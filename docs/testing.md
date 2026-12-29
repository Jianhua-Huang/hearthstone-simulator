# 测试运行与影响范围筛选

本文件说明日常增量验证与阶段全量验证的工具用法。验收结论与实际运行记录仍只在[项目状态](project-status.md)和[机制清单](mechanism-backlog.md)登记。

## 运行器

统一入口 `tools/run_tests.py`，每个测试模块在独立子进程中运行，输出目录必须新建：

```powershell
python -B -X utf8 tools/run_tests.py --workers 8 --keep-going --output outputs/新的目录 test_模块A test_模块B
```

- 省略模块名即全量发现。`--source` 可指向冻结副本（例如 `git archive` 导出），这样运行期间可以继续修改工作区；源码守卫只核对被测副本。
- 干净导出没有本地 `outputs/` 和被 Git 忽略的客户端提取文件，和别人克隆仓库后的环境一致。测试只能通过 `hs_sim.reference_inputs.reference_path` 读取历史来源；需要客户端提取（`data/extracted/cards.json`）的比对通过 `tests/local_inputs.py` 读取，文件缺失时显式跳过并写明原因。

## 构建模板（测试提速）

完整本地注册表一次构建要 5～10 秒，而大量测试模块会在同一进程里反复构建。`hs_sim.engine.build_templates.templated` 装饰了代表包、构筑注册表和三个 CN37 格式构建函数：同一进程第一次照常构建，同时保存一份私有模板；之后返回模板的独立副本（约 30 毫秒）：

- 可变容器全部复制；深层不可变的冻结记录、元组、函数共享；
- 闭包引用了被复制对象的回调（大多数卡牌行为闭包引用了注册表）会被重建，并绑定到副本；
- 只有当所有已加载 `hs_sim` 模块的全局变量、其中定义的类属性、公开模块级容器都保持原样时才复用模板；测试用 `patch` 改了注册函数、数据路径或类属性时，自动退回到重新构建；
- 遇到无法安全复制的对象，该构建入口退回到每次重新构建；`HS_SIM_BUILD_TEMPLATES=0` 可全局关闭。

重新应用同一个补丁（同一定义重新创建的函数，代码、全局、默认值和闭包内容都相同）视为未变，照样复用。注册表的逐卡校验、指纹行和身份守卫遍历另由 `hs_sim.engine.record_memo` 按记录复用，`HS_SIM_RECORD_MEMO=0` 可关闭。

`tests/test_build_templates.py` 验证副本与新建结果的指纹一致、完整 CN37 宿主对局快照一致、副本之间互不影响、补丁会触发重新构建。

## 影响图与受影响测试

按静态导入关系筛选几乎没有效果：引擎大量使用函数内导入，而构建注册表又会导入所有卡牌模块。所以改为按实际执行情况筛选。

1. 记录影响图（每个基线做一次，可以和阶段全量合并进行）：

   ```powershell
   python -B -X utf8 tools/run_tests.py --workers 10 --keep-going --impact --output outputs/新的目录
   ```

   每个模块记录自己执行过的仓库函数（Python 3.12 `sys.monitoring`，每个代码对象只记首次调用）和读取过的 `data/` 文件，合并为 `impact-map.json`。

2. 按工作区或某个提交范围筛选，并可直接运行：

   ```powershell
   python -B -X utf8 tools/select_tests.py --map outputs/基线/impact-map.json
   python -B -X utf8 tools/select_tests.py --map outputs/基线/impact-map.json --base master --run --output outputs/新的目录
   ```

   改动行落在某个函数内时，选中执行过该函数（或其中嵌套代码）的模块；改动在函数外、函数在影响图中未出现、或文件未被记录时，退回到"执行过该文件任何代码的模块"；数据文件改动选中读过它的模块；改动了的测试模块总是选中自身。

影响图会随代码变化而过时：新增或改名的调用路径可能被漏选。大改动之后要重新生成，阶段和发布的全量义务不变。筛选结果不能替代全量结论。

## 在远程 macOS 主机上跑全量

M3 Ultra（24个性能核）单核跑测试约为本机 i5-12600K 的2.3倍，22进程全量约16分钟。连接方式与凭据不在本仓库保存。步骤：

1. `git archive` 导出要验证的提交，上传后解压到以提交号命名的新目录。
2. 用 miniforge 建独立的 Python 3.12 环境，按 `requirements.txt` 安装依赖。
3. 本机 `outputs/` 中被批次证据引用的文件不随仓库分发，需要完整执行时打包同步到该目录的 `outputs/`；不同步则相关测试显式跳过。
4. `python -B -X utf8 tools/run_tests.py --workers 22 --keep-going --output outputs/新的目录`，跑完把 `result.json` 和 `test-times.jsonl` 取回本机 `outputs/`。

单个模块是一个进程，墙钟时间不低于最慢模块（目前约2～3分钟）。

## 何时跑全量

- 阶段收尾、合并到 master 或为训练固定版本之前；
- 修改了几乎所有对局都会经过的公共层：复制、事务与回滚、事件发布、序列化与快照格式、待选恢复、注册表冻结与指纹、RNG；
- 更换 Python 版本、解释器或机器；
- 大范围机械性改动（批量重命名、迁移数据路径、改卡牌定义格式）；
- 定期体检，可安排在后台或夜间。

其余情况优先使用影响图筛选，并辅以专项测试和 `tools/rl_throughput_bench.py --strict` 这类逐步行为对照。全量结果须对照同一基线逐用例比较，不把部分完成的运行当作全量通过。
