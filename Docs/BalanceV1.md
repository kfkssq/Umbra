# 初始数值配置 V1（2026-11-25）

权威输入为本轮用户附件及随后给出的具名技能映射；不是暗黑 4 的掉率或经验数据。数据源为 `Scripts/balance_v1_data.py`，UE 幂等生成入口为 `Scripts/configure_balance_v1.py`。

## 编辑位置与优先级

### 2026-12-02 角色生命调整（LoL 参考）

按用户要求采用英雄联盟生命方案；当前共用角色成长表选用盖伦基础生命690、生命成长98作为原型基线，未引入英雄间差异。[数值参考](https://wiki.leagueoflegends.com/en-us/Garen)、[成长公式参考](https://wiki.leagueoflegends.com/en-us/Champion_statistic)。

`HP(L) = 690 + 98 × (L−1) × [0.7025 + 0.0175 × (L−1)]`。1级690、2级760.56、18级2356；保留Umbra的30级上限，19～30级按同式外推，30级4128.82（并非LoL官方30级数值）。不提前取整，显示仍由既有UI格式化。替换原180基础、每级12的线性方案。

作者源为 `Scripts/balance_v1_data.py::character_health`，运行时读取 `CT_CharacterGrowth.MaxHealth`；基础生命之后仍叠加现有装备/GE修正。`ApplyGrowth`在已绑定成长表但MaxHealth行缺失时后备690；没有绑定成长表时不执行该成长函数。单项更新脚本 `Scripts/configure_player_health_growth.py` 只替换MaxHealth行，并比对其余行完全一致；不要为此运行会重写其他配置的全量生成入口。现有按最大生命比例计算的技能自然读取新生命值，未修改其比例。

生命回复已由 `UUmbraAbilitySystemComponent::StartSecondaryRecovery/PulseSecondaryRecovery` 接入：初始化属性/绑定Avatar后启动，权威端每0.25秒读取当前GAS HealthRegen（生命/秒），按实际游戏时间差通过瞬时GE恢复生命，封顶MaxHealth；零生命或State.Dead不回复，无脱战条件。治疗加成不乘到被动回复上。此次仅检查该链路，不改HealthRegen来源、回复预算或加入盖伦被动。PIE验证脚本 `Scripts/smoke_player_health_growth.py`，结果见 `Docs/Progress.md` 本日记录。

本次主地图实际开局角色回读HealthRegen=0，缺血观察3.019秒恢复0；临时测试值10生命/秒在2.993秒内恢复29.924，满血封顶及零生命不复活通过，测试值未保存。回复机制已接入，但当前开局配置没有被动回血预算；不能把这两点混为一谈。

- `/Game/Balance/V1/CT_CharacterGrowth`：角色 1～30 级经验、基础生命／资源、四主属性基础值、逐级奖励点数。PlayerState 的 ProgressionComponent.CharacterGrowth 读取；未引用时保留旧成长规则。
- `/Game/Balance/V1/CT_EnemyGrowth`：敌人等级经验。EnemyGrowth.Experience 覆盖旧固定 ExperienceReward，ExperienceMultiplier 配置普通／精英／Boss 倍率。
- `/Game/Balance/V1/CT_AttributeScaling`：主属性收益曲线。已有非线性 CurveFloat 按整数投入采样迁移；武器原有评级系数及 K 不改，BenefitRows 指定的表行优先于旧 CurveFloat。没有旧收益曲线的评级不凭参考样例补造系数。
- `/Game/Balance/V1/CT_SkillGrowth`：技能等级 1～5，使用实际技能 ID 对应的行。物理曲线用于斩切波、剑刃风暴、跃击、复苏落地；复苏熔岩另用总量行；护盾另用基础值和 AP 行，最大生命比例固定 0.08。
- `/Game/Balance/V1/DA_GenerationBalance`：共享梯度概率、等级带稀有度概率、Boss 稀有度权重、部位类别权重、稀有度词缀数量、平值等级缩放及武器等级点伤预算。
- 同目录 `DA_Affix_*`：家族、类别、部位、六档区间及原生单位精度；`DA_AffixPool` 为具体词缀权重；`DA_Generation_Equipment` 为现役生成引用。
- `/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype`：普通敌人装备掉落入口；V1 目录精英／Boss 表定义对应额外次数和条件类别概率。源表快照 `DA_Loot_PreBalance` 供重复生成使用，不是运行时掉落表。
- `/Game/Items/Rules/DA_SchoolRules_Prototype`：新增 BalanceV1 预算组以 T5 上限为所有六档共用分母，增伤与抗性共同竞争；旧预算组保留供旧实例解析。
- `/Game/Balance/V1/DA_DamageRules`：新百分比专抗模型，K=100+10×攻击者等级，专抗上限 0.7；未迁移的测试／旧规则资产仍可使用旧评分模型。

## 生成与单位

单条词缀先按部位类别权重，再按家族权重，再按具体词缀权重选择。过滤互斥、重复目标及无法完成足额生成的选择后重新归一化。家族及具体权重未在原表给出，初始采用 1；不把类别百分比误作词缀权重。

T1 最低、T6 最高。选中档位后按该档显示精度等概率抽值；生命、护甲、魔抗抽值后乘物品等级缩放并四舍五入。新实例继续保存 AffixTierId、实际 Value、候选值和 SelectedTier，SelectedTier 仍为候选下标。拾取／装备不重掷；实例记录 Capture/Restore 保存同一值。项目目前只有实例序列化边界，没有完整磁盘存档系统，本轮不宣称完成存档 UI 或跨会话玩家成长保存。

数据源百分比使用展示单位；生成 UE 词缀配置时除以 100，GAS 直接使用原生小数，Tooltip 再格式化为百分比。主属性及生命／护甲平值不作百分比转换。攻击力／法强百分比在最终面板汇总后各乘一次，不添加武器原始点伤到技能。

## 技能与成长边界

普攻单击 100% AD，回资源 8；基础攻击周期为 1 秒，攻击动作保留现役配置。斩切波 30+140%AD，逐级 +6 基础和 +0.05 AD；剑刃风暴整次 60+300%AD，逐级 +12 和 +0.10 AD；跃击 55+185%AD，逐级 +10 和 +0.07 AD；复苏落地 40+120%AD，逐级 +8 和 +0.04 AD；熔岩整段 60+180%AP，逐级 +12 和 +0.07 AP；护盾 50+60%AP+8%最大生命，逐级 +10 和 +0.03 AP。

现役环绕剑按持续时间／环绕周期的向上取整次数分摊完整释放预算，并限制每目标最多该次数；离开范围、提前收回或未全部命中不会补发伤害。普通有限段风暴按 PulseCount 分摊。熔岩按实际计费时间比例分摊总量，并补齐末尾不足一跳的时间。

等级奖励点数和 GAS AbilitySpec.Level 分开。原型阶段六主动技能初始等级为 1 且全部可用，技能树现有按钮消费一点升级，最多 5 级；初始技能点保留，正式解锁流程以后设计。升级或加点在服务端校验余额，活动中的技能不能改等级；多级奖励逐级发放，满级不再奖励。角色面板四个主属性行在有剩余点数时显示 [+]，点击消费一点；AllocatePrimary 是玩家拥有组件上的 Server RPC，服务端重新校验余额。

两个互斥机制分支尚无行为数值，现有占位节点保持不可购买，不用空事件冒充实现。战意、治疗、技能动作时间／冷却／消耗和已有专属表现保留现值；不把附件原型的动作时间强套到用户重新指定的技能。跃击采用附件明确的 20% 转化份额和额外 20% AP；其他未指定的统一附魔数值不擅自补造，保留已有独立配置。压制没有获批触发条件，不向普通词缀池投放自动压制。

## 本轮验证

- UE 5.8.2 `UmbraEditor Win64 Development` 最终完整构建成功（2026-11-25）。仍有现有引擎弃用、MSVC 非首选版本等警告，不代表全日志无警告。
- UE 实际保存 892 个配置相关资产（含已有资产更新）；新 Balance/V1 目录含 477 个 uasset：4 张 CT、34 个词缀定义、432 个主副手模板，以及 7 个共享／掉落／规则资产。新增二进制 LFS filter 检查通过。具体保存清单为 `Saved/BalanceV1/assets.json`。
- 最终 Automation：`Umbra.Balance.V1`、`Umbra.Equipment.SchoolBudgets`、`Umbra.Skills.LevelDamageSnapshot`，3/3 Success、0 失败。V1 使用实际表执行 1000 个固定种子抽样，得到 104 件装备、0 次生成失败，验证稀有度条数及实例 Capture/Restore 的 GUID／已掷值一致；验证升级、连续升级到 30、主属性分配、87 主属性总点数及 30 技能总点数。1000 次为运行时抽表，不冒充 1000 次 PIE 击杀。
- 最终渲染 PIE `Scripts/smoke_balance_v1.py` passed：22 次正常敌人死亡获得一件等级 1 魔法防具（生命词缀 T1，最终值 4），实际拾取／装备成功且载荷不变；120 经验令角色 1→2，奖励 3 主属性点，技能点由 1→2；学习斩切波消费 1 点。新存活靶标无盾、无防御、关闭暴击，AD=10，投射物快照为等级 1、基础 30、系数 1.4，生命 10000→9956，实际损失 44，符合设计。
- 证据：`Saved/BalanceV1/Automation/index.json`、`Saved/BalanceV1/pie.json`、`Saved/BalanceV1Configure.log`、`Saved/BalanceV1Automation.log`、`Saved/BalanceV1PIE.log`。早期 PIE 测试夹具选到死亡对象／读取未暴露属性已修正，不能用早期失败日志替代最终结果。
- 未验证：联机、打包、所有技能／所有等级的完整战斗矩阵、主属性与技能树的人工点击体验、跨会话完整存档；本轮未执行完整 Umbra.* 测试集。原型地图没有据此新增精英／Boss 摆放。只保存了对应掉落配置及来源标签接入。

## 补充值与尚待设计

- 原表未给出的家族／具体词缀权重初始均为 1；武器没有独立攻击频率配置，当前按每秒一次参考预算使用，既有评级系数与门槛保留。
- 旧材料来源保持独立 10% 抽取，不占装备类别条件概率。旧实例保存值不重写；历史评分单位抗性在正式配置装备应用／显示时适配为比例，不改变保存的掷值载荷。
- 技能互斥分支的具体行为、压制触发条件、尚未定义的元素变异需后续设计。没有新建空占位 CurveTable，也没有将未定义行为宣称为完成。
- 未定的敌人生命／攻击成长公式沿用当前值，CT_EnemyGrowth 仅包含本次已给出的经验曲线。

2026-11-25 后续补齐：正式池从 34 项扩为 45 项，恢复之前 11 项次要属性，暂沿用原型数值；完整生成脚本已同步。梯度 ID 仅用于内部计算／保存，词缀文字不显示 T1～T6。最新范围与验证见 [SecondaryStats](SecondaryStats.md#2026-11-25-正式池恢复)。

2026-11-25 后续规则：力量／敏捷／智力／信仰已从随机词缀池移除，正式池现为41项；旧词缀定义保留供旧实例解析，不重写已掷值。主属性加点、武器补正、固定装备属性不变。完整V1生成、次要属性修复及随机装备导入脚本已同步排除主属性。


## 2026-11-27 角色加点默认值与按钮

新会话在 ProgressionComponent.InitializeGrowth 一次性发放主属性点99、技能点99；CharacterGrowth 可选行 InitialPrimaryPoints / InitialSkillPoints 优先，缺失时使用原型后备99。与逐级 PrimaryPointsAward / SkillPointsAward 分离，不因重新打开菜单或重新绑定角色补发。四项基础值继续由 CT_CharacterGrowth 的 Strength / Dexterity / Intelligence / Faith 行提供（各10），已分配点数叠加到 GAS 基值，装备仍走原有修正链。

角色 WBP_PrimaryAttribute 增加“可分配点数”栏，WBP_StatEntry 的 AllocateButton 独立加号消费一点；不再点击整行加点。StatsPanel 订阅成长变化，刷新余额及全部行，零余额禁用加号，升级奖励重新启用。服务端继续校验余额与属性枚举。技能页沿用既有 AvailablePoints 与学习按钮。可编辑布局由 Scripts/configure_primary_allocation.py 调用编辑器辅助函数保存，二进制只能由匹配编辑器改动。

验证入口：Scripts/smoke_primary_allocation.py（PIE初值、四按钮、余额、超额拒绝、耗尽禁用、升级刷新、技能扣点）；Umbra.Balance.V1 断言已同步99初始预算。实际执行结果见 Progress.md。


2026-11-27：已补齐42份现有武器的主属性补正，接入共享 DA_WeaponScaling 与 CT_AttributeScaling，并同步Tooltip评级和随机装备/学派武器生成作者源。原测试剑/锤旧补正保留，徒手不变。评级表、公式、参数覆盖顺序及PIE验证见 [武器主属性补正](WeaponAttributeScaling.md)。此项覆盖此前学派武器全None、评级尚未配置的历史记录。

2026-11-27：装备基础数值由 [EquipmentProgression](EquipmentProgression.md) 后续层完善：武器基础速率与等级单击预算、基础魔抗成长、真实来源重量、轻中重甲和双槽武器。旧主副手两份模板只保留兼容ID，正式掉落合并；完整作者脚本末尾自动应用新层。

2026-12-01：现役生成的品质职责已由六品质来源规则接管，详见 [六品质恢复](RandomEquipmentExpansion.md)。本文前述四品质概率、0/1/2/4条数及精英/Boss品质覆盖现为历史配置；等级/T1～T6梯度、基础数值、掉落机会及件数继续有效。旧四项数组保留供未迁移配置兼容，在UseSourceRarityRules模式下不生效。
