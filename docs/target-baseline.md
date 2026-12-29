# 目标版本与代表卡基线

[历史目标](../data/targets/local-2026-09-23.json)和[代表卡清单](../data/support/m1-representatives.json)用于复现实验与检查数据结构。它们和标准对战入口属于不同的验证范围。当前运行输入见[数据说明](../data/reference/README.md)。

## API 与维护

```python
from hs_sim.targets import load_baseline, summarize_baseline, validate_baseline

baseline = load_baseline()
validate_baseline(baseline.target, baseline.support)
print(summarize_baseline(baseline))
```

`load_baseline(target_path, support_path=None)` 可读其他目标文件；默认从目标文件相对位置加载 `support_file`。返回对象是普通 JSON 数据的独立副本，调用方可用于报告，不会触发导入卡牌、动态执行代码或下载文件。

每次完成一个增量：

1. 对照机制和卡牌记录更新实现状态及限制，未接入的效果仍明确拒绝。
2. 实际运行相关测试后再登记 `internal_tests` 证据；引用具体测试位置和本次验证结果。
3. 增加或修改代表卡时，从锁定源快照复制真实记录并重算 `data_sha256`；规则手写实现与来源数据分开。
4. 新规则证据区分“官方描述”和“具体校准记录”。不要因找到了一个官网链接就升级为 `officially_calibrated`。
