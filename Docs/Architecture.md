## 2026-12-06 Cave Troll Boss

2026-12-07 姿态复修覆盖：当前 17 段活动动作由 Repair 中 14 段与 Support 中 3 段组成。Alert 为 IdleRestless；跪地通过离线胸椎伸展、固定石斧接触方向和两骨支撑求解生成，攻击通过连续肩肘修正生成且保留原腕轨道。运行时仍为动画播放与刚性 hand_r 挂接，没有新增地形 IK、伤害或一次性挣链状态。旧通用手部抬升/腕向优化不再用于攻击和跪地。参数、脚本覆盖顺序见 [当前复修记录](CaveTrollAnimationQualityReview.md)。

当前动作修复版（2026-12-07）：Boss/Repair 保存从干净重定向生成的 17 段动作；武器改用巨魔原装 SM_Stone_axe，组件单位缩放、保留源几何，项目材质连接原石斧贴图。Club 组件继续挂 hand_r；有限腕部朝向调整与原肘平面内的手部抬升共同处理接地，不在运行时修改武器形状。ABP_CaveTrollRepair 统一待机/行走和 DefaultSlot。Turn 状态按原动画 60 Hz 根转角曲线驱动 Actor；攻击通过胶囊扫掠恢复根骨水平位移，并应用原根转角，导航移动仍由 CharacterMovement/AAIController 负责。动画副本根骨归零，避免两次应用运动。`AnimationBlendTime` 默认/BP/地图为 0.25 秒；`Turns`、`Attacks.RootYawSamples/RootTranslationSamples` 来自显式配置脚本。详见 [修复配置与验证](CaveTrollAnimationQualityReview.md)。

`AUmbraTrollBoss : AUmbraEnemyCharacter` 独立管理六招、朝向锁定、逐击去重、追击/返回、跪地失衡与死亡；`AAIController` 只负责导航。BP_CaveTrollBoss 配置动画、武器、伤害和时序；ABP_CaveTrollCombat 使用现有移动图和 DefaultSlot。CharacterMovement 驱动位移，专用动画为原地副本。当前默认 `bBehaviorTestOnly=true`，AI 保持完整但拒绝双方伤害和玩家攻击选中；统一伤害入口在状态/反伤前拒绝，IncomingDamage 另行兜底。F7 / TriggerTestStanceBreak 提供不依赖伤害的跪地测试链。行为评审通过后再设计战斗交互，不能将实验伤害实现视为已批准规则。

伤害仍通过 UmbraDamage 与 GAS 结算。新的 `Umbra.Damage.Direct` Spec 标记区分直接命中与 DOT/反伤；AttributeSet 在结算实际生命伤害后调用敌人默认空接口 ReceiveSettledDamage，Boss 重写累计独立失衡。普通敌人防御层、技能伤害公式与 UI 计算不变。默认地图实战实例与参数优先级、验证边界见 [Cave Troll 适配与 Boss](CaveTrollGolem.md)。

## 2026-12-04 Cave Troll 动作适配预览

2026-12-05：握持变换由 `Scripts/CaveTrollGrip.json` 配置、显式应用到 BP 和实例。下砸/跪地使用两个独立离线右臂校准副本；运行时仍是骨骼挂接和直接动画播放，不增加地形 IK 或战斗规则。当前默认地图预览入口与校准验收见下述报告。

`/Game/Enemies/CaveTroll` 保存 Giant Golem 到 Cave Troll 的离线重定向结果、IK 配置和独立评审图。85 段目标骨架动画运行时直接播放；`BP_CaveTrollGolemPreview` 仅组合模型、动画和右手木棒，不承担 AI/GAS 或武器命中规则。头骨 `head1` 的映射、来源、尺寸及验证边界见 [Cave Troll 适配](CaveTrollGolem.md)。

## 2026-12-01 地牢展示图局部遮挡

`AUmbraDungeonCutaway` 是地图主动放置的局部表现 Actor，只作用于带 `DungeonCutaway` 标签的结构组件。对玩家/附近敌人与相机间的包围盒交叉执行可恢复显隐，不改变碰撞、导航或战斗规则。不修改源材质，不是透明渐变方案。配置来源、空间地图边界和验证见 [HallowedDepths 战斗展示图](HallowedDepthsShowcase.md)。

## 2026-12-01 Greystone 技能分支

PlayerState 的 Progression 持有本局节点等级与点数，服务器处理购买/退款。`UmbraSkillBranches` 将技能 DA 配置与等级解析为施放快照，剑气消费快照和本次施放去重账本；环绕剑消费快照并按每把剑的实际接触独立结算；伤害仍通过既有 GAS。技能树复用现有页面，读取配置与权威进度，不计算战斗结果。字段、边界和验收见 [技能分支实现](SkillBranchesImplementation.md)。

## 2026-11-30 敌人受击震退

ControlFrame 复制受力来向；恢复 Profile 提供完整四方向受击片段及独立移动时段。控制组件按减速曲线积分推动胶囊，动画实例保留退出姿态直至混合结束，避免空动画参考姿态闪变。原伤害、坚韧和死亡链不改。来源、覆盖规则和验证见 [敌人受击震退](EnemyRecoil.md)。

## 2026-11-30 骑士与骷髅四种敌人

四种 Definition/BP 复用原生 ARPG AI、GAS、坚韧与恢复组件。骷髅采用自己的重定向动作与动画蓝图，编辑器恢复资源作者工具仅放行两个项目派生目录。配置与验证见 [骑士与骷髅敌人](KnightSkeletonEnemies.md)。

## 2026-11-30 双角色头像与商店切换

最新覆盖：HUD使用C完整模板，商店使用旧版竖框样式的 `WBP_ShopPartyPortrait`（ShopCharacter0/1）。两者共用 UUmbraPartyEntry 的点击切换规则，HUD开启动态捕获，商店 bUseDynamicPortrait=false 使用静态画像，商店切换后重建交易会话并绑定所选角色背包。详见 [CharacterSwitching](CharacterSwitching.md) 顶部。

`UUmbraPartyEntry` 绑定获用户确认的 Fantasy GUI `W_Nameplate_4` 完整模板，以角色索引读取 Controller 保留的 PlayerState，GAS 提供生命/资源，Progression 提供等级；不会为只读头像创建游戏状态。每项动态摄影棚使用现有 `UUmbraCharacterPreviewComponent` 的显式无Pawn模式与独立RT，控件拥有暂停/恢复/销毁生命周期。HUD与Shop使用不同WBP，共用同一原生类；Controller集中处理指定角色切换、交易等待保护、Possess提交后重建商店会话，交易结算仍归现有TradeRules。配置、资产及验证见 [CharacterSwitching](CharacterSwitching.md)。

## 2026-11-30 中键镜头旋转

`AUmbraPlayerController::InputKey`拥有本地中键+MouseX镜头输入，直接调整当前`AUmbraPlayerCharacter`的绝对旋转SpringArm Yaw；角色朝向、移动和GAS规则保持原归属。敏感度使用`umbra.Camera.OrbitSensitivity`，不写地图/角色资产。PIE专用轴事件注入位于EditorTools；实现与验证见 [CameraOrbit](CameraOrbit.md)。

## 2026-11-30 同场景角色切换

F6 在 Greystone / Sparrow 间切换，各自保留本次游玩的 PlayerState，世界不重载。配置、限制及当前验证见 [CharacterSwitching](CharacterSwitching.md)。

## 2026-11-30 独立地牢与夜间表现整合

`AUmbraDungeonDemo` 仅在两张 AshenVigil 演示地图中配置，拥有本局遭遇顺序、一次性交互状态和完成时间；现有敌人 Blueprint/AI、GAS、SurvivalComponent 与 WorldItem/Inventory 继续拥有战斗、治疗和物品事务。`UUmbraDungeonShrineEffect` 是限时护甲 GE，死亡/关卡结束清除，无新伤害公式或存档系统。数据优先级、单人边界、原灰盒保留与回退见 [NightDungeonDemo](NightDungeonDemo.md)，真实执行证据见 [NightAcceptance_2026-11-30](NightAcceptance_2026-11-30.md)。

毒火从已结算直接火伤和命中前毒状态启动独立 Reaction 请求，复用 TypedDamage/GAS；冻结与爆发由 `AUmbraElementalVisual` 承担表现，状态组件仍拥有冻结生命周期。见 [PoisonFireReaction](PoisonFireReaction.md)、[FrozenPresentation](FrozenPresentation.md)。Rogue 弓口发射表现与箭矢安全、蒙太奇相位配置见 [RogueCombatPolish](RogueCombatPolish.md)。
## 2026-11-29 Sparrow 角色与箭矢

独立角色资产配置共享 PlayerCharacter/PlayerState/控制器；AUmbraArrow 持有发射时进攻快照与独立生命周期，负责扫掠、穿透去重和箭雨延迟。结算仍统一进入 UmbraDamage/GAS，受击防御实时读取。技能树按 PlayerState 的实际技能槽显示。配置、复用边界与验证见 [SparrowImplementation](SparrowImplementation.md)。

## 2026-11-29 生存技能表现

冲刺的位移由单一CharacterMovement MoveToDynamicForce与DA_BlinkDash进度曲线控制；全身重定向蒙太奇禁用动画根运动，避免双重位移。生存组件组装动画、普通尘土及可选火系表现；AUmbraSurvivalVisual只管理本地短时Billboard，不持有战斗规则。地面药瓶服务器预留成功拾取后复制收缩状态并销毁。配置和验证见[SurvivalSkills](SurvivalSkills.md)。

## 2026-11-29 HallowedDepths 玩法副本

独立地图 `/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab` 通过地图 GameMode 接入正式角色与镜头，复用既有骑士 Blueprint、EnemyDefinition、AIProfile 和 GAS 技能。遮挡剖切、曝光与门洞碰撞仅属于副本配置；没有引入新的运行时战斗规则。导航辅助函数只增加该地图精确路径白名单。配置和当前验收状态见 [HallowedDepthsGameplay](HallowedDepthsGameplay.md)。

## 2026-11-28 生存技能初版

`UUmbraSurvivalComponent` 位于PlayerState，持有服务器药水次数与补瓶计时；`UUmbraSurvivalAbility`通过既有技能授予/InputTag链执行药水和冲刺，治疗仍走GAS，冲刺由CharacterMovement Root Motion执行。`AUmbraPotionPickup`独立于背包物品，在成功补瓶后销毁。`ReadFirstAccessorySchool`按装备先后读取第一件饰品，不改动原六技能学派入口。配置、视觉占位和验证状态见 [SurvivalSkills](SurvivalSkills.md)。

## 2026-11-28 地牢第一阶段灰盒

新增独立灰烬修道院地图，入口、墓道、中庭、侧室回环、礼拜堂、前厅与 Boss 场地使用普通关卡几何和正式角色配置。数据配方、导航、低墙镜头边界和验证入口见 [DungeonGreybox](DungeonGreybox.md)。当前仅为空间验证，不包含遭遇推进、Boss、检查点恢复或通关奖励运行时规则。

## 2026-11-27 技能1学派飞行表现

`AUmbraSkillProjectile` 从既有施放伤害快照复制 VisualSchool，由 `DA_BreachSlash.ProjectileSchoolVisuals` 选择完整飞行预制件；无学派/缺项/空类回退原表现，覆盖项与旧飞行层互斥。子表现只跟随投射物，原生运动、碰撞、GAS和音频链不变。火焰与暗影已配置，来源、参数优先级和验证边界见 [Skill1SchoolVisuals](Skill1SchoolVisuals.md)。

## 2026-11-27 敌人坚韧结算更新

`UmbraEnemyDefenseComponent`初始化GAS的Toughness/MaxToughness/ToughnessLayerSize，旧双命中计数与自动恢复退役。`UmbraAttributeSet`在原防御结算及技能Shield之后扣坚韧，再将溢出扣生命；控制、元素异常和周期附魔新附着均检查剩余坚韧。恰好破层命中也可准入效果。`UmbraEnemyHealthBar`只观察复制属性并向场景专用覆盖MID提交比例/层数；英雄和详细UI不由本轮资产入口保存。容量来源、验证及边界见[EnemyToughness](EnemyToughness.md)。

## 2026-11-27 暗黑式敌人原型

`UmbraDamage` 以实际扣血结算驱动 `UmbraEnemyControlComponent`，技能快照拥有阶段反应与 CastId；旧敌人默认不加入新韧性门控。`UmbraARPGEnemyCharacter` 读取 `EnemyDefinition` 初始化 GAS、攻击选项与五部件表现，独立 `UmbraARPGEnemyController` 负责群体追击/回家，`UmbraEnemySpawner` 负责服务器一次性种子生成。配置覆盖顺序、测试入口和验证边界见 [ARPGEnemies](ARPGEnemies.md)。

## 2026-11-27 战意原包手持附魔

`AUmbraFocusVisual` 从 `DA_BattleFocus.FocusSchoolVisuals` 按既有复制施放快照选择完整子预制件及独立拖尾；手持动画更新后采样实际源剑剑尖，角色平移局部框架保留挥动历史，Niagara ForceTickLast 消费本帧数据。五种已核实组合接入，辉光没有明确对应而保留中立底层。ASC/GAS仍拥有刷新、到期、死亡清理，不新增战斗规则；来源、覆盖顺序及本轮验证见 [FocusOriginalEnchantment](FocusOriginalEnchantment.md)。

## 2026-11-27 寒冰与毒素附魔音频

`UUmbraEnchantmentAudioComponent` 在环绕剑和战意的表现Actor上播放附魔音频，配置来自技能DA的EnchantmentAudio学派映射；不参与伤害结算。环绕剑复用VisualSchool快照，战意复制AudioSchool快照。双层循环和单条随机短音共享Actor生命周期清理，毒素短音完成后才开始计算下一次随机间隔。配置优先级、资源来源和验证边界见 [EnchantmentAudio](EnchantmentAudio.md)。

## 2026-11-27 技能4原包学派护罩

`DA_Guard.GuardSchoolEffects` 按施放学派快照选择 FANVFXCollection2 原始 Cascade 色版；ASC将其登记到既有 SkillActiveEffects，沿用刷新/破盾/到期/死亡清理。无学派只显示缩放0.8的双盾，元素护罩不再动态染色；配置优先级、颜色映射和尺寸见 [NeutralVFXImport](NeutralVFXImport.md)。

## 2026-11-26 冰霜环绕剑原包预制件

OrbitSchoolVisuals 的 SourceVisual/SourceRotation/SourceTrailCleanupDelay 承载逐学派原包组合；Cold 与 Poison 使用新入口；Poison 以原 Water 为基础，仅重排原颜色通道，材质图不改，见 [OrbitPoisonWater](OrbitPoisonWater.md)。运行时整组外观优先于旧 Aura/Overlay 调色，火焰独立字段仍优先。火焰与冰霜统一使用角色圆心 Local Space 和实际剑尖外缘定位，冰霜的发射距离读取局部环绕速度，历史粒子不落在地面留下世界轨迹；采样契约见 [OrbitTrailFrame](OrbitTrailFrame.md)。配置、来源与边界见 [OrbitOriginalIce](OrbitOriginalIce.md)。

## 2026-11-26 原包火焰剑作为完整视觉预制件

火焰 `OrbitFireVisual` 优先使用 Blueprint 子Actor，原地图模型、材质与完整 Niagara 组件一起复制，保持相对变换和实例参数。`AUmbraOrbitSword` 只控制整体环绕运动和生命周期，火焰分支不再运行旧调色、覆盖材质与参数覆盖路径；独立 OrbitFireTrail 使用原包完整拖尾的项目副本，只适配角色圆心局部采样和剑方向；伤害继续由既有Sweep/GAS链负责。配置源与边界见 [OrbitOriginalFire](OrbitOriginalFire.md)。

## 2026-11-26 环绕剑学派视觉配置

`FUmbraOrbitSchoolVisual` 将每种学派的 Niagara、覆盖材质及色值保存在技能数据资产。`AUmbraOrbitSword` 复制单一 `VisualSchool` 施放快照，选择该配置创建组件；火焰保持旧字段回退，无学派不创建元素层。C++不修改学派选择/伤害计算，编辑器派生资产不覆盖第三方源文件。入口与验证见 [OrbitSwordSchools](OrbitSwordSchools.md)。

## 2026-11-26 战意无元素视觉分支

`AUmbraFocusVisual` 保存并复制施放时的无元素表现选择，读取技能定义中独立的开启/持续Niagara。ASC仍以同一战意GE拥有表现生命周期；无元素火焰命中音效在表现Actor端再次门控。配置入口见 [SchoolBuffRevision](SchoolBuffRevision.md)。

## 2026-11-26 学派附伤与每次命中结算

技能定义/成长曲线作为配置来源，`UmbraSkillDamage` 捕获施放学派与伤害，运行时与描述共享解析。环绕剑仅使用每次命中数值与每目标间隔，不再分摊施法总量。ASC 管理护盾附带护甲/抗性及战意生命周期；战意普攻附伤进入既有单次伤害通道，攻速使用 MultiplyCompound。火焰表现与燃烧按施放学派门控。参数入口、覆盖顺序及边界见 [SchoolBuffRevision](SchoolBuffRevision.md)。

## 2026-11-25 六元素正常掉落与预算组

现役掉落链保留类别/类型组选择，SchoolPilot模板及公共防具候选补齐六槽六元素。FUmbraAffixIdentity携带SchoolBudgetGroup；SchoolRules按预算组与内容档解析，旧实例通过显式AffixId映射兼容，不重掷、不重发GE。旧表仅留作双算。副手新模式武器的Tooltip校验与装备规则对齐。来源、统计、迁移与验证边界见 [SchoolDropPilot](SchoolDropPilot.md)。

## 2026-11-24 CharacterMenu 物品分类与估值

`UmbraItemClassification::DisplayCategory` 统一五种 UI 分类；`UUmbraItemValueRules` 读取固定／实例词条、等级、品质和强化次数，`FUmbraItemInstance::GetGoldValue` 提供单件金币价值，Tooltip builder 生成只读显示数据。`UUmbraInventoryMenu` 的过滤只改变可见网格，不修改存储索引。`UUmbraHeroInfo` 读取 PlayerState 身份与 ProgressionComponent。资产、参数优先级和来源详见 [CharacterInventoryRevision](CharacterInventoryRevision.md)。

## 2026-11-23 商店、武器强化与技能树展示

2026-11-24交易修订：金币横栏复用 InventoryMenu.GoldText；实时绑定时只读 Currency.Gold，关闭绑定的商人预览通过 PreviewGold 提供显示值（默认0，不修改库存）。面板细边框通过Designer的ScaleBox与双倍SourceSize实现，格子统一80；天平改为有署名的Lorc图片按钮。详见 [当前金币栏契约](ServiceUI.md#交易界面金币栏与细边框2026-11-24)。

当前交易 A 版：Gideon 服务控制器打开原 WBP_Shop；玩家栏由 UUmbraInventoryMenu 订阅 PlayerState.InventoryComponent 快照，商人栏复用同类控件但关闭玩家数据绑定。GoldText 只汇总 Currency.Gold；bAllowItemTransfers 关闭服务展示中的拖动与装备操作，普通背包默认开启。布局与两侧议价占位均存于 WBP，不含交易结算规则。详见 [ServiceUI 当前交易契约](ServiceUI.md#交易界面-a-版2026-11-23)。以下未接入的说明为初版历史。

补充 `UI/Dialogue/WBP_MerchantDialogue` 商人对话展示：下半屏面板、商人身份、滚动正文和四个独立回复按钮；所有布局序列化在 Designer，尚未接 NPC 或对话执行逻辑。创建与预览复用编辑器工具，契约见 [ServiceUI 商人对话框](ServiceUI.md#商人对话框2026-11-23)。

三张独立可编辑 WBP 位于 `/Game/UI/Shop`、`/Game/UI/Forge`、`/Game/UI/Skills`；技能树嵌入现有角色菜单 `SkillsPage`，沿用 `UUmbraCharacterMenu` 的切页与隐藏装备暂停逻辑。编辑器模块 `UmbraServiceUIAuthoring.cpp` 仅负责一次性创建、渲染与临时 PIE 预览，无新增运行时规则。所有布局保存在 Designer，商店/强化服务与技能树规则尚未接入。素材、配置来源、可调项与验证入口见 [ServiceUI](ServiceUI.md)。

## 2026-11-22 伤害音效已接入

技能通过 `DamageAudio / DamageAudioPhases` 配置伤害形式与阶段，随施放快照传入统一GAS结算；`DA_Audio_Default` 的 `DamageImpact` 行按Form/Style/Surface选取素材。技能1为MagicBurst，技能2为Slash/Sword，技能3中心/外环及技能5下砸为Blunt/Rock、裂隙为Burn，技能5岩浆周期为Burn；实际正火焰分量可追加Burn层。表现音保持独立。字段、优先级、兼容路径、验证及边界见[伤害音效架构](DamageAudioArchitecture.md#第一版已落地)。

## 2026-11-22 伤害音效设计纲领（早期设计记录，实施见上）

受击声音统一按“实际伤害作用形式 × 目标材质”配置，例如挥砍金属、挥砍血肉、钝击金属、魔法爆发与燃烧。技能表现音、伤害命中音、状态生命周期音分别拥有触发入口；同一技能不同伤害阶段必须携带各自描述，不能只用SkillId决定全部命中音。混合伤害可有主层与附加层，但不增加伤害GE、重复暴击或重算公式。伤害音只消费GAS权威结算结果，状态音不冒充尚未实现的DOT。

复用现有UmbraDamage → AttributeSet → UmbraDamageAudio → AudioComponent/AudioLibrary链与施放快照。详细字段建议、技能1/2/3/5阶段映射、统一库匹配、旧入口迁移、周期伤害与验证矩阵见[伤害音效架构](DamageAudioArchitecture.md)。当前代码仍采用Hit/SkillHit和SkillId旧分流，不能把此设计记为已实现。该工作与[伤害数值重构](DamageDesignMigration.md)独立推进，不改变其数值语义。

> 2026-11-16：技能4现为独立生命周期的吸收护盾：ASC计时与特效，AttributeSet在GAS伤害结算中消费Shield，SweepAbility仅拥有短施法动作。 详见 [技能4护盾](GuardShield.md)。

> 2026-11-15 鼠标反馈：Controller复用可攻击悬停查询切换剑形软件光标，UUmbraAttackCursor仅负责图片表现；地面移动命令接受时生成一次本地Niagara，连续点击替换、结束自动清理。资源引用与尺寸/缩放由控制器BP配置，详见[鼠标与地面点击反馈](PointerFeedback.md)。

> 2026-11-12 可玩Manny实验场：独立L_MannySkillLab → BP_MannyLabMode → BP_MannyLab/BP_MannyLabState，BP_MannyLabController继承现有Controller并配置独立IMC_MannyLab（技能从1开始），沿用Enhanced Input及GAS。地图动态导航支持鼠标地面寻路。UUmbraLocomotionAnimInstance仅提供速度/移动状态，ABP_MannyLab配置待机/跑步混合与全身Montage Slot；DA_MannyArcBolt配置原生动画和四阶段Niagara、复用现有投射物技能图标，不替换正式角色或原技能。UpperBody为兼容已有Montage工具的Slot名，在此ABP中作用于全身。配置与直接PIE步骤见[路线图](SkillImportRoadmap.md)。

> 2026-11-12 原生表现基础：DA新增四阶段可选Niagara引用，校验同阶段Cascade/Niagara互斥；ASC拥有施法实例，投射物拥有飞行实例，命中及生命周期结束清理。释放/命中为有限时长自销毁系统。GAS权威伤害/费用/冷却不变。Manny/Quinn基准与后续可玩实验场均与正式角色隔离；[原生路线与分工](SkillImportRoadmap.md)记录配置来源和验证边界。

> 2026-11-06 辉石魔砾：既有技能执行器新增 Projectile 分支，服务器生成 `AUmbraSkillProjectile`，子步扫掠与首次命中锁定后走既有 GAS 伤害链；动画/粒子/声音引用由DA配置，UI仍观察GAS。2026-11-07新增DA.ProjectileSound：投射物拥有附着的FlightAudio，BeginPlay启动、命中及EndPlay停止，专用服务器跳过播放；原声音源、循环及空间衰减由编辑器资产配置。数据流、适配差异和验证见 [辉石魔砾导入记录](GlintstonePebbleImport.md)。

> 2026-11-05 技能原型：新增数据驱动横扫/广域横扫、Q/E 输入和 Designer 可编辑技能栏。技能费用、冷却、伤害由 GAS 执行，WBP 观察真实 GE 状态；参数来源、控件契约、逐步编辑和验收见 [技能栏蓝图指南](SkillBarBlueprintGuide.md)。

> 2026-11-04 遗物规则更新：Accessory类别统一使用右侧四栏；装备、背包UI、Tooltip和词条筛选使用GetAllowedEquipmentSlots/CanEquipInSlot。左侧头胸手腿，右侧护符护符戒指戒指的背景只是视觉区分。见 [四遗物栏与布局](RelicSlots.md)。

> 2026-11-04 背包更新：锻造石按定义+品质堆叠，Quantity归属实例并随背包快照复制；服务器合并，UI投影数量。边界和验证入口见 [锻造石堆叠](SmithingStoneStacks.md)。

> 2026-11-04 素材更新：116件护符和19种锻造石接入独立NativeAccessoriesV1配置。生成器用bMaterialRarityOnly分支复用品质选择但跳过战斗词条；混合掉落表支持Accessory/Material，材料Tooltip不查询装备需求。配置与数据流见 [原生护符与锻造石](NativeAccessoriesImport.md)。

> 2026-11-04 栏位更新：Feet 停用，原鞋子位置改为 Amulet2；Legs 包含裤靴，仍为十个有效栏位。旧文中的 Feet 配置及独立腿鞋规划由 [双护符栏说明](AccessoriesAndConsumables.md) 覆盖。

## 2026-11-03 低概率晋升与高品质标记（覆盖前版限制）

原始 SourceRarity=0 仍只允许普通/魔法/稀有；=1 允许普通/魔法/稀有/史诗，当前 AffixCountWeights=50/30/15/5，史诗概率5%；=2允许史诗/传奇，用户指定传奇25%、史诗75%；=3保留传奇/独特各50%。SourceTwoLegendaryChance 为独立的[0,1]概率，不受源3高档相对权重影响，也不取决于 AffixCountWeights；非法概率拒绝生成。规则版本6。

正式配置来源为 Scripts/EquipmentImport/random_equipment_v2.json：source_two_legendary_chance=0.25。迁移脚本将其保存到五个 DA_Generation_*，运行时从物品的 GenerationProfile.SourceTwoLegendaryChance 读取。0/1低档使用 AffixCountWeights；3使用 Rarities 对应权重。高档仍4条普通随机词条，传奇威能和独特效果未实现。

FUmbraItemInstance.HasSpecialEffect()/IsUnique() 根据已保存的实例品质返回预留特殊效果身份/独特标记；不重复保存可与品质冲突的布尔值，不产生GE或战斗加成。Tooltip向WBP暴露 bHasSpecialEffect/bIsUnique，传奇显示“特殊效果待实现”，独特另显示“独特物品”。标记随原有品质的复制/记录恢复而保留；低品质重用Tooltip时清除。已有高品质实例也可显示标记，已有物品品质不重掷。
## 2026-11-03 法环原始稀有度限制随机品质

正式 V2 每件定义的 Generation.SourceRarity 从 Library 来源元数据 item.raw_params.rarity 导入。0/1 仅普通/魔法/稀有，2 仅史诗，3 仅传奇（用户称传说）/独特；-1 表示旧测试/未导入物品，沿用旧规则。非法源值或允许范围内全零权重直接拒绝生成，不降级或回退到禁止品质。限制在品质抽取前应用，不改变分类、具体类型和模板选择概率。

普通/魔法/稀有继续使用 AffixCountWeights 的 50:30:15，相对权重在允许集合内重新归一化；史诗固定4词条。原始3使用 Profile.Rarities 的 Legendary/Unique 权重，默认1:1，两档各4条普通随机词条，未增加传奇威能或独特专有效果。生成配置 Scripts/EquipmentImport/random_equipment_v2.json 的 high_rarity_weights/high_rarity_affix_count 为生产来源，rules_version 更新至5。运行时高档权重/词条数由各 DA_Generation_* 配置，低档仍由 AffixCountWeights 配置。

Scripts/EquipmentImport/apply_source_rarity.py 先核对580个来源再通过编辑器迁移 V2 定义和5个Profile，并更新生产配方版本；不保存 Library 原始资产。生成器同步生成 SourceRarity。旧实例保留已生成品质，新掉落使用新规则；不回溯改写背包或装备。详见本轮 Progress 验证记录。
## 2026-11-03 六梯度词条颜色

普通属性及加法伤害词条若有六个候选值，按实例 SelectedTier 0..5 映射普通/魔法/稀有/史诗/传奇/独特，名称、实际数值、区间同时着色，与装备自身品质无关。优先读取 ItemDefinition.GenerationProfile.Rarities 对应行的 Color；缺少对应行时使用既有白/绿/蓝/紫/粉/金默认色（sRGB FFFFFF/4BCB63/448AFF/6B30B7/E83E8C/A88732）。不按数值间距插值，也不修改生成结果或 GAS 数值。

固定词条、配置预览、无效索引及非六候选区间保持白色。FUmbraTooltipAffixDisplayData.RollColor 由 BuildDisplayText 投影；WBP_TooltipAffixEntry 三个文本控件及原生回退行使用该色，复用时重新赋色。字体与布局仍由 WBP 配置，无需修改资产。已生成实例也能读取已有候选梯度着色。
## 2026-11-03 武器伤害明细字号修正

DamageKeyValueEntryClass 单独配置武器 DamageRows，未配置时回退 KeyValueEntryClass。WBP_TooltipDamageEntry 的 LabelText/ValueText 为 24；基础伤害汇总与防具主属性仍为 30。字体由 WBP Designer 管理，C++ 只选择对应行类。编辑器配置脚本为 Scripts/configure_damage_row_font.py。此记录覆盖上次将伤害明细一起放大的设置。

## 2026-11-03 物理词缀与展示配置

V2 的斩击、打击、穿刺增伤资产及生成脚本采用 AttackSource=Any，仍按实际伤害类型匹配，由既有 GAS 计算，不在 UI 重算。初始测试剑/锤从各自 Definition 读取品质背景；主属性字体保存在 WBP 模板。Tooltip 的特殊效果区只读取 SpecialEffects，不再混入装备门槛或惩罚提示。编辑器脚本使用开发辅助库 GetBlueprintWidgets 读取 WidgetTree，再通过编辑器编译和保存资产；不直接修改二进制文件。详见 [展示契约](ItemTooltipUI.md)。

## 2026-11-03 Tooltip 与实例等级

装备穿戴、需求预览及Tooltip统一读取实例 ItemLevel；RequiredLevel旧字段仅为序列化兼容。UpgradeLevel独立保存在实例与记录中，只驱动名称后缀；防御区改为独立 DefenseSection/DefenseRows。详细契约见 [ItemTooltipUI](ItemTooltipUI.md)。

## 2026-11-03 Tooltip 防御投影与边框

BuildDisplayText 将 Intrinsic Armor/MagicResistance 投影为 DefenseEntries，与 AffixEntries 分离；Tooltip 只呈现，不重算战斗值。FUmbraEquipmentItemDisplay 从实例品质对应配置行读取 RarityFrameTexture，FUmbraItemSlotVisual 对背包/装备槽统一应用彩色资产原色。见 [展示契约](ItemTooltipUI.md#2026-11-03-基础防御分栏与品质边框)。

# Umbra 架构与维护地图

2026-11-03：[全类型随机装备V2](RandomEquipmentExpansion.md)：580件完整投放、28武器类型+4防具部位独立权重。特殊92件先可掉落/拾取，Definition的EquippingEnabled服务器门禁在库存/GE变更前拒绝穿戴，Tooltip独立显示可用性；格挡/远程/施法规则已规划，未冒充实现。V1资产与旧实例保留。

2026-11-03：[导入资产随机装备 V1](RandomEquipmentProduction.md)：Library 展示草稿 → 保留名称/分类/属性需求的独立玩法定义 → 大类/类型/模板分层选择 → 1–4 条词条确定普通至史诗 → 既有实例/GAS/背包装备链。旧平面掉落与旧品质先行生成模式保留，传奇/独特正式生成未启用。

2026-11-01：[跨类型批测](EquipmentBatchCoverage18.md)：逐包转换失败隔离→成功资源继续进入UE→逐行草稿创建；盾等未映射类型仅在测试计划显式允许时导入资源，不伪造分类。18件样本7成功/11阻断，下一步优先解析detail层语义。

2026-11-01：[直接RG法线](DaggerNormalValidation.md)：普通ER模板→语义/引用/保真检查→原_n PNG→UE Normalmap。模板级自动化与逐资产视觉验收分开，未知B/A和_m不扩展接线。

2026-11-01：[物品导入桥接](EquipmentItemImport.md)：显式源物品选择→资源硬门槛与哈希→复用DCX/模型材质管线→UI icon与现有ItemDefinition类的独立展示草稿；原始信息保留编辑器元数据，战斗/生成字段不自动映射。

2026-11-01：[装备源资料目录](EquipmentItemCatalog.md)：源 CSV/FMG 文本/icon/parts → 表名+行ID稳定身份 → 分类建议与精确资源候选 → 独立报告；原始数值只作参考，现有 ItemDefinition 仍为项目配置权威。此阶段不写 UE 资产。

2026-11-01：[1140材质审计](Material1140Audit.md)：明确通道配方→独立派生纹理→Normalmap/线性RoughnessMap→单样品候选；roughness_texture为可选新接口，旧Master/MI配方和默认规则保持兼容。

2026-11-01：[DCX导入前端](EquipmentDcxImport.md)：只读原DCX→隔离解包→插件材质索引适配/通道转换校验→自动manifest→M1导入器；内容哈希缓存，不修改原插件或运行时装备系统。

2026-10-31：[装备模型材质导入M1](EquipmentAssetImportM1.md)：纯Python清单计划→UE分件导入纹理/材质/网格→配方归属保护→报告；WorldDrop/Wearable分目录，不修改运行时装备、Definition或Icon。

2026-10-31：[六品质修复](SixRarityRepair.md)：实例品质行统一驱动文字、槽位和Tooltip背景；LootSpawn按品质限流并等待客户端时钟；客户端Tooltip读取复制快照，不调用服务端需求查询器。

2026-10-30：[M5 清单管线](EquipmentPipelineM5.md)：离线源哈希/来源验证 → UE 类型与生成规则预检 → 缺失导入 → Definition受控字段/物理拟合 → 同包基线保存。三方差异保护手改字段，重复执行零保存；未新增运行时全库加载或异步框架。

2026-10-30：[随机装备M4](RandomEquipmentM4.md)：装备GE Context携带固定/随机伤害条件快照并复制，GetBonuses统一读取；Controller拥有者请求按GUID/槽位/Revision执行原PlayerState事务，远端菜单和拖拽接入。

2026-10-29：[随机装备 M1–M3](RandomEquipmentMVP.md)：完整版本化实例跨世界/背包/装备传递；GenerationProfile opt-in 公共 Primary/Attribute 池；独立随机流生成，展示和音频读取实例品质；旧 Blueprint 投影和旧 A/X 路径保留。内存 DTO 不等于完整存档。

2026-10-24：[音频第一阶段](Audio/AudioSetupGuide.md)：AudioLibrary 配置事件/上下文，AudioSubsystem 负责无 Tick 的本地选择、冷却和原生播放；AudioComponent 提供角色配置与权威瞬时表现通知。AttributeSet 只增加结算表现快照；UI 使用最终结果，拾取沿用 Client RPC，掉落真实碰撞与生成提示分离。攻击/移动动画接口为纯表现 Notify，待手动添加；未改伤害公式、攻击周期或业务权威规则。[审计与资产证据](Audio/AudioAudit.md)。

2026-10-21：[地面标签与悬停](WorldItemLabels.md)：骨骼展示组件增加三角形 Visibility 查询；本地 Controller 排布标签、缓存屏幕矩形并优先解析到原 WorldItem，复用高亮/拾取链。Tooltip 顶部名称固定白色，稀有度文字保留原色。

2026-10-21 修订：[掉落自然收敛](DropPhysics.md) 将3秒硬截止改为接地后的阻尼渐变，正常固定不再调整落点或旋转。定义增加 PhysicsRotation，FitWorldDropPhysics 编辑器按钮按缩放后的模型本地边界生成有向盒；根与模型使用逆变换保持外观不变。6件定义已通过 UE 保存几何字段。

2026-10-21：[短时掉落物理](DropPhysics.md)：WorldItem 的 PhysicsBody 盒体成为根，服务器模拟并复制统一运动快照；落稳/超时回收后永久关闭模拟。模型仍由 VisualComponent 管局部姿态/描边，物理模式禁止旧动画；拾取球与标签跟随实际位置。几何由 ItemDefinition 配置，运动参数由 BP_WorldItem 配置，PhysicsCore 为私有依赖。

2026-10-20：[1730 防具掉落](Armor1730.md) 复用既有实例/库存/GAS。ItemDefinition 新增可选 WorldDropSkeletalMesh；WorldItem 异步选择静态/骨骼组件，VisualComponent 统一驱动变换和描边。新增仅测试地图使用的 LootTestSpawner，不改敌人掉落概率。


地面展示职责：ItemDefinition 配置软引用 StaticMesh 与局部变换；WorldItem 异步加载并按包围盒定位标签，独立 Sphere 保持拾取权威。WorldItemLabel 使用品质文字色及可逆 Hover 亮度，不绑定背景；不改变实例、背包、装备或伤害链。见 [标签契约](LootAndPickup.md#地面标签原生刷新与-designer-高亮)。

2026-10-10：Tooltip 视口适配改为 `UUmbraItemTooltip` 共用尺寸预算 + `SUmbraTooltipViewport` 纯绘制缩放，切断视口适配对自然布局/文字测量的反馈。背包/装备沿用同一基类与事件数据链；不改用户 WBP 布局。参数与回归见 [ItemTooltipUI](ItemTooltipUI.md)。

2026-10-10：[掉落与拾取第一阶段](LootAndPickup.md) 接入 Enemy 权威 Die → LootTable → 既有 ItemInstance.Create → 独立复制 WorldItem；Controller 点击/导航 → Server RPC → PlayerState.AcceptLootInstance → Inventory.AddInstance → OwnerOnly 快照/UI。保持完整 GUID/词缀，不改装备/伤害系统。以下旧阶段“未实现掉落”说明由此条更新，PIE/网络仍待验证。

2026-10-09：武器真实伤害区间、GUID 实例离散随机词缀、GAS 转移与 AffixEntry / SpecialEffects 新契约见 [ItemInstanceAffixes](ItemInstanceAffixes.md)。该文覆盖下文相关旧阶段说明；本轮未修改 Content，验证边界见 Progress。

2026-10-05 Tooltip第三阶段：InventorySlot / EquipmentSlotWidget 原生Hover → 所属Menu重取真实组件Snapshot并校验身份 → FromInventory / FromEquipment → 惰性缓存UUmbraItemTooltip → Slot.SetToolTip。CharacterMenu向两个Menu传递页面活动状态；快照、ASC生命周期及四主属性事件清理/刷新当前Hover，刷新保护内的查询延后到合并GameThread任务，不改变装备/GAS规则。TooltipQualityBackgroundColor经数据层只驱动quality_bg和SlotBackground的Tint，保留Brush。详情与人工验收见[ItemTooltipUI](ItemTooltipUI.md)。以下未接悬停为历史阶段记录。

2026-10-04 Tooltip第二阶段：ItemDefinition新增显示专用ItemCategory/WeaponType，分类本地化/诊断与已计算结果的展示文本由Builder统一生成。UUmbraItemTooltip只投影FUmbraItemTooltipData，动态行由UUmbraTooltipStatEntry或TextBlock承接；整树HitTestInvisible，更新/析构清空旧行，无Tick/游戏状态读取或父窗口操作。未接槽位悬停，未改Content或装备/伤害系统；准确绑定与生命周期见[ItemTooltipUI](ItemTooltipUI.md)。

2026-10-04 物品Tooltip数据层：ItemDefinition/WeaponProfile原始配置 + Inventory/Equipment快照 → UUmbraItemTooltipDataBuilder → FUmbraItemTooltipData（原始属性、来源、条件与格式化文本）。Equipment.QueryRequirements与正式Refresh共享过滤自身GE的规则；CombatInfo共享数字格式化函数。品质、物品等级、背景故事和参考评级仅用于展示；不改DerivedStats或伤害公式，不创建Widget或修改资产。完整API、配置与第二阶段边界见[ItemTooltipData](ItemTooltipData.md)。

2026-10-04 背包↔装备转移：PlayerState.EquipFromInventory/UnequipToInventory统一协调InventoryComponent与EquipmentComponent，保持GUID、校验槽位/返还空间，失败回滚不丢物品。背包双击与装备右键现已接入此接口；双击只选唯一可用槽，歧义显式选槽，右键以原GUID返还。启动清单把TestSword/TestMace发入背包一次。详见[UI交互闭环](InventoryEquipmentInteraction.md)。

2026-10-04 背包基础：PlayerState → InventoryComponent（权威非堆叠实例/固定槽位/容量，OwnerOnly快照）→ InventoryMenu事件投影 → InventorySlot共用品质表现。GAS不参与背包存储；PlayerState统一转移，现有UI卸装自动返还。配置与接口边界见[InventoryFoundation](InventoryFoundation.md)。

2026-10-04 装备交互：EquipmentSlot的右键请求由EquipmentMenu校验活动页、锁定状态、当前PlayerState与快照来源，再调用PlayerState.UnequipToInventory校验容量与槽位/GUID。组件复用Unequip清理GE并发布快照，BP_UnequipFinished只提供结果展示和卸下实例信息。成功事件中的实例已返还背包，禁止再次发放；不含客户端RPC，见[EquipmentUIBinding](EquipmentUIBinding.md)。

2026-10-04 槽位表现统一：ItemDefinition提供Icon、SlotBackgroundTexture、RarityFrameTexture；EquipmentItemDisplay.FromDefinition供装备/背包共用，ItemSlotVisual在BP交互刷新之后落实物品层并保存空槽默认Brush。装备菜单继续读真实快照；InventorySlot由InventoryMenu按真实快照绑定稳定身份与容量。详见[EquipmentUIBinding](EquipmentUIBinding.md)。

2026-10-04 固定词缀：ItemDefinition.AttributeBonuses → 原生装备GE的SetByCaller → 已有GAS属性；DamageBonuses → 同一句柄的EquipmentDamageBonusComponent按Context.SourceObject读取 → 统一A/X结算及面板摘要。每实例仍一个GE句柄，属性/效果事件更新UI，固有防御需求惩罚与固定词缀分开。见[EquipmentAffixes](EquipmentAffixes.md)。

2026-10-04 StatsPanel八项共用CombatInfo读取/格式化及AD/AP快照通知；装备槽位由所属PlayerState的Equipment快照按Slot+InstanceId投影，菜单成对订阅/解绑，组件注销通知清空视图。ItemDefinition提供只读展示元数据，UI不重算需求或修改装备。见[EquipmentUIBinding](EquipmentUIBinding.md)。

2026-10-03 第六阶段CombatInfo数据绑定：现有页面订阅ASC、DerivedStats和Equipment事件；独立CombatStat标识和状态由CombatStatData读取/格式化，复用CombatStatEntry/StatEntry。伤害模块提供不假设目标的A分类摘要，条件项和X显式排除并标记，无新增GAS属性或UI伤害计算。最新配置与边界见[CombatInfoBinding](CombatInfoBinding.md)，下文旧纯展示说明为历史阶段。

2026-10-03 敌人易伤快捷入口：数字7即时光标选敌/遮挡检查 → 玩家ASC创建Level1 Spec → 敌人ASC应用GE_TestVulnerable；数字6用独立句柄撤销，不影响玩家8/9 Buff。一次保存一个敌人目标，重复不叠加、换目标清理、EndPlay清理；无新增Tick/RPC。配置见[DamageBuckets](DamageBuckets.md#敌人易伤快捷键)。

2026-10-03 测试GE快捷入口位于现有Controller Debug实现：本地数字8/9 → 权威校验 → PlayerState ASC → 配置的Level1 GE。Controller保存ASC弱引用与ActiveGameplayEffectHandle，阻止重复应用并精确撤销，EndPlay清理；无Tick或新增RPC。配置与蓝图接口见[DamageBuckets](DamageBuckets.md#测试ge快捷入口)。

2026-10-03 第五阶段：Typed可显式开启Damage Buckets，攻击者有效GE内的UmbraDamageBonusComponent配置A/X条件条目，按类型/来源/暴击/易伤/双方标签筛选；基础C/V来自DamageRules，旧总暴击倍率保持兼容路径。GAS句柄管理效果生命周期，无额外Tick或AD/AP重复写入，见[DamageBuckets](DamageBuckets.md)。

2026-10-03 第四阶段：统一入口可显式选择武器通道继承或显式AD/AP类型技能，九种GAS类型抗性参与分类型两层防御，汇总一次IncomingDamage；Legacy默认保留。模型、规则资产及迁移见[TypedDamage](TypedDamage.md)。

2026-10-03 第三阶段：默认关闭的EquipmentComponent与ItemDefinition负责槽位/等级、排除自身贡献的四维需求、装备GE、防御惩罚和负重；接管DerivedStats武器输入，权威事件驱动更新。UI当前仍未订阅装备数据；规则与边界见[最小装备组件](EquipmentFoundation.md)。

第二页战斗属性 UI 的 C++ 支持与手动接线见 [CombatInfoUI](CombatInfoUI.md)。`UUmbraCombatInfo` 仅控制原第二页的两个分类折叠；`UUmbraCombatStatEntry` 复用 StatEntry 的纯显示路径，以实例 TestValue 显示固定文本，无 GAS 订阅。用户手动修改现有 WBP_CombatInfo，蓝图尚待接线/PIE；现有 AttributeMenu、PrimaryAttribute、HeroInfo、TalentInfo 未修改。

第一阶段空背包：`UUmbraInventoryMenu` 持有生成的 `UUmbraInventorySlot`，按容量/列数构造UniformGrid，独占Selected状态；Construct幂等复用、Destruct解绑，所有格子保持Empty，无物品模型。CharacterMenu中Attribute、Equipment、Inventory三栏同时显示，不加互斥Tab；未来SkillTreeMenu应在CharacterMenu外层并列。背包分类按钮复用属性页按钮的文字变体，当前无过滤/切页订阅；预览监听链不改。InventorySlot空内容层强制Collapsed；EquipmentSlot的RarityFrame在BP刷新后仅按HasItem显示。配置、当前资产检查及完整接线见 [Inventory第一阶段](InventoryPhase1.md)。

CharacterMenu 四维复用 `UUmbraCharacterStatsPanel` 的 PlayerState/ASC 生命周期订阅和 `UUmbraStatEntry` 纯 View；扩展原 Stat 枚举与属性映射，只监听已注册行。父级配置本地化名称/纹理，子行接收格式化快照。空槽图标由既有 `EUmbraEquipmentSlot` 查 WBP Class Defaults 的 `EmptySlotIcons`，不涉及装备计算。现有 WBP_PrimaryAttribute 的迁移步骤与本轮证据见 [四维与空槽接线](CharacterMenuStatsAndIcons.md)。强化服务页直接嵌入 `WBP_Equipment`，四主属性紧凑布局复用同一 StatsPanel/StatEntry 类与源面板配置，新背包布局仍由 `UUmbraInventoryMenu` 观察库存；根页使用 `UUmbraCharacterMenu` 的有效可见性生命周期，由 Service Controller 打开/替换/关闭时激活和释放。布局与数据边界见 [ServiceUI](ServiceUI.md#强化右栏复用角色与背包2026-11-23)。 2026-11-24 强化根新增 UUmbraForgeMenu（继承 CharacterMenu），仅负责精铸/回火页面、属性抽屉和身份文本；强化页直接嵌入原WBP_Equipment，不修改其内部元素，抽屉直接引用原 WBP_CombatInfo。规则和覆盖顺序见 ServiceUI 的精铸/回火小节。

装备页：`UUmbraEquipmentSlotWidget` 按枚举接收显示快照；`UUmbraEquipmentMenu` 建立十槽映射，使用既有头像 BP 的独立实例；`UUmbraCharacterPreviewComponent` 默认读取子 BP 的 Mesh/Capture/灯光配置，直接输出到用户配置的专用 RT，UI 使用 Designer 材质创建 MID；`UUmbraCharacterMenu` 通过可见性和 Switcher FieldNotify 启停。没有装备 Gameplay 计算或装备 Tick 轮询。当前流程见 [Capture 蓝图编辑](BlueprintCapturePreview.md)，证据与架构见 [EquipmentMenu](EquipmentMenu.md)，资产接入待编辑器确认。

属性菜单 Tab：`UUmbraMenuTabButton` 绑定既有按钮 WBP 的内部 `Button_0`，点击时广播实例 `TabIndex`；`UUmbraAttributeMenu` 监听三个子控件的事件，并统一更新 `WidgetSwitcher_0`、按钮选中状态和 `CurrentTabIndex`。选中视觉由按钮 WBP 实现 `BP_OnSelectedChanged`。页面内容与 GAS 属性读取仍由各自现有 WBP 负责。编辑器接线见 [EditorSetup](EditorSetup.md#属性菜单-tab-接线)。

正式角色属性面板的数据流与 Editor 接线见 [CharacterStatsPanel](CharacterStatsPanel.md)。`UUmbraCharacterStatsPanel` 观察本地 PlayerState 的 ASC 委托，`UUmbraStatEntry` 通过 Blueprint 事件更新格式化数值，图标 Brush 由条目 WBP 设置，`UUmbraStatTooltip` 单独显示属性名称及说明；根 HUD 由既有 PlayerController 创建。

依据：2026-09-16 仓库 C++、配置、维护修复及回归检查。资产文件存在不代表其 Graph 或全部引用已确认；专项自动化读取的资产范围见 [Progress](Progress.md)。配置见 [EditorSetup](EditorSetup.md)。本文记录现有实现，不要求建立新的框架。

2026-10-02：统一伤害提交入口已接入双方普攻，公式仍为旧物理/魔法规则。来源标签与旧玩家测量标记分离，完整契约和验收见 [统一伤害入口](UnifiedDamageEntry.md)。

2026-10-02 第二阶段：玩家PlayerState/敌人Character持有默认关闭的DerivedStatsComponent，武器类型基础伤害和四主属性补正生成AD/AP并发布复制快照；旧模式保持。类型结算仍未实现，见 [武器派生阶段](WeaponDerivedPower.md)。

## 模块与关键类

只有一个游戏运行时模块 `Umbra`。下表路径均相对仓库根；同名 `.h` 声明契约，`.cpp` 实现行为。

| 职责 | 类 / 入口 | 准确实现路径 |
| --- | --- | --- |
| 默认 PlayerState 类 | `AUmbraGameMode` | [Source/Umbra/UmbraGameMode.cpp](../Source/Umbra/UmbraGameMode.cpp) |
| 玩家 GAS 所有者、一次性授予能力 | `AUmbraPlayerState` | [Source/Umbra/Player/UmbraPlayerState.cpp](../Source/Umbra/Player/UmbraPlayerState.cpp) |
| ASC 初始化、输入队列、攻击意图 RPC、就绪通知 | `UUmbraAbilitySystemComponent` | [Source/Umbra/AbilitySystem/UmbraAbilitySystemComponent.cpp](../Source/Umbra/AbilitySystem/UmbraAbilitySystemComponent.cpp) |
| 属性、边界、复制、最终扣血 | `UUmbraAttributeSet` | [Source/Umbra/AbilitySystem/UmbraAttributeSet.cpp](../Source/Umbra/AbilitySystem/UmbraAttributeSet.cpp) |
| 初始调试覆盖数据 | `FUmbraDebugInitialAttributes` | [Source/Umbra/AbilitySystem/UmbraDebugInitialAttributes.h](../Source/Umbra/AbilitySystem/UmbraDebugInitialAttributes.h) |
| GE 校验、构造并发送伤害 Spec | `UmbraDamage::Apply` / `FUmbraDamageRequest`；旧 `UmbraPhysicalDamage::Apply` 为适配器 | [Source/Umbra/AbilitySystem/Damage/UmbraDamage.cpp](../Source/Umbra/AbilitySystem/Damage/UmbraDamage.cpp) |
| 物理/魔法公式 | `UUmbraPhysicalDamageExecution` | [Source/Umbra/AbilitySystem/Damage/UmbraPhysicalDamageExecution.cpp](../Source/Umbra/AbilitySystem/Damage/UmbraPhysicalDamageExecution.cpp) |
| 结算后的表现路由快照 | `FUmbraDamageNotification` | [Source/Umbra/AbilitySystem/Damage/UmbraDamageNotification.cpp](../Source/Umbra/AbilitySystem/Damage/UmbraDamageNotification.cpp) |
| 技能输入标签与激活策略 | `UUmbraGameplayAbility` | [Source/Umbra/AbilitySystem/UmbraGameplayAbility.h](../Source/Umbra/AbilitySystem/UmbraGameplayAbility.h) |
| 玩家连招、目标命中检测 | `UUmbraBasicAttackAbility` | [Source/Umbra/AbilitySystem/Abilities/UmbraBasicAttackAbility.cpp](../Source/Umbra/AbilitySystem/Abilities/UmbraBasicAttackAbility.cpp) |
| 敌人近战与移动锁定 | `UUmbraEnemyBasicAttackAbility` | [Source/Umbra/AbilitySystem/Abilities/UmbraEnemyBasicAttackAbility.cpp](../Source/Umbra/AbilitySystem/Abilities/UmbraEnemyBasicAttackAbility.cpp) |
| 敌人受击动画 | `UUmbraHitReactAbility` | [Source/Umbra/AbilitySystem/Abilities/UmbraHitReactAbility.cpp](../Source/Umbra/AbilitySystem/Abilities/UmbraHitReactAbility.cpp) |
| 动画命中窗口事件 | `UUmbraAnimNotifyState_AttackHitWindow` | [Source/Umbra/Animation/UmbraAnimNotifyState_AttackHitWindow.cpp](../Source/Umbra/Animation/UmbraAnimNotifyState_AttackHitWindow.cpp) |
| 玩家攻击安全衔接点事件 | `UUmbraAnimNotify_AttackChainPoint` | [Source/Umbra/Animation/UmbraAnimNotify_AttackChainPoint.cpp](../Source/Umbra/Animation/UmbraAnimNotify_AttackChainPoint.cpp) |
| 标签定义（跨类契约） | `UmbraGameplayTags` | [Source/Umbra/GameplayTags/UmbraGameplayTags.cpp](../Source/Umbra/GameplayTags/UmbraGameplayTags.cpp) |
| 玩家移动、朝向、Avatar 绑定 | `AUmbraPlayerCharacter` | [Source/Umbra/Characters/UmbraPlayerCharacter.cpp](../Source/Umbra/Characters/UmbraPlayerCharacter.cpp) |
| 敌人 ASC、死亡、高亮、能力授予 | `AUmbraEnemyCharacter` | [Source/Umbra/Characters/UmbraEnemyCharacter.cpp](../Source/Umbra/Characters/UmbraEnemyCharacter.cpp) |
| 寻敌、追击、返程与攻击时机 | `AUmbraAIController` | [Source/Umbra/AI/UmbraAIController.cpp](../Source/Umbra/AI/UmbraAIController.cpp) |
| 可攻击性与高亮接口 | `IUmbraAttackable` | [Source/Umbra/Interfaces/UmbraAttackable.h](../Source/Umbra/Interfaces/UmbraAttackable.h) |
| 指针输入、导航、选敌、自动攻击与最新指令协调、调试高亮 | `AUmbraPlayerController` | [Source/Umbra/UmbraPlayerController.cpp](../Source/Umbra/UmbraPlayerController.cpp) |
| 调试输入、授权与 GE 句柄 | 同一 Controller 的实现分文件 | [Source/Umbra/UmbraPlayerControllerDebug.cpp](../Source/Umbra/UmbraPlayerControllerDebug.cpp) |
| 飘字 RPC、投影、Widget 管理 | 同一 Controller 的实现分文件 | [Source/Umbra/UmbraPlayerControllerDamage.cpp](../Source/Umbra/UmbraPlayerControllerDamage.cpp) |
| 调试属性观察 | `UUmbraAttributeDebugPanel` | [Source/Umbra/UI/UmbraAttributeDebugPanel.cpp](../Source/Umbra/UI/UmbraAttributeDebugPanel.cpp) |
| 敌人血条与目标注入 | `UUmbraEnemyHealthBar` / `UUmbraEnemyHealthBarComponent` | [Source/Umbra/UI/UmbraEnemyHealthBar.cpp](../Source/Umbra/UI/UmbraEnemyHealthBar.cpp)、[Source/Umbra/UI/UmbraEnemyHealthBarComponent.cpp](../Source/Umbra/UI/UmbraEnemyHealthBarComponent.cpp) |
| 飘字格式与动画 | `UUmbraDamageNumber` | [Source/Umbra/UI/UmbraDamageNumber.cpp](../Source/Umbra/UI/UmbraDamageNumber.cpp) |
| 固定调试效果 | `UUmbraDebugAttributeEffect` / `UUmbraDebugDamageEffect` / `UUmbraDebugHealEffect` | [Source/Umbra/AbilitySystem/Effects/UmbraDebugEffects.cpp](../Source/Umbra/AbilitySystem/Effects/UmbraDebugEffects.cpp) |

`Umbra.Build.cs` 引用 GAS、EnhancedInput、NavigationSystem、AIModule、UMG/Slate 和 StateTree 模块；当前列出的 AI C++ 流程由 Tick 驱动，不能因启用了 StateTree 插件就认定蓝图在使用它。`Source/Umbra/UmbraCharacter.h/.cpp` 是仍保留的第三人称移动/跳跃/环绕相机类，和 top-down `AUmbraPlayerCharacter` 各自直接继承 ACharacter；不可在没有编辑器引用检查时删除前者。

## 数据归属与原因

- 玩家：PlayerState 创建并拥有 ASC / AttributeSet，Character 是 Avatar。换 Pawn 不等于换属性容器；此布局支持属性与技能跨 Pawn 绑定存续，但**当前没有实现完整重生**。
- 敌人：Character 自己拥有 ASC / AttributeSet，生命周期随敌人结束；ASC 使用 Minimal 效果复制，玩家使用 Mixed。常驻属性由 AttributeSet 显式复制；是否在实际网络地图正确工作需 PIE。
- 19 个常驻属性是 GAS 当前数据源；其中 `Strength`、`Dexterity`、`Intelligence`、`Faith` 是无硬上限的非负点数；旧模式无派生收益，显式启用武器派生后作为补正输入。`AttackSpeed` 直接存攻速倍率，1.0 是基础攻速。`IncomingDamage` 是瞬时结算中间值，不复制、不展示、不当作持续增益。技能只持有本次攻击目标、连招进度、攻速快照与命中集合。
- Controller 拥有本地指针操作状态与 UI 实例；UI 持有弱目标和委托句柄，不另存一套战斗数值。血条比例、百分比文字和显示舍入属于表现计算，不是重复伤害结算。
- 调试面板的 GE 句柄由服务器 Controller 按目标 ASC 保存，仅清除自己创建的增益。调试按钮不负责属性初始化。

## 主要流程

### 1. 出生与属性初始化

玩家 `PossessedBy` / `OnRep_PlayerState` → Character::InitializeAbilitySystem → 清输入队列 → ASC::InitAbilityActorInfo(PlayerState, Character) → PlayerState::InitializeAttributes / GrantInitialAbilities。

敌人 `BeginPlay` → 设置实际移动速度 → ASC::InitAbilityActorInfo(this, this) → InitializeAttributes → 订阅 Health → 权威端授予受击技能及配置的普攻。

首次 InitAbilityActorInfo 在权威端把 Character 原有 MaxWalkSpeed 作为 MoveSpeed 的兼容后备值。ASC::InitializeAttributes：AttributeSet 构造后备值（MoveSpeed 使用上述兼容值）→ 初始 Instant GE → 非 Shipping 下可选的整组 Debug Override GE → SetNumericAttributeBase 填满 Health/Resource。`bAttributesInitialized` 使同一 ASC 只初始化一次；重复绑定不会回血或重设移速。初始 GE 应简单、无拒绝条件；当前代码在施加 GE 前设置初始化标志，不能依赖失败后重试。

MoveSpeed 由 ASC 监听属性变化，统一写当前 Avatar 的 CharacterMovement.MaxWalkSpeed；玩家同时按共享的移动动画参考移速事件驱动更新 CharacterMovement.RotationRate.Yaw，参考点默认500cm/s→动画1.0x及Yaw 600°/s，Yaw上限1800°/s。AttributeSet 与调试结构的 MoveSpeed 后备也统一为500；敌人首次绑定仍以自己的 EnemyMoveSpeed（默认300）播种。初次绑定立即同步，换 Avatar 时先解绑再绑定，ClearActorInfo/OnUnregister 清理。修改速度不恢复 MovementMode 或朝向所有权，因此死亡/攻击锁移动仍生效；敌人转向不走玩家倍率。旧 EnemyMoveSpeed 和玩家 BP 的 MaxWalkSpeed 仅作兼容初值，正式调参以 GAS 为准。

运行时 GE 聚合变化 → AttributeSet::PreAttributeBaseChange / PreAttributeChange 限制合法范围；PostAttributeChange 在上限降低时裁剪池，上限增加不补血。不要把聚合后的所有 CurrentValue 回写 BaseValue，否则会固化临时增益。

### 2. 输入到玩家攻击

Controller::SetupInputComponent 注册 PrimaryAction / PrimaryAttackAction。PrimaryAction 负责地面短按寻路、长按移动；命中可攻击目标时进入 Ability 上下文并返回，真正选敌攻击由独立 PrimaryAttackAction::Started → BeginAttackTarget → UpdatePendingAttack 负责。**两个 Action 的实际按键与触发关系必须在 IMC 中确认**，不能只接空的 HandlePrimaryAbilityPressed。

点击目标后 Controller 保存 PendingAttackTarget；距离使用 Character.IsTargetInPrimaryAttackRange（PrimaryAttackRange 加目标胶囊半径），超出范围沿现有导航追近。客户端通过 ASC RPC 传意图，服务器核对目标；玩家伤害只由服务端前摇计时器结算。自动攻击按本击起手时间加逻辑周期续击，出范围时结束当前 Ability 并恢复 Controller 追击。

Controller 只保留一条待执行指令。移动立即停止自动攻击并取消当前前摇或后摇；出手后的伤害与 ASC 已提交的攻击间隔仍保留。死亡、眩晕、外部 CancelAllAbilities、Controller EndPlay 和 Avatar 更换清理计时器、能力任务与目标。

BasicAttackAbility 每击快照原目标、倍率、周期、前摇和动画。服务端在前摇结束核对实例/存活/攻击标签/原目标/范围及可选 Visibility 遮挡，只对原目标调用统一 UmbraDamage::Apply 一次，并沿用受击事件、暴击与飘字链。旧 Hit Window Notify 不再驱动玩家普通攻击伤害；敌人及其他技能的 Notify/扫掠能力保留。LocalPredicted 客户端仅播放表现，不能扣血。

激活首击和每个后续攻击段开始时，从 ASC 快照 `AttackSpeed`（AttributeSet 限制0.2～10.0）。倍率达到 `HighSpeedAttackThreshold`（默认3.0）时按 `HighSpeedAttackMontages` 顺序循环有效项；配置A、B即得到A-B-A-B，空项会跳过，数组无有效项则安全回退普通第一段。降回阈值以下从普通连招第一段恢复并重置高速索引，再次进入高速模式从A开始。模式、索引与倍率都只在每击开始决定。

逻辑周期=BaseAttackInterval/AttackSpeed，前摇=周期×AttackWindupRatio。BaseAttackInterval=0 只读取普通第一段原始完整长度和 Rate Scale；前摇出手时 ASC 提交从本击起手算起的下一次许可时间，取消前摇不新增间隔。Montage/Chain Point 不门控逻辑频率；视觉出手标记来自 GA 覆盖值或首个旧 Hit Window Begin，请求播放率考虑资产 Rate Scale，并受表现上限控制。旧高速动画赶不上逻辑出手时记录警告。

Controller 的鼠标 Pawn 射线显式忽略当前受控 Pawn；这是贴身时玩家胶囊遮挡敌人、导致攻击入口未触发的修复。仍保留最近其他 Pawn 的选择语义，不扩大攻击半径或添加无条件距离伤害。

### 3. 敌人攻击与死亡

AI::Tick → FindPlayerPawn（当前固定玩家索引 0）→ 检测距离/追击 → 朝向与冷却检查 → Enemy::TryActivateBasicAttack → EnemyBasicAttackAbility（ServerOnly）。蒙太奇命中 Tick 按二维 HitRadius 检测目标，每次攻击只结算一次；不是玩家的 socket 扫掠，也没有攻击扇形判断。

Health 从正数降到零 → Enemy::HandleHealthChanged → authority Die → bIsDead → ApplyDeathState：加 State.Dead、取消能力、清目标、停移动、禁碰撞、播放死亡动画、计时冻结姿势、OnDeathStarted 蓝图事件、可选尸体寿命。复制到客户端经 OnRep_IsDead 应用同一表现。治疗回正生命不撤销死亡状态。

玩家 C++ 未见对应 Health 死亡监听与重生流程；不得把敌人死亡规则推断为玩家已具备的功能，蓝图补充情况待编辑器确认。

### 4. 伤害到最终数据修改

双方普攻 → UmbraDamage::Apply（BasicAttack）→ 校验 Instant / 无 Modifiers / 恰好一个指定 Execution → Spec 写 Damage.Type、AD/AP 系数 → ApplyGameplayEffectSpecToTarget → PhysicalDamageExecution 实时捕获攻击方 AttackPower/AbilityPower、暴击率/倍率与目标对应抗性。

`Raw = max(0, AttackPower × AD系数 + AbilityPower × AP系数)`；`Damage = Raw × 暴击总倍率（未暴击为1）× 100 / (100 + 对应抗性)`。物理用 Armor，魔法用 MagicResistance；类型与 AD/AP 缩放独立。系数及其 SetByCaller Tag 保留既有名称，以兼容攻击蓝图。保留 Physical 类名是为了兼容已引用资产，不代表仅支持物理。

Execution 写本 Spec 的 Damage.ResultCritical，并输出正 IncomingDamage → AttributeSet::PostGameplayEffectExecute **先清 IncomingDamage，再 SetHealth(Health.BaseValue - Damage)** → 属性边界裁剪 → 属性委托 / 复制 → 死亡与 UI。旧负 Health GE 仍可改血，但绕过当前伤害公式/飘字链，不应叠加在普攻 GE 上。

### 5. 数据到 UI / 调试修改

- 血条组件 InitWidget 注入 Enemy → 血条 Bind 订阅 Health/MaxHealth → Refresh 读取 GAS、生成 `FUmbraEnemyHealthBarViewState` 并调用 Blueprint 表现事件；WBP 将0..1比例写入静态贴图进度条；UUmbraProgressBar 兼容 SetProgressValue 蓝图入口，底层设置 UProgressBar.Percent。Health≤0时由 C++ 隐藏整棵 Widget。防线与目标面板按约定控件名更新原生 UProgressBar，不创建进度条动态材质。
- 血条布局：WBP 根 SizeBox 定义宽高；组件 OnRegister 强制 Draw at Desired Size，覆盖旧资产固定尺寸模式，C++ 不指定数值宽高。预览用 Desired 模式，运行遵循相同布局和视口 DPI。
- 飘字：AttributeSet 仅在唯一扣血点调用 FUmbraDamageNotification::Capture / Dispatch；Notification 内部在扣血前捕获敌人 Mesh Bounds 与攻击者 PC，扣血后发 ClientShowDamageNumber（Unreliable）→ Controller 屏外过滤和 CreateWidget → DamageNumber::Start。Start 按缩写前实际伤害选择并规范化字体档位，只随机一次基础字号，暴击再乘字体倍率并受最终上限限制；数字格式独立按 k/M/B/T 格式化且在舍入到下一阈值时进位。随后保存世界起点/终点，NativeTick 仅处理既有投影、移动、缩放和淡出，不再随机字号。快照不引用受害者，过量伤害不裁成生命差；丢包只丢表现。
- 调试：F1/F2 → Controller → Panel::ViewPlayer/ViewEnemy → 订阅 19 个属性 → 生成 `FUmbraAttributeDebugViewState`；AttackSpeed 保留直接倍率并提供两位小数显示文本（1.00、2.30），CriticalChance/CriticalDamageMultiplier 乘100后交给 WBP。WBP 决定窗口尺寸、控件和样式。WBP 按钮调用 `RequestOperation` → Controller RPC 校验目标、距离、开发开关 → 原生调试 GE → GAS 修改。固定伤害10绕过公式，无飘字；治疗10修改 Health；Add Effect 每次给全部19项新增一层，普通值（含四主属性）+20、攻速倍率及两个暴击值+0.2，层数不限但 AttackSpeed/CriticalChance 分别受10.0/1.0上限；Remove Effect 移除本控制器在当前目标上的全部层。

## 生命周期清理检查

血条 `Shutdown/UnbindASC` 移除属性、静态 ASC 生命周期及 Enemy EndPlay 监听；组件 EndPlay 和 Widget NativeDestruct 都调用清理。调试面板 `ShutdownPanel/UnbindTarget` 清理属性、Pawn、ASC、按钮与目标监听；Controller EndPlay 清理面板、专用输入映射、调试增益和飘字。未发现这些路径缺少清理的代码证据。

Enemy 的 Health 监听使用 AddUObject 且 ASC 与 Enemy 共生命周期，没有保存句柄；这不足以证明内存泄漏。以后支持对象复用/重复注册时再加入明确解绑。双方普攻自身清理已统一到 EndAbility，遵循 GAS ScopeLock 延迟结束并防重入；玩家释放当前 Montage、连招/命中/标签等待任务和目标缓存，Controller 清自动攻击与最新指令。ASC 更换或清除 Avatar 前取消活动能力并清输入，避免任务引用旧 Avatar；敌人恢复攻击前 MovementMode（死亡时不恢复）。

## 有依据的维护问题

位置按本次静态检查行号，同时给出函数名便于代码变动后检索。前三项已在本次处理，表中保留验证边界。

| 优先级 / 问题 | 代码依据与影响 | 最小处理建议 / 验证 |
| --- | --- | --- |
| 1. 属性结算承担飘字路由 | `Source/Umbra/AbilitySystem/UmbraAttributeSet.cpp:66`–92，PostGameplayEffectExecute 直接 Cast Enemy、访问 Mesh、寻找 PlayerController 并发 UI RPC。扩展目标类型或显示接收者就需改底层属性代码。 | 后续独立小改动把表现路由移到明确的通知处理函数/现有 ASC 边界，保留唯一扣血点，无需新建通用事件框架。验证致死、过量伤害、调试伤害和多人只显示一次。 |
| 2. 移速曾有两套来源（已处理） | 历史上 AttributeSet MoveSpeed=600、玩家 MaxWalkSpeed=500，且属性变化不驱动物理移动。当前两项玩家后备均为500，ASC委托负责首次及实时同步；敌人仍用 EnemyMoveSpeed 默认300作为首次播种值。 | 自动化覆盖初始500、增益添加/移除及换Avatar；仍需PIE验证动画观感和多人复制。 |
| 3. 技能清理依赖特定回调 | `Source/Umbra/AbilitySystem/Abilities/UmbraBasicAttackAbility.cpp:167` 的 FinishAbility 清目标/连招；`Source/Umbra/AbilitySystem/Abilities/UmbraEnemyBasicAttackAbility.cpp:87` 的 FinishAttack 恢复移动。两类没有 EndAbility override，外部取消的清理依赖 Montage 回调；玩家连招等待期已无 ActiveMontageTask。 | 将自身状态释放收敛到幂等 EndAbility 清理，Finish 函数只请求结束，避免递归。不是已证实卡死；需要测试蒙太奇中、连招等待中 CancelAllAbilities、受击中断和死亡取消。 |
| 后续：普通输入映射清理不对称 | `Source/Umbra/UmbraPlayerController.cpp:144/151` 添加 Default/MobileExcluded 映射，EndPlay 没有对应移除；专用 Debug 映射已有清理。Controller 切换而 LocalPlayer 留存时可能留下旧映射。 | 跟踪自己添加的普通映射并成对释放，保护共享映射；验证切 Controller/关卡后移动攻击仅触发一次。当前未复现运行故障。 |
| 后续：参数意图隐藏于字面量 | `Source/Umbra/Characters/UmbraPlayerCharacter.cpp:207` 的攻击距离容差 +100cm；`Source/Umbra/AI/UmbraAIController.cpp:85` 的追击停止系数0.85；`Source/Umbra/AbilitySystem/Damage/UmbraPhysicalDamageExecution.cpp:93` 抗性尺度100。 | 分别命名容差、导航余量和抗性尺度，注明原因/单位；只有需要策划调整的值才暴露配置。三者含义不同，不合并为“通用战斗距离”。 |

表中前三项是本次整理时识别的维护问题，现已分别由 `FUmbraDamageNotification`、ASC 的 MoveSpeed 监听、攻击能力 `EndAbility` 覆写处理；验证边界见 [Progress](Progress.md)。

未发现 UI 重算伤害公式；重复的基础数值校验属于入口与结算防护，不建议为消除重复而移除。Controller 虽同时承担输入、导航和 UI 管理，已用 Debug/Damage 实现分文件隔开；当前不建议仅因文件长就新建继承层。

## WorldItem 视觉组件（2026-10-17）

AUmbraWorldItem 持有 UUmbraWorldItemVisualComponent，复用 Mesh。Actor 负责异步加载、服务器生成时间/动画窗口复制与 Hover 转发；组件只插值模型局部变换并切换 CustomDepth，不参与拾取和背包。窗口结束后停止 Tick，清理不清除已消费实例 ID；迟加入旧物品静止。参数、后处理 Stencil 2 接线与人工验收见 [LootAndPickup](LootAndPickup.md)。

### WorldItem 标签稳定布局（2026-10-21）

本地 PlayerController 在原有 Labels 实现文件维护每物品弱引用布局缓存和实际显示命中矩形。UmbraWorldLabelLayout 复用候选放置并批量预留历史目标、优先悬停、验证平滑扫掠路径；目标与显示位置独立。物理运动与相机变化通过每帧投影进入布局，未引入物理事件依赖。OnDestroyed/Controller EndPlay 管理缓存和委托寿命。参数、根因与验收边界见 [WorldItemLabels](WorldItemLabels.md)。

### 角色受伤与暴击语音路由（2026-10-27）

受伤沿用 AttributeSet 唯一伤害结算点 → DamageAudio → 受击者 AudioEvents；CriticalVoice 新增为同一结算结果驱动的攻击者事件，使用攻击者上下文和位置，保持目标 Critical 音效独立。枚举只在末尾追加，避免重编号既有资产。角色 BP 的 CharacterType 必须与库的 Match.CharacterType 一致；玩家映射与验证见 [音频指南](Audio/AudioSetupGuide.md)。

## 玩家死亡状态（2026-10-27）

PlayerCharacter 观察 PlayerState ASC Health → 权威死亡状态复制 → 取消能力/移动/碰撞 → 单次动画与 AudioEvents 死亡音；AI 忽略死亡目标。配置与生命周期边界见 [PlayerDeath](PlayerDeath.md)。

### 敌人挥动音频资产接线（2026-10-27）

已通过 UE 5.8.2 为敌人实际攻击蒙太奇 AM_Enemy_BasicAttack 配置0.339秒 AttackSwing Notify，走 AudioEvents 本地空间播放和默认库映射；服务端命中窗口不变。资产、时刻、备份和 PIE 验证边界见 [音频指南](Audio/AudioSetupGuide.md)。
## 批量装备导入更新（2026-11-02）

[批量入口](EquipmentBulkImport.md)由bulk_import编排固定选择、分进程导入与失败重试；matbin_rules负责源材质默认引用，flver_layout负责主顶点语义；玩法定义仍由现有C++拥有，导入只创建展示草稿。Special材质不做未知通道回退。

## 六档掉落 Niagara 光效（2026-11-04）

AUmbraWorldItem 在实例初始化/复制与视觉刷新处更新自有 LootVFX 组件；BP_WorldItem 提供六档系统与颜色参数配置。组件跟随位置、保持绝对旋转/缩放，拾取立即清理，专用服务器不播放。品质来源仍为 ItemInstance，新增覆盖色只作用于 VFX。参数优先级、来源和验证见 [LootVFX](LootVFX.md)。

## 开局六品质测试掉落（2026-11-04）

原型地图新增 BP_SixRarityStartup，继承既有 AUmbraLootTestSpawner；开局服务端只生成一批六档实例，模板与词条通过既有生成器随机采样，正式规则不变。该功能只在开发构建运行。配置来源、关闭方法和验证见 [SixRarityStartup](SixRarityStartup.md)。
# 2026-11-06 材料品质规则补充

`bMaterialRarityOnly` 生成器按 `ItemDefinition.Rarity` 固定品质，材料不参与SourceRarity门槛、权重抽取或晋升。等级到品质映射由导入配置写入定义；实例快照驱动UI和掉落光效。装备/护符随机规则不变。配置源、覆盖顺序及19种开局展示见 [锻造石固定品质](StoneGradesAndStartup.md)。

## Greystone 主动技能扩展（2026-11-06）

现有 SweepDefinition/Ability 以 Execution 区分扇形、风暴脉冲、实际落地震击、防御 GE 和蓄力恢复。保留序列化类型与 Q/E 默认行为；PlayerState 继续按 Definition SourceObject 授予同一能力类。伤害统一进入 UmbraDamage/GAS，防御与治疗通过专用 GE；技能自身拥有定时器、根运动任务与增益清理，ASC 拥有角色粒子的开始/停止多播。UI 继续只观察槽位定义和真实冷却。资源、时点、原地副本、输入与维护入口见 [Greystone 技能](GreystoneSkills.md)。

## Greystone 原生技能组（2026-11-12）

现役六槽改为独立原生动作组与数字键1–6，见 [原生六技能](GreystoneNativeKit.md)。`UUmbraSweepAbility` 新增BattleFocus执行方式，施法成功产生定时`UUmbraSkillFocusEffect`，结束施法不撤销已成功的增益；重施刷新，PlayerCharacter死亡路径移除。效果只修改现有CriticalChance，伤害仍走既有GAS链，不新增附魔/元素计算。Editor-only ConfigureGuardMontage管理防御三段时间组织，不修改供应商序列；运行时蒙太奇由资产引用。旧横扫及辉石素材保留但不在InitialSkillSlots授予。

## UI目标观察与主页面（2026-11-12）

`AUmbraPlayerController.OnHighlightedTargetChanged` 发布已有悬停/自动攻击高亮来源的变化；`UUmbraEnemyTargetPanel` 解析当前目标，继承 `UUmbraEnemyHealthBar` 的GAS生命值监听、ASC生命周期与EndPlay清理，WBP只负责布局。敌人身份由 `AUmbraEnemyCharacter.UI|Identity` 类默认值配置，等级为显式展示字段，不推导掉落等级或战斗倍率。

`UUmbraCharacterMenu` 新增主页面按钮与可选MainPageSwitcher绑定；整组三栏内容仍为原Widget实例，技能页为空Canvas；既有递归可见性监听继续管理装备预览和背包页面生命周期。资产入口、配置覆盖顺序及验证见 [UI扩展](UIExpansion.md)。

## 2026-11-12 Greystone 技能音频

技能专用声音继续由 `UUmbraSweepDefinition` 配置。ASC multicast 负责起手/生效语音与可停止的附着 ActiveSound；`UUmbraSweepAbility::EndAbility` 传递取消状态，ASC 死亡标签/换角色/注销负责清理。真实伤害音保留 `FUmbraDamageAudio → UUmbraAudioComponent → Library` 路径，避免空挥播放命中音。配置、素材缺口与验证见 [GreystoneAudio](GreystoneAudio.md)。

## 2026-11-13 斩切波投射物

`AUmbraSkillProjectile` 增加可配置静态网格表现、宽体盒扫掠；HalfWidth=0保留既有球体行为。起点清障与飞行使用同一碰撞形状；转向率0同时禁用初始目标吸附。具体资产、尺寸和验证见[斩切波](SlashWave.md)。

## 2026-11-13 可移动引导旋风

技能2由 `UUmbraSweepAbility` 的 SwordStorm 分支处理按住/释放、持续伤害和结束清理；ASC 标签输入路径转发释放事件，ClearAbilityInput 同样结束引导。`State.Skill.SwordStorm` 由无限 GE 授予并在 EndAbility 移除，Controller 只对该状态解除移动锁。动画资产和完整配置边界见 [SwordStormChannel](SwordStormChannel.md)。

### 技能文字Tooltip（2026-11-13）

UUmbraSweepDefinition.Description存储玩家可读机制说明，SkillSlot的ReadViewState与DisplayName一起投影。UUmbraSkillSlotWidget按授予状态缓存/解除UUmbraSkillTooltip，通过原生MouseEnter/Leave控制悬停，并使用视口Slate坐标优先定位在技能框上方，不建立第二套技能状态。UUmbraSkillTooltip更新两段FText和相对槽位的位置，WBP拥有文字、换行和物品同系列底板。手动配置及边界见[UI扩展](UIExpansion.md)。

### 2026-11-13 用户纠正：保留原技能动画与移动朝向

技能2已恢复Ability_E、UpperBody槽和原Greystone_AnimBlueprint；不再使用额外制作的整圈根骨旋转与合成迈步。仅保留可移动长按引导，CharacterMovement朝移动方向转向规则未改。见 [SwordStormChannel](SwordStormChannel.md)。此修正覆盖上文全身DefaultSlot方案。

## 2026-11-13 独立跃击选点原型

PlayerController持有UUmbraSkillTargetingComponent，负责本地鼠标投影、输入消费和独立可见Actor上的参数化贴花。仅bTargetedLeap定义进入选点；ASC从已授予Spec验证并消费一次确认目标，SweepAbility等待真实Landed后经现有GAS结算。范围参数与轨迹曲线在预览、服务器检查和执行之间共享。第8空槽承载测试，原有六技能不接入。详见[技能目标选择](SkillTargeting.md)。

## 2026-11-13 分段前摇

投射物技能可通过SweepDefinition.WindupEndTime/WindupDuration定义准备动作区间与真实时长，SweepAbility在准备阶段使用区间长度/时长作为播放速率，再通过ASC切回PlayRate；发射延迟使用同一分段公式，取消清理WindupTimer。默认0保留其余技能。当前斩切波调整接口见[SlashWave](SlashWave.md)。

### 2026-11-13 方向型目标选择

同一选点组件新增bTargetedDirection：第9槽扇形、第10槽条形，现有技能保持关闭。服务器消费确认方向，SweepAbility在出手时创建AUmbraDirectionalSkillEffect；该Actor在服务端通过共享ContainsTarget几何规则与既有GAS结算，客户端仅显示参数化贴花。发波独立推进并对目标去重。数据与执行边界见[技能目标选择](SkillTargeting.md)。

## 2026-11-13 旋风节拍与受击火星

SwordStorm的伤害间隔改由首段蒙太奇周期/PlayRate/StormPulsesPerCycle推导（显式开启SyncStormToAnimation）；重复Timer避免逐脉冲重设产生累积偏移。ASC持续Cascade组件播放速度跟随PlayRate。

SwordStorm不再在施法者中心生成StrikeEffect；Sweep权威端保存每个受击者位置，GAS结算后检测其Health实际降低，再MulticastStormHit于该位置生成短命火星。持续旋风和受击火星使用独立项目粒子副本，源Paragon资产不变。参数/观感调校见 [SwordStormChannel](SwordStormChannel.md)。

### 2026-11-15 实际技能的目标选择

实际斩切波的bTargetedDirection走原AUmbraSkillProjectile，而非原型AUmbraDirectionalSkillEffect；确认方向后保留原动画/音效/飞行表现，Projectile用同一矩形对目标中心判定并在第一个命中处消散。定向飞行寿命由显式射程与速度推导。跃击由同一距离高度函数生成预览48段轨迹和实际RootMotion曲线，能力拥有空中Pawn碰撞响应的临时修改与恢复。真实Landed命中点传给震地表现，伤害仍经现有GAS。配置与验证见[技能目标选择](SkillTargeting.md)。

## 2026-11-15 开关式环绕剑

技能2保留Sweep能力生命周期，改为一次召唤蒙太奇后生成AUmbraOrbitSword，第二次InputPressed收回，InputReleased不结束。ASC主动能力按键转发服务器。OrbitSword负责跟随Owner公转、分段接触扫掠、GAS伤害及命中火星；Ability End销毁实体。模型由编辑器从Greystone剑骨骼权重顶点提取，原厂资产不变。配置与验证见 [SwordStormChannel](SwordStormChannel.md) 文末。

### 跃击普攻保护

ASC::IsLeapSkillActive从活跃技能Spec的LeapSlam定义读取施放状态；Controller和Character的本地/服务器普攻入口共用它。SweepAbility拥有本次临时State.SuperArmor效果句柄并在退出时撤销，不改GAS伤害计算。范围和参数入口不变，见[技能目标选择](SkillTargeting.md)。

### 技能3/5施放期间输入保护（2026-12-02）

`UUmbraSweepAbility::MovementRequested` 在 `LeapSlam` 或 `bSkyRecovery` 且尚未 `bLanded` 时忽略移动取消事件，保护从已提交施放、升空、选点到下坠的连续流程。落地后仍可取消后摇并执行既有移动队列；不改变 GAS 数值、DA 参数或表现。技能5选点的右键/Esc主动取消、死亡/眩晕、路径失败与超时仍走原中断清理。回归入口 `Scripts/smoke_airborne_input_lock.py`；旧回归脚本的中断场景改用强制取消，不再把移动指令视为空中强制中断。

### 技能5分阶段高空震地

SweepAbility以bSkyRecovery启用上指、消失、实际胶囊下落及Landed结算。ASC负责光束/可见性及本地摄像机固定恢复；IsLeapSkillActive同时保护该模式免受普攻意图打断。配置与取消边界见[SkyRecovery](SkyRecovery.md)。

### 2026-11-16 BP_Teleport_4接入

技能5的RecoveryPhase增加材质曲线阶段，ASC从DA配置创建临时MID并采样原蓝图曲线，在高空显形/中断时恢复原材质。最高点组播播放一次ResolveVoice，落地表现跳过该语音，伤害和治疗仍由Landed事件驱动。编辑器工具读取实际蓝图图表及曲线，并核对骨骼名称/父级后将动画副本绑定现有Greystone骨架。详见[SkyRecovery](SkyRecovery.md)。

### 2026-11-16 Overview实例与原皮肤修复

技能5取Overview中标签BP_Teleport_4的实例覆盖，而非类默认绿叶：Start_10/End_10红焰。RecoveryTeleportMaterials为空时保留原材质，并跳过对现有MID的参数写入，避免白模及皮肤参数污染；阶段定时/最高点怒吼/落地结算不变。见[SkyRecovery](SkyRecovery.md)。

### 环绕剑拖尾生命周期（2026-11-16）
AUmbraOrbitSword拥有Blade与SwordTrail组件，使用静态剑TrailRoot/TrailTip采样AnimTrail；技能EndAbility调用Retire，停止伤害和新拖尾采样、隐藏Blade，保持现有尾迹更新后延迟销毁。DA配置OrbitTrail与OrbitTrailCleanupDelay；粒子Lifetime由粒子资产负责，清理延迟必须大于最长粒子寿命。资产保存与验证状态见[SwordStormChannel](SwordStormChannel.md)。

第三方VFX目录已统一到 Content/Asset；编辑器迁移工具位于 UmbraEditorTools/UmbraAssetOrganizationLibrary，维护规则和验证见 [特效资产目录整理](VFXAssetOrganization.md)。

### 2026-11-16 瞄准预览样式

白色预览由两个共享参数化贴花材质呈现，组件只传入技能DA几何和目标有效性。Preview=1启用白色边线/深色描边/低透明填充及箭头、落点/红叉标记；Preview=0保留释放后效果分支。没有新增命中算法。配置与验收见[SkillTargeting](SkillTargeting.md#2026-11-16-白色瞄准预览)。

### 独立环绕剑持续时间（2026-11-16）
召唤蒙太奇成功完成后，UUmbraSweepAbility放弃剑引用并结束能力、释放攻击占用。AUmbraOrbitSword自行管理OrbitDuration到期及Owner的死亡/眩晕/Avatar失效；ASC以ServerToggleOrbitSword路由再次输入2的收回，只有新召唤走完整GAS激活检查。此生命周期取代前述由能力持续持有剑的版本，其他技能可在剑存在时施放。详见[SwordStormChannel](SwordStormChannel.md)。

### 跃击落地地裂（2026-11-16）

SweepDefinition新增StrikeVisualClass、StrikeGroundSocket、StrikeVisualLifetime；DA选择表现蓝图，SweepAbility在实际落地回调将剑身插槽投影到地面，ASC表现多播创建无碰撞、限时的本地视觉Actor。蓝图表现与旧StrikeEffect/StrikeNiagara互斥，校验生命周期必须在(0,30]秒。伤害中心不随表现插槽偏移。具体配置与验收见[技能瞄准](SkillTargeting.md#2026-11-16-跃击剑身落点地裂)。

2026-11-16：AUmbraSkillProjectile 可按 UUmbraSweepDefinition::ProjectileVisualClass 创建本地 Blueprint 表现（当前 BP_SlashWave_BarBar 继承第三方 BP_BarBar_Projectile），禁用表现自主移动/碰撞/复制，随原生投射物清理。权威运动与 GAS 伤害仍属于原生 Actor；表现旋转与按目标宽度缩放来自技能 DA。配置与验证证据见 [SlashWave](SlashWave.md)。

### 技能5准备吼声与碎岩落地

RecoveryTeleport计时在开始升空特效时播放一次吼声（当前0.8动画秒），不再由最高点触发。实际Landed结算经既有StrikeVisualClass通路生成BP_Barbar_Skill_RockSmash，保持GAS单次伤害与治疗、视觉Actor无碰撞且8秒清理。当前配置及测试见[SkyRecovery](SkyRecovery.md)。

### 技能5原材质散开适配

RecoveryMaterialStartTime在红焰之后才切换临时材质；在原曲线控制下逐步显示发光/顶点散开，显形或中断时恢复原材质、BoundsScale与阴影标志。项目材质副本保留供应商图，压暗底色并基于原color Opacity增加渐进碎片遮罩，避免白模和实心长条。参数与原素材差异见[SkyRecovery](SkyRecovery.md)。

### 熔岩坑＋裂痕并集（2026-11-16）

实际技能3通过DA的bLeapGroundCrack启用复合范围。SweepDefinition集中维护Radius、LeapCrackLength、LeapCrackHalfWidth和LeapContactOffset；GetLeapImpactOrigin与TargetingComponent.ResolveLeapImpactGround共享表现位置，M_TargetGroundCrack消费同一组参数。SweepAbility落地DamagePulse以该中心查询覆盖矩形远角的候选目标，ContainsTarget判定圆/矩形并集，Actor去重后走现有GAS一次伤害。取代前版角色中心圆形伤害与实时插槽偏移，保证预览不因动画求值帧漂移。具体配置/边界见SkillTargeting.md最新节。

### 环绕剑Niagara呈现（2026-11-16）
AUmbraOrbitSword同时支持旧Cascade和优先使用的新OrbitTrailNiagara；拥有SwordAura/ElementalTrail组件，不由角色动画通知驱动。独立剑Socket决定长度、位置和局部轴，DA指定特效/颜色/Overlay。Overlay保留原材质槽，所有呈现不参与GAS伤害。Retire停止新轨迹、隐藏剑身附着效果并保留尾迹至清理延迟。调校和来源见[SwordStormChannel](SwordStormChannel.md)。

### 环绕剑呈现调校所有权（2026-11-16）
DA拥有剑身色调/强度、火焰大小倍率、拖尾独立颜色/绝对宽度/寿命。AUmbraOrbitSword创建独立Overlay MID并在激活Niagara前写用户参数；编辑器工具BindOrbitTuning将寿命与火焰尺寸绑定到Niagara图表，避免只暴露无效字段。Retire按尾迹寿命自动延后清理。编辑器模块新增NiagaraEditor依赖，运行时无新增编辑器依赖。见[SwordStormChannel](SwordStormChannel.md)。

环绕剑拖尾空间：AUmbraOrbitSword::UpdateTrailFrame 为 ElementalTrail 提供仅平移的角色圆心坐标系和剑中点/径向用户参数。Niagara Local Space 保存历史环绕样本，避免把角色移动混入刀光轨迹；退场阶段仍更新圆心直到粒子寿命结束。伤害轨迹仍采用世界坐标。

### 技能6战意表现

GAS 战意应用成功后由 ASC 跟踪具体效果句柄；复制的 AUmbraFocusVisual 负责开启爆发、肩背循环气焰和独立剑身红光。效果移除通知负责清理，和施法动画生命周期分离。见 [BattleFocus](BattleFocus.md)。

技能6刀光由 AUmbraFocusVisual 采样 sword_bottom 骨骼空间的实际刀刃端点驱动现有 Niagara ribbon，和增益 Actor 同生灭；位置在动画更新后采样，粒子随后更新。见 [BattleFocus](BattleFocus.md)。

### 技能3 RockSmash圆形接触范围（2026-11-16，当前）

SweepDefinition新增bLeapRockSmash，与bLeapGroundCrack互斥；UsesLeapContactFootprint统一控制剑身偏移、地面投影与DamageOrigin。RockSmash复用圆形ContainsTarget和M_TargetCircle，只有旧GroundCrack使用复合并集。DA_LeapSlam切换RockSmash后，前方矩形不再参与实际技能命中；详见SkillTargeting.md最新节。

### 技能5重型熔岩砸地

落地视觉DA引用改为BP_Barbar_Skill_LavaImpactHeavy，沿用StrikeVisualClass的本地无碰撞Actor及8秒生命周期；原蓝图1.5秒二段爆发仅属表现，不新增伤害。见[SkyRecovery](SkyRecovery.md)。

技能6施法现使用独立临时 State.Skill.FocusCasting 标签解除移动限制，EndAbility 清理该标签；移动不再取消技能6，持续增益仍由独立 GAS 效果管理。见 [BattleFocus](BattleFocus.md)。

### 六技能事件音频
BattleSoundLibrary接入见 [BattleSkillAudio](BattleSkillAudio.md)：ASC拥有施法/复苏阶段音频和护盾事件，环绕剑Actor拥有按圈掠过声音，投射物拥有飞行声音；战意自然到期由GAS移除通知驱动。声音不参与伤害计算。

移动施法的减速由UUmbraMobileCastEffect（GAS MoveSpeed乘法Modifier）负责，UUmbraSweepAbility持有效果句柄并随施放结束/中断移除；表现不能自行写回MaxWalkSpeed。Greystone移动施放基础姿势由项目BlendSpace及现有AnimBlueprint混合，Character只提供相对移动方向、实际速度倍率和状态查询，EventGraph缓存后驱动AnimGraph。配置/资产边界与验证见[SlashWave](SlashWave.md)“移动施放减速与方向步态”。

### 2026-11-17 技能命中身份与接地音频
伤害Spec的SourceObject可携带技能定义，结算捕获SkillId，音频库按技能匹配；玩家AudioEvents在最终骨骼姿势更新后检测脚部接地，替代不完整的旧Notify。规则/参数/证据见 [AudioRefinement](AudioRefinement.md)。

2026-11-17 伤害音频边界补正：FUmbraDamageAudio 清除受害者武器分类，仅 BasicAttack 使用攻击者武器；技能依赖 SkillId，未知来源不推断成剑击。见 [AudioRefinement](AudioRefinement.md)。

2026-11-17 命中音频时序：SetHealth 后立即 Audio.Dispatch，再执行伤害统计及UI通知。剑击使用起音对齐的独立Impact层，暴击使用独立HolyLight短提示，来源与参数见 [AudioRefinement](AudioRefinement.md)。

2026-11-18 音频输出新增引擎基础SoundMix层，覆盖音频子系统事件和技能独立AudioComponent；不把总增益重复乘入各播放路径。见 [AudioRefinement](AudioRefinement.md)。

### 2026-11-18 RockSmash地面外沿标定

实际技能3 Radius=590cm替代旧500cm。中心与规则通路未改；预览WorldRadius、贴花投影尺寸和ContainsTarget继续读取同一DA值。calibrate_leap_rock_smash.py只在编辑器标定时读取供应商外圈贴花布局，不把素材遍历加入运行时；测量/验证见SkillTargeting.md最新节。

## 技能5飞升后落点选择（2026-11-18）

DA_StoneRecovery启用bRecoveryAimAfterAscent，仍不属于UsesTargeting()，避免释放前打开预览。SweepAbility在飞升隐藏后暂停等待，Targeting组件通过拥有者Client RPC显示圆形落点；服务器共用EvaluateRecoveryTarget验证地面、胶囊容纳及完整垂直下落通道，不检查起飞点距离或相对高差。每次选择使用独立令牌隔离过期RPC，成功确认只消耗一次等待状态。恢复点与选定落点分别保存；打断回起点，实际Landed才结算。RecoveryPhase将本地镜头从起点地面平移到确认落点，结束后重新挂回角色。详细参数与验证见[SkyRecovery](SkyRecovery.md)。

### RockSmash平面细节材质（2026-11-18）

M_TargetRockSmash由编辑器脚本读取供应商蓝图的三道裂痕/11处岩石地面贴花布局生成。TargetingComponent对UsesLeapContactFootprint使用可选LeapImpactIndicatorMaterial，并传入世界中心、施法方向和表现缩放；材质负责坑、裂痕、岩石圈的平面示意，C++圆形伤害规则不变。项目材质与DA引用由configure_rock_smash_plan.py维护，供应商资源不修改。

2026-11-18 连续暴击提示由攻击者AudioComponent在权威伤害结算时记录，音调随FUmbraAudioContext传给受击方音频事件；客户端只播放，避免不同受击目标/网络端独立累计。见 [AudioRefinement](AudioRefinement.md)。

2026-11-18 同批Critical/CriticalVoice由攻击者AudioComponent在权威端10ms去重后才Multicast；区别于音频子系统按受击目标节流，支持技能3多目标只发一次提示。见 [AudioRefinement](AudioRefinement.md)。

### RockSmash 分段地面结算
`UUmbraSweepAbility::DamagePulse` 对技能 3 的 RockSmash 分支仅提交表现和 `AUmbraRockSmashImpact`，跳过原整圆伤害。独立 Actor 管理坑/裂痕/岩石环三段和分段去重，统一调用 UmbraDamage；位置判断在 Definition::ContainsRockPhase，参数同步至指示器。AI 在 Falling 时暂停寻路/攻击调度，避免覆盖击飞速度。详见 SkillTargeting.md 的 2026-11-18 三段伤害说明。

技能2音效生命周期（2026-11-18）：AUmbraOrbitSword 持有 OrbitAudio（每圈短音）和 FlameAudio（剑身循环），独立于召唤 Ability。Retire 的复制通知统一淡出两者，Actor 销毁时组件停止；专用服务器不启动声音。命中爆燃复用 GAS → SkillHit/SwordStorm 音效库路由。详见 [OrbitSwordAudio](OrbitSwordAudio.md)。

技能5吼声接地同步（2026-11-18）：ResolveVoice为1.49秒首段，新增可选RecoveryLandingVoice由真实Landed→DamagePulse→MulticastSkillPresentation触发。没有音频定时器参与伤害或提前落地；取消路径不调用落地表现。高空42米时本地拥有者两段语音用SpawnSound2D，避免摄像机在地面导致衰减静音；其他监听者保持附着空间声，语音组件仍使用现有SkillVoice清理。数据与资源来源见[RecoveryRoarSync](RecoveryRoarSync.md)。

技能2命中混音覆盖（2026-11-18）：运行时仍只有一次 SkillHit 分发，库中随机选择三种 SC_OrbitSword_Impact Cue；每个 Cue 的 Mixer 同时解析原刀剑声和点燃声，避免第二次同事件分发被限频抑制。ConfigureOrbitImpactLayers 是仅编辑器的建图/回读接口，验证双输入、声音引用、非循环和 unity 增益；未更改运行时音频调度。

技能3阶段表现音频（2026-11-18）：MulticastSkillPresentation 生成实际 RockSmash Visual 时绑定弱生命周期定时器，使用 DA.RockCrackDelay/Duration 调度裂地和迸发；StrikeSound 保持砸地立即播放。各客户端从本地 VFX生成时刻计时，弱Visual失效不补播，已落地表现独立于角色后摇和移动。专服跳过音效；伤害仍由既有 AUmbraRockSmashImpact 执行，原敌人受击音路由不变。见 [RockSmashAudio](RockSmashAudio.md)。

2026-11-18 补充：RockSmash 裂痕几何由六段折线简化为三条直矩形；ContainsRockPhase 与 M_TargetRockSmash 共用中心方向、130 cm 起点、1.88×中心距离终点和半宽。表现移除岩石多边形与刻面，保留中心圆与外侧环形区域。跃击距离/高度仅由 DA_LeapSlam 调参，轨迹仍由 GetTargetLeapOffset 同时服务预检和实际位移。
# 2026-11-18 护盾音频配置

技能4生成音效复用 `GrantGuardShield → MulticastSkillActiveEffect → PlaySkillCastSound`，无新增运行时逻辑。配置来源及验证见 [护盾音效](GuardAudio.md)。

## 2026-11-18 技能5引力与岩浆控制

UUmbraSweepAbility 在起手建立限时引力捕获定时器；UUmbraEnemyControlComponent负责敌人服务器牵引/击倒/恢复/垂直击飞及复制姿势，AI和攻击能力遵守控制状态。实际Landed创建AUmbraRecoveryLava，按技能Radius执行击倒、GAS火焰脉冲与1.5秒喷发；表现边界直接读同一半径。独立落地区域不会因收招结束中断。参数、动画回退和验证见 [RecoveryLava](RecoveryLava.md)。


技能5落地音频沿用Phase2播放FallSound、实际Landed播放StrikeSound；将原音最终主震响拆出以实际接地锚定，不修改位移或GAS。见 [Rock Cinematic 接地同步](RockCinematicLanding.md)。

技能5风场声复用ASC的MulticastSkillActiveEffect → PlaySkillCastSound通路；DA选择素材，1秒SoundWave覆盖拉拢时段，中断复用现有淡出清理。见[风场音效](RecoveryWindAudio.md)。

技能5腾空音效：ASC在RecoveryPullDuration结束触发RecoveryLaunchSound，独立组件跨正常消失阶段存活；取消/下坠/死亡清理。见[腾空音效](RecoveryLaunchAudio.md)。

技能5起飞音效定时器现在读取RecoveryPullDuration减RecoveryLaunchAudioLeadTime；音效相对聚集结束可提前，不改变玩法阶段与视觉时钟。

2026-11-18 踉跄修订：EnemyControl的落地状态改为Staggered，动画只读取敌人StaggerAnimation并按原速正播，短动作结束即恢复ABP；移除死亡序列回退与Recovering倒放分支。实际喷发和伤害逻辑不变，见 [RecoveryLava](RecoveryLava.md)。

踉跄最终播放路径：HitReact_Front是additive素材，EnemyControl经AnimInstance.PlaySlotAnimationAsDynamicMontage → DefaultSlot叠加到现有基础姿势，保持AnimationBlueprint模式，0.05秒淡入/0.1秒淡出。取消、死亡或Airborne切换时仅停止该组件自己的StaggerMontage，避免停止无关动画。

技能5下坠破空采用独立RecoveryDescentAudio组件：Phase2启动逼近，Phase0停止，实际Landed后MulticastSkillPresentation播放峰值续段；不占用CastSound/StrikeSound/Voice的播放槽，见[下坠音效](RecoveryDescentAudio.md)。

技能5岩浆音频：本地StrikeVisual实例上的UUmbraRecoveryLavaAudio监听Niagara实际激活/完成事件，拥有循环清理，喷发独立播放；不由技能收招或伤害脉冲驱动。见[RecoveryLavaAudio](RecoveryLavaAudio.md)。

技能6附魔音效：AUmbraFocusVisual 持有随增益销毁的 FlameAudio；FUmbraDamageAudio 在有效剑类普攻结算前捕获活动 FocusVisual，结算后通过 MulticastFireHit 追加目标位置火焰声音，保留原受击/暴击分发，不改变伤害。参数来源和验证入口见 [BattleFocus](BattleFocus.md)。

燃烧状态UI（2026-11-18）：UmbraDamage将技能/活动战意的BurningDuration写入命中GE；AttributeSet在正伤害结算后应用无伤害的UmbraBurningEffect，State.Burning由GAS维护。EnemyHealthBar监听目标tag事件生成bBurning，EnemyTargetPanel仅显示既有WBP状态栏。详见[燃烧状态UI](BurningStatusUI.md)。

角色状态UI（2026-11-18）：UUmbraPlayerStatusBar每0.1秒从所属PlayerState ASC只读查询UUmbraSkillFocusEffect及存活条件，WBP负责素材和位置，不复制技能持续时间或战斗逻辑。详见[角色状态UI](PlayerStatusUI.md)。

## 新武器倍率面板入口（2026-11-22）

Equipment.Refresh → 新模式门槛H及副手贡献 → DerivedStats.Calculate → WeaponScalingRules.Evaluate → 每类型基础×侧别P×H×手贡献 → 双手同类型汇总 → GAS AD/AP一次发布。MainHandChannels/OffhandChannels保留来源明细；旧武器默认仍走加算模型。技能显式通道读取最终AD/AP，不重复武器补正。学派与技能等级组合尚未接入，具体阶段见[DamageDesignMigration](DamageDesignMigration.md)。

### 学派读取边界（2026-11-22）

SkillSlot.ResolveEquipmentSlot提供六栏→装备槽映射；Equipment.ReadSchool读取当前单件实例并调用SchoolRules.Resolve。解析只读RolledAffixes，不读取装备总属性、不重复应用GE；固定词条与遗物不决定学派。当前未由技能命中入口消费该结果，属于后续技能组合的接口。

## 四技能施放快照与命中采样（2026-11-22）

SweepAbility.ActivateAbility → AbilitySpec输入标签/等级 → SkillSlot.ResolveEquipmentSlot → Equipment.ReadSchool → UmbraSkillDamage.Capture（解析曲线、固定学派）。CastDamage值快照由SweepAbility、SkillProjectile、OrbitSword、RockSmashImpact各自持有，避免能力结束/换装覆盖在途攻击。

各命中入口 → DamageRequest.SkillDamage → UmbraDamage.Apply → Snapshot.Sample（两次独立掷值）→ ExplicitChannels → 既有TypedExecution（一次暴击/一次IncomingDamage）。BaseHitDamage读AD，EnchantmentDamage读AP；不继承武器类型。附魔HitEffect取自同一快照，通过ASC.MulticastEnchantmentImpact发送。RecoveryLava使用独立周期请求，不套用直伤快照。Guard/BattleFocus保持原功能。实现与剩余视觉边界见[DamageDesignMigration](DamageDesignMigration.md)。

### 2026-11-22 分类型防御公式更新
TypedDamage.Prepare沿用Rules.DefenseK/DefenseKByLevel提供KR；TypedDamageExecution将护甲或魔抗与对应GAS类型抗性相加为Q，仅计算一次KR/(KR+Q)。旧TypeResistanceK与MaxTypeReduction移除；未分类型Legacy执行器不在本次迁移范围。配置与验证见[伤害迁移记录](DamageDesignMigration.md)。

### 持续附魔运行链（2026-11-22）
Capture解析Delivery/Duration/Interval→命中Apply固定AP与整份基础掷值→实际生命或护盾损失后附加/覆盖目标PeriodicEnchantmentComponent→Timer按时间份额生成无暴击ExplicitChannels→统一防御/护盾/生命结算。来源/技能/目标隔离，目标死亡委托清理；与既有Burning标签、复苏熔岩分离。配置边界和验证见[迁移记录](DamageDesignMigration.md)。

## 基础成长与货币（2026-11-23）

PlayerState 的 `UUmbraProgressionComponent` 为等级/经验/金币真源。GAS IncomingDamage 更新 Health 前捕获本次施法来源，敌人单次权威死亡门禁发经验并生成独立 `AUmbraGoldPickup`；升级写入现有装备等级检查，金币不进入物品背包。`UUmbraProgressionBar` 只观察数据并更新现有 WBP。配置边界、资产来源、当前验证见 [ProgressionAndGold](ProgressionAndGold.md)。

学派 UI 数据流：`EquipmentComponent.SchoolRules` 绑定 `DA_SchoolRules_Prototype`，`SchoolRules.Resolve` 在武器分支比较基础元素范围平均值、在非武器分支读取实例词条；`SkillSlotWidget.ReadViewState` 按输入槽读取 `ReadSchool`，`ItemTooltipDataBuilder` 对同一实例调用 Resolve，`UmbraSchoolStyle` 为图标和 SchoolText 提供共享颜色。UI 不计算战斗伤害，职业边框保持原配置。详见 [SkillHUDLayout](SkillHUDLayout.md) 2026-11-23 节。

2026-11-23 次要属性：原占位的荆棘、闪避、格挡率/减伤、盾强度、治疗与盾生成加成，以及仅存储的生命/资源恢复、技能急速已接通；幸运一击作为权威命中事件新增并加入通用栏。全部11项加入6个现役装备/遗物词缀池，原型数值与事件边界见 [SecondaryStats](SecondaryStats.md)。

## 场景服务入口（2026-11-23）

`AUmbraServiceActor` 持有中立角色/道具表现及 UI 类引用，Controller 的 Service 分文件拥有悬停、接近和本地面板生命周期。Gideon 与铁砧复用这一入口，现有 WBP 的实例按钮在 C++ 绑定；无经济结算、敌人接口或 UI 资产重写。完整配置与验证见 [ServiceInteraction](ServiceInteraction.md)。

### 实体金币修订（2026-11-23）

取代本日早先独立钱包：金币真源移至Inventory.ItemInstance.Quantity，Currency分类复用现有堆叠事务；GoldPickup保留单次GUID，成功AcceptLootInstance后销毁并调用拾取者ClientGoldPickup，经中央音频库播放。ProgressionComponent移除Gold与GrantGold，只管理经验/等级。经验条只观察经验；DA_Gold统一引用地面模型、比例、枢轴补偿和透明图标。详见 [ProgressionAndGold](ProgressionAndGold.md)。

### 六技能树浏览结构（2026-11-23）

UUmbraSkillTreeView 负责本地选择、缩放、拖动画布；UUmbraSkillTreeNode 持有技能 Definition 引用并转发点击。WBP_SkillTree 保存完整可编辑控件树、六个独立分支及占位节点；角色菜单仍管理入口和装备页挂起/恢复。无技能授权、战斗运算或存档写入。配置和验证边界见 [ServiceUI](ServiceUI.md#六技能树修订2026-11-23)。

### 羊皮纸技能分页（2026-11-24）

WBP_SkillTree 内的 SkillPageSwitcher 持有六张 Designer Canvas 页，UUmbraSkillTreeView 只切换当前页、选择节点与管理本页缩放。背景复用角色属性页的 Paper_01；背景铺满原菜单容器，内容在纸面内等比适配。已移除全树总览入口，升级区仅展示规划与禁用按钮，不产生技能成长事务。详细配置与未来数据真源见 [ServiceUI](ServiceUI.md#羊皮纸独立技能页2026-11-24)。

技能页样式后续修订：羊皮纸仅在左侧分支区域使用；根背景、导航/详情/技能栏复用常用深色底板和 Fantasy 通用框，所有数值展示有独立小框。运行时所有权与六页切换不变，更新入口与控件名见 ServiceUI“技能页分区背景与数值框”。

### 锻造词缀对比（2026-11-24）

UUmbraForgeMenu 从真实背包选中实例调用现有 TooltipDataBuilder 获取当前词缀，并使用与背包一致的 DisplayCategory 兼容旧武器。精铸/回火各自的 ScrollBox 用 WBP_ForgeAffixRow 展示前后值与变化状态；规则服务可经 ShowAffixComparison 提交带选中 GUID 的预览或结果，UI 不计算强化、不消费物品。选择或内容变化清理旧结果，空槽稀有度边框复用 FUmbraItemSlotVisual 的隐藏规则。右侧仍使用原装备页类，仅该实例的根布局高度适配外框，人物原尺寸保留。配置和验证契约见 ServiceUI“锻造词缀对比修订”。

技能页最新紧凑布局：外框随根背景 Fill 到窗口边界，取消左右留带；右侧只保留 SelectedSkillDescription 与 LearnSkillButton，旧标题/图标/类型绑定改为可选并空值保护。节点选择仍读取 Definition，未增加升级规则；素材混用对话面板、tooltip 与 leather 框。见 ServiceUI 最新修订。

最终边界适配由FitLayout按LayoutReferenceSize执行ScreenCanvas二维缩放，替代ScaleBox Fill；根背景与内容锚点均铺满。预览渲染调用同一适配方法，右侧可选绑定移除后的空值路径已PIE验证。

### 锻造身份栏与四行对比（2026-11-25）

WBP_ForgeHeroInfo 复用 UUmbraHeroInfo 的角色身份/Progression 绑定，并复制角色页头像 Brush；锻造自己的紧凑布局与名称适配容器保留在该 WBP。ForgeEquipmentFrame 使用 info_window_2，原装备资产不修改，运行时只隐藏该锻造实例原背景。WBP_ForgeAffixRow 改为固定48高的单行四列，四条属性占192高度；材料框隐藏稀有度图层，库存底框使用 Fantasy tooltip Brush，文字仍观察真实库存。配置和验证见 ServiceUI“锻造紧凑布局与角色身份”。

### 三栏技能页（2026-11-25）

WBP_SkillTree 增加 LeftColumn/MiddleColumn/RightColumn；介绍和升级保留在右列，六技能入口位于中列底部。ThreeColumnSkillLayout 选择 FitLayout 等比缩放分支，以列尺寸吸收非设计比例空间，避免文字拉伸。资产迁移只负责表现，不改六个技能 Definition；素材、字号换算与可编辑边界见 ServiceUI“三栏技能布局”。

### 正式初始数值 V1（2026-11-25）

现役掉落改由共享 GenerationBalance 驱动部位类别→家族→具体词缀→内容梯度→区间掷值；四张真实 CurveTable 分管角色成长、敌人经验、武器主属性收益及具名技能成长。ProgressionComponent 发放与消费主属性点／技能点，角色面板主属性行和技能树学习按钮调用服务端校验接口。分类型伤害使用新百分比专抗规则，AD/AP 百分比只进入面板一次，风暴与熔岩分别分摊整次总量。此配置覆盖此前试点的掉率及学派 40% 调参结果，不沿用历史比例作为当前验收。来源、覆盖顺序与未实现边界见 [BalanceV1](BalanceV1.md)。

### Merchant barter ownership (2026-11-25)

`AUmbraServiceActor.InitialStock` supplies Blueprint-authored catalog rows; its authority-only BeginPlay fills `MerchantInventory` using existing generation/legacy instance creation. `UUmbraTradeMenu` owns temporary client quotes and external inventory projections. `AUmbraPlayerController` relays stock/settlement requests and validates service context. `UUmbraTradeRules` recomputes prices from authoritative instances, stages both final inventories, and commits only if both fit. Inventory transfer permissions for ordinary service bags remain disabled; `UUmbraTradeDragOperation` changes quote membership only. Settlement preserves generated payloads and updates inventory identity/absorption bookkeeping. UI close destroys quotes without inventory mutation. Validation and deferred multiplayer/save coverage: `Docs/Progress.md`, 2026-11-25 merchant barter entry.

2026-11-25 原型规则调整：六技能初始 1 级、技能点仅用于后续升级；开局新增独立学派验证包。配置和验证见 [StarterPreview](StarterPreview.md)。

2026-11-26 漂字分量显示：TypedDamageExecution 保存各类型最终值，结算后一次批量 RPC 分发物理合计与各元素数字；仍只有一次 IncomingDamage／命中事件。元素色复用 UmbraSchoolStyle，间距在 WBP_DamageNumber.ComponentSpacing 调整。详见 [DamageNumbers](DamageNumbers.md#2026-11-26-同次命中分类型显示)。

技能伤害来源：Capture 负责现有命中/附魔快照，ResolveLava 共享独立熔岩公式，SkillPreview 用 SourceId + Type 区分来源；UI 格式化预览，GAS 保持最终结算所有权。人工入口：[SkillConfiguration](SkillConfiguration.md)。


## 2026-11-26 敌人双防线第一阶段

Defenses组件拥有命中次数和恢复状态机；GAS四属性承载物理韧性/魔法耐受当前值与上限。统一命中描述随施放快照传到生命结算，UI监听属性和阶段，头顶与顶部目标面板共享数据。第一阶段不拦截已有控制或异常。配置、边界与验收见[敌人双防线](EnemyDefenses.md)。


## 2026-11-26 双防线实际伤害侧与并排材质修订

防线扣除改读伤害Execution结算后的正物理/正魔法分量，一击的多个元素只计魔法一次；旧DefenseHit非None值仅保留启用含义，周期/护盾门控保持。当前头顶和顶部两条已改为血条下方纵向等宽叠放，Fantasy GUI 4静态纹理填充，哑金/灰紫着色，无计数标签和不透明背景，整组带暗铁细边框。英雄血条恢复原包黄色材质控件，敌人配置限定两个敌人WBP。见[StaticProgressUI](StaticProgressUI.md)。见[EnemyDefenses](EnemyDefenses.md)。

## Dark Knight 敌人恢复扩展（2026-11-27）

新增 `UUmbraEnemyRecoveryProfile`（BP 数据配置）和 `UUmbraEnemyRecoveryAnimInstance`（只读表现）。`UUmbraEnemyControlComponent` 对配置完整的敌人管理击退、倒地、滞空、落地、倒地停留和起身阶段；未配置的旧敌人沿用原流程。权威阶段复制到客户端，CharacterMovement/胶囊扫掠拥有位移，ABP 读取阶段姿势。死亡终止恢复，冻结暂停阶段。配置来源、动作裁剪与验收限制见 [DarkKnightEnemyRecovery](DarkKnightEnemyRecovery.md)。


## 2026-11-27 角色加点默认值与按钮

新会话在 ProgressionComponent.InitializeGrowth 一次性发放主属性点99、技能点99；CharacterGrowth 可选行 InitialPrimaryPoints / InitialSkillPoints 优先，缺失时使用原型后备99。与逐级 PrimaryPointsAward / SkillPointsAward 分离，不因重新打开菜单或重新绑定角色补发。四项基础值继续由 CT_CharacterGrowth 的 Strength / Dexterity / Intelligence / Faith 行提供（各10），已分配点数叠加到 GAS 基值，装备仍走原有修正链。

角色 WBP_PrimaryAttribute 增加“可分配点数”栏，WBP_StatEntry 的 AllocateButton 独立加号消费一点；不再点击整行加点。StatsPanel 订阅成长变化，刷新余额及全部行，零余额禁用加号，升级奖励重新启用。服务端继续校验余额与属性枚举。技能页沿用既有 AvailablePoints 与学习按钮。可编辑布局由 Scripts/configure_primary_allocation.py 调用编辑器辅助函数保存，二进制只能由匹配编辑器改动。

验证入口：Scripts/smoke_primary_allocation.py（PIE初值、四按钮、余额、超额拒绝、耗尽禁用、升级刷新、技能扣点）；Umbra.Balance.V1 断言已同步99初始预算。实际执行结果见 Progress.md。


2026-11-27：已补齐42份现有武器的主属性补正，接入共享 DA_WeaponScaling 与 CT_AttributeScaling，并同步Tooltip评级和随机装备/学派武器生成作者源。原测试剑/锤旧补正保留，徒手不变。评级表、公式、参数覆盖顺序及PIE验证见 [武器主属性补正](WeaponAttributeScaling.md)。此项覆盖此前学派武器全None、评级尚未配置的历史记录。


2026-11-27 武器补正更新：独立 CT_WeaponAttributeBenefit 提供物理/魔法软上限；实例 UpgradeLevel 经 Equipment → DerivedStats → WeaponScalingRules 仅放大属性增量，主副手独立。参数、覆盖顺序、强化服务边界和验证入口见 [WeaponAttributeScaling](WeaponAttributeScaling.md)。本段取代此前线性收益/无强化收益说明。

## 2026-11-27 装备交换
PlayerState.EquipFromInventory 统一执行占用槽替换，Inventory私有存储在GAS回调期间保留，成功后用同格提交。Equipment.MoveRelic 同步交换完整实例槽位与已有GE句柄；PlayerController的MoveRelic请求复用版本和所有权校验，ItemDragDropOperation只发起请求。配置与复现见 [EditorSetup](EditorSetup.md)。

## 装备等级与模板（2026-11-27）
见 [EquipmentProgression](EquipmentProgression.md)：实例统一求护甲/魔抗和单击预算；装备组件将双手归一到标准周期GAS威力，普攻读取主手基础攻速，Tooltip复用实例结果。

## Rogue 跑动展示与脚步（2026-11-30）

UUmbraBowAnimInstance 从实际水平速度计算 MovementBlendAlpha/RunPlayRate；UUmbraRogueLocomotionLibrary 仅在编辑器中配置 ABP_RogueBowDown 的连续混合。脚步仍由 UmbraAudioComponent 的最终姿态触地检测驱动，DA_Audio_Default 的 Sparrow Footstep 行选择声音。配置、验证及维护见 [RogueLocomotion](RogueLocomotion.md)。

敌人头顶异常图标通过 `UUmbraEnemyHealthBar` 既有 GAS 标签监听读取，WBP负责素材与布局；身体毒雾由敌人Statuses组件持有和清理。新敌人配置、独立燃烧候选与验证边界见 [EnemyStatusPresentation](EnemyStatusPresentation.md)。
# Burning presentation update — 2026-11-30

`UUmbraEnemyStatusComponent` now owns a transient set of bone-attached Niagara components for Burning. Blueprint `BurningAttachments` configures system/bone/scale/activation offsets; nonempty configuration supersedes the legacy single effect. GAS tag presence controls creation and expiry, refresh preserves components, and death/EndPlay cleans them. Approved bindings cover the four Knight/Skeleton normal/elite variants. [Implementation evidence and configuration](PerfectFireImport.md#approved-production-binding--2026-11-30); [current elemental rules and optimization audit](ElementalReactionReview.md).
# 元素状态伤害与解除 — 2026-11-30

状态 GE 继续拥有标签和时长，冰冻 GE 增加既有 Vulnerable 标签。Damage.Apply 在已有技能等级快照上为直接火毒状态创建 AP 系数载荷，复用 PeriodicEnchantment 调度和统一结算；来源标记贯穿通知/RPC至漂字，UI不计算伤害。玩家冰火解除在原伤害结算后处理，抑制本次新状态/载荷并进入控制组件的 Stunned 状态。视觉副本与下坠漂字保持审核开关，未正式绑定。配置与验证见 [ElementalStatusRevision](ElementalStatusRevision.md)。


## 2026-12-01 元素基础伤害实施（等待构建）

普通攻击不再取得状态资格；战意附魔普攻是例外，仅授权战意学派。技能与战意状态整段基础值使用 StatusDamageBase，战意命中基础值使用 FocusEnchantmentBase，主动技能直伤与熔岩复用原公式字段。配置及等级表见 [元素基础伤害](ElementalBaseDamageProposal.md)。延迟战意攻击保留捕获的资格与状态公式。此轮不更换或绑定视觉资产。

验证现状：源码修改、定向作者脚本和回归用例已完成；静态 diff 空白检查通过。编辑器仍开启，尚未完整编译、运行新增用例、执行配置保存或 PIE；不得将新增字段视为当前实机已经生效。

2026-12-02：精铸以现有FUmbraItemInstance.UpgradeLevel统一0～25升级。UUmbraUpgradeRules拥有倍率、词缀例外、现役锻造石报价与库存原子事务，FUmbraItemInstance提供基础防御/武器因子及GetEffectiveAffixes，供装备GE、Tooltip和学派共同读取。原始实例词缀不改；原武器补正升级倍率停止应用。PlayerController服务端校验铁匠与距离，UUmbraForgeMenu只发GUID/Revision并显示结果。无独立精铸等级，无新回火机制。配置、Designer和运行时边界见ServiceUI的2026-12-02小节。

2026-12-05：UUmbraCameraPresentationComponent 归属 PlayerController，管理会话内三档距离及每个本地视图的剖切组件；角色提供实际 CameraBoom 中档基础值。控制器和技能鼠标射线共享忽略列表，战斗碰撞规则不变。UUmbraDungeonNavigationLibrary 为限定地图的显式编辑器工具，生成刷体并构建静态导航，不参与运行时战斗。配置和验证见 [地牢镜头与导航](DungeonCameraNavigation.md)。

2026-12-05 起点遮挡样板：`AUmbraCutawayRegion` 拥有原地牢区域、进出滞回、运行时材质副本与恢复；明确顶棚整组淡出，其余石壁/横梁采用限定深度的局部窗口。组件临时标记 `UmbraCameraManaged`，旧 CameraPresentation 不再硬隐藏它们。控制器鼠标与技能落点查询通过 `TraceVisible` 跳过已裁掉的表面，不忽略整个组件；伤害和导航仍走原碰撞。`UUmbraCutawayEditorLibrary` 仅为测试材质追加 OpacityMask，第三方原材质不改。当前只做单人本地样板，非全图生产方案。参数与证据见 [地牢镜头与导航](DungeonCameraNavigation.md)。
