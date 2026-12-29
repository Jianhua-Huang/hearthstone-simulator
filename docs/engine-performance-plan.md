# 性能与诊断

优化前固定代码版本、模式、牌组、随机种子和操作预算。优先比较合法动作、操作接受情况、玩家视图、最终状态和随机行为。只比较成功操作会漏掉先回滚再重试的错误。

## Release / Debug 运行模式（2026-11-01）

正常对战和强化学习默认使用 `RuntimeMode.RELEASE`（`release`），保留原生内存帧与缓存路径；`RuntimeMode.DEBUG`（`debug`）开启逐动作状态、历史和结算边界审计。成功日志只记动作、对局标识、前后位置、分段耗时、结算/事件总数、队列峰值及已有状态摘要；失败再附最近32项结算类型、异常原因链和堆栈。不扫描事件分类、不写成功动作的完整步骤列表、不为日志额外复制状态或计算摘要。两种模式共用原结算器、支付/目标/候选与随机处理；合法操作、事务回滚、信息隔离和外部读档校验始终保留。模式本身不是稳定版本认证，发布稳定性仍由对应版本的验收决定。

模式是宿主运行配置，不进入快照、回放身份、状态摘要或玩家DTO。`Game.from_scenario`、`Game.from_decks`、`Game.from_snapshot` 及 `replay` / `load_replay` 接受关键字 `mode='debug'`；默认都是 `release`。已有对局只在动作边界设置 `game.runtime_mode`；`game.runtime_audits` 保留为兼容布尔别名。clone继承模式但使用独立空诊断缓冲区；从快照恢复需由宿主明确传入模式。`game.audit()` 仍可在release中按需检查独立副本。

Python调用示例：

```python
from hs_sim.engine import Game, RuntimeMode

game = Game.from_scenario(scenario, registry, mode=RuntimeMode.DEBUG)
game.apply(action)
records = game.debug_records  # 宿主最近128次动作的独立记录副本
```

命令行的 `demo` / `simulate` / `match` / `replay` 和测试服务统一使用 `--mode release` 或 `--mode debug`。debug默认写入 `outputs/engine-debug/cli-进程号.jsonl` 或 `server-端口-进程号.jsonl`，可用 `--debug-log 路径` 指定文件；release不接受此调试日志参数。每文件5MiB轮转，保留两个旧文件。库调用默认只保留内存记录，可使用 `hs_sim.engine.runtime.debug_log(path)` 上下文启用JSONL。独立训练进程使用各自日志文件。

```powershell
python -B -X utf8 -m hs_sim demo --mode debug --max-actions 3 --debug-log outputs/engine-debug/demo.jsonl
python -B -X utf8 -m web_ui.server --port 8770 --mode release
python -B -X utf8 -m web_ui.server --port 8770 --mode debug
```

详细记录覆盖 `Game.apply` 的成功与失败，包括非法原生动作和审计失败；保留异常原因链以及已丢弃事务的位置和结算步骤，不逐步复制全知快照。记录为宿主调试材料，可能包含原生命令实体ID和异常消息，不通过玩家/HTTP数据接口导出。日志写入失败不改变已完成动作或原异常。release不构造调试记录、不做分段计时、不输出引擎详细日志；既有HTTP/浏览器耗时日志保持其独立用途。测试加牌/法力调整、实验卡场景和新会话继承服务启动时的模式，不让读档操作悄悄切换模式。已启动进程不自动改模式。

## 固定对局对照

在项目根目录运行，输出目录每次使用新名称。

```powershell
python -B -X utf8 tools/rl_throughput_bench.py --host match --strict --seeds 1010 1049 --output outputs/check-before
python -B -X utf8 tools/rl_throughput_bench.py --host match --strict --seeds 1010 1049 --output outputs/check-after
python -B -X utf8 tools/rl_throughput_bench.py --compare outputs/check-before/report.json outputs/check-after/report.json
```

如规则本身发生有意修改，应定位首次差异并用专项测试解释。计时比较时区分首次构建、查询、提交、视图与复制开销。单局提速不能推断整体性能。
