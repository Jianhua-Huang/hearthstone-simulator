# 卡牌与数据入口

| 需要查找的内容 | 位置 |
| --- | --- |
| 固定来源数据 | [运行输入](../data/reference/) |
| 牌面与来源清单 | [卡牌数据](../data/cards/) |
| 实际行为与注册 | [卡牌模块](../hs_sim/cards/)、[构筑注册表](../hs_sim/cards/constructed.py) |
| 本地目标与生成范围 | [本地格式](../hs_sim/local_pool_format.py) |
| 代表卡演示 | [代表卡注册表](../hs_sim/engine/representative.py) |
| 网页预设与自动对战共用牌组 | [兆示萨与控制牧](../web_ui/autoplay_decks.json) |

新卡按[接卡流程](card-integration-plan.md)核对原始记录、衍生牌和已有公共能力。示例可看[历史抉择](../hs_sim/cards/past_choice_source.py)和[对应测试](../tests/test_past_choice_source.py)。正式支持范围见[项目状态](project-status.md)。
