# 开局技能与学派验证包（2026-11-25）

六个主动技能在 GrantInitialAbilities 中统一授予 1 级，初始技能点仍为 1，用于后续升级到最高 5 级。正式解锁流程和分支暂不实现。普攻不变。

`/Game/Blueprints/Player/BP_UmbraPlayerState` 的 InitialInventoryItems 保留原剑、锤两件，并增加 22 件 [验证] 装备；进入新关卡／新 PIE 时放入背包，不自动穿戴。重复初始化不会重复发放；没有新增跨会话存档。

- 6 件混合直剑：六元素各一件，可放主手或副手，使用正式等级 1 武器预算，物理／元素比例 60%／40%。
- 6 件单元素 A 增伤防具：火／光在头，雷／毒在手，冷／暗在腿。
- 6 件单元素抗性胸甲：六元素各一件。
- 4 件无学派对照：头、胸、手、腿。

这些专用模板全部物品等级 1、无属性门槛；A／抗性件为一条随机词缀，强制选择正式 T3 区间以方便观察（A 为 9～11%，抗性为 6～8%）。武器及无学派对照为普通品质。它们是人工验证组合，不代表正常掉落概率。穿脱使用同一实例 GUID／掷值，普通掉落表不修改。

编辑位置 `/Game/Balance/StarterPreview`，可重复生成入口 `Scripts/configure_starter_preview.py`。初始发放对有 GenerationProfile 的模板调用现有 Generate→AddInstance；旧固定模板仍走 AddItem。模板只改变测试来源约束，伤害、面板、学派和 Tooltip 继续走现役链路。

验证脚本 `Scripts/smoke_starter_preview.py`：真实 PIE 检查 22 件入包、28 次主副手／防具穿脱、学派与 Tooltip 一致、完整实例不变、6 技能栏已授予且未锁定；不消耗技能点施放一级斩切波，AD=37.2，实际生命损失 82.080078，预期 82.08。六技能逐个完整释放、联机、打包及人工鼠标操作未在本次覆盖。

最终完整构建成功；Umbra.Inventory.InitialTestItems 自动化 1/1 Success、0 warnings/errors，覆盖六技能均为 1 级、24 件总开局物品完整发放、重复初始化不重复发放、移除后不补发。隔离测试显式注册 GAS 属性集以匹配实际 possession 初始化。证据 Saved/StarterPreview/Automation 与 pie.json；新增资产 LFS filter 已核对。

2026-11-25 扩充：新增 11 件次要属性头部样品，验证包现为 33 件，连同旧剑锤共 35 件。详见 [SecondaryStats](SecondaryStats.md#2026-11-25-正式池恢复)。各样品仅一条对应属性，无学派；正式池同步接回，词缀不显示 T1 等字样。
