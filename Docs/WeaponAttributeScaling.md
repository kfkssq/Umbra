# 武器主属性补正（2026-11-27）

## 当前配置与来源

本次补齐42份已有武器配置：GeneratedEquipment V1的10份、V2的20份、SchoolPilot的12份。两个已配置旧式加法补正的测试武器保留原值；无武器引用的盾牌/未开放武器类型不凭空新增攻击配置。徒手仍是固定AD10/AP0。

共享配置 `/Game/Balance/V1/DA_WeaponScaling`：D=0.40、C=0.75、B=1.10、A=1.50、S=1.85，物理/魔法K均100。这是参考法环分段收益后的 Umbra 调参值，并非逐武器复刻。四属性收益读取独立的 `/Game/Balance/V1/CT_WeaponAttributeBenefit` 同名行，0–99 每整数点采样、点间线性插值，99 之后常量外推。旧 CT_AttributeScaling 保持原样，避免改变两个旧加法补正测试武器。

每武器的 Damage.CombatGrades 按力量/敏捷/智力/信仰排序；表行优先于旧 CurveFloat，None不贡献。Tooltip的四项GradeOverride同步战斗评级，避免显示为空。所有新增武器使用乘法模式且旧通道Scaling为空；不叠加两套补正。

公式：强化倍率 U=1+0.04×Clamp(UpgradeLevel,0,25)，负强化等级拒绝。物理倍率 P=1+U×(力量评级系数×f(力量)+敏捷评级系数×f(敏捷))/100；魔法倍率同理使用智力/信仰。每伤害类型的基础区间均值乘对应倍率、需求满足率H，再按既有主副手贡献及装备百分比修正得到GAS AD/AP。没有魔法伤害通道的武器不会凭智力产生AP。H和补正是两件事，加点可能同时解除门槛惩罚并提升补正。

## 武器评级

|类型|力量|敏捷|智力|信仰|
|---|---|---|---|---|
|匕首、连枷、矛、镰刀、爪、武士刀|D|B|—|—|
|双头剑、戟、单手剑、重刺剑|C|C|—|—|
|单手锤、单手斧、双手剑、拳套|B|D|—|—|
|双手锤、双手斧、巨型武器|A|—|—|—|
|鞭、刺剑|—|A|—|—|
|普通火把/火焰学派|—|—|C|C|
|雷电学派|—|—|D|B|
|寒冷/毒素学派|—|—|B|D|
|光耀学派|—|—|—|A|
|暗影学派|—|—|C|C|

学派混合剑在上述魔法评级之外增加力量C/敏捷C。所有武器保留原始伤害通道、基础区间、需求、词缀和资源引用。

## 编辑器生成与维护

`Scripts/weapon_scaling_tuning.py` 是上述评级和系数的统一作者源；`Scripts/configure_weapon_scaling.py` 配置42份非旧加法武器并保存共享规则与独立收益表。它保留已有旧式Scaling，不改CT_AttributeScaling内容，不触碰库存实例，不修改历史掉落掷值。迁移报告：Saved/WeaponScaling/assets.json。

重新生成随机装备和学派武器的脚本已调用共享作者源；首次生成前运行配置脚本建立共享规则。迁移同步已有随机装备的recipe元数据中本次明确修改的字段，保留来源及版本信息。其他人工调参冲突仍由原脚本拒绝覆盖。全量BalanceV1继续维护旧曲线，新 CT_WeaponAttributeBenefit 由 weapon_scaling_tuning.py / configure_weapon_scaling.py 独立维护。

## 验证

`Scripts/smoke_weapon_scaling.py` 在PIE使用真实已保存WeaponProfile、无额外词缀/需求的临时ItemDefinition，经装备组件装备每个配置，使用Progression.AllocatePrimary依次分配四属性各20点，与独立公式比较AD/AP，并检查副手贡献与卸下还原。临时测试定义不保存为资产。实际结果与验证边界见Progress.md。


## 2026-11-27：软上限与强化补正

力量/敏捷参考法环 correction graph 0：1→0%、18→25%、60→75%、80→90%、99→95.42857%。1–18 使用 t^1.2，18–60 使用 1−(1−t)^1.2，之后线性；18 是分段转折，主要软上限为60/80。智力/信仰参考 graph 4：1→0%、20→40%、50→80%、80→95%、99→100%，分段线性；20/50/80后每点收益递减。0–1收益为0，99之后封顶的是武器收益，并非禁止继续加属性。

强化参数属于 DA_WeaponScaling：UpgradeScalingPerLevel=0.04，MaximumScalingUpgrade=25。+10为基础补正的1.4倍、+25为2倍；不额外提高基础武器伤害。攻击公式为 Base×物品等级因子×需求满足率×[1+U×Σ(评级系数×收益)/100]，副手再乘一次贡献率，装备AD/AP百分比仍在现有GAS发布前应用。等级/强化/需求互相独立。None始终零补正，没有魔法通道不会凭空产生AP。

Tooltip评级仍展示+0基础评级，强化提高内部精确系数，并未自动重分配字母等级。实例UpgradeLevel经过装备组件传入派生计算，主副手独立，卸下/换装会重置，禁止修改共享WeaponProfile来存储强化等级。

参考数据：[法环 v1.17 固定版本导出](https://github.com/ThomasJClark/elden-ring-weapon-calculator/blob/3539d87e446f3b9d5b94157f8a2023e28ffea7d2/public/regulation-vanilla-v1.17.js)、[ERDB伤害计算实现](https://github.com/EldenRingDatabase/erdb/blob/master/src/erdb/utils/attack_power.py)。法环按武器/伤害通道选择曲线与强化表，Umbra此版本按物理/魔法两侧使用统一曲线；固定4%强化成长是Umbra设计，不是法环通用常数。

强化服务边界：已有铁砧按钮仍是占位，未新增费用、扣材料、交易或可点击强化操作。本次完成实例强化等级的战斗收益。PIE通过仅编辑器可用的 EquipScalingTestInstance 构造独立强化实例，走真实 EquipInstance/GAS/派生快照，不模拟铁砧消费。加点走真实 Progression 和 WBP 按钮。不能将本次结果表述为完整铁砧强化流程验收。

验证命令：Umbra.Attributes.MultiplicativeWeaponRules、Umbra.Attributes.WeaponSoftCaps；Scripts/smoke_weapon_scaling.py、Scripts/smoke_weapon_scaling_inventory.py。当前结果见 Docs/Progress.md，Saved/WeaponScaling 下保存本次报告。

本次结果（2026-11-27）：完整编译成功；3项Automation通过；42武器×5组属性×4个强化等级的840组AD/AP对照及软上限/副手/卸装共1703项PIE检查通过；真实库存WBP加点AD43.7032→60.4184、AP31.8484→44.6400，剩余19点。详见Progress.md本日验证记录（含进程退出码与服务流程边界）。

## 2026-12-02 精铸统一为装备升级（取代升级仅提高补正的规则）

现役UpgradeLevel仍为0～25，倍率由DefaultGame.ini的[/Script/Umbra.UmbraUpgradeRules] IncreasePerLevel=0.04控制。武器的等级调整后基础区间、防具等级调整后固有护甲/魔抗、固定与随机词缀均按+0值×(1+0.04×等级)读取。等级防御先按原规则取整，再乘升级倍率，避免每级截断。主副手各自只乘一次；人物属性收益曲线、需求效率、基础攻速和GAS标准化保持原链。武器旧UpgradeScalingPerLevel/MaximumScalingUpgrade字段仅留作资产兼容，不再改变补正系数；不是同时放大基础与评级。+25使装备基础值翻倍，人物最终威力若还受到装备主属性/增伤词缀影响，不保证只翻倍。

原始RolledAffixes.Value、CandidateValues、SelectedTier、AffixTierId和GUID不改。GetEffectiveAffixes提供临时有效值，装备GE、Tooltip和学派解析共同读取；X类倍率只放大超出1的增量。CooldownReduction、ResourceCostReduction首轮保持原值；重量、需求、基础攻速及特殊机制不升级。没有新增精铸等级字段、重点强化、随机跳级、重置或回火规则。旧实例强化等级保留但收益按上述新公式重算；超出0～25的实例拒绝，不静默裁剪。已有+0装备行为保持。
