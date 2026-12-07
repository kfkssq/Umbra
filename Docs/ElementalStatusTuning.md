# 元素状态手动调参入口

## 普通元素技能命中的默认时长

内容浏览器打开实际敌人蓝图，在 Components 选择 `Statuses`（Umbra Enemy Status Component），Details 搜索以下属性，单位为秒。修改后 Compile、Save，再重新开始 PIE。

| 显示名 | 属性 | 含义 |
|---|---|---|
| Frozen Duration | FrozenDuration | 冰冻时长 |
| Burning Duration | BurningDuration | 燃烧时长 |
| Poisoned Duration | PoisonedDuration | 中毒时长 |
| Thermal Stun Duration | ThermalStunDuration | 玩家冰火解除后的眩晕时长，不是异常状态总时长 |
| Status Damage Interval | StatusDamageInterval | 普通火毒状态伤害的跳伤间隔，不是总时长 |

主要敌人资产：

- `/Game/Enemies/DarkKnight/BP_KnightNormal`
- `/Game/Enemies/DarkKnight/BP_KnightElite`
- `/Game/Enemies/Skeleton/BP_SkeletonNormal`
- `/Game/Enemies/Skeleton/BP_SkeletonElite`

这几个字段是 EditDefaultsOnly，应修改蓝图组件默认值，不是在关卡里选择实例临时改。子蓝图已经覆写的值不会随父蓝图一起变化，要检查四个最终使用的蓝图。2026-12-02按用户要求，C++默认值和六个正式敌人蓝图均改为：冰冻5秒、燃烧7.5秒、中毒10秒。保存资产的实际值以编辑器为准。

## 周期附魔技能的覆盖入口

打开该技能使用的 `UmbraSweepDefinition` 数据资产，展开 `Damage → Level → Enchantment Damage`，找到 Fire/Poison等对应元素项：

- `Delivery = Periodic` 时，`Duration` 是周期附魔总时长，会覆盖该次状态的敌人默认时长。
- `Interval` 是周期跳伤间隔。
- `Duration`/`Interval` 是 Scalable Float；若绑定 Curve Table，要改实际使用的行/等级曲线，不能只改默认 Value。
- `Delivery = Direct` 时，不用此周期 Duration，普通火毒状态时长来自敌人的 Statuses。

数据流：技能学派对应的 EnchantmentDamage → 当前等级计算快照 → 命中时 GAS 状态时长；普通直接附魔则读取敌人 Statuses。敌人对应Duration为0会禁止施加该状态。延长时长不应当作提高总DOT伤害的方法：现有持续伤害按技能已计算的整段伤害分摊，时长变长会改变每跳分配。

不要把技能数据资产顶层 `Status → Burning Duration` 当作当前通用运行时入口：当前源码只在旧技能描述拼接处读取该字段，实际状态应用由上述链路决定。也不要改 Niagara 的粒子寿命来延长GAS状态。

## 毒雾外观入口及覆盖关系

2026-12-02用户批准正式接入烘焙版。当前使用 `/Game/Combat/Elements/Poison/M_PoisonBaked` 与 `T_PoisonBakedCaptured`，来源为之前批准的 `/Game/Combat/Elements/Review/Poison/NS_PoisonCenterApproved`。原流体及密度模块保留作来源，不再绑定到正式敌人的 `Poisoned Effect`。

当前入口：`Statuses → Status → Presentation → Baked Poison` 的 `Poisoned Baked Mesh`、`Poisoned Baked Material`、`Poisoned Baked Size`。前两项同时配置时优先使用烘焙版，禁止再生成该敌人的旧毒雾Niagara；缺少任意一项才回退到旧 `Poisoned Effect`。正式六个BP同时配置新引用并清空旧引用/参数表。Size=260厘米，对应100厘米Plane的世界缩放2.6，不继承敌人旋转或精英缩放；位置始终跟随胶囊中心，朝向由C++按本地摄像机更新，不能把组件旋转当作可自由编辑的最终朝向。

源参数 `_height=0`、`_Size=0.45`、`_AllAlpha=0.55` 已烘焙进贴图，不能再通过旧Niagara参数表调新效果。材质负责原色和循环帧插值；C++只覆盖每实例 `Phase` 与 `Fade`，后者依 `Poisoned Fade In=0.8`秒平滑从0到1，不再重复乘0.55。刷新复用组件/相位且不重启渐入。循环动画由材质时间驱动，C++持续Tick仅做朝向和渐入；解除、反应消费、死亡和EndPlay清理。视觉参数不改变GAS时长、伤害或状态图标。

`Scripts/configure_baked_poison.py`为正式配置入口，显式执行才保存引用和材质，不改时长。`configure_approved_poison.py`转发到该入口；`configure_enemy_status_presentation.py`同步使用正式烘焙引用，避免重跑又恢复旧流体。旧修复/试验脚本不是生产调参入口。验证见 [PoisonBakedPreview](PoisonBakedPreview.md)。

## 详细信息面板的状态颜色
WBP_EnemyTargetPanel中的W_Buff/W_Buff_0/W_Buff_1分别对应燃烧/冰冻/中毒，内部item_icon沿用现有M_icon材质及火焰/雪花/毒滴纹理。运行时读取UUmbraSchoolStyle的Fire/Cold/Poison，写入材质IconColor，图像控件的ColorAndOpacity设为白色以避免二次染色；无材质时直接使用Image颜色。Designer仍管理图标尺寸、布局和边框；状态颜色由C++按统一学派配色覆盖，应在Project Settings的Umbra Element Colors修改统一色，而不是单独改此Image染色。


### 2026-12-02 指定时长与图标修正验证
configure_status_durations.py通过Unreal保存六个正式敌人，毒10秒/火7.5秒/冰5秒，并同步C++默认值。扫描Game/Skills中的UmbraSweepDefinition，当前未发现Fire/Poison/Cold的Periodic项；脚本支持这些项时清除曲线绑定并设为指定常量。现有非零旧BurningDuration说明字段同步7.5秒，旧configure_burning_status_ui.py也不再回写3秒。
UI实际原因：详细面板只替换IconTexture，未设置M_icon的IconColor；FrozenIcon引用为空。已保留原火焰/毒滴，补齐现有fg4_iconsSilver_snow，运行时按统一Fire/Cold/Poison给IconColor着色。未改尺寸、布局、边框。配置保存后的编辑器退出曾在后台线程崩溃，最终以独立进程重新加载的PIE结果为准，不将写盘日志单独当作运行验证。
构建时遇到工作区并行新增UmbraEnemyStatusChain.cpp的编译错误，仅修正重复ToSharedRef调用及缺失的AbilitySystem头文件，随后UmbraEditor Win64 Development完整构建通过。该最小编译修正不改连锁规则，本次未验证连锁玩法。


最终独立PIE通过：火/冰/毒三个实际item_icon动态材质IconColor与统一学派设置RGBA逐项一致；GAS实测冰5秒、火7.5秒、毒10秒在截止前仍有效、截止后解除（检查容差为帧间隔）。Saved/StatusDurationColor/smoke.json及StatusDurationColorPIE.log为证据。正常退出，全程无截图；未做肉眼截图比色或全Combat回归。

