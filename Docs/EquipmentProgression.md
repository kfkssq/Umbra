# 装备等级、模板与武器攻速 V1

2026-11-27：本层接在 BalanceV1 上。C++ 负责实例数值、GAS 威力、普攻周期；Python 只在编辑器中写配置，UI 不另算战斗公式。

## 配置与覆盖顺序

- `Scripts/equipment_progression_data.py`：版本1，武器基础攻速、各部位轻/中/重甲重量阈值、护甲/魔抗系数及显式例外。先用明确武器类型；防具按同部位重量分类，`OVERRIDES` 优先。未知来源拒绝迁移，不随机补数。
- `Scripts/configure_equipment_progression.py`：读取本机 `Saved/EquipmentImport/Catalog/*/catalog.json` 最新目录，将源文件路径、SHA256、源版本状态、逐件来源重量/分类理由写入 `Saved/EquipmentProgression/assets.json`。法环版本仍未核对，不宣称最新官方数值。
- 正式 `ItemDefinition.SourceWeight` 保存原始重量；`Weight` 是实际负重，默认等于来源重量，显式例外优先。无来源的学派原型保留旧重量且 SourceWeight=-1。等级不改变重量。
- `ItemDefinition.EquipmentTemplate` 保存模板身份；防具模板系数由作者脚本烘焙入 Armor/MagicResistance，运行时不猜类型。模板变更需重新运行作者脚本。
- `/Game/Balance/V1/DA_GenerationBalance` 的 WeaponBaseDamage/WeaponDamagePerLevel 与 FlatScaleBase/FlatScalePerLevel 仍控制1～30级成长。无 Balance 的旧定义保留固定基础数值；MR 还需显式开启 ScaleIntrinsicMagicResistance。
- 武器 `WeaponProfile.BaseAttackRate` 单位次/秒，范围0.25～3，默认1兼容旧配置。已同步武器补正作者源；完整 `configure_balance_v1.py` 最后自动应用本层，避免重跑基础配置抹掉模板。
- 旧 `create_random_equipment.py` 是带配方冲突保护的初次导入入口；已同步新生成字段，但现有配方不匹配会继续拒绝覆盖。已有资产用本层迁移，不删除配方冲突保护。

## 数值契约

武器等级输出预算 B=round(55+6.75*Clamp(ItemLevel,1,30))。单击基础均值=B/BaseAttackRate，保留原通道份额与区间宽度。基础攻速不随等级上涨，无新增基础数值随机掷骰。

护甲和魔抗均为 round(部位基础值*模板系数*(.30+.035*Clamp(ItemLevel,1,30)))。部位基础值头20/胸45/手12/腿23；轻甲系数.65/1.35、中甲1/1、重甲1.35/.65。这是首轮 Umbra 调参，不是直接复制法环减伤值。词缀另走原有生成与GAS链。旧定义未开启MR成长时保持旧值。

重量阈值（轻甲上限/中甲上限）：头3/5、胸7/12、手2/4、腿4/7；超中甲上限为重甲。阈值可通过作者源及逐件override调整，未把不同部位混用一个重量阈值。来源防御字段保留在目录，本轮不据其自动改变预算或宣称逐件防御还原。

首轮攻速：匕首1.6、拳/爪1.5、刺剑1.25、双头剑/鞭1.2、刀1.1、剑/斧/矛/火把1、锤/连枷.9、重刺剑/镰刀.85、戟.8、重剑/重斧/重锤.75、巨型武器.65。

## GAS、技能与双持边界

装备组件将各手单击基础值乘各自基础攻速，分别完成等级/需求/属性补正，再合并为一秒标准威力发布到 GAS AD/AP。副手贡献率沿用角色现有配置（原型0.5），不将慢副手高单击直接叠到快主手。

技能继续读标准化 AD/AP，不额外吃慢武器高单击优势。普攻每步捕获主手基础攻速：周期=原能力基础周期/(角色AttackSpeed*武器基础攻速)，本次伤害配置仅除一次武器基础攻速。角色攻速增益仍增加持续输出。每击回资源也除武器基础攻速，使纯模板差异不改变每秒回资源；角色攻速增益仍增加回资源频率。

本阶段仍为主手驱动普攻、副手标准化贡献；未实现左右手交替动作。只有副手时仍为徒手节奏+副手贡献。每步内基础攻速变化将拒绝该击，避免混用旧周期与新武器；同基础攻速换装仍沿用现有命中时取威力规则，不宣称完成全普攻伤害快照。技能既有释放快照不变。

高攻速动画分支按角色倍率*武器速率选择，动画播放上限不放宽。幸运一击等按命中触发的现有概率仍保留；本轮只归一基础伤害和固定回资源，未把所有触发词缀改成每分钟次数。

全部已开放近战武器允许两手；原TwoHanded枚举序号保留，显示改为重剑/重斧/重锤。旧主/副手定义ID不删除，已有实例仍可解析；普通/精英/Boss未来掉落合并同源手版本并累加权重。随机武器统一使用主手类别预算（AllowedSlots首项MainHand），词缀拾取/换手不重掷。盾、远程、法器保持原有未开放状态。

角色负重容量和阈值沿用现有可调配置；接入来源重量会改变装备负重状态，重甲不保证低力量下全套可穿。没有自动扩大所有角色负重容量。本轮需实测实际重量、容量和超重门槛，后续根据体验调参。

## 兼容和验证入口

基础数值从定义和等级动态求值，因此迁移会更新现有实例的基础伤害/重量/防御；GUID、等级、强化、已经掷出的词缀不改。不承诺旧基础战斗值永久冻结。无完整磁盘存档迁移需求。

- 离线：匹配引擎 Python 执行 `Scripts/test_equipment_progression.py`。
- 完整构建：UmbraEditor Win64 Development（新增反射字段，不能以Live Coding作最终验证）。
- 编辑器作者入口：`UnrealEditor-Cmd.exe <project> -unattended -nullrhi -nosound -ExecutePythonScript=<project>/Scripts/configure_equipment_progression.py`。
- Automation：`Umbra.Equipment.LevelTemplates`（等级/模板预算、真实源重量、主副手、GAS、实例恢复），`Umbra.Balance.V1`（真实掉落生成），`Umbra.Attributes.MultiplicativeWeaponRules`/`WeaponSoftCaps`（补正兼容）。
- 渲染PIE：`Scripts/smoke_equipment_progression.py`，实际普攻验证.75/1/1.6三种节奏的单击伤害和回资源，并在Output Log核查周期与动画上限。

实际执行结果见 Progress.md；脚本存在不等于已通过。多人、完整装备视觉、所有攻速增益组合、完整战斗平衡和全部Umbra.*不在本阶段已验证范围。
