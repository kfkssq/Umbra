# Greystone 冲刺重做（2026-11-30）

2026-12-07补记：用户要求Rogue采用相同冲刺时序与转向控制，现已派生独立Rogue定义和持弓动画。当前实际Greystone冷却资产值为0，历史5秒说明不代表当前值。详见 [Rogue冲刺与转向](RogueDashAnimationReview_2026-12-05.md) 末节；本次未修改Greystone资产。

用户审核后实施：保留5米距离与5秒冷却，Greystone位移延长至0.55秒，动作独立制作为0.7秒，补足持剑姿势与收尾。没有新增无敌、穿敌或伤害规则。Sparrow继续使用原0.32秒定义和自己的动画。

## 原因与修正

旧运行时以Montage长度/位移时长作为播放倍率，0.966667秒动作被压到0.32秒，约3.02倍速。旧进度曲线是17点的1-(1-t)^2，5米位移首段约30.3m/s，随后持续减速，缺少加速阶段。

新版使用原项目重定向序列为基础，通过匹配版本编辑器的AnimationDataController制作独立60fps副本。时间分段为0–0.08秒准备、0.08–0.42秒主体、0.42–0.55秒落脚、0.55–0.70秒恢复；上臂/锁骨混入72% Greystone原生Idle姿势，手指/握剑局部姿势使用原生持剑姿势。根锁定且禁用动画根运动，仍只有CharacterMovement负责实际位移。最终观感以渲染PIE与用户审看为准，不把自动重采样当作手工动画验收。

进度曲线改为33点平滑起止的t²(3-2t)，时间与距离均归一化，理论峰值约13.64m/s。蒙太奇0.06秒混入、0.12秒混出。正常位移结束允许恢复动作继续，取消/死亡/眩晕/冻结仍停止动画和位移；新的攻击可通过原蒙太奇槽替换收尾，不额外增加输入锁。

注意：旧历史采样用Montage_IsPlaying，返回false也可能处于混出，不能据此断言姿势瞬间消失。新版检查使用Montage_IsActive，并结合截图检查。

## 配置与覆盖

| 内容 | 配置入口 |
|---|---|
| Greystone距离/时长/冷却 | `/Game/Skills/Survival/DA_GreystoneEvade`：500cm/0.55秒/5秒，BP_UmbraPlayerState第8技能引用 |
| 进度 | `/Game/Skills/Survival/C_GreystoneEvadeProgress` |
| 动画与蒙太奇 | `/Game/Skills/Survival/Animation/AS_Greystone_Evade_Weighted`、`AM_GreystoneEvade_Weighted` |
| 独立播放时序 | BP_UmbraPlayerState.SurvivalComponent.bUseAuthoredDashTiming=true；原生默认false，保留旧角色行为 |
| 重建入口 | `Scripts/configure_greystone_evade.py`，会重写以上派生资产与六件护符配置，不修改供应商源动画 |

旧configure_survival_polish.py保留已启用独立时序的动画引用。日常微调直接编辑新版资产；重跑新版制作脚本会覆盖上述调参。

## 初始护符与手动验证

初始背包保留36件既有测试物品，追加六件`[验证] 火焰/雷电/寒冷/光耀/毒素/暗影·冲刺护符`，共42件，不自动穿戴。资产位于`/Game/Balance/StarterPreview/DA_Item_EvadeTalisman*`，使用现有正式单学派生成Profile、词缀预算和学派解析，不硬编码显示学派。重复运行配置脚本不重复添加引用。

开始新的Greystone PIE，打开背包装备一件护符，空格冲刺。当前只有火系有独立火焰特效，其他五系与无饰品使用普通尘土。多个护符同时穿戴时取**最早装备且仍在身上的第一件**，与饰品格位置无关；逐个验证时先卸下其他护符。卸下第一件后顺延，再穿回会排在末尾。重新PIE重新发放；本次没有新增存档。

## 验证入口

- `Umbra.Skills.Survival.Definitions`：资产、曲线、时长与独立恢复契约。
- `Umbra.Inventory.InitialTestItems`：42件完整发放、六护符学派、36件技能样品、实例唯一性、重复初始化不增发。
- `Scripts/smoke_greystone_evade.py`：渲染PIE中实际开局护符穿脱、学派与火焰选择、五米位移、收尾与中断，普通/火系/慢放截图；`-LegacyEvadeReview`仅在内存中恢复旧配置用于对照，不保存。
- `Scripts/smoke_survival_skills.py -GreystoneEvade`：既有药水、碰撞、冷却、中断与死亡门控回归，输出Saved/GreystoneEvade/Behavior。

当前验证结果将在完成本轮PIE后记录。多人、打包、复杂坡地与人工音频试听不在本轮验证范围内。
