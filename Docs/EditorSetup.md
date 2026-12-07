## 2026-12-01 技能树手动调整边界

2026-12-02：旧地牢8张样本地图和6个专用材质已退役，历史样本入口不再可用；本地导入副本和历史构建产物清理详见 [项目清理审查](ProjectCleanup.md)。默认地图仍为 L_Prototype。

[技能树编辑指南](SkillTreeEditingGuide.md) 列出 Designer、运行时 C++、主动配置脚本的控制边界。保留用户原法阵，不随节点修改背景；所有技能说明数值使用既有下划线富文本。定向配置入口为 `Scripts/configure_skill_description_formatting.py`，只处理本次明确指定的背景恢复、文案和富文本呈现。

## 2026-12-01 技能分支配置

`DA_BreachSlash` / `DA_SwordStorm` 的 `bEnableBranches` 与 `BranchTuning` 管理本次两技能分支；基础长度、宽度、周期和寿命仍读取原 DA。`WaveImpactDepth`（cm，默认 120，合法 0–500）控制普通/三锋首次接触的横向伤害带纵深；环绕剑重复接触周期读取 `OrbitPeriod / 分支速度系数`，不再共享固定命中间隔。`Scripts/configure_skill_branches.py` 仅启用这两项并扩展现有 WBP，先备份/hash，再通过 UE 保存。反射变更需关闭编辑器后完整构建。操作、参数优先级、测试与回退见 [技能分支实现](SkillBranchesImplementation.md)。

## 2026-11-30 受击震退配置

骑士/骷髅恢复 Profile 的 KnockbackDuration=0 使用所选片段原始时长，KnockbackTravelDuration=.16 限制移动阶段；四方向资源及默认速度200cm/s由 `Scripts/configure_enemy_recoil.py` 配置。重新运行初版敌人作者脚本后必须最后执行此脚本。详细配置与验证见 [敌人受击震退](EnemyRecoil.md)。

## 2026-11-30 四种敌人测试入口

常用地图 /Game/Maps/L_Prototype 的 Testing/EnemyFormations 下有骑士普通/精英、骷髅普通/精英四个3×3方阵。AI默认关闭；Details 的 AIBehaviorEnabled 可用于主动战斗测试。定义数值、恢复资源来源、生成脚本和验证边界见 [骑士与骷髅敌人](KnightSkeletonEnemies.md)。

## 2026-11-30 双角色动态头像

玩家CombatHUD配色：`WBP_PlayerHealthBar.W_ProgressBar_Red.ProgressBarMaterial` 使用 Mat_GUI_ProgressBar_Green，`WBP_PlayerResourceBar` 的同名控件使用 Mat_GUI_ProgressBar_Blue（控件沿用历史名称，不代表当前颜色）。配置脚本 `configure_player_bar_colors.py` 仅更新这两个引用。侧栏动态条在材质Value未变化时不再调用模板高亮事件，保留原流动表现；见 [CharacterSwitching](CharacterSwitching.md) 顶部。

切换成功反馈：`BP_UmbraPlayerController` 的 `CharacterSwitchEffect` 指向 NS_Blink_Psionic、`CharacterSwitchEffectScale=0.65`。提示音由 `DA_Audio_Default` 的 `CharacterSwitch` 行控制（Kenney confirmation_001、UI分类、2D、音量0.65、固定音高1）；Q、HUD头像及商店头像共用成功入口。详见 [CharacterSwitching](CharacterSwitching.md)。

最新覆盖：商店保留旧版布局，通过 `ShopCharacter0/1` 放置 Greystone/Rogue 竖框静态头像，点击切换购买角色；`ConfigurePartyUI` 同时配置HUD的C模板与商店的 `WBP_ShopPartyPortrait`，不把C卡片用于商店。配置与验证见 [CharacterSwitching](CharacterSwitching.md) 顶部。

`/Game/UI/Party/WBP_PartyEntry` 完整复用 Fantasy GUI C 模板 `W_Nameplate_4`。在 CombatHUD 的 `PartyCharacter0/1`、Shop 的 `ShopCharacter0/1` 实例中调整角色索引、显示名称、位置和大小；当前选中状态和真实数值由C++绑定。商店 UseDynamicPortrait=false，使用各角色静态画像；HUD每个角色优先使用其PlayerState配置的动态摄影棚与材质；Greystone回退至已存在的 `BP_HerorPortraitCapture`。运行时关闭离场景摄影棚的雾效，未改原资产。安装脚本、配置优先级与测试入口见 [CharacterSwitching](CharacterSwitching.md)。切换音效/特效已按顶部配置接入。

## 2026-11-30 中键镜头旋转

PIE中按住鼠标中键左右拖动，松开停止；俯角和距离不变。`umbra.Camera.OrbitSensitivity 0.3`控制灵敏度，0禁用，无需修改输入映射资产。菜单打开时阻挡旋转，WASD沿用当前镜头方向。实现、配置来源和测试边界见 [CameraOrbit](CameraOrbit.md)。

## 2026-11-30 HallowedDepths 线性地图入口

> 当前状态（2026-12-08）：自建 HallowedDepths 地图此前已退役，本次原素材场景包也已清理。本文所有 HallowedDepths 地图入口仅供历史追溯，不再可用；Manny 兼容依赖保留方式见 [资源精简结果](ResourceReduction20261208/RESULT.md)。

打开 `/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo` 后PIE，从作者原走廊沿负X方向走到扩宽末端房。当前仅场景空间，尚未接入Boss与奖励；默认地图不变。源场景复用、灯光覆盖和验证边界见 [HallowedDepthsLinear](HallowedDepthsLinear.md)。

## 2026-11-30 HallowedDepths 模块样板入口

打开 `/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_ModularSamples`；默认从直廊进入，其他独立样板按大纲01–05前缀定位。样板尚未连接成完整地图。尺寸、源组合、展示相机与正式镜头差异、脚本和验证边界见 [HallowedDepthsSamples](HallowedDepthsSamples.md)。

## 2026-11-30 同场景角色切换

Q 在 Greystone / Sparrow 间切换，各自保留本次游玩的 PlayerState，世界不重载。配置、限制及当前验证见 [CharacterSwitching](CharacterSwitching.md)。

## 2026-11-30 独立守夜演示

入口与实测边界见 [NightDungeonDemo](NightDungeonDemo.md) 和 [NightAcceptance_2026-11-30](NightAcceptance_2026-11-30.md)。两个独立地图的 RunDirector 实例覆盖原生遭遇、交互范围、神龛GE和奖励参数；不修改默认地图/角色。运行期间将 IgnoreCooldowns 设为0，结束恢复原值。F近距交互，Backspace仅在死亡/完成后重开。

作者配方依次为 configure_night_dungeon.py（首次创建，拒绝覆盖）、configure_night_chests.py（石箱/可动盖绑定）、configure_night_readability.py（文本朝向/墙基座/1.5强度冷补光）。后两项重跑会覆盖对应演示参数，手调后不要盲重跑。Rogue箭模型局部-Z为箭尖，configure_rogue_arrow_axis.py只设置三个技能DA的Pitch90、统一scale .55；不动原包网格与角色Studio。元素资源来源、CDO覆盖和测试边界见 [FrozenPresentation](FrozenPresentation.md)。

## 2026-11-29 药水与普通冲刺表现

DA_BlinkDash配置500cm/.32秒/5秒与C_EvadeProgress；BP_UmbraPlayerState.SurvivalComponent配置AM_Evade、三种反馈Actor、分离音效和FireEffectScale=.42。药瓶模型与材质在/Game/Skills/Survival；新材质必须连接Substrate Front Material。完整配置脚本configure_survival_polish.py会调用finalize_survival_polish.py，重跑会覆盖本功能参数；只调整数值时优先编辑数据资产/Blueprint默认。详细单位、覆盖顺序和验证见[SurvivalSkills](SurvivalSkills.md)。

## 2026-11-29 HallowedDepths 场景入口

原包主场景 `/Game/Asset/HallowedDepths/Levels/LVL_HallowedDepths_Main`，模块展示 `/Game/Asset/HallowedDepths/Levels/LV_HallowedDepths_Showcase`。主图沿用供应商第三人称演示 GameMode，尚未适配正式俯视战斗。原始压缩包、哈希、隔离迁移、排除的残缺测试图、纹理兼容修复及验证边界见 [HallowedDepthsImport](HallowedDepthsImport.md)。

正式角色测试使用独立副本 `/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab`，打开后 PIE。它具有局部剖顶、独立导航和四名骑士；地图覆盖项、输入验证和限制见 [HallowedDepthsGameplay](HallowedDepthsGameplay.md)。不要将玩法调整写回原包地图。

## 2026-11-28 药水与冲刺入口

正式角色第7格R药水、第8格空格冲刺；配置位于BP_UmbraPlayerState.SurvivalComponent、/Game/Skills/Survival与敌人PotionPickupClass/PotionDropChance。初版火系表现复用BlinkAndDashVFX，饰品按装备先后而非位置选择。详细默认值、覆盖顺序、输入替换及验证见 [SurvivalSkills](SurvivalSkills.md)。

## 2026-11-28 灰烬修道院灰盒入口

打开 `/Game/Dungeons/AshenMonastery/Maps/L_AshenMonastery_Greybox`，沿用正式 `BP_UmbraGameMode` 和角色镜头。房间/通道尺寸配方在 `Scripts/dungeon_greybox_layout.py`；创建脚本只允许创建新地图，拒绝覆盖已有关卡。低墙剖面、导航初始化、单位和 PIE 测试方式见 [DungeonGreybox](DungeonGreybox.md)。项目默认地图保持原配置。

## 2026-11-27 技能1学派剑气配置

`DA_BreachSlash → Projectile / Visual → ProjectileSchoolVisuals`：Fire/Shadow两项配置完整Blueprint、相对Rotation与源全宽ReferenceWidth（cm）；按当前270cm碰撞条全宽作均匀缩放。无学派、未支持学派或空类仍使用原EzrealSlash02，不清空中立字段，不复用环绕剑圆心空间。材质/纹理/原包启用层保留，原包不修改。作者脚本、配置覆盖顺序、回退和实际截图见 [Skill1SchoolVisuals](Skill1SchoolVisuals.md)。

## 2026-11-27 敌人坚韧层配置

新吸收容量由Defenses组件的ToughnessLayers（层数，默认1）与ToughnessLifePerLayer（每层最大生命倍数，默认1）配置；ARPG敌人使用EnemyDefinition同名字段覆盖组件默认。旧PhysicalPoise/MagicalTolerance等计数值仅保留序列化兼容，不再调节战斗容量。场景UI配置入口为Scripts/configure_enemy_toughness.py，只保存世界敌人条、动态覆盖材质和空心金属边框材质，不运行历史静态三条迁移；最终外框144×18、内层132×10由该脚本设置。完整规则、覆盖顺序及测试见[EnemyToughness](EnemyToughness.md)。

## 2026-11-27 新骑士敌人配置

测试关卡 `/Game/Enemies/DarkKnight/Maps/L_DarkKnightEncounter`；固定敌人 `BP_DK_Soldier/Raider/Elite` 与 `BP_DarkKnightEncounter` 生成器。`Definitions/DA_Enemy_*` 配属性、攻击与完整装备组合，`DA_AI_*` 配暗黑式追击；技能 DA 的 `HitReactionPhases` 配每段击倒/击飞。配置单位、覆盖顺序、脚本重跑会覆盖的范围及验收证据见 [ARPGEnemies](ARPGEnemies.md)。

## 2026-11-27 战意原包附魔配置

`DA_BattleFocus → Focus → Source Visual → FocusSchoolVisuals` 保存完整组合、骨骼局部整组变换和独立原包拖尾。显式学派配置优先于旧 Focus|Visual/Trail 调色字段；共有中立底层保留。脚本 `configure_focus_original.py` 默认只配置火焰，`-FocusOtherElements` 复用冰霜/毒液，`-FocusRemainingElements` 依据已审计原地图创建闪电/暗影。不修改源素材、音效映射或GAS参数；单位、覆盖顺序、来源及验证边界见 [FocusOriginalEnchantment](FocusOriginalEnchantment.md)。

## 2026-11-25 学派掉落试点配置

`/Game/Items/SchoolPilot`保存六元素A/抗性词缀、火把/混合直剑及None补正规则；现役NativeAccessoriesV1/DA_Loot_Prototype保留32/48/10/10和类型组权重。防具新候选权重0.34，预算组与T1/T2正分母配置在DA_SchoolRules_Prototype。新实例优先使用持久化SchoolBudgetGroup，旧实例仅在组为空时用LegacyAffixBudgetGroups，预算模式不回退旧References。副手全局原型贡献0.5；所有数值仍是试点，不是正式曲线。通过UE运行Scripts/configure_school_drops.py，不能直接修改二进制资产；迁移前先运行Umbra.Items.SchoolDropAudit留存before.json。详见 [SchoolDropPilot](SchoolDropPilot.md)。

## 2026-11-24 CharacterMenu 分类、估值与角色资料

新配置入口：BP_UmbraPlayerState 的 CharacterClassName（当前战士）；`DefaultGame.ini [/Script/Umbra.UmbraItemValueRules]` 的估值参数；WBP_HeroInfo 的原生父类 UmbraHeroInfo。六个筛选按钮及 Tooltip ValueSection 均在 Designer 保存。详见 [配置与复现步骤](CharacterInventoryRevision.md)。

## 2026-11-23 商店、强化、技能树 Designer 入口

2026-11-24当前商店调整：`*Scale` 为最终边框矩形，子级 `*SourceSize` 设其两倍实现细边；`WBP_TradeItemSlot` 当前80×80，中间每方2×9固定格。`GoldRowFrame` 和 `BarterButton` 位于头像与背包之间。商人预览金币配置为 `WBP_TradeMerchantInventory` Class Defaults → Inventory/Preview → PreviewGold；玩家金币来自真实背包，不能用此值覆盖。最新迁移脚本为 `refine_shop_gold_row.py`，材质/图片来源与优先级见 [ServiceUI](ServiceUI.md#交易界面金币栏与细边框2026-11-24)，以下56像素及旧初始化入口为历史记录。

交易 A 版当前入口仍为 `/Game/UI/Shop/WBP_Shop`，在 L_Prototype 与 Gideon 对话选择交易调试。主界面 Designer 控制比例与面板；`WBP_TradePlayerInventory`、`WBP_TradeMerchantInventory` 控制两侧6列库存，`WBP_TradeItemSlot` 控制56像素物品格。玩家真实容量由 InventoryComponent 决定；商人数据独立占位，议价/结算未实现。迁移脚本会显式重设列宽、头像和面板样式，手工调整后勿随意重跑。配置优先级、空槽边框、验证脚本见 [ServiceUI](ServiceUI.md#交易界面-a-版2026-11-23)。以下原型未接入说明为历史。

商人对话框：`/Game/UI/Dialogue/WBP_MerchantDialogue`。Designer 调整 `DialoguePanelHeading / MerchantPortrait / DialogueBody` 和四个 `*ResponseButton`；数字是视觉编号，未绑定快捷键，按钮事件待商人交互层接入。详见 [ServiceUI](ServiceUI.md#商人对话框2026-11-23)。

新增 `/Game/UI/Shop/WBP_Shop`、`/Game/UI/Forge/WBP_WeaponUpgrade`、`/Game/UI/Skills/WBP_SkillTree`。在 Designer 中调整 `DesignSize`、各面板 Canvas Slot、命名文本/图标/按钮；运行时无强制样式覆盖。技能页已接现有角色菜单，商店/锻造暂未接 NPC 入口，所有交易/强化/加点操作均不执行。尺寸、素材与数据契约及脚本使用限制见 [ServiceUI](ServiceUI.md)。

## 2026-11-22 伤害音效已接入

技能通过 `DamageAudio / DamageAudioPhases` 配置伤害形式与阶段，随施放快照传入统一GAS结算；`DA_Audio_Default` 的 `DamageImpact` 行按Form/Style/Surface选取素材。技能1为MagicBurst，技能2为Slash/Sword，技能3中心/外环及技能5下砸为Blunt/Rock、裂隙为Burn，技能5岩浆周期为Burn；实际正火焰分量可追加Burn层。表现音保持独立。字段、优先级、兼容路径、验证及边界见[伤害音效架构](DamageAudioArchitecture.md#第一版已落地)。

## 伤害音效配置契约（2026-11-22）

后续配置按伤害形式与受击材质在统一库选音色；技能DA只提供阶段描述/必要覆盖，不能用StrikeSound、飞行声或VFX喷涌声代替真实伤害音。普通剑与四个现有伤害技能已使用DamageImpact；旧Hit/SkillHit行仅供无描述的兼容请求，字段、覆盖顺序及技能阶段映射见[DamageAudioArchitecture](DamageAudioArchitecture.md)。当前Burning仅为状态，熔岩Burn才是独立周期伤害，Erupt目前只击飞；配置不得虚构额外扣血或受击事件。

## 零散网络音效归档（2026-11-22）

单条或少量网络下载音效的原始导入统一存放 `Content/Asset/DownloadedAudio/<作者或来源集合>/`，包括Codex协助搜索下载的素材。完整资源包仍按 `Content/Asset/<PackName>/` 保存，游戏派生音频仍归属对应技能/功能目录。移动必须通过UE，保存引用并核对重定向器；同步导入脚本、路径及许可记录，具体清单与以后规则见[DownloadedAudioOrganization](DownloadedAudioOrganization.md)。

## Live Coding（2026-11-18）

项目在 `Config/DefaultEditorPerProjectUserSettings.ini` 的 `[/Script/LiveCoding.LiveCodingSettings]` 设置 `bEnabled=True`、`Startup=AutomaticButHidden`：启动编辑器时启用，控制台默认隐藏。配置来源顺序为引擎默认值 → 项目默认值 → 本机 `Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini` 用户覆盖；Editor Preferences → General → Live Coding 中的个人设置可覆盖项目默认值。

编辑器打开时，Codex 对适合热更新的 C++ 函数实现修改应通过编辑器 `Ctrl+Alt+F11` 触发编译，读取 Live Coding 控制台结果；成功后进行相关 PIE 验证。普通 `Build.bat` 不是 Live Coding 触发入口，不应绕过活动 Live Coding 锁。新增/修改反射类型、类布局、模块/Target、构造函数/CDO 默认值时，仍按项目要求保存并关闭编辑器、完整构建再重开。启用 Live Coding 不保证任意代码修改均可在编辑器打开时安全生效。

本次核对本机 UE 5.8.2 的 LiveCodingSettings 源码与引擎默认配置；修改时无运行中的 Unreal Editor，本机用户配置无该节覆盖。已检查配置键和文档；尚未启动编辑器、执行 Live Coding 编译或 PIE。首次启动后在上述偏好设置核对 Enable Live Coding，并用 Ctrl+Alt+F11 检查实际编译结果。

> 2026-11-16：技能4调参和资源入口见护盾文档；DA_Guard管理30%容量、5秒持续与包裹角色的P_Shield_01_01。 详见 [技能4护盾](GuardShield.md)。

> 当前状态（2026-11-15）：按用户要求移除Coloso及其附带ParagonPhase资产；石化复苏升空Niagara引用已清空，配置/预览/验证脚本同步更新。下文涉及它们的导入和自动播放记录仅为历史，不代表当前可用资源。保留ProjectileHitVFX与NiagaeaBigVFXPack。

> 2026-11-15 鼠标反馈：BP_UmbraPlayerController的UI | Pointer Feedback配置剑光标贴图/40 Slate单位尺寸及官方Top Down点击Niagara/1倍缩放。资产来源、覆盖顺序与PIE步骤见[配置说明](PointerFeedback.md)。

> 2026-11-06 辉石魔砾：数字5/第七格，正式配置 `/Game/Skills/GlintstonePebble/DA_GlintstonePebble`。7资源、0.35秒释放、1.8秒冷却（服从现有IgnoreCooldowns开关）；厘米/秒弹道、Cold/AP伤害适配、原贴图重建Cascade和自制声音。配置优先级、导入来源与PIE步骤见 [辉石魔砾导入记录](GlintstonePebbleImport.md)。

> 2026-11-05 技能原型：新增数据驱动横扫/广域横扫、Q/E 输入和 Designer 可编辑技能栏。技能费用、冷却、伤害由 GAS 执行，WBP 观察真实 GE 状态；参数来源、控件契约、逐步编辑和验收见 [技能栏蓝图指南](SkillBarBlueprintGuide.md)。

> 2026-11-04 布局与遗物：WBP_Equipment左右顺序已按用户新要求重排；Accessory类别及现有116护符均支持右侧四格。四格背景保持双护符/双戒指，SlotType与背景一致，玩法统一为遗物。优先级和UE迁移脚本见 [四遗物栏与布局](RelicSlots.md)。

> 2026-11-04 堆叠配置：19种锻造石开启ItemDefinition.bStackableMaterial，同种同品质合并，现有WBP_InventorySlot.StackCountText显示实例Quantity；[迁移与配置边界](SmithingStoneStacks.md)。

> 2026-11-04 素材配置：当前原型敌人LootTable切换至 `/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype`，包含原V2武器/防具与新116护符/19锻造石。新Profile复制现有rarity概率和表现，材料不生成词条；导入流程、覆盖顺序和配置入口见 [原生护符与锻造石](NativeAccessoriesImport.md)。

> 2026-11-04 栏位更新：Feet 停用，原鞋子位置改为 Amulet2；Legs 包含裤靴，仍为十个有效栏位。旧文中的 Feet 配置及独立腿鞋规划由 [双护符栏说明](AccessoriesAndConsumables.md) 覆盖。

## 2026-11-03 传说与独特共用红框

传奇（传说）与独特的RarityFrameTexture统一使用现有同系列 `/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/SpecialFrames/Frame_red`。五套V2生成Profile均配置两档红框，Scripts/rarity_palette.py 的 frame(4)/frame(5)同步返回red；Scripts/configure_high_rarity_frames.py通过编辑器保存并同步配方记录。字体配色、icon背景贴图、掉落概率保持现有配置。
## 2026-11-03 提亮紫色与金色品质文字

为匹配现有icon背景辉光，史诗sRGB色由6B30B7提亮为B070FF，独特由A88732提亮为FFD34D。Scripts/rarity_palette.py为生产配色来源；Scripts/brighten_rarity_colors.py通过编辑器只更新五个V2 Profile的Epic/Unique Color并同步配方元数据。背景、边框资产与概率不变。C++词条默认色同步，品质文字和六梯度对应词条共用颜色；无需重新生成已有物品。手工调色位置为各DA_Generation_*的Rarities.Color。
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

## 2026-11-03 物理词缀来源、初始背景与主属性字号

正式V2的SlashingA/BluntA/PiercingA三种物理增伤词缀全部梯度取消BasicAttack限制，AttackSource=Any；仍按伤害通道类型匹配，普攻与技能都能受益，不改变加算/乘算公式、数值或类型过滤。生成脚本同步默认值；不修改测试夹具中的刻意普攻/技能条件，已经生成的实例保留原快照，重新进入PIE后新掉落使用新配置。

初始 DA_Item_TestSword / DA_Item_TestMace 均为普通品质，独立Definition的SlotBackgroundTexture、TooltipIconBackgroundTexture、TooltipTitleBackgroundTexture配置为fg4_glowGreyLight，TintRarityBackgrounds=false。生成品质Profile不覆盖这两个固定初始物品，因此需独立配置。

WBP_ItemTooltip 的“基础伤害”标题和 TotalDamageText、WBP_TooltipKeyValueEntry 的 LabelText / ValueText 字号由24改为30。后者供伤害通道和DefenseRows共用；字号由WBP Designer配置，C++不覆盖字号。通过匹配UE编辑器修改并保存，原字体资源/颜色/布局保留。Scripts/fix_item_presentation.py与Saved/ItemPresentationFix/assets.json记录修改前后；重复执行使用记录的原始字号，避免累乘。

SpecialEffectRows/Section不再接收RequirementStatusText或PenaltyText；无真实特殊效果则整栏隐藏。不满足需求只由属性行“不满足”和等级红色×表达，实际装备惩罚规则保持不变。相关原始状态数据仍可查询。

## 2026-11-03 独立防御区、精简需求与统一物品等级

本节取代此前复用 DamageSection 展示基础防御的临时方案。WBP_ItemTooltip 的 DefenseSection / DefenseRows（VerticalBox）独立绑定并显示基础护甲/魔抗；DamageSection / DamageRows / TotalDamageText 只展示武器伤害。FlavorTextSection 包含用户添加的分隔线与 FlavorTextBlock，整体随风味文字显示/折叠。

RequirementRows 只显示非零四维属性需求，格式“力量 8”；不满足为红色“力量 8 不满足”。满足时使用条目默认颜色，未知时灰色且不虚构不满足。没有属性需求时 RequirementsSection 整体折叠。不再显示等级行、当前属性值、已满足汇总。未开放穿戴及实际惩罚说明转入 SpecialEffectRows，旧 PenaltyText 隐藏。

ItemLevelText 读取构建器格式化文本：等级不足显示红色“物品等级 N ×”，满足或上下文未知时恢复 WBP 原始颜色，无×号。角色等级来源为 EquipmentComponent.CharacterLevel（原型固定配置，复制给所属客户端），需求等级来源为 Instance.GetItemLevel；定义预览回退 Definition.ItemLevel。装备执行、GAS需求查询、装备快照刷新和Tooltip共用该等级来源。旧 Definition.RequiredLevel 仅保留序列化兼容，退出编辑器调参/运行判定，不自动迁移为 ItemLevel。

UpgradeLevel 为实例独立非负元数据，默认0；名称通过 GetDisplayName 显示“名称 +N”，不改 Definition.DisplayName、不改变 ItemLevel。Tooltip、装备显示投影、地面标签统一使用；实例记录保存/恢复该字段。未实现强化操作、消耗、成功率或数值加成。

验证入口：Umbra.UI.Items.TooltipCompactContract 读取真实用户WBP，检查防御控件类型/可见性、等级红色和×清除、空需求栏隐藏；Umbra.Equipment.RequirementsAndLifecycle 验证实例等级穿戴判定与强化字段记录往返。具体执行结果见 Progress。

## 2026-11-03 六档品质背景已配置

按用户指定的 fantasy_gui_4/textures/quality 资产，V2 五个 DA_Generation_* 的全部六档（共30行）配置为 fg4_glowGreyLight / Green / Blue / Violet / Pink / Yellow，依次对应普通/魔法/稀有/史诗/传奇/独特。SlotBackgroundTexture、TooltipIconBackgroundTexture 与共用开关的 TooltipTitleBackgroundTexture 均使用对应彩色光晕，TintBackgrounds=false，避免二次染色。品质边框引用保持原配置。本节覆盖旧“背景待用户配置”状态。

编辑入口仍为各 Profile 的 Rarities 行；Scripts/configure_production_rarity_backgrounds.py 通过 UE 编辑器保存，rarity_palette.py 同步新建默认配置。没有修改战斗参数、品质概率或 C++。

## 2026-11-03 Tooltip 主属性与边框配置

基础护甲/魔抗复用 Tooltip 的 DamageSection / DamageRows 独立主属性区域，防御词缀留在 StatsSection。在 GenerationProfile.Rarities 各品质行手动配置 RarityFrameTexture；边框使用彩色资产原色，不受背景染色开关影响。数据来源、覆盖顺序和检查步骤见 [ItemTooltipUI](ItemTooltipUI.md#2026-11-03-基础防御分栏与品质边框)。

# 编辑器配置入口

2026-11-03：[V2全类型配置与特殊类别规则](RandomEquipmentExpansion.md)：默认`PrepareRandomEquipment.ps1`读取random_equipment_v2.json，生成580件独立定义。武器内部权重近战70/盾15/远程10/施法器5，具体类型权重独立于资产数量；盾/远程/施法器保留需求、设置EquippingEnabled=false及中文原因，只有掉落/背包功能，不开启未实现战斗。可用`-Config`显式选择旧V1配置。

2026-11-03：[随机装备配置来源及验证](RandomEquipmentProduction.md)：正式定义位于 `/Game/Items/GeneratedEquipment/V1`，武器需求原样继承 Library 的 Requirements；基础伤害/防御使用独立原型 JSON 调参。运行时以 DataAsset 为准，创建器保护手改字段。类型权重独立于资产数量，CountWeights 决定 1–4 条词条，品质行仅负责新模式展示。

2026-11-01：[1140材质候选](Material1140Audit.md)：review规则必须显式指定并匹配DDS哈希；粗糙度图乘Roughness标量（有图默认1，无图沿用preset），Normal/Roughness均关闭sRGB。Material1140Review与用户Test01分开，视觉确认前不推广规则。

2026-11-01：[DCX一键入口](EquipmentDcxImport.md)：ImportDcx.ps1读取Saved中的本机工具路径，默认用户parts目录；关闭UE后Apply。基础模板规则→完整模板路径覆盖，未知特殊材质和Alpha须明确配置后重试。

2026-10-31：[装备批导入M1](EquipmentAssetImportM1.md)：Run.ps1默认Dry Run、ImportFolder.ps1文件夹入口；预设→显式材质数值覆盖，标准DX法线须声明、Alpha须明确策略；脚本自动解析关联引擎，Apply前关闭交互编辑器。

2026-10-31：[六品质配色与音效配置](SixRarityRepair.md)：白/绿/蓝/深紫/玫红/暗金；固定Definition与随机Profile的配置优先级、中性背景染色、迁移脚本及复验入口见该文。

2026-10-30：[M5 批量资产配置](EquipmentPipelineM5.md)：清单默认 dry-run/CreateMissingOnly；更新需基线和托管字段，手工锁与冲突阻止覆盖。来源、厘米单位、静态/骨骼导入边界、可选 Blender、10件隔离样品和重复执行验收入口见该文。

2026-10-30：[M4伤害词缀和网络测试](RandomEquipmentM4.md)：新测试资产在 `/Game/Items/Tests/RandomM4`，A为比例、X为因子；运行网络脚本仅临时修改播放设置并在结束恢复，不改正式地图或掉落表。

2026-10-29：[随机装备 MVP 配置](RandomEquipmentMVP.md)：独立资产位于 `/Game/Items/Tests/RandomMVP`；参数来源、覆盖顺序、量纲、模板校验、创建脚本及测试生成器使用方式见该文。正式地图/敌人掉落表保持原配置。

2026-10-24：[音频配置指南](Audio/AudioSetupGuide.md)：新建 UmbraAudioLibrary，Project Settings → Game → Umbra Audio 选择默认库；角色 AudioEvents 可覆盖库/角色类型/命中表面。所有资源默认空，现有自动触发点无需增加蓝图播放节点；挥动/脚步需手动在动画添加 Umbra Audio Notify。未保存任何 Content 资产。[32项素材需求](Audio/AudioAssetRequirements.md)、[实际音频清单](Audio/AudioAssetInventory.md)。

2026-10-21：[WorldItemLabel 避让与悬停](WorldItemLabels.md)：四件防具源模型已保存 Per Poly Collision；标签默认自动避让且可悬停/点击对应物品，无需新增 WBP Graph。控制器 World Item Label Gap 默认4 Slate单位。

2026-10-21 修订：现有剑、锤和四件1730防具的有向盒已分别拟合。修改模型展示变换后，点击物品定义的 **Fit World Drop Physics** 并保存。BP 的旧 Maximum Simulation Time 显示为 **Settling Start Time**，现在只控制接地后开始减速，不再超时瞬移。新增渐变/异常回收参数和具体资产值见 [DropPhysics](DropPhysics.md)。

2026-10-21：[掉落物理配置](DropPhysics.md)：BP_WorldItem 默认开启短时物理；每件 ItemDefinition 需校准 PhysicsExtent/Center；地面 WorldStatic 与动态 PhysicsBody 均需阻挡 WorldDynamic。无需给模型开启物理或新增 Graph，完整参数、覆盖顺序和 PIE 清单见链接。

2026-10-20：[四件1730防具配置与验收](Armor1730.md)：已创建四件 ItemDefinition 和 BP_LootTest_Armor1730。世界骨骼模型共用 Scale/Rotation/Offset，包围盒底部补偿导入枢轴；静态武器字段保持兼容。


地面外观由 ItemDefinition.Presentation 的 WorldDropMesh/Scale/Rotation/Offset 配置；WBP 必需 ItemName、可选 ItemIcon，旧背景需删除或清空 Brush。Hover 使用文字亮度，Label 相对位置复用为模型顶部偏移；无需 Graph。详见 [配置契约](LootAndPickup.md#地面标签原生刷新与-designer-高亮)。

2026-10-10：Tooltip 新增 `ViewportFitReferenceSize`，C++ 默认 `(400, 1440)` Slate 单位 → WBP Class Defaults 可覆盖；这是所有物品共用的视口适配预算，不是 Designer 固定尺寸。保留现有 SizeBox/ScaleBox 设置；当前剑/锤无需改资产。超出预算的未来内容与验证边界见 [ItemTooltipUI](ItemTooltipUI.md)。

2026-10-10：[掉落与拾取配置](LootAndPickup.md) 包含 LootTable 权重/概率/数量上限、敌人 Loot 配置、BP_WorldItem 通用碰撞/可选 Mesh、WBP_WorldItemLabel 数据事件、Controller 距离/失败反馈及 NavMesh。名称/品质色/图标沿用 ItemDefinition。未自动修改 Content，资产接线均待编辑器确认。

2026-10-09：武器真实伤害区间、GUID 实例离散随机词缀、GAS 转移与 AffixEntry / SpecialEffects 新契约见 [ItemInstanceAffixes](ItemInstanceAffixes.md)。该文覆盖下文相关旧阶段说明；本轮未修改 Content，验证边界见 Progress。

2026-10-04 Tooltip第二阶段：手工复制现有素材制作WBP_ItemTooltip（父类UmbraItemTooltip）和WBP_TooltipStatEntry（父类UmbraTooltipStatEntry）。前者必需ItemName/TextBlock、StatRows/VerticalBox，后者必需EntryText/TextBlock；StatEntryClass指定行WBP，其余区域可选。物品的Presentation/Classification配置ItemCategory和WeaponType，默认Unknown兼容旧资产。完整绑定表、推荐树、Class Defaults、素材拖动逻辑清理和未来悬停接口见[ItemTooltipUI](ItemTooltipUI.md)；本轮没有创建或保存WBP资产。

2026-10-04 物品Tooltip第一阶段：ItemDefinition.Presentation新增ItemLevel（默认1）、Rarity（默认Common）和可选FlavorText；原颜色/背景/框继续由资产配置。WeaponProfile.Weapon/Tooltip四项Grade可显式覆盖为S/A/B/C/D/None，默认自动；评级阈值在Game配置的UmbraTooltipSettings集中定义。本轮没有WBP/悬停接线，后续视图通过三个BlueprintPure构建入口消费统一数据，详见[字段、格式、需求和第二阶段API](ItemTooltipData.md)。

2026-10-04 背包↔装备转移：PlayerState新增EquipFromInventory(Slot, InstanceId)与UnequipToInventory(Slot, ExpectedInstanceId, OutReturnedItem)，均为AuthorityOnly。临时测试事件在权威端AddItem后用同一GUID调EquipFromInventory；槽位占用/背包满/重复GUID按返回枚举处理。UI右键与背包点击尚未接入。见[InventoryTransfer](InventoryTransfer.md)。

2026-10-04 背包容量改由PlayerState.InventoryComponent.InitialCapacity配置（默认96，0..512），WBP_Inventory默认Bind Inventory Data=true。原InventoryCapacity仅供独立原型/Designer；组件数据驱动物品格与实际容量文字。测试添加/移除和待编辑器验收项目见[InventoryFoundation](InventoryFoundation.md)，无需改变布局。

2026-10-04 装备槽新增原生右键卸装。重新构建原项目后生效，无需更改布局；可在EquipmentMenu的BP_UnequipFinished将Message接入既有提示区。当前仅权威端执行，未接真实背包返还；手动验收及已有鼠标事件兼容说明见[EquipmentUIBinding](EquipmentUIBinding.md)。

2026-10-04 物品品质背景/框在ItemDefinition.Presentation配置Slot Background Texture、Rarity Frame Texture，Icon同处。装备槽UImage命名ItemIcon、SlotBackground、RarityFrame；移除旧物品层Brush/Visibility绑定及空槽强制隐藏逻辑，交互效果仍由BP_RefreshVisual处理。此轮仅独立副本构建，保存/关闭编辑器后重编译原项目再配置，详见[EquipmentUIBinding](EquipmentUIBinding.md)。

2026-10-04 固定词缀在ItemDefinition → Equipment → Affixes配置AttributeBonuses和DamageBonuses，无需另建装备GE。普通词缀使用原始属性单位，A为比例、X为倍率；伤害仍需开启Typed.UseDamageBuckets。具体范围、单位及有空时的手动验收见[EquipmentAffixes](EquipmentAffixes.md)。

2026-10-04 StatsPanel与次要属性八个重叠项已统一。装备页默认开启Bind Equipment Data，给ItemDefinition填Presentation名称/图标/颜色，保留十个SlotType并移除旧手填装备假数据；接线、未就绪状态和验收见[EquipmentUIBinding](EquipmentUIBinding.md)。

2026-10-03 CombatInfo运行时已转为真实数据绑定，行实例使用新的Combat Stat枚举；TestValue只供Designer预览，Utility三绑定可选。保留现有布局，具体行数据来源、状态与手动步骤见[CombatInfoBinding](CombatInfoBinding.md)，旧CombatInfoUI测试文本接线仅供历史参考。

2026-10-03 敌人易伤测试：同一Controller配置组的`Quick Vulnerable Gameplay Effect`默认GE_TestVulnerable。鼠标指向敌人按7应用，6撤销；无需F2锁定。确认GE通过Grant Tags to Target Actor授予State.Vulnerable，详见[DamageBuckets](DamageBuckets.md#敌人易伤快捷键)。

2026-10-03 新增测试GE快捷入口：Controller Class Defaults → Debug → Quick Gameplay Effect配置测试类，默认GE_TestDamageBonuses；8应用Level1、9按句柄撤销，重复应用不叠加，仅开发构建权威端。蓝图调用与按键冲突处理见[DamageBuckets](DamageBuckets.md#测试ge快捷入口)。

2026-10-03 A/X与新暴击/易伤通过Typed.Use Damage Buckets显式启用；GE Components添加`Umbra Damage Bonuses (A/X)`管理增伤，目标GE授予`State.Vulnerable`。关闭开关保持第四阶段。编辑器运行期间采用独立副本验证，用户需关闭编辑器并重建原项目后配置新增反射类，详见[DamageBuckets](DamageBuckets.md)。

2026-10-03 九类型伤害在实际GameplayAbility的DamageConfig → Typed选择Model，默认Legacy不改变已有攻击。WeaponChannels完整继承混合武器，原外层AD/AP系数仅用于Legacy；新模式使用原生GE，无需改旧伤害GE蓝图。数值验收和抗性规则资产配置见[TypedDamage](TypedDamage.md)。

2026-10-03 最小装备组件的开关、ItemDefinition创建、服务器Equip/Unequip测试与数值验收见[EquipmentFoundation](EquipmentFoundation.md)。默认关闭；启用后由已穿戴主手取代InitialWeapon。UI/背包接线与PIE由用户完成，本阶段未保存Content资产。

第二页战斗属性的手动接线见 [CombatInfoUI](CombatInfoUI.md)：保留原 WBP_CombatInfo/ScrollBox/纸张背景，仅移除其 PrimaryAttribute 占位实例；创建行副本、设置两个父类和六个必需绑定，填写16+10行测试文本。现有三页菜单不改，蓝图接线与PIE由用户完成。

2026-09-30 第一阶段空背包的完整创建/迁移步骤见 [InventoryPhase1](InventoryPhase1.md)：两类Parent、全部控件名称与Is Variable、40/8配置、高亮节点、三栏并排接入、复用属性按钮制作文字分类按钮、Equipment空稀有度修复和PIE验收。Attribute、Equipment、Inventory同时显示；未来技能树与整个CharacterMenu在外层并列，当前不创建该外层切页。

## CharacterMenu 四维与空槽图标

本轮操作见 [四维与空槽接线](CharacterMenuStatsAndIcons.md)：在现有 WBP_EquipmentSlot 新增 EmptyIcon，并在该类的 Empty Slot Icons 映射中配置十种纹理；WBP_PrimaryAttribute 改用已有 UmbraCharacterStatsPanel，四行使用唯一 WBP_StatEntry 的四个实例。文档列出准确控件名、需要替换的旧实例、参数覆盖顺序及 PIE 步骤；Preview、高亮和页面切换不变。

## 装备页面与动态全身角色

当前默认流程见 [Capture 蓝图编辑](BlueprintCapturePreview.md)：复用已有头像子 BP 的 Capture，由用户新建专用 RT / UI 材质，直接在子 BP 编辑镜头、人物与 Idle，在 Designer 指定材质。三个 WBP 的父类与十槽配置、资产检查证据、菜单启停及 PIE 清单见 [EquipmentMenu](EquipmentMenu.md)。本次未代改二进制资产；需保存当前编辑工作、重建原项目并重新打开编辑器后接线。

## 角色菜单按键开关

`AUmbraPlayerController` 复用现有 Enhanced Input 和 `/Game/Input/IMC_Default`。编辑器内的配置来源与覆盖顺序是：`IA_ToggleCharacterMenu` 只定义 Digital/Bool；`IMC_Default` 定义实际按键（测试可用 C，C++ 不固定）；`BP_UmbraPlayerController` 的 Class Defaults 指定 `ToggleCharacterMenuAction=IA_ToggleCharacterMenu`、`CharacterMenuClass=WBP_CharacterMenu`；运行时 Controller 读取这些配置并创建 Widget。不要把同一动作放到角色的 `AbilityInputActions`，也不要为菜单新建或移除 Mapping Context。

1. Content Browser → Input → Input Action，新建 `IA_ToggleCharacterMenu`，Value Type 选 **Digital (bool)**，保存。
2. 打开 `IMC_Default`，新增映射 `IA_ToggleCharacterMenu`，测试键选 **C**；保持该 IMC 在 `BP_UmbraPlayerController.DefaultMappingContexts` 中，保存。
3. 打开 `BP_UmbraPlayerController` → Class Defaults：在 **Input | Character Menu** 设置 `ToggleCharacterMenuAction`；在 **UI | Character Menu** 设置 `CharacterMenuClass` 为现有 `WBP_CharacterMenu`。Compile、Save。若地图的 GameMode 覆盖了 Player Controller Class，先确认运行时使用这个 BP。
4. 从关卡编辑器启动 PIE（不是 WBP Designer 的预览），点击游戏视口使其获得键盘输入。按 C：菜单第一次创建并加入视口，鼠标保持显示，输入模式为 **Game and UI**；再按 C：菜单折叠但不销毁，鼠标仍显示，输入模式仍为 **Game and UI**。再次按 C 应复用原实例。菜单打开时测试三个页签可以点击，点击地面、敌人及移动/技能键不会下达新 gameplay 指令；关闭后测试原点击移动和攻击恢复。整个过程不暂停游戏，也不移除 `IMC_Default`。本项目的鼠标点地移动依赖持续可用的光标坐标；`Game Only` 会永久捕获鼠标并可能吞掉返回游戏后的第一次点击，因此这里按实际玩法恢复原有的 `Game and UI` 基线。菜单开关时的 gameplay 输入阻断由 C++ 状态检查负责，而不是靠切成 `Game Only`。不要在蓝图与 C++ 两处同时写输入模式或光标状态。

Controller 只执行 `CreateWidget`、`AddToViewport` 与 `Visible/Collapsed`，**没有设置角色菜单的宽高、位置、缩放或锚点**。视口容器会承载 WBP，实际菜单面板的尺寸和布局由现有 `WBP_CharacterMenu` 的 Designer（例如 Canvas Slot、SizeBox、锚点与 DPI 缩放规则）决定，不需要改 C++。若看起来铺满全屏，先区分全屏的根容器与内部菜单面板；检查蓝图布局和根控件的可见性/命中设置。

若 Designer 中菜单大小与 PIE 视觉不一致：先在 Designer 底部把预览 **Screen Size** 调为实际 PIE 视口分辨率，并把画布缩放调到 **1:1**；Designer 的截图缩放倍数不是菜单运行时的 Render Scale。再检查 `Project Settings → Engine → User Interface → DPI Scaling` 的规则/曲线；PIE 运行时的缩放可用蓝图 `Get Viewport Scale` 查看，不要仅凭两张截图像素估计实际尺寸。截图中的 `WBP_CharacterMenu` 使用全屏画布，菜单内容在 `SizeBox_Main`；如需固定菜单面板的逻辑宽高，选择该控件核对 Width/Height Override，并在其 Canvas Slot 使用居中锚点、Alignment=(0.5,0.5)、Position=(0,0)，让全屏背景与菜单面板分别布局。不要为了单个菜单随意改全项目 DPI 曲线，否则 HUD 和调试 UI 也会受影响。先匹配预览分辨率/DPI，再决定是否需要本 WBP 局部 ScaleBox/尺寸调整。

`WBP_CharacterMenu` 必须能被鼠标命中，其交互子控件需保持可见/可命中；若 C 无反应，先查运行时 Controller 类、Action/IMC 配置，再查 Output Log 中 `No ToggleCharacterMenuAction` 或 `CharacterMenuClass is not configured`。若菜单能打开但 UI 无法点击，检查根控件的 Visibility 与是否被其他全屏 Widget 挡住。此处不要求重做角色菜单或属性页 Designer；既有属性页签的接线见下节。

若菜单能显示但嵌套 WBP 的按钮点不到，先看当前 `WBP_CharacterMenu` 层级，不要重做 Designer。Controller 将菜单加到视口 ZOrder 100，保持高于现有 HUD/调试层；打开后使用 Game and UI。Designer 中对仅用于显示的全屏 `background` 和位于 `SizeBox_Main` 后面的同级 `border`，以及覆盖菜单的装饰 `Image_162`，设 **Visibility = Not Hit-Testable (Self Only)**（纯图片无子按钮时也可 Self & All Children）。尤其检查末尾 `border` 的 Canvas Slot ZOrder/实际覆盖范围：透明图片也可能挡住按钮命中。`SizeBox_Main → Overlay/SizeBox/ScaleBox → WBP_AttributeMenu → Button_page* → Button_0` 的每一级均不可是 **Not Hit-Testable (Self & All Children)**；真正的 `Button_0` 必须 Visible、Is Enabled。不要把带按钮的父容器设成 Self & All Children。检查旧 Level Blueprint/Widget Graph 是否仍另行 CreateWidget、AddToViewport 或 Set Input Mode；正式菜单只由 Controller 创建。

验证命中路径：在 PIE 中 `Tools → Debug → Widget Reflector`（Ctrl+Shift+W），选 **Pick Hit-Testable Widgets**，把鼠标移到失效按钮上并按 Esc 固定查看命中层级。若顶层命中的是 `border`/`background`/装饰图像而不是按钮，就按上条调整该装饰控件的 Visibility；若命中了 `Button_0` 但页面不切换，再核对按钮 WBP 是否 Reparent 到 `UUmbraMenuTabButton`、`Button_0` BindWidget 名称及三个 TabIndex，并检查 Output Log 的蓝图编译错误。修改资产后 Compile、Save 并重新进入 PIE。

## 属性菜单 Tab 接线

构建新 C++ 类并重启 UE 5.8 编辑器后，在原资产上操作，不新建 Designer：

1. 将现有三个 `Button_page` 实例使用的自定义按钮 WBP（当前资产名称线索为 `/Game/Asset/fantasy_gui_4/widgets/templates/buttons/W_ButtonBrownSquare_Icon`）Reparent 为 `UUmbraMenuTabButton`。该 WBP 的内部 **UButton** 必须名为 `Button_0`，并在 Designer 勾选 **Is Variable**。资产字符串含 `Button_0`，其实际类型、父类、Graph 与其他引用仍待编辑器确认；若三个实例实际引用不同 WBP，分别对其真实 WBP Reparent，并把内部按钮名称与 C++ `BindWidget` 对齐。共享模板被其他 UI 使用时，还需检查这些使用处。
2. 将现有 `/Game/UI/CharacterMenu/WBP_AttributeMenu` Reparent 为 `UUmbraAttributeMenu`。Designer 中 `WidgetSwitcher_0` 必须是 `UWidgetSwitcher`；`Button_page1`、`Button_page2`、`Button_page3` 必须是上述按钮 WBP 的实例，四者都勾选 **Is Variable**。先编译按钮 WBP，再编译菜单 WBP；核对旧 Graph 的鼠标/可见性事件不会重复切页。
3. 在菜单 Designer 中选择三个按钮实例，分别把 `TabIndex` 设为 `0`、`1`、`2`。顺序保持 `WidgetSwitcher_0` 子项 0=`HeroInfo`、1=`WBP_CombatInfo`、2=`WBP_TalentInfo`。类默认值可被各嵌入实例覆盖；C++ 打开菜单时会选 0，但不会替实例改写 `TabIndex`。
4. 在按钮 WBP 实现 `BP_OnSelectedChanged(bool bSelected)`。现有 `W_ButtonBrownSquare_Icon` 的 `Button_0` 已配置 Normal/Hovered/Pressed/Disabled Brush，`icon_object` 使用动态材质 `IconTexture`/`IconColor`；选中态不需要新图片，也不应改图标材质。选中事件首次执行时，以 `bStyleCached` 防止重复缓存：从 `Button_0.Style` 保存 `UnselectedStyle`，复制为 `SelectedStyle`，只将副本的 Normal 与 Hovered Brush 改为原样式的 Pressed Brush，保留 Disabled、Padding、Sound 等其他字段。之后按 `bSelected` 对 `Button_0` 调用 `Set Style(SelectedStyle / UnselectedStyle)`；两种状态均完整赋值，重复打开菜单不会累积修改。`Button_0` 是 C++ 继承的 BlueprintReadOnly BindWidget，若未显示在 My Blueprint，启用 Show Inherited Variables，并确保关闭编辑器重建后打开的是 `UUmbraMenuTabButton` 子类；不要另建同名变量。C++ 每次 `SetSelected` 都调用事件，包括初次打开的三个初始状态。

若误将 `WBP_AttributeMenu` Reparent 到 `UUmbraMenuTabButton`，编译器会在菜单上报缺少 `Button_0`。把菜单改回 `UUmbraAttributeMenu`，按钮 WBP 保持 `UUmbraMenuTabButton`；先编译按钮 WBP，再编译菜单。旧菜单 Graph 中若还保留三个 `On Visibility Changed (Button_page*)` 事件及旧切页逻辑，删除不再使用的事件节点，避免无效组件警告和重复切页。修改了 C++ `UPROPERTY` 标记后须保存其他编辑工作、关闭编辑器、完成构建并重新打开，不能用旧进程的蓝图编译结果判断新代码。

PIE 中打开原属性菜单，应先显示 HeroInfo 且仅 page1 选中；依次点击 page2、page3、page1，页面应按 CombatInfo、TalentInfo、HeroInfo 切换，且每次仅一个按钮选中。重复打开菜单及连点同一按钮，确认没有多次回调或状态错乱；传入非法 `SetActiveTab(-1/3)` 时应保留当前页。在 Output Log 检查 `BindWidget`/WBP 编译错误。

当前 C++ `AUmbraPlayerController` 仅负责创建现有 Combat HUD，并没有创建 `WBP_AttributeMenu`；WBP Designer 只是编辑预览。若项目尚无其他打开属性菜单的蓝图入口，可在 `/Game/Maps/L_Prototype` 的 Level Blueprint 临时接 `Event BeginPlay → Create Widget(Class=WBP_AttributeMenu, Owning Player=Get Player Controller 0) → Add to Viewport(ZOrder=100) → Set Input Mode Game and UI(Widget to Focus=菜单返回值, Player Controller=0) → Set Show Mouse Cursor(true)`。从关卡编辑器用 Play → New Editor Window (PIE) 测试，而不是在 Widget Blueprint Designer 中点预览。验证后移除临时 Level Blueprint 节点；正式打开/关闭入口应另行设计在游戏 UI/Controller 中，不将临时测试接线作为持久规则。

八项正式角色属性面板的 WBP 创建与验证见 [CharacterStatsPanel](CharacterStatsPanel.md)。根 HUD 复用 `/Game/UI/HUD/WBP_CombatHUD` 与 `CombatHUDClass` 的现有创建流程。

2026-09-19 更新普通攻击逻辑命中。关联：[架构](Architecture.md)、[状态与验收](Progress.md)。

## 证据边界

- `Umbra.uproject` 的 EngineAssociation 为 `5.8`；历史文档记录使用过 5.8.2，本次未启动引擎核对本机补丁版本。
- `Config/DefaultEngine.ini` 明确默认地图与编辑器启动地图为 `/Game/Maps/L_Prototype`，默认 GameMode 为 `/Game/Blueprints/Core/BP_UmbraGameMode`。地图 World Settings 覆盖、实际 Pawn/Controller/PlayerState 类仍待编辑器确认。
- 下表资产路径均通过文件列表确认存在。**“所需父类”来自 C++ 契约/现有配置指南，不是本次读取资产确认的实际父类。** 所有实际父类、Graph、默认值和引用均待编辑器确认。旧文档的编辑器检查属于历史记录。

## 蓝图与引用核对表

`/Game` 对应仓库 `Content`。在已有资产上核对，不重复创建。

| 已存在资产 | 所需父类 / 类型 | 配置位置与引用契约 |
| --- | --- | --- |
| `/Game/Blueprints/Core/BP_UmbraGameMode` | AUmbraGameMode | Class Defaults：Default Pawn Class、Player Controller Class、Player State Class；原生 GameMode 仅设 PlayerStateClass=AUmbraPlayerState |
| `/Game/Blueprints/Player/BP_UmbraPlayerCharacter` | AUmbraPlayerCharacter | MoveAction、AbilityInputActions、PrimaryAttackRange、CharacterMovement（Rotation Rate.Yaw）、Mesh/Anim Class；Mesh 必须包含普攻配置的 socket |
| `/Game/Blueprints/Player/BP_UmbraPlayerState` | AUmbraPlayerState | InitialAttributesEffect、InitialAbilities（含所需普攻类）、Use Debug Initial Attributes / Debug Initial Attributes |
| `/Game/Blueprints/Player/BP_UmbraPlayerController` | AUmbraPlayerController | DefaultMappingContexts、MobileExcludedMappingContexts、PrimaryAction、PrimaryAttackAction；Combat/Auto Attack 的 bEnableAutoAttack、bChaseAttackTarget；DamageNumberClass；Debug/Attributes 专用面板、IMC、两个 Action 与启用开关 |
| `/Game/Blueprints/Enemies/BP_Enemy_Melee_01` | AUmbraEnemyCharacter | InitialAttributesEffect、Debug 初值、BasicAttackAbilityClass、HitReactMontage、DeathMontage、EnemyMoveSpeed、CorpseLifetime、AI 开关、HealthBarComponent.WidgetClass |
| `/Game/Blueprints/AI/BP_EnemyAIController` | AUmbraAIController | DetectionRange、AttackRange、LoseTargetRange、AttackCooldown、转向参数。敌人 C++ 默认使用原生 AUmbraAIController；是否引用本蓝图需核对敌人 AIControllerClass |
| `/Game/Blueprints/Abilities/Attack/GA_BasicAttack` | UUmbraBasicAttackAbility | AttackMontages（普通顺序）、HighSpeedAttackMontages、高速阈值、BaseAttackInterval、AttackWindupRatio、VisualStrikeTimeOverrides、HitDistanceTolerance、bCheckAttackOcclusion、MaxAttackMontagePlayRate、DamageEffectClass、DamageConfig；旧武器 socket/radius 字段对玩家普通攻击不再生效 |
| `/Game/Blueprints/Abilities/Attack/GA_EnemyBasicAttack` | UUmbraEnemyBasicAttackAbility | AttackMontage、HitRadius、DamageEffectClass、DamageConfig |
| `/Game/Blueprints/Abilities/Effects/GE_Damage_PlayerBasic`、`GE_Damage_EnemyBasic` | UGameplayEffect | Instant、Modifiers 为空、Executions 恰好一个 UUmbraPhysicalDamageExecution；分别由双方普攻引用 |
| `/Game/UI/Combat/WBP_DamageNumber` | UUmbraDamageNumber | 必需 TextBlock `DamageText`；Controller.DamageNumberClass 引用；Class Defaults / Damage Number 下分别调 Animation、Style 字号档和 Formatting 缩写 |
| `/Game/UI/Enemy/WBP_EnemyHealthBar` | UUmbraEnemyHealthBar | 实现 `Apply Enemy Health Bar State`，把0..1的 `Health Normalized` 传给任意表现控件；Enemy.HealthBarComponent.WidgetClass 引用 |
| `/Game/UI/Debug/WBP_AttributeDebugPanel` | UUmbraAttributeDebugPanel | 实现 `Apply Attribute Debug State`，自行控制控件树、格式、尺寸和样式；四个按钮调用 `Request Operation` |

原生受击技能由 Enemy C++ 直接授予，不必另建 GA。已存在 `/Game/Blueprints/Enemies/Animation/AM_Enemy_BasicAttack`、`AM_Enemy_HitReact_Front`、`AM_Enemy_Death`；它们是否被正确引用、命中 Notify 窗口、Slot、动画蓝图连接均待编辑器确认。不能从 `Greystone_AnimBlueprint` 或 `ABP_Enemy_01` 名称推断内部实现。

## 配置来源与覆盖关系

1. 类参数通常按 C++ 构造后备值 → Blueprint 类默认值 → 允许实例编辑的关卡实例覆盖取值。BeginPlay 的显式赋值仍会覆盖某些编辑器值：敌人 MaxWalkSpeed 取 EnemyMoveSpeed；玩家/敌人高亮初始状态也由 C++ 重设。
2. GAS 初始数值：AttributeSet 后备值（角色 MoveSpeed 首次取已有 MaxWalkSpeed 作兼容初值）→ InitialAttributesEffect → 非 Shipping 且开启开关时的 **整组** DebugInitialAttributes Override → Health/Resource 填满。调试覆盖不是“仅覆盖你改过的字段”。每个 ASC 权威端只执行一次，PIE 中改配置不会重新初始化。

四主属性 `Strength`、`Dexterity`、`Intelligence`、`Faith` 的 C++ 和 DebugInitialAttributes 后备值均为0，单位为点数、下限0、无硬上限。可在玩家/敌人的 InitialAttributesEffect 或整组 DebugInitialAttributes 中配置；当前不影响伤害、攻击力、法强、护甲、移速或攻速。
3. 玩家初值配在实际 PlayerState 类，敌人初值配在 Enemy；初始 GE 不要设置 Health、Resource、IncomingDamage，不依赖施加条件，也不要用持续 GE。当前仓库没有在此确认具体初始 GE 资产引用；不要臆造路径。
4. 普攻 DamageConfig 只配置类型和 AD/AP 系数；攻击力 AttackPower、法术强度 AbilityPower、双抗和暴击参数来自 GAS 属性。当前默认 AttackPower=10、AbilityPower=0、AD 系数=1、AP 系数=0；没有独立基础伤害或 Can Crit 参数。系数仍沿用 `AttackPowerCoefficient` / `AbilityPowerCoefficient` 字段及对应 SetByCaller Tag。

恢复属性名后，UE 5.8 编辑器曾编译/保存玩家和敌人蓝图及 `WBP_AttributeDebugPanel`。新增同名四主属性后，旧 `Strength → AttackPower`、`Intelligence → AbilityPower` 属性重定向已因名称冲突移除，`AttackSpeedBonus → AttackSpeed` 保留。已知玩家/敌人资产的只读字符串核查未发现旧主属性名，但 `WBP_AttributeDebugPanel` 包仍残留 Strength/Intelligence 名称，不能据此证明其 Graph 已安全迁移。重新构建后必须打开玩家/敌人蓝图和该 WBP，Refresh All Nodes；确认旧攻击力/法强行仍接 `AttackPower`/`AbilityPower`，再新增四主属性行并分别接 `Strength`/`Dexterity`/`Intelligence`/`Faith`，Compile/Save。若另建正式 Initial Attributes GE，同时核对这些属性和 `AttackSpeed` 的 Modifier Attribute。真实 PIE 显示仍待验证。
5. **MoveSpeed 已驱动实际移动**：ASC 绑定和属性变化时把 GAS 当前值写入 Avatar.MaxWalkSpeed，清除/更换 Avatar 时解绑。兼容初值为玩家 MovementComponent 默认500或现有 BP 覆盖；敌人 EnemyMoveSpeed 默认300或现有 BP 覆盖。AttributeSet 与 DebugInitialAttributes 的 C++ MoveSpeed 后备均为500；初始 GE / 已保存的 Blueprint Debug MoveSpeed 仍优先于后备值。旧 EnemyMoveSpeed 不再是独立的运行时控制入口，不必删除或重命名已有资产属性。`AUmbraPlayerCharacter.GetLocomotionAnimationPlayRate` 向 AnimBP 提供由当前 MaxWalkSpeed 推导的倍率，但 C++ 不直接修改动画资产。
6. **普通攻击逻辑时序**：最终倍率直接取 AttackSpeed；每击开始快照倍率、周期、前摇和动画。周期=BaseAttackInterval/AttackSpeed，前摇=周期×AttackWindupRatio（默认0.3，运行时限制0.01～0.99）。前摇结束由服务端对原目标判定并提交本击间隔，挥空也消耗周期；前摇取消不新增周期。跨击间隔存在 ASC，不随 Ability End 清零。BaseAttackInterval=0 仅按普通 AttackMontages[0] 的原始完整时长和 Rate Scale 自动校准，不按高速动画或当前播放率重算。Montage 长度、Chain Point、Hit Window 和播放率上限均不推迟逻辑下一击。
7. **自动攻击与移动**：BP_UmbraPlayerController 的 bEnableAutoAttack、bChaseAttackTarget 继续控制持续攻击和追击。起手与出手使用同一个 Character.PrimaryAttackRange，距离按目标胶囊半径计入；出手可加 GA.HitDistanceTolerance。移动立即停止自动攻击并取消当前前摇或后摇，已结算的伤害与剩余间隔保留。重复点击同一目标不重启当前前摇。周期到期若目标失效或出范围，当前 Ability 结束，Controller 依原有规则追击。
8. UI：血条宽高只在 WBP 根 SizeBox 配置；WidgetComponent 注册时强制 Draw at Desired Size，不使用旧 Draw Size，Designer 使用 Desired 预览。C++ 监听 GAS 并通过 `FUmbraEnemyHealthBarViewState` 发送 Health、MaxHealth、0..1比例和可见性；敌人WBP把状态写入原生静态贴图进度条；英雄血条保留原UI包材质样式，不允许敌人配置工具覆盖；当前资产、尺寸与覆盖顺序见 [StaticProgressUI](StaticProgressUI.md)。飘字数字、位置、字号和动画由 C++ 写，参数取 WBP 类默认值；按缩写前实际伤害选字号档并只随机一次，暴击字体倍率默认1.15、最终字号上限28。命中时保存世界起点/终点，每帧按当前相机投影，终点固定在场景中。不要加第二套属性绑定、伤害计算或重复 CreateWidget。属性调试面板接收 `FUmbraAttributeDebugViewState`；攻速显示 `AttackSpeedDisplay` 的两位小数，不带百分号；暴击率、暴击伤害由 C++ 转成百分比，WBP 对这两项追加 `%`。窗口锚点、位置、尺寸、精度和样式全部由 WBP 负责；C++ 只以 ZOrder20 添加实例。

## 玩家攻击动画配置与验证

在 Rider 对 `UmbraEditor / Win64 / Development` 执行 Build，或关闭编辑器后用 UE 5.8 `Engine/Build/BatchFiles/Build.bat UmbraEditor Win64 Development -Project=<Umbra.uproject绝对路径> -WaitMutex`；重新打开项目，不依赖 Live Coding 替换带 UPROPERTY 的类布局。打开 `/Game/Blueprints/Abilities/Attack/GA_BasicAttack` 的 Class Defaults，Compile/Save 并核对：

- `AttackMontages` 普通 A/B/C 顺序；`HighSpeedAttackMontages` 高速 A/B，资产路径分别为 `/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Attack_A_Fast_Montage` 和 `Attack_B_Fast_Montage`。已有普通资产为同目录 `Attack_PrimaryA_Montage`、`Attack_PrimaryB_Montage`、`Attack_PrimaryC_Montage`。上述是实际文件路径，数组内部引用待编辑器确认。
- `HighSpeedAttackThreshold=3.0` 是最终倍率阈值，退回低速后普通连击从 A 重置。`BaseAttackInterval=0` 使用普通 A 的完整原始时长除以其 Rate Scale；也可指定正数秒。必须配置普通 A 或填写正周期。
- `AttackWindupRatio=0.3`，有效范围 0.01～0.99。`MaxAttackMontagePlayRate=3` 仅限制表现；触顶仍按逻辑周期出手和续击。`MovementCancelBlendOutTime=0.10s` 保留移动时动画淡出。
- `HitDistanceTolerance` 默认 0cm，按实测误差微调；`bCheckAttackOcclusion=true` 使用 Visibility 射线。确认墙体阻挡 Visibility，避免穿墙攻击。攻击进入距离由 `BP_UmbraPlayerCharacter.PrimaryAttackRange` 控制，起手/出手均复用该范围与目标胶囊半径。
- `DamageEffectClass` 和 `DamageConfig` 沿用现有 GE/伤害系数。旧 `HitDetectionSocketName`、`HitDetectionStartSocketName`、`HitDetectionRadius` 不再参与玩家普通攻击。

逐个打开普通 A/B/C 和高速 A/B Montage，在可见出手姿势处确认第一个 `Umbra Attack Hit Window` Begin 是否准确。C++ 默认只读取这一时间作为视觉标记，Notify 本身不造成玩家普通攻击伤害；若不准确，在 GA 的 `VisualStrikeTimeOverrides` 里以 Montage 为键填写从资产起点起算的原始秒数。配置覆盖值后可移除这些普通攻击 Montage 的旧 Hit Window；敌人和其他技能仍可保留 Hit Window。旧 `Umbra Attack Chain Point` 可以保留作表现标记，但不控制逻辑频率。检查高速 A/B 的 Slot 与实际 AnimBP Slot 匹配，编辑器内检查 Rate Scale、Blend In/Out 和是否包含 Root Motion，不依据文件名推断其内部值。

运行时请求实际播放率=视觉出手原始时间/本击逻辑前摇；传给 Montage 的倍率会除以资产自身 Rate Scale，避免重复叠乘。若触及播放率上限导致动画赶不上逻辑出手，Output Log 会提示缩短或替换高速 Montage；伤害仍按服务端计时结算，视觉错位不会自动消失。

在 `/Game/Maps/L_Prototype` 双人 PIE 测试，服务端控制台输入 `umbra.Attack.Log 1` 开启日志，完成后设为 0。用固定单击伤害、无额外触发效果的目标，分别设 AttackSpeed 1.0、2.99、3.0、4.0、5.0、10.0，稳定阶段统计服务端日志中的起手次数与时间跨度，再用实际总扣血/同一跨度算 DPS。理论起手频率为 AttackSpeed/BaseAttackInterval，理论 DPS=每击固定伤害×该频率；将实测单列，勿把预测写成实测。另测同目标最多一次扣血、前摇移动、出手后反复移动取消、目标死亡/离距/遮挡、快速取消重攻、移动后无补刀与双人 PIE 服务端唯一伤害。服务器 Timer 在游戏线程按帧触发；低帧率或服务器更新间隔大于前摇/周期时，实际频率会低于理论值，调度不会在同帧无限补发。

### n 秒普通攻击伤害统计

在服务端控制台输入 `umbra.Attack.MeasureSeconds 10`（将 10 换成所需正数秒），然后对目标开始普通攻击。命令只武装**服务器上任意角色的下一次普攻起手**，由该角色独立统计，起手时自动归零；窗口结束后 Output Log 输出 `[AttackMeasure] Complete`，包含起止服务端时间、起手次数、GE 结算命中次数、总结算伤害和 DPS（总结算伤害/n）。统计该攻击者对所有目标的**普通攻击在服务端 GE 结算的伤害值**，按结算前剩余 Health 封顶；不计其他技能、客户端预测伤害或超出目标剩余生命值的溢出伤害。若 Avatar 在窗口结束前更换或 ASC 清理，输出 `Aborted` 和已统计时长。计时器可能因服务器帧延迟才打印结果，但到期后的伤害不会算入 n 秒窗口；这是服务端游戏时间，不是现实秒表。建议先使角色进入稳定连续攻击，再输入命令等待下一击起手，分别记录倍率、n、起手数、总伤害与 DPS。

统计完成时，服务端还会通过攻击者的 PlayerController 把结果发到其本地视口，以青色调试文字显示 10 秒，包含时长、起手数、结算命中数、总伤害和 DPS；中途更换 Avatar 或 ASC 清理则以黄色显示“中断”和已统计时长。Output Log 的服务器记录仍是精确起止时间的依据。专服没有本地视口，消息发送到对应玩家客户端；若攻击者没有有效的 `AUmbraPlayerController`，只记录日志。这个视口文字不需要另建 WBP；若编辑器关闭了屏幕调试消息，应重新启用后查看。

统计窗口内会自动写入服务端 `Attack start` / `Attack strike` 日志，后者包含命中/挥空或 GE 提交结果；目标 `IncomingDamage → Health` 结算时，带普攻来源标记的本次 Spec 会额外输出 `[AttackMeasure] Settled`（目标、服务端时间、`settledDamage`）并累加。窗口外可用 `umbra.Attack.Log 1` 延长起手/出手记录；若“起手大于 0、结算命中和伤害为 0”，可打开 `umbra.Damage.Log 1` 对照 `[Damage]` 与 `[DamageHealth]`。`settledDamage` 是 GE 结算伤害，**不是逐击实际 Health 浮点差值**；目标 Health 极大时，单次伤害可能小于 `float` 在该数值附近的最小间隔，`[DamageHealth]` 会显示 Health 未变，此时应把测试目标的 Health/MaxHealth 降到合理范围，才能用血条或 Health 差值核验扣血。攻击挥空、GE 被拒绝、结算伤害为 0 或目标无剩余 Health 时，统计为 0。

C++ 后备 `AttackSpeed=1.0`；实际初值以 PlayerState 的初始 GE / 调试覆盖为准。`BaseAttackInterval=0` 会以普通 `AttackMontages[0]` 的**完整原始时长 / Rate Scale** 作为基础周期；若旧版使用 1 秒周期，新节奏可能显得较慢。可在 `/Game/Blueprints/Abilities/Attack/GA_BasicAttack` 的 Class Defaults 将 `BaseAttackInterval` 填成期望的正数秒，例如想要约每秒一击可设 `1.0`；这会同时缩短逻辑前摇，需结合 `umbra.Attack.Log 1` 的请求/实际播放率及姿势错位警告确认动画表现。不要把 `AttackSpeed` 调高来掩盖基础周期配置问题。

需要反馈：服务端 `Attack start` / `Attack strike` 日志（实例号、目标、倍率、周期、前摇、服务端时间、命中/挥空原因、Montage 请求/实际速率和触顶），每档倍率的实际起手次数、计时区间、总伤害，以及动画出手是否提前/滞后、穿墙、重复扣血、移动后补刀或旧回调误结束新攻击。所有资产内部默认值、Notify 时间和 PIE 结果目前待编辑器确认。

## 攻击取消后的旋转与姿势混合

这部分的运行时所有权由 C++ 固定：普通移动只由 CharacterMovement 根据本帧输入或当前导航路径段方向旋转；不再保存点击终点朝向，也不再在 Character Tick 中执行 `RInterpTo/SetActorRotation`。攻击开始时，当前 `AttackInstanceId` 临时关闭 `Orient Rotation to Movement` 并朝目标定向；所有 Ability 结束路径只在实例号仍匹配时交还旋转所有权，不写 Actor Rotation。旧攻击回调不能释放新攻击的朝向，死亡标签存在时也不会恢复普通移动旋转。Controller Rotation 和 `Use Controller Desired Rotation` 始终不参与玩家 Yaw。

编辑器中按以下顺序核对；这些资产是仓库与运行日志中确认的真实路径，但二进制 Blueprint/AnimGraph 内部连接仍须在 UE5.8 编辑器中目视确认：

1. 保存全部资产并关闭 Editor，再执行完整 `UmbraEditor Win64 Development` 构建后重开。此次修改改变了原生类成员布局、旋转函数和 CDO 默认值；不要依赖 Live Coding/Reinstancing 作为最终验收。
2. 打开 `/Game/Blueprints/Player/BP_UmbraPlayerCharacter`，选中 `CharacterMovement`，在 Details 搜索 `Rotation Rate`，展开后把 **Yaw** 设为 `600 deg/s`。这是540～720建议区间的中值：180°急转约0.3秒完成，既避免瞬翻，也不会明显拖慢操作；需要更利落时可逐步提高到720。再搜索 `Orient Rotation to Movement`（应勾选）与 `Use Controller Desired Rotation`（应取消）。在 Class Defaults 搜索 `Use Controller Rotation Yaw`（应取消）。后三项运行时会由代码纠正，人工设置是为了清除旧 Blueprint 默认值造成的编辑器误导；`Rotation Rate.Yaw` 则由 Blueprint 实际调参，代码不会在 BeginPlay 覆盖合法值。每次改完 Compile/Save；移动时预期朝当前输入/路径段平滑转向，不朝最终点击点抢转。
3. 打开 `/Game/Blueprints/Abilities/Attack/GA_BasicAttack`，在 Class Defaults 搜索 `Movement Cancel Blend Out Time`，位置为 `Attack | Cancellation`，设为 `0.10 s`，Compile/Save。既有 Blueprint 可能仍序列化旧值0.05而覆盖新的 C++ 默认值，必须目视确认。预期是移动在取消帧立即生效，而攻击上身姿势约0.10秒淡出；若移动也延迟0.10秒，记录输入阶段与日志，这不是预期行为。
4. 打开 `/Game/Blueprints/Player/Greystone_AnimBlueprint`。当前仓库无法静态读取其二进制 AnimGraph，因此不指定或臆造节点名，也不要求本次新增节点。请在 AnimGraph/State Machine 中检查：实际输出姿势路径包含 `UpperBody` Slot；Locomotion 状态由实时 `Velocity/Speed` 更新；没有以 `State.Attacking` 把整个移动状态机硬锁到 Montage 完成；Event Graph 没有 `Set Actor Rotation`、`Set Control Rotation` 或自定义 Tick Yaw 插值。取消时预期基础 Locomotion 当帧开始更新、Slot 同时淡出。若仍突兀，请提供 Final Animation Pose 附近、`UpperBody` Slot 前后和 Locomotion 转换规则截图。
5. 逐个打开 `/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Attack_PrimaryA_Montage`、`Attack_PrimaryB_Montage`、`Attack_PrimaryC_Montage` 及 `/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Attack_A_Fast_Montage`。确认 Slot 都是 `UpperBody`。再打开它们引用的 Animation Sequence，在 Asset Details 搜索 `Root Motion`；普通原地挥击应不启用根位移/根旋转。代码只在检测到当前攻击 Montage 含 Root Motion 时采用0秒停止并打印 `Movement-cancelling root-motion attack montage` 警告。如果出现该警告，反馈 Montage 名称、Sequence 的 Root Motion 设置和是否确实需要根运动，不要全局修改 AnimBP Root Motion Mode。

没有专门的急转/转身动画时，CharacterMovement 的平滑 Yaw 仍可能让脚底出现少量滑动。本阶段先用 `Rotation Rate.Yaw` 与0.10秒 Montage 混合验收；不要再叠加 Blueprint Tick 插值，否则会重新形成两个旋转写入者。

## 玩家移动动画速度配置

打开 `/Game/Blueprints/Player/BP_UmbraPlayerCharacter` → Class Defaults → `Animation / Locomotion`：

- `LocomotionAnimationReferenceSpeed=500 cm/s`：共享参考移速；默认玩家 MoveSpeed 500cm/s 时起步/急停动画为1x、移动Yaw为600°/s。只有动画实际标定速度不同且允许动画与Yaw使用不同基准时才应拆分。
- `MinLocomotionAnimationPlayRate=0.25`、`MaxLocomotionAnimationPlayRate=3.0`：只限制提供给 AnimBP 的表现倍率，不修改 GAS MoveSpeed。

同一角色 Class Defaults → `Movement / Rotation`：

- `BaseMovementYawRate=600 deg/s`：在共享的 `LocomotionAnimationReferenceSpeed` 时，CharacterMovement 使用的 `RotationRate.Yaw`。
- `MaxMovementYawRate=1800 deg/s`：高速安全上限。
- 实际公式为 `Clamp(BaseMovementYawRate * MoveSpeed / LocomotionAnimationReferenceSpeed, 0, MaxMovementYawRate)`；由 ASC 的 MoveSpeed 变化委托同步，不在 Tick 计算。默认出生 MoveSpeed 500cm/s 时严格为动画1.0x、Yaw 600°/s。
- 攻击期间技能临时关闭 `bOrientRotationToMovement`，倍率更新不会抢走攻击朝向；攻击结束恢复移动朝向后使用最新Yaw速率。敌人保持自己的AI转向配置。

实际玩家动画资产是 `/Game/Blueprints/Player/Greystone_AnimBlueprint`，其 `Locomotion` 状态机包含 `JogStart`、`JogStop` 和 `Idle/Jogs`。按以下方式接线：

1. 新建对象变量 `UmbraCharacterRef`，类型选 `UmbraPlayerCharacter Object Reference`；新建 float 变量 `LocomotionAnimationPlayRate`，默认1.0。
2. Event Graph 的 `Event Blueprint Initialize Animation`：`Try Get Pawn Owner` → `Cast To UmbraPlayerCharacter` → `Set UmbraCharacterRef`。预览窗口 Cast Failed 属正常情况，不发送 Gameplay Event，也不打印错误。
3. `Event Blueprint Update Animation`：对 `UmbraCharacterRef` 做 `Is Valid`；有效时调用 `Get Locomotion Animation Play Rate` 并写入同名 float，无效时写1.0。必须在 Event Graph 缓存，不在线程安全 AnimGraph 函数中直接访问 CharacterMovement。
4. 打开 `AnimGraph → Locomotion → JogStart`，选择播放 `Jog_Fwd_Start` 的 Sequence Player。在 Details 中把 `Play Rate` 暴露为 Pin，将 `LocomotionAnimationPlayRate` 连接到该 Pin；`Play Rate Basis` 保持1.0。
5. 打开 `JogStop`，对播放 `Jog_Fwd_Stop` 的 Sequence Player 做同样连接。
6. 检查离开 `JogStart/JogStop` 的 Transition Rule：优先使用 `Automatic Rule Based on Sequence Player in State` 或 `Time Remaining (Ratio)`，不要使用固定秒数 Delay。剩余时间节点会自然跟随动态 Play Rate；固定秒数会导致加速后被截断或等待空帧。
7. `Idle/Jogs` 当前使用 `JogFwdSlopeLean` BlendSpace。第一轮只保留原有 Speed 输入，不再乘本倍率，避免 BlendSpace 与 Sequence Play Rate 双重提速。只有 PIE 确认循环脚步仍明显打滑时，才单独处理循环动画。
8. Compile、Save AnimBP；关闭并重新进入 PIE，确保现有实例重新初始化并缓存角色引用。

这里使用 `MaxWalkSpeed / LocomotionAnimationReferenceSpeed` 而不是当前 Velocity：起步第一帧和急停末帧的 Velocity 接近0，若直接按 Velocity 算，正好会把需要加速的起步/急停动画压到最慢。AnimBP 每帧只读取已经由 GAS 委托同步好的 CharacterMovement 值，不重新轮询 GAS 属性。

跑步循环若 BlendSpace 已用 Speed 轴选择不同步幅，先不要再乘倍率，避免双重加速；只有确认脚步频率仍落后时才把同一倍率接到该循环。最佳观感方案是给起步/急停动画制作距离曲线并使用 Distance Matching，跑步循环使用 Stride Warping；这部分需要动画资产和 AnimBP 配置，C++ 无法替代。

若提高 MoveSpeed 后物理起步/刹停距离本身也变长，还需在 CharacterMovement 中按设计同步调节 Max Acceleration、Braking Deceleration Walking 和 Ground Friction。它们控制物理响应，AnimBP Play Rate 只解决姿态节奏；两者应分别验收。

最小 PIE 验收：分别令 MoveSpeed 为250、500、750、1500，预期动画倍率为0.5、1.0、1.5、3.0，Yaw为300、600、900、1800°/s；超过1500两者保持各自上限，动画倍率低于125时保持0.25。每档分别从静止按下移动、持续移动、松开移动，确认 `JogStart/JogStop` 不截断、不停留、脚步与位移方向一致，180°反向时高速角色明显更快转身但不瞬间抖动。再在一次起步、急停或攻击期间改变 MoveSpeed，确认表现倍率/Yaw实时更新但状态机不会重进、攻击朝向不会被移动旋转抢占；Listen Server和客户端各测试一次。

## 数值单位与边界

| 参数 | 单位 / 约定 |
| --- | --- |
| Health/Resource 与上限 | 点；Health∈[0,MaxHealth]，MaxHealth≥1；Resource∈[0,MaxResource]，MaxResource≥0 |
| HealthRegen / ResourceRegen | 点/秒，当前只存储 |
| AttackPower / AbilityPower / Armor / MagicResistance | 非负数值；抗性公式尺度100；AD/AP 系数无量纲，最终原始伤害整体裁到≥0 |
| AttackSpeed | 直接攻速倍率，1.0=基础攻速；限制0.2～10.0倍，调试面板显示为0.20～10.00 |
| HighSpeedAttackThreshold | 最终攻速倍率；默认3.0，无量纲 |
| MaxAttackMontagePlayRate | 实际Montage倍率安全上限；默认3.0，无量纲 |
| CriticalChance | 小数比例，0.2=20%；限制0–1 |
| CriticalDamageMultiplier | 总倍率，2=两倍，最低1；调试面板显示200% |
| AbilityHaste | 非负数值，当前未接入冷却规则 |
| 世界距离、范围、命中容差、组件位置 | 厘米；玩家普通攻击按二维中心距离和目标胶囊半径判定，并可启用三维 Visibility 遮挡射线 |
| MoveSpeed / EnemyMoveSpeed / MaxWalkSpeed | 厘米/秒；来源区别见上节 |
| Cooldown、ComboWindow、BaseAttackInterval、尸体寿命、动画阶段 | 秒；BaseAttackInterval 是1x攻速的相邻起手周期；敌人 AttackCooldown 从成功激活时计时，不是 Montage 结束时 |
| 玩家 / AI 转向速率与容差 | 度/秒 / 度；玩家共享LocomotionAnimationReferenceSpeed=500cm/s，对应Yaw 600°/秒并随MoveSpeed线性增加，默认上限1800°/秒；AI保持独立配置 |
| 飘字距离、面板位置尺寸 | DPI 换算后的 UI 布局单位；SpreadAngleDegrees 是向上方向两侧合计张角 |

属性调试面板的 Add Effect 每层把普通数值增加20，把 AttackSpeed、CriticalChance、CriticalDamageMultiplier 增加0.2（攻速面板显示增加0.20）。允许重复添加且不限制层数，但 AttackSpeed/CriticalChance 继续受10.0/1.0边界约束；Remove Effect 一次清除本控制器对当前目标添加的全部层。

## 输入、导航与高亮

- `DefaultInput.ini` 使用 EnhancedPlayerInput / EnhancedInputComponent，并移除 F1/F2 引擎 viewmode 调试绑定。
- 已存在 `/Game/Input/IMC_Default`、`IMC_MouseLook`、`IMC_AttributeDebug` 及 `/Game/Input/Actions/IA_Move`、`IA_PrimaryAction`、`IA_Attack_Primary`、`IA_Debug_ViewPlayer`、`IA_Debug_LockHovered`。实际按键映射、轴修饰器和 Trigger 待编辑器确认。调试契约是两个 bool Action，分别 F1/F2，专用 IMC 优先级10；普通 IMC 由 Controller 以0加入。
- PrimaryAction 与 PrimaryAttackAction 是独立入口；不要把普攻再加入通用标签输入绑定。专用调试 IMC 不要重复放进普通 IMC 数组。详细步骤见 [AttributeDebugPanel](AttributeDebugPanel.md)、[AttributeDebugF1F2](AttributeDebugF1F2.md)。
- 鼠标选敌查 Pawn 对象及 Attackable，并显式忽略自己的 Pawn，避免贴身时自己的胶囊挡住敌人；地面查 Visibility；F2 额外做 Visibility 遮挡校验，普通攻击悬停不具有同样的遮挡校验。实际敌人碰撞响应待编辑器确认。
- 启用 `BP_UmbraPlayerController.bEnableAutoAttack` 后，当前自动攻击目标在本地持续使用既有 `SetAttackHighlighted` 高亮；鼠标移开目标不熄灭，追击期间也保持。换目标时旧目标取消、新目标高亮；移动、停止、目标失效、攻击取消、角色更换及 Controller 结束时清理。鼠标悬停高亮仍独立生效，因此取消攻击后若鼠标仍停在该敌人身上，它会继续按悬停规则高亮。关闭自动攻击选项时仍只使用悬停高亮。该逻辑由 C++ 管理，不需要改动敌人资产或后处理配置。
- 地面移动依赖可投影且完整的 NavMesh 路径；关卡导航覆盖待编辑器确认。`r.CustomDepth=3` 已配置，后处理材质与 stencil 引用待编辑器确认。

## 第三方资源与资产维护

- 保留资源包原始目录、授权/来源说明及版本信息；记录来源、作者、许可、允许的分发范围和项目使用方式后再扩大使用。不能依据目录名认定授权。
- 当前新增 `Content/fantasy_gui_4/` 为用户已有未跟踪内容；来源、许可及是否已被 UI 引用待用户记录/编辑器确认，本次未移动、导入或删除。
- 项目逻辑与可调默认值优先放在项目自有 C++ / BP / WBP；使用第三方资源通过引用、子蓝图或材质实例配置，避免直接改供应商原件后失去升级依据。不为遵守此条迁移现有资产。
- 已引用资产只能通过匹配版本 UE Editor 移动/重命名，并检查 Reference Viewer、重定向器、蓝图编译和地图加载；同时更新配置中的软路径、测试 LoadObject/LoadClass 路径和文档。
- `.gitattributes` 已将 `.uasset/.umap` 配置为 Git LFS；新增二进制类型先确认追踪规则。不得直接修改二进制内容，也不能仅凭文件存在判断引用安全。

## 专题入口

- [AttributeSetPhase1](AttributeSetPhase1.md)：属性生命周期与边界验收。
- [BlueprintAttributeAccess](BlueprintAttributeAccess.md)：初始调试参数与蓝图只读访问。
- [MagicalDamage](MagicalDamage.md)：当前物理/魔法公式配置；[PhysicalDamageTroubleshooting](PhysicalDamageTroubleshooting.md)：旧 GE 迁移与日志排查。
- [DamageNumbers](DamageNumbers.md)、[EnemyHealthBar](EnemyHealthBar.md)：现有 UI 的控件契约、表现参数与 PIE 步骤。

## 统一伤害入口兼容阶段（2026-10-02）

现有 GA 的 DamageEffectClass / DamageConfig 与伤害 GE 均无需重接或迁移，继续使用 UmbraPhysicalDamageExecution。来源 BasicAttack/Skill 由 C++ 请求指定，不新增蓝图开关；旧暴击总倍率、初始属性与调试 GE 保持。参见 [统一伤害入口与最小 PIE 验收](UnifiedDamageEntry.md)。本阶段不是 A/X 区或装备派生功能。

## 武器与AD/AP派生（默认关闭）

新组件与DataAsset配置、参数覆盖顺序、单位及手动验收见 [WeaponDerivedPower](WeaponDerivedPower.md)。原有资产无需开启；开启后AD/AP由武器与四主属性派生，调试AddEffect不再直接增加AD/AP。类型明细暂不代表混合伤害已经接入。

## WorldItem 动画与描边（2026-10-17）

BP_WorldItem 的继承 VisualComponent 配置动画时长（秒）、高度（cm）、倍率、空中附加角度（度）与可选 0..1 曲线，以及 Enable Hover Outline / CustomStencilValue（默认 2）。最终姿态仍由 ItemDefinition.Presentation 配置；敌人仍使用 1。M_PP_EnemyOutline 必须手工增加 Stencil==2 的物品边缘/独立颜色分支，RarityColor 接口不会自动改变后处理颜色。完整配置优先级及接线步骤见 [LootAndPickup](LootAndPickup.md)。Content 未修改，实际 Blueprint/Material 内容待编辑器确认。

## PIE 渲染默认值（2026-10-18）

- DefaultEngine.ini 的 [/Script/Engine.RendererSettings] 显式设置 r.AntiAliasingMethod=4（TSR）与 r.SecondaryScreenPercentage.GameViewport=100。UE 5.8.2 LaunchEngineLoop.cpp 使用 ApplyCVarSettingsFromIni 遍历该段全部 CVar，以 SetByProjectSetting 加载；第二项无需 RendererSettings UPROPERTY 也会加载。SceneView.cpp 注册 AA 方法 0..5（4 默认 TSR）；GameViewportClient.cpp 注册二级比例默认 0（自动 DPI），正值除以100且上限为1，因此100表示二级输出比例1。
- 不设置主 r.ScreenPercentage、sg.*、窗口/桌面分辨率或动态分辨率；保留现有用户设置。优先级：Scalability < GameSetting < ProjectSetting < SystemSettingsIni < DeviceProfile < GameOverride（省略中间无关级别）。未来玩家若直接选择这两个 CVar，应由设置系统用 SetByGameOverride 应用；普通 SetByGameSetting 不能覆盖项目默认。不要把两项再次写入更高优先级段落。
- 项目无 DefaultScalability.ini / DefaultGameUserSettings.ini；检查 Config、Saved/Config 和项目 Source，未发现目标 CVar 冲突。ConsoleHistory 的 AA 0/2/4 和比例记录仅为命令历史，不是启动设置。Saved 的 bUseDynamicResolution=False 为现有用户值，本轮未改。原文件 AutoExposure.ExtendDefaultLuminanceRange 与 DefaultGraphicsRHI 存在同值重复，非此次问题，保持原样。
- 重启编辑器并进入 PIE，分别只输入 r.AntiAliasingMethod 和 r.SecondaryScreenPercentage.GameViewport（不带数值），应报告4、100和 LastSetBy: ProjectSetting；检查 Output Log 有无优先级拒绝。若不同，按 LastSetBy 查设备配置、启动参数或控制台覆盖。然后观察角色移动、敌人/物品 Hover 描边，并用 stat gpu 对比 GPU 时间；二级100并不代表主渲染比例也为100。TSR和更高二级输出分辨率可能增加GPU耗时，需实机衡量。
- 已完成源码注册/消费/加载优先级及INI静态核对；未启动或重启编辑器，未执行PIE、编译或自动化测试。实际CVar值、画质、描边闪烁及性能改善由用户手动验收；未改Content、Stencil或Gameplay。

## 模型鼠标查询补充（2026-10-20）

WorldItem.Mesh 的运行时碰撞现在是 QueryOnly / Visibility Block，其余通道 Ignore，替代此前 NoCollision。用于覆盖根部拾取球以外的锤头/剑尖；不启用物理或导航。鼠标复杂查询沿用模型复杂碰撞数据，导入模型若设置 Use Simple Collision As Complex 则不能保证逐三角形命中，需用户在编辑器确认。详见 [LootAndPickup](LootAndPickup.md)。

渲染排查：2026-10-20 Saved/Logs/Umbra.log 已记录启动加载 AA=4、SecondaryScreenPercentage.GameViewport=100，并于07:56 UTC查询确认 LastSetBy=ProjectSetting。因此两项持久化有效，不能据画面问题认定配置未加载。主渲染比例/PIE编辑器覆盖及实际画质仍待现场核验，本轮没有再次改渲染配置。

## 玩家死亡配置（2026-10-27）

玩家蓝图 Death Animation 与 AudioEvents 的 Death 映射、配置脚本和覆盖顺序见 [PlayerDeath](PlayerDeath.md)。新增反射属性后需要关闭编辑器完整构建；资产由匹配版本编辑器脚本保存。

## 六档掉落光效（2026-11-04）

BP_WorldItem → World Item|VFX 配置 LootVFXStyles 和 LootVFXColorParameters；系统顺序对应普通/魔法/稀有/史诗/传说/独特，末两档交换原包金/红色，保持各档形态。完整参数来源、优先级、第三方来源及验收见 [LootVFX](LootVFX.md)。

## 开局六品质测试器（2026-11-04）

L_Prototype 中选中 `Six Rarity Startup - Random Test Loot`，Loot Test → Enabled 可开关；Source Level默认10，Spacing默认150cm，位置/旋转决定排列位置。每次进入游戏重抽各品质一件。详细模板来源、覆盖顺序及调参边界见 [SixRarityStartup](SixRarityStartup.md)。
# 2026-11-06 锻造石配置覆盖

锻造石/失色锻造石改为按等级固定品质，旧的材料随机品质说明已失效。等级映射、Definition/Profile覆盖顺序、19种展示、关闭/恢复入口及复验步骤见 [锻造石固定品质与开局展示](StoneGradesAndStartup.md)。

## Greystone 技能配置（2026-11-06）

2026-11-12原生路线基础：已导入匹配引擎自带`Templates/TemplateResources/High/Characters/Content`到`/Game/Characters`（编辑器LoadPackage/SavePackage，非文件系统搬移；禁止覆盖原有资源）。Manny/Quinn Simple共用`SK_Mannequin`，97段原生动画包含运动/攻击/枪械等，并非97个法术。来源为UE5.8.2模板内容，沿用其适用条款，不来自第三方下载；`/Game/SkillLab/Fixtures`的两个Niagara分别来自引擎FountainLightweight和SimpleExplosion，资产metadata记录来源，仅供技术测试。

后续可玩入口为`/Game/SkillLab/Maps/L_MannySkillLab`，地图级GameMode Override选择BP_MannyLabMode；项目默认地图/GameMode与正式Greystone不变。BP_MannyLab以原生PlayerCharacter为父类，不继承Greystone武器/动画图；网格相对位置(0,0,-90)cm、旋转Pitch0/Yaw-90/Roll0。ABP继承UUmbraLocomotionAnimInstance，bMoving阈值5cm/s，动画资源在图中配置；UpperBody Slot在这里输出全身姿态。DA_MannyArcBolt参数覆盖类默认值，测试PlayerState的DebugInitialAttributes配置回复与移动速度；技能全局冷却开关仍优先。具体键位、共享标签限制和PIE步骤见[路线图](SkillImportRoadmap.md)。

技能DA四阶段新增`ActiveNiagara/StrikeNiagara/ProjectileNiagara/ImpactNiagara`，与同阶段Cascade互斥，原资产默认空。施法与释放复用既有offset/scale/socket配置；飞行绑定弹体、命中采用实际碰撞法线。施法循环取消时销毁，飞行命中/销毁立即停止；单次释放/命中必须选择能够自行结束的系统。正式角色与辉石魔砾表现没有切换；脚本、用户待办和验证入口见[原生路线分工](SkillImportRoadmap.md)。

辉石魔砾音效更新（2026-11-07）：正式DA的StrikeSound/ProjectileSound/ImpactSound已指向原版发射、飞行循环、三变体命中Cue，CastSound为空以移除旧合成音。源增益在SoundWave.Volume，播放端乘数1；空间衰减在 `/Game/Skills/GlintstonePebble/ATT_Pebble`，400cm内半径＋2400cm衰减距离为本项目配置。导入脚本会覆盖这些设置，bootstrap会保留原声引用。详见 [原音频来源及验证](GlintstonePebbleImport.md)。原FXR视觉仍未还原。后续FXR审计确认523001无可见appearance，DA.StrikeEffect已清空，bootstrap同样不再接入自制释放闪光；其余旧粒子仍是待替换近似版，法阵510010尚未接入。

`/Game/Skills/Greystone/DA_*` 是新增四种技能的参数源；技能栏第3–6格对应主键区1–4。蒙太奇使用当前 AnimBP 的 UpperBody Slot，复苏使用独立限高下砸副本 `A_StoneRecovery_Slam`，根骨骼可见高度压缩到220cm，不能直接换回具有约41米根位移的源 Ultimate。`DefaultEngine.ini` 中 `umbra.Skills.IgnoreCooldowns=1` 暂时关闭技能CD；控制台设为0恢复DA原值。冷却UI使用 `Img_Cooldown` 的顺时针动态材质，开启CD后可见。Definition、PlayerState槽位、IMC输入、WBP预览与第三方图标来源的完整对应见 [Greystone 技能指南](GreystoneSkills.md)。脚本为显式配置入口，会重写四个新 DA 的原型数值；人工调参后不要无意重跑。

## 2026-11-12 Greystone 技能图标配置

当前六项技能图标由各 Definition.Icon 提供，统一指向 `/Game/Asset/Icons/flat_skills_icons_color/warrior`；Designer 的 PreviewIcon 只作预览。辉石魔砾已从 PlayerState 授予、玩家输入及 IMC 中停用，源素材保留。图标映射、可重复迁移入口、旧引导脚本的覆盖注意事项及动画素材约束见 [Greystone 方向与素材](GreystoneDirection.md)。Combat HUD 属性区本轮只提供图标推荐，未替换或导入外部资产。

## Greystone 原生六技能配置（2026-11-12）

当前入口见 [GreystoneNativeKit](GreystoneNativeKit.md)：主键区1–6，顺序为破阵斩、剑刃风暴、跃击震地、坚盾防御、凤凰俯冲、战意。取代早前Q/E与彩色图标映射，原资产保留。`Scripts/configure_greystone_native_kit.py` 是当前显式配置入口；无色图标来自现有Icons包。战意持续时间与暴击率增量由DA_BattleFocus覆盖C++默认，通过GAS应用并在死亡清理；完整参数、覆盖边界与动画备用素材登记见专项文档。

## 敌人卡与角色/技能整窗切页（2026-11-12）

`WBP_CombatHUD.EnemyTargetPanel` 位于左上角，身份配置位于敌人BP的UI|Identity；健康信息只读GAS。`WBP_CharacterMenu.MainPageSwitcher` 包含原三栏角色页和空白技能页，顶部居中两个按钮切换整窗。素材来源、迁移入口、头像回退及静态显示等级边界见 [UI扩展配置](UIExpansion.md)。八项属性图标本轮仅提供下载推荐，未导入/替换。

## Greystone 技能音效配置

见 [GreystoneAudio](GreystoneAudio.md)。执行 `Scripts/configure_greystone_audio.py` 需在匹配版本 UE Editor 中；素材仅引用，配置保存在六个 Skill DA、`/Game/Skills/Greystone/Audio` 与默认音频库。缺少的循环/岩石/地面重击等素材留空。全量 native kit 配置之后再次运行音频配置。禁止把缺少音效的字段直接填入无限循环声音而不使用 ActiveSound 生命周期入口。

## 斩切波编辑入口

1技能仍引用DA_BreachSlash以保留技能栏链接，显示斩切波，蒙太奇为AM_SlashWave。调整和配置源见[斩切波](SlashWave.md)。不要重跑历史native kit配置覆盖手动打磨；已增加保护。

## 技能2引导编辑入口

`DA_SwordStorm` 开启 ChannelWhileHeld，引用 `AM_SwordStorm_Channel`（Loop段自连接）；玩家动画类为 `ABP_GreystoneMobileStorm`，最终 DefaultSlot 保留全身旋转。具体动画来源、参数单位、覆盖顺序和手工调校见 [SwordStormChannel](SwordStormChannel.md)。`configure_mobile_sword_storm.py` 只迁移技能2，保存前必须关闭占用同一资产的编辑器；已有旋转动画会保留人工修改。

技能2后续纠正：当前玩家动画类恢复Greystone_AnimBlueprint，蒙太奇使用Ability_E与UpperBody槽；上文ABP_GreystoneMobileStorm/DefaultSlot方案已停用。入口及验证见 [SwordStormChannel](SwordStormChannel.md)。

## 2026-11-13 跃击目标选择编辑入口

第8槽测试使用`/Game/Skills/TargetingPrototype/DA_TargetLeap`。LeapDistance控制最大选点距离，Radius同时控制小圈与伤害半径，CV_TargetLeap控制路径，M_TargetCircle控制颜色与线宽；ResourceCost必须为0。配置脚本会覆盖初值，人工调参后不要重跑。完整参数单位、覆盖顺序及PIE操作见[技能目标选择](SkillTargeting.md)。

斩切波前摇可在DA_BreachSlash的Timing/Windup分类调整；WindupDuration控制实际准备时长，PlayRate控制其后的挥剑速度。StrikeTime仍是源动画时刻。具体当前值、公式和限制见[SlashWave](SlashWave.md)。

### 方向型原型参数入口

`/Game/Skills/TargetingPrototype/DA_TargetSector`调整Radius/ArcDegrees；`DA_TargetWave`调整TargetLineLength/TargetLineHalfWidth/TargetWaveSpeed。M_TargetDirection由同一组参数驱动。9键/0键进入瞄准，左右键确认/取消；资源消耗为0。现有六技能及第8槽跃击不迁移。配置脚本、单位、覆盖顺序与手测步骤见[技能目标选择](SkillTargeting.md)。

技能2特效当前分为P_SwordStorm_Channel与P_SwordStorm_HitSparks，均在/Game/Skills/Greystone/FX；前者去除Sparks层且无限循环，后者仅火星层，实际扣血时在受击者位置生成。调校时分别使用ActiveEffectScale/Offset与EffectScale/Offset；SyncStormToAnimation开启时PulseInterval不再决定伤害频率，改PlayRate可同步动画和持续粒子速度。详见 [SwordStormChannel](SwordStormChannel.md)。

### 2026-11-15 实际技能瞄准与跃击高度

实际DA_BreachSlash/DA_LeapSlam分别接入方向/落点预览。斩切波TargetLineLength/TargetLineHalfWidth是定向模式的唯一范围参数；ProjectileHalfWidth仅用于旧立即释放路径，定向寿命由Length/InitialSpeed决定。跃击启用bDistanceScaledLeap后，TargetLeapMinHeight与LeapHeight决定近远弧顶，原TargetLeapCurve的Z高度不再参与；关闭该开关才使用原曲线。跃击EffectOffset为0，表现输入已是实际地面命中点，不再添加旧的-90cm补偿。DA覆盖C++默认，配置脚本会重写初值；完整单位、调参入口和验证见[技能目标选择](SkillTargeting.md)。

## 2026-11-15 外部特效包

魔法弹道、Coloso Trail/Sprite/Mesh、大型法术包已通过匹配编辑器迁入原路径；启用NiagaraFluids与XRBase。目录、阶段配置边界、来源与已知兼容问题见[外部特效导入](ExternalVFXImport.md)。已有646个技能图标保留，不重复覆盖。

技能2当前为开关式环绕剑：DA_SwordStorm的Orbit参数、AM_SwordStorm_Summon的一次起手、SM_Greystone_OrbitSword的当前武器模型。配置脚本configure_orbit_sword.py，验证smoke_orbit_sword.py，早期旋风配置脚本不应再执行。见 [SwordStormChannel](SwordStormChannel.md) 的2026-11-15章节。

### 2026-11-15 斩切波飞行特效

DA_BreachSlash直接引用已导入`/Game/Asset/ProjectileHitVFX/NS/NS_SonicBlade`，移除旧平面表现引用；色彩仍为原素材蓝白辉光。参数入口及替换边界见[SlashWave](SlashWave.md)末节，供应商资产保留。

### 跃击防普攻打断

此规则由C++按Execution=LeapSlam启用，无需重跑资产配置。保护覆盖前摇到收招结束；本地/服务器普攻意图被忽略，临时State.SuperArmor阻止普通受击硬直，伤害照常。死亡、眩晕及主动移动中断保留。测试入口与边界见[技能目标选择](SkillTargeting.md)。

### 技能5上指消失与高空下落

DA_StoneRecovery的Recovery|Sky为调参入口，专用A_StoneRecovery_Sky和AM_StoneRecovery_Sky保留原生动作，物理位移由C++驱动。上升阶段引用已有Coloso金白光束，落地沿用Greystone原震地及吼声，资源0。时序、单位、配置覆盖与测试见[SkyRecovery](SkyRecovery.md)。

特效演示入口更新：20张序列演示地图已开启AutoPlay，打开后点击播放/模拟启动。Coloso循环、大型法术单次，保留源设置。入口及例外见[外部特效导入](ExternalVFXImport.md#2026-11-15-演示关卡自动播放)。

## 2026-11-15 Fantasy 与 Teleportation 导入

新增/Game/Asset/FANVFXCollection2（89个Cascade粒子）与/Game/Asset/TeleportationFX（24个Niagara），共493个资产。原包目录修复、跳过的坏文件、来源及预览入口见[导入说明](FantasyTeleportImport.md)。仅导入素材，正式技能引用不变。

### 2026-11-16 技能5传送素材

配置脚本已使用BP_Teleport_4实际引用的Ability_Ultimate、NS_Teleport_Start/End、17槽M_Metal及原时间轴曲线。CV_RecoveryTeleport、RecoveryTeleportMaterials/Color、RecoveryAscendStartTime位于DA_StoneRecovery；修改前备份，供应商蓝图不修改。吼声从25米最高点开始一次播放。原包来源及骨架兼容处理见[SkyRecovery](SkyRecovery.md)。

### 技能5红焰选择纠正

configure_sky_recovery.py现在从Overview关卡唯一BP_Teleport_4标签实例读取Niagara、End_Teleport及Scale_Niagara，得到NS_Teleport_Start_10/End_10；RecoveryTeleportMaterials留空以保持原皮肤。此前类默认材质/特效说明属于历史实现。当前设置见[SkyRecovery](SkyRecovery.md)。

### 环绕剑拖尾配置（2026-11-16）
Scripts/configure_orbit_trail.py通过UE编辑器复制原厂OnlyWind到/Game/Skills/Greystone/FX/P_OrbitSword_OnlyWind，并保存剑模型的TrailRoot/TrailTip Socket；目标Lifetime=0.15秒，循环=0、世界空间，停用不杀死已有粒子。DA_SwordStorm.OrbitTrail覆盖空C++默认，OrbitTrailCleanupDelay默认为0.3秒并由DA覆盖；运行时清理延迟最低0.2秒。手动增大粒子寿命必须同步增大清理延迟。脚本重跑覆盖这些调校，原厂资源不改。当前保存/实测状态见[SwordStormChannel](SwordStormChannel.md)。

第三方资产统一目录及当前VFX入口见 [特效资产目录整理](VFXAssetOrganization.md)。新导入默认使用 Content/Asset/<PackName>。

新增AOE与野蛮人VFX来源、目录和演示入口见 [AOE与Barbarian导入记录](AoeBarbarianImport.md)。

### 白色瞄准指示器（2026-11-16）

UE内运行Scripts/style_aim_indicators.py可重建两个共享指示器材质，运行前自动备份；不要运行旧初始化脚本来调色，以免覆盖技能配置。参数默认值、组件覆盖顺序和验收入口见[SkillTargeting](SkillTargeting.md#2026-11-16-白色瞄准预览)。本轮不引入外部资源或新许可证依赖。

### 环绕剑独立持续时间（2026-11-16）
DA_SwordStorm.OrbitDuration覆盖C++默认10秒，从剑出现时开始，有限且>=0.1秒。Scripts/configure_orbit_duration.py通过UE保存此参数；完整configure_orbit_sword.py同样设置10秒。召唤蒙太奇结束后允许其他技能；冷却仍在施放时开始。到期或按2提前收回均使用既有自然拖尾清理。

### 技能3地裂配置（2026-11-16）

DA_LeapSlam的Presentation：StrikeVisualClass=`/Game/Asset/Barbar/Blueprints/BP_BarBar_Skill_GroundCrack`；StrikeGroundSocket=`FX_Sword_Top`；StrikeVisualLifetime=8秒；EffectOffset=零；StrikeEffect/StrikeNiagara=None。DA覆盖C++默认值，运行时应用DA的EffectScale。通过UE编辑器或Scripts/configure_leap_groundcrack.py保存，禁止直接编辑二进制。Barbar素材使用现有导入资源，供应商蓝图及内部引用不变；来源记录见AoeBarbarianImport.md。释放前预览仍启用，旧落地黄色圈停用。地裂延伸是视觉效果，不扩展圆形伤害范围。

### 斩切波 Blueprint 表现配置（2026-11-16）

DA_BreachSlash 的 Projectile/Visual 优先使用 ProjectileVisualClass（BP_SlashWave_BarBar，继承 BP_BarBar_Projectile），与 Niagara/Cascade/Mesh 飞行引用互斥。ProjectileVisualRotation=(Pitch=0,Yaw=0,Roll=90)，ProjectileVisualReferenceWidth=500 cm；目标半宽 135 cm，因此缩放 0.54。修改 TargetLineHalfWidth 自动改变表现宽度；参考宽度用于视觉标定。供应商粒子含烟雾/火星，扩散边缘不是伤害边界。原包不改动。原生类关闭表现 Actor 的独立移动与碰撞，负责销毁。详细配置、验证及脚本见 [SlashWave](SlashWave.md)。

2026-11-16 更新：BP_SlashWave_BarBar 的 Projectile 指向 `/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly`，该系统是原 PS_Projectile_Ground 的项目副本，仅 Projectile 发射器启用。需要调整弧形本体可打开此 Niagara；不要改供应商原系统。水平旋转、参考宽度和指示器宽度入口不变。详见 [SlashWave](SlashWave.md)。

### 技能5RockSmash

DA_StoneRecovery的StrikeVisualClass已改为Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash，StrikeGroundSocket=None，Offset=0，Scale=1，Lifetime=8秒；旧StrikeNiagara/StrikeEffect清空。吼声随RecoveryAscendStartTime（当前0.8动画秒）在准备起飞时触发。只更新落地表现使用configure_recovery_rock_smash.py；详见[SkyRecovery](SkyRecovery.md)。

### 持续刀风的初始颜色与LOD（2026-11-16）
P_OrbitSword_OnlyWind的Initial Color=(2,1.733333,1.6)、Initial Alpha=1使用常量，ColorScaleOverLife负责0.15秒粒子寿命内淡出；所有LOD启用。ConfigureOrbitTrail/configure_orbit_trail.py重跑会恢复这些值。原厂随EmitterTime在0.5秒归零的Initial Color/Alpha不适合持续环绕。参见[SwordStormChannel](SwordStormChannel.md)。

Slash Trail Elemental目录、来源及兼容性处理见 [导入记录](SlashElementalImport.md)。

2026-11-16 补充：NS_SlashWave_ArcOnly 当前保留弧形、前后火星及 Trail_Small_Ground 共 4 个发射器；文件名沿用，黑烟/熔岩仍禁用。弧形局部对称轴修正配置在 Projectile → Mesh Renderer → Meshes：Pitch=-11.5、Pivot Offset Z=-4.26（Simulation）；整体水平由技能 DA 的 Roll=90 保持。详见 [SlashWave](SlashWave.md)。

### 技能5化粒参数

configure_recovery_dissolve.py创建FX/M_RecoveryFireDissolve副本，源M_Metal及供应商Niagara不修改。DA：RecoveryMaterialStartTime=0.9，Vanish=2.05，HiddenDuration=0.4，Color取Overview实例(155,0,0)。材质的暗底0.015和余烬遮罩系数1.8在项目副本中配置；原噪声/位移/发光曲线保留。详见[SkyRecovery](SkyRecovery.md)。

### 下砸复合指示器（2026-11-16）

实际DA_LeapSlam启用Leap|Impact.bLeapGroundCrack，并引用/Game/Skills/TargetingPrototype/M_TargetGroundCrack。Radius=150cm、LeapCrackLength=900cm、LeapCrackHalfWidth=128cm、LeapContactOffset=(206,32,0)cm；DA值覆盖C++默认值，运行时预览MID再读取DA，命中直接读取同一DA。矩形长度从熔岩坑中心开始，交集不重复伤害。TargetIndicatorMaterial仍用于最大跳跃圈，LeapImpactIndicatorMaterial仅替换落点预览。EffectScale=1与EffectOffset=0保持标定关系；换动画/缩放后应重标剑身接触偏移和范围。Scripts/configure_groundcrack_shape.py是可重复配置入口，覆盖上述字段并通过UE保存，旧DA和材质按时间备份；其他配置脚本不替代这组复合范围配置。第三方Barbar资产不修改。

### 技能2红色附魔调校（2026-11-16）
DA_SwordStorm的OrbitTrailNiagara/OrbitSwordNiagara/OrbitSwordOverlay指定项目副本；OrbitEnchantColor覆盖Niagara User.Color，材质发光颜色在MI_OrbitSword_RedEnchant.Color调整。TrailRoot/TrailTip决定有效刀刃长度，覆盖原厂User.Trail Width与User.SwordLength默认值。Niagara选用时不播放旧Cascade。Scripts/configure_orbit_elemental.py用于重建本轮红色基础配置，会覆盖相关参数，修改前保留人工调校记录。完整生命周期见[SwordStormChannel](SwordStormChannel.md)。

2026-11-16：斩切波当前速度1264.8648 cm/s，在收尾混出开始时抵达900 cm；Trail_Small_Ground的Ribbon Width=270 cm。修改指示器宽度或动画时序后，使用Scripts/configure_wave_speed_trail.py重算DA速度/寿命及项目Niagara世界空间拖尾宽度。详见[SlashWave](SlashWave.md)。

2026-11-16 颜色/对齐更新：斩切波使用 MI_SlashWave_Arc（Depthfade=15）及 MI_SlashWave_Trail（TrailColorGain=1、TrailOpacity=0.45）。拖尾取消原出生偏移和噪声；Custom Facing 通过 User.WaveTrailNormal 局部Y补偿表现Actor Roll=90。所有改动仅在项目副本，详见[SlashWave](SlashWave.md)。

### 技能2人工调校统一至DA（2026-11-16）
入口DA_SwordStorm → Storm|Orbit|Tuning：OrbitSwordGlowColor/Intensity、OrbitFlameSizeScale、OrbitTrailColor/Width/Lifetime。宽度单位cm、寿命单位s，宽度不再受Socket剑长覆盖。DA在召唤时覆盖Niagara用户参数；Overlay使用每把剑的MID。尾迹清理自动取配置延迟与寿命+0.1秒的较大值。修改后重新召唤生效，详细默认值及脚本覆盖边界见[SwordStormChannel](SwordStormChannel.md)。

Stylized Slashes Vol.1的来源、入口与验证见 [导入记录](StylizedSlashesImport.md)。

环绕剑 Niagara 拖尾应保持 Local Space、InitializeParticle Direct Set Position → User.OrbitBladePosition、Ribbon Facing Vector → User.OrbitBladeFacing。组件坐标由角色圆心驱动且旋转固定，不能重新挂成跟随剑旋转的局部坐标；美术仍只需调整 DA_SwordStorm 的 Storm|Orbit|Tuning。修复绑定可运行 Scripts/configure_orbit_local.py（不重设 DA）。

技能1当前剑气改为 NS_EzrealSlash02 的项目副本；速度入口为 DA_BreachSlash → Projectile → Projectile Initial Speed / Projectile Max Speed，两值需一致，单位cm/s。现值约1265，900cm约飞行0.712秒。配置覆盖顺序与原资源适配见 [SlashWave](SlashWave.md) 的 EzrealSlash02 条目。

### 技能6战意调参

战意表现参数统一在 DA_BattleFocus 的 Focus|Visual 中。配置脚本仅写表现字段；材质与 Niagara 使用已有素材的项目副本。原角色材质不改，剑身光层使用骨骼空间提取的独立几何。配置入口、单位、默认值及来源见 [BattleFocus](BattleFocus.md)。

技能6现已增加随剑身运动的红色刀光，实际几何端点和0.14秒粒子寿命在 DA_BattleFocus → Focus|Trail 配置。独立增量脚本与坐标说明见 [BattleFocus](BattleFocus.md)。

### 技能3 RockSmash配置（2026-11-16，覆盖旧地裂方案）

DA_LeapSlam：bLeapRockSmash=true，bLeapGroundCrack=false，Radius=500cm，ArcDegrees=360；StrikeVisualClass=/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash，StrikeEffect/StrikeNiagara=None，EffectScale=1，EffectOffset=0，Lifetime=8秒，LeapContactOffset=(206,32,0)。TargetIndicatorMaterial=M_TargetCircle，旧LeapImpactIndicatorMaterial仅在地裂模式生效。DA覆盖C++默认，预览MID与实际ContainsTarget均读取Radius；轮廓为圆形而非长条。配置脚本Scripts/configure_leap_rock_smash.py只修改技能3，保留技能5及原供应商蓝图。换动画需重新标定剑身偏移，改VFX缩放需同步校准Radius。

### 技能5重型熔岩砸地

落地视觉DA引用改为BP_Barbar_Skill_LavaImpactHeavy，沿用StrikeVisualClass的本地无碰撞Actor及8秒生命周期；原蓝图1.5秒二段爆发仅属表现，不新增伤害。见[SkyRecovery](SkyRecovery.md)。

技能1现启用 DA_BreachSlash → Targeting → Quick Cast：按1锁定鼠标方向直接开始施放，无指示器/左键确认；Target Line Length=1500 cm，保留用户当前速度1500 cm/s。前摇与发波帧保留，飞行约1秒。Quick Cast默认false，其他技能原有确认方式不变；配置与验证见 [SlashWave](SlashWave.md) 最新条目。

技能6可移动施放使用 A_BattleFocus_Mobile（Cast项目副本，关闭根运动、锁根）与 AM_BattleFocus 的 UpperBody 插槽；保持 DA 原有生效时刻和播放倍率。专用配置脚本及验证入口见 [BattleFocus](BattleFocus.md)。

Battle Sound Library音频分类、Unity转换边界及源WAV问题见 [导入记录](BattleSoundImport.md)。

技能1移动施放与节奏入口均在 DA_BreachSlash：Animation → Cast While Moving=true；Play Rate=0.8；Timing → Windup → Windup Duration=0.5s；Projectile Initial/Max Speed=1800cm/s。发波姿态不变，实际发波延迟0.59375s；1500cm飞行0.8333s。详见 [SlashWave](SlashWave.md) 最新条目。

### 六技能 BattleSoundLibrary 音频
音效源、DA字段、增益优先级、生成/导入脚本和生命周期见 [BattleSkillAudio](BattleSkillAudio.md)。仅通过UE保存音频资产，供应商原库不修改。

技能1施放减速：DA_BreachSlash → Animation → Mobile Cast Move Speed Multiplier=0.7（1取消减速），走GAS MoveSpeed并在施放结束/中断时移除。移动施放方向步态使用项目BS_Greystone_CastMovement，源自动画包四向Jog；普通移动保留原动画。方向/实际速度在AnimBlueprint EventGraph缓存后驱动LocoPose局部替换，保留上身挥剑及LegIK，细节见 [SlashWave](SlashWave.md) 最新条目。

### 2026-11-17 普攻、技能命中与脚步调音
当前配置入口、音量层级、角色FootContactSteps开关和技能4/6语音见 [AudioRefinement](AudioRefinement.md)。此页早期手工补全脚步Notify方案对已启用接地检测的玩家不再适用。

2026-11-17 剑击音效过滤补正：通用 Hit 改为剑类武器限定，未知 SkillHit 不再使用剑击兜底；伤害上下文只允许明确普攻继承攻击者武器，不能继承受害者武器。Greystone 自带剑默认分类在 BP AudioEvents 配置，装备定义优先。详见 [AudioRefinement](AudioRefinement.md)。

2026-11-17 命中/暴击最终配置由 configure_damage_audio.py 写入，重建时在 configure_audio_refinement.py 之后执行。剑击音量1.1；专用衰减内圈1200cm、外段1800cm；派生SoundWave RetainOnLoad，匹配规则仍限定剑类。详情及原始素材来源见 [AudioRefinement](AudioRefinement.md)。

2026-11-18 总音效增益统一由 DefaultEngine.ini → Engine.AudioSettings.DefaultBaseSoundMix → SM_UmbraMaster 控制：Master及子类2倍（+6dB）。单音效与技能自身音量保持原值。详见 [AudioRefinement](AudioRefinement.md)。

技能1弹道预测入口：DA_BreachSlash → Targeting → Show Projectile Prediction=true，沿用Target Indicator Material。该开关不更改Quick Cast；浅蓝待施放，淡金色前摇锁向并跟随当前角色位置，发波/冷却时隐藏。当前场景墙体/首敌截断与原生剑气盒体/中心规则一致，详见[SlashWave](SlashWave.md)最新条目。

### 2026-11-18 技能3指示器与特效外沿对齐

当前DA_LeapSlam.Radius=590cm（覆盖此前500cm）。使用Scripts/calibrate_leap_rock_smash.py按RockSmash外圈地面贴花中心距离与半宽读取实际配置，计入统一EffectScale后向上取整10cm；只保存Radius并备份DA。configure_leap_rock_smash.py默认值同步590。DA仍是运行时唯一来源，预览和伤害一致，LeapContactOffset不变。镜头和青色叠图只属于preview_rock_smash_fit.py的临时PIE验收，不进入正式玩法。

## 技能5飞升后选点（2026-11-18）

调整入口为/Game/Skills/Greystone/DA_StoneRecovery：Recovery|Sky的Recovery Aim After Ascent=true；TargetIndicatorMaterial=M_TargetCircle，Radius=实际圆形伤害半径（cm），ResourceCost=0。C++默认关闭，DA覆盖开启；LeapDistance、TargetMaxHeightDifference不限制该模式。RecoveryHiddenDuration后进入等待，无自动落下计时；确认后RecoverySkyHeight相对选定地面计高，RecoveryFallDuration控制下落游戏秒数。右键/Esc取消回起点，取消不返还冷却。增量配置脚本Scripts/configure_recovery_targeting.py；详细流程及当前验证入口见[SkyRecovery](SkyRecovery.md)。

技能1移动施放朝向现为持续面向激活时选定的理论终点（世界坐标），不再冻结Yaw；预测和发波方向同步指向该点，发射后不追踪。射程仍从实际发波位置计算，详见[SlashWave](SlashWave.md)最新条目。无需重存技能资产。

技能5吼声更新（2026-11-18）：启用Recovery Aim After Ascent时，ResolveVoice只在接受落点后的RecoveryPhase=2播放，RecoveryAscendStartTime仅控制飞升视觉。音量/资源/衰减仍以DA_StoneRecovery的SkillVoiceVolume、ResolveVoice、SkillAttenuation为准。取消选点不发声，落地不重播；具体流程见[SkyRecovery](SkyRecovery.md)。

### 技能3平面结构材质（2026-11-18）

DA_LeapSlam.LeapImpactIndicatorMaterial=/Game/Skills/TargetingPrototype/M_TargetRockSmash；TargetIndicatorMaterial仍是M_TargetCircle，用于跳跃最大距离圈。configure_rock_smash_plan.py读取RockSmash实际蓝图布局生成中央坑/三道裂痕/11块岩石轮廓，备份后保存项目材质与DA引用。WorldRadius与PresentationScale在运行时分别由DA.Radius和EffectScale.X覆盖，ShapeOrigin/ShapeForward每帧由预览传入；更换动画不影响图案结构，改变VFX布局需要重跑生成脚本。Radius仍为590cm，图案内所有间隙也属于整圆命中范围。

技能1当前输入是斩切波普攻模式：DA_BreachSlash → Targeting → Toggle Primary Attack Mode=true；按1开/关，敌人左键走远程普攻，Shift+左键单次定向发波。Enable Auto Attack继续控制是否持续攻击，现有Cooldown Seconds=4保持。指示器仅实际前摇显示；详情和当前验证脚本见[SlashWave](SlashWave.md)最新条目。

2026-11-18 暴击音色最终覆盖为configure_magical_critical.py：Magical Hit完整尾音、固定基础Pitch1，连续暴击的PitchMultiplier来自攻击者AudioComponent，窗口1.5秒/步长0.03/上限1.12；角色BP可覆写。见 [AudioRefinement](AudioRefinement.md)。

### 技能 3 RockSmash 调参
DA_LeapSlam → Leap|RockSmash：RockPitRadius 150、RockCrackHalfWidth 25、RockRingInnerRadius 300（本地 cm）；Radius 590（世界 cm）；RockCrackDelay .1、RockCrackDuration 1（秒）；RockLaunchHorizontal 650、RockLaunchVertical 600（cm/s）。所有阶段共用原 Damage 配置，每阶段单独最多命中一次。第三方 BP 原时序由编辑器读取 Timeline 长度 1 秒并核对 Delay .1；不要仅改 Gameplay 时序而不改 VFX。详见 SkillTargeting.md。

技能2音效（2026-11-18）：DA_SwordStorm.SustainPulseSound 每 OrbitPeriod 触发一次；OrbitLoopSound 由飞剑 Actor 独立维持燃烧循环。OrbitPassVolume=.3、OrbitLoopVolume=.15 乘 SkillSoundVolume=.65，均可在 DA 覆盖。命中由 DA_Audio_Default 的 SkillHit/SwordStorm 行配置。素材署名、派生处理和验证见 [OrbitSwordAudio](OrbitSwordAudio.md)。

技能5两段吼声同步：DA_StoneRecovery.ResolveVoice=SW_Recovery_Roar_Fall、RecoveryLandingVoice=SW_Recovery_Roar_Land；RecoverySkyHeight=4200cm，RecoveryFallDuration=1.43秒。第二段由实际接地后的震地表现触发，本地拥有者语音不受42米垂直距离衰减，其他音效不变。参数、原厂录音来源和重建顺序见[RecoveryRoarSync](RecoveryRoarSync.md)。

技能2调音覆盖（2026-11-18）：DA_SwordStorm 的 OrbitPassVolume=.6、OrbitLoopVolume=.3（分别提高2倍），乘 SkillSoundVolume=.65 得最终 .39/.195。SkillHit/SwordStorm 改用 SC_OrbitSword_Impact_6/37/68，每个 Mixer 将原 SwordOnFlesh 变体和 FireImpact 同时播放，两个输入增益1，库行音量仍 .42。使用 configure_orbit_audio_mix.py 保存；原始完整配置脚本也会自动应用此覆盖。

技能3音效（2026-11-18）：DA_LeapSlam.StrikeSound=SW_RockSmash_Slam；RockCrackSound=SW_RockSmash_Crack；RockBurstSound=SW_RockSmash_Burst。对应当前 RockSmash 蓝图中心砸地0秒、裂缝Delay .1秒、Timeline完成1.1秒。SkillSoundVolume=.65 与既有衰减/并发沿用；不是敌人 SkillHit 替代音。详见 [RockSmashAudio](RockSmashAudio.md)。

### 简化跃击预览与远跳参数
2026-11-18 更新：DA_LeapSlam 的 LeapDistance=900、TargetLeapMinHeight=300、LeapHeight=800（cm），原飞行时长不变。当前参数写入入口为 Scripts/configure_rock_smash_plan.py；配置层级仍为 C++ 默认 → 技能资产覆盖。该脚本同时生成中心高亮圆、低透明度岩石环和三条直矩形裂痕；实际裂痕判定已同步为直矩形。

2026-11-18 暴击提示最新调音：SW_MagicalCritical长0.8秒，尾段0.25秒淡出；DA_Audio_Default Critical.Volume=0.45。此项覆盖此前0.65/2.45秒参数，其他音效及总增益保持不变。详见 [AudioRefinement](AudioRefinement.md)。
# 2026-11-18 护盾生成音效

技能4的 `DA_Guard.CastSound` 配置与第三方 CC BY 4.0 署名要求见 [护盾音效](GuardAudio.md)。新增资产通过 UE 5.8.2 导入，后续全量音频重配可能覆盖本次选择，需再次执行 `Scripts/configure_guard_audio.py`。

## 技能5引力、击倒与岩浆

DA_StoneRecovery → Recovery|Lava控制引力半径、加速度/速度上限、持续时间、燃烧DPS、喷发延迟及垂直速度；C++默认值由DA覆盖，显式重配脚本为Scripts/configure_recovery_lava.py。BP_Enemy_Melee_01的CrowdControl.KnockdownAnimation绑定同骨架Death_B，原DeathMontage保留。原地击飞不提供水平推力参数。详细单位与原特效1.5秒时序约束见 [RecoveryLava](RecoveryLava.md)。


技能5 Rock Cinematic 配置：DA_StoneRecovery.FallSound为1.43秒铺垫，StrikeSound为接地主震响与余音，沿用原音量/衰减。重建脚本与来源见 [Rock Cinematic 接地同步](RockCinematicLanding.md)。

技能5风场音效使用DA_StoneRecovery.CastSound，裁剪长度与RecoveryPullDuration一致；调整规则、素材许可见[风场音效](RecoveryWindAudio.md)。

技能5RecoveryLaunchSound由DA配置，延迟取RecoveryPullDuration（游戏秒），当前1秒；旧VanishSound清空避免重复。许可与生命周期见[腾空音效](RecoveryLaunchAudio.md)。

技能5飞掠声提前量：DA_StoneRecovery.RecoveryLaunchAudioLeadTime=0.25秒，实际延迟=max(0.001,RecoveryPullDuration-LeadTime)，当前0.75秒；允许与风场重叠。

2026-11-18 覆盖前述击倒配置：BP_Enemy_Melee_01的CrowdControl.StaggerAnimation绑定现有ParagonMinions/Down_Minions/Animations/Melee/HitReact_Front（约0.667秒）；不再绑定Death_B。Scripts/configure_recovery_stagger.py仅更新动画及技能描述，不重置技能调参。RecoveryKnockdownDuration保留序列化名称以兼容DA，但编辑器显示Landing Stagger Duration，语义为踉跄控制时长。

DA_StoneRecovery新增RecoveryDescentWhoosh与RecoveryDescentArrivalSound，分别配置下坠逼近和真实落地峰值；共用SkillSoundVolume/Attenuation，不共用并发限制，裁剪规则与ZapSplat署名见[下坠音效](RecoveryDescentAudio.md)。

技能5岩浆音频入口：DA_StoneRecovery → Recovery|Lava|Audio；持续声/喷发声、独立音量倍率、0.35秒淡出、Niagara组件名由DA覆盖C++默认值。资源来源、导入脚本和时序契约见[RecoveryLavaAudio](RecoveryLavaAudio.md)。

技能6火焰音效（2026-11-18）：DA_BattleFocus → Focus|Audio 由 Scripts/configure_battle_focus_audio.py 增量保存，复用技能2素材；循环最终音量0.195，命中0.42。只叠加战意期间剑类普攻真实命中的火焰层，现有音效不覆盖。参数与生命周期见 [BattleFocus](BattleFocus.md)。

燃烧状态UI（2026-11-18）：技能DA的Status.BurningDuration控制状态秒数，0禁用，2/5/6三项配置3秒；敌人面板BurningIcon及原Buffs行负责表现。配置来源、触发边界及WBP控件契约见[燃烧状态UI](BurningStatusUI.md)。

角色状态提示（2026-11-18）：WBP_PlayerHUDGroup的SizeBox_33内使用独立Canvas槽承载WBP_PlayerStatusBar，位置/尺寸由WBP控制；RageIcon默认Fantasy GUI 4狮首徽章，状态读取实际战意GE。来源、间距和覆盖规则见[角色状态UI](PlayerStatusUI.md)。

战士技能栏（2026-11-18）：六个正式技能的FrameTexture在WBP_SkillBar实例上统一为/Game/Asset/fantasy_gui_4/textures/quality/fg4_slotRed，运行时写入ContentBorder。第七空槽及后三个测试槽已从控件树移除；PlayerState授予表只留六项，IA_Skill8/9/10从正式角色和IMC_Default解绑。入口Scripts/configure_warrior_skill_bar.py，详见[原生六技能](GreystoneNativeKit.md)。

## 新伤害面板可选接入（2026-11-22）

配置入口及覆盖顺序见[DamageDesignMigration](DamageDesignMigration.md)。新武器必须显式开启Damage.bUseMultiplicativeScaling，提供ScalingRules和四项CombatGrades，并清空旧通道Scaling；未配置K/曲线不会隐式套用测试数据。旧资产不自动迁移。副手贡献由Equipment.OffhandWeaponContribution全局配置，默认-1表示尚未定案；无点伤盾牌不需要此值即可装备。门槛仍排除本装备自身GE来判断，统一H取最不足属性比例；原防具门槛惩罚不变。空手使用既有可配置UnarmedProfile。

暂未改造Tooltip等级/补正说明展示，请勿将旧Tooltip显示等级当作新CombatGrades。新旧模式并存仅为可控迁移，现役资产仍待参数设计与编辑器验证。

### 学派参考配置（2026-11-22）

Equipment.SchoolRules可选引用UUmbraSchoolRules；空引用表示未启用判定。参考表按实例AffixTierId+SelectedTier+元素+是否抗性唯一匹配，增伤使用比例、抗性使用点数。固定词条暂不参与。ReadSchool为只读接口，尚未接入技能伤害/特效；规则与用户决策见[DamageDesignMigration](DamageDesignMigration.md)。

## 技能直伤配置入口（2026-11-22）

四个伤害技能可显式开启Definition.bUseLevelDamage；BaseHitDamage配置逐级Minimum/Maximum/PowerCoefficient（AD），EnchantmentDamage[元素]配置相同字段（AP）及可选HitEffect。全部按每目标每段命中计量。FScalableFloat可使用CurveTable，正式曲线尚未制作，默认基础-1会拒绝启用；不要将测试90/.8、35/.6当作正式默认值。

施放时按AbilitySpec输入标签读取装备槽学派并以AbilitySpec.Level解析基础参数，快照传给延迟命中Actor；命中时分别采样本体/附魔并读取最终GAS AD/AP。未选中学派不生成附魔，选中学派却没有合法公式会在扣费前拒绝施放。护盾/战意不允许开启；熔岩DOT保持独立路径。Damage.Typed.Rules和bCanCritical保留为结算配置，新直伤强制ExplicitChannels和A/X桶，旧WeaponMultiplier/Channels不再参与。

HitEffect通过与伤害相同的快照选取并由ASC多播；旧飞行/轨迹/环绕剑视觉不自动迁移。新模式仅代码/测试接入，现役资产尚未保存切换。验证与边界见[DamageDesignMigration](DamageDesignMigration.md)。

### 2026-11-22 KR配置
分类型攻击的Typed.Rules指定UUmbraDamageRules；空指针使用CDO。DefenseK编辑器显示KR，要求有限正数；DefenseKByLevel（防守方等级曲线）优先于标量。暂沿用100过渡，正式数值未定。新防御为Q=max(0,护甲或魔抗+当前类型抗性)，R=KR/(KR+Q)，旧类型减伤上限不再生效。基础抗性沿用现有GAS初始化与装备加成，不另外叠加基础表。验收见[迁移记录](DamageDesignMigration.md)。

### 持续附魔配置（2026-11-22）
技能EnchantmentDamage[元素].Delivery=Periodic时，Minimum/Maximum/PowerCoefficient表示整份DOT，Duration/Interval为秒，均按AbilitySpec.Level解析并随施放快照固定。Duration/Interval必须有限正数，比例不超过10000；默认为0未定值，不能直接启用。每次附加固定AP，覆盖旧同来源/技能DOT；尾跳按时间份额。PeriodicAudio配置跳伤实际音效，HitEffect仅用于命中，不是持续状态表现。正式数值/曲线/资源尚未设定。复苏熔岩和辅助技能不使用此配置。

## 基础 RPG 成长配置（2026-11-23）

敌人 Rewards：ExperienceReward=25、GoldMin=3、GoldMax=8；PlayerState.ProgressionComponent：首级100经验、每级需求+50、上限100级。金币模型由 DefaultGame.ini 的 UmbraGoldPickup.CoinMesh 指向项目原创 SM_UmbraCoin；拾取半径180cm。经验条已绑定实时状态，字号14、高22，Vitals容器92，延续原有其他 HUD 布局。完整覆盖顺序、单位、验证及会话边界见 [ProgressionAndGold](ProgressionAndGold.md)。

次要属性配置（2026-11-23）：见 [SecondaryStats](SecondaryStats.md)。11项原型词缀均在 `/Game/Items/Affixes/SecondaryPrototype/`，通过现有装备GE进入GAS；6个现役池已绑定。幸运一击行位于WBP_CombatInfo.UtilityRows，沿用原字体布局；不使用UI模拟概率。技能急速实际验收需关闭既有 `umbra.Skills.IgnoreCooldowns` 调试绕过。未来主动治疗调用ASC.ScaleActiveHealing；幸运奖励订阅OnLuckyHit或Event.Combat.LuckyHit，不额外模拟随机判定。

## Gideon 与铁砧（2026-11-23）

`/Game/Blueprints/Services/BP_GideonMerchant` 与 `BP_InteractiveAnvil` 已放入 L_Prototype。C++ 默认 → BP 资产引用/表现默认 → 场景可编辑参数覆盖；详见 [ServiceInteraction](ServiceInteraction.md)。现有对话、商店与强化 WBP 不改布局，按钮按控件名动态绑定；角色菜单键或 Escape 可关闭服务页面。交易/强化确认仍保持原 UI 的未实现状态。

## 敌人红色边缘高亮（2026-11-23）

`BP_Enemy_Melee_01` 的 `Presentation | Highlight | AttackHighlightMaterial` 指向 `/Game/Blueprints/Enemies/Materials/M_EnemyHover`。材质采用 Additive / Unlit，Fresnel Exponent=3、BaseReflectFraction=0.035 控制透明度，`HighlightColor` 默认线性 RGB=(1.5,0.025,0.01) 控制红色自发光，可通过材质实例调节。配置来源为 C++ 可空引用 → 敌人 BP 默认；未配置时不显示高亮。

`SetAttackHighlighted` 沿用 Controller 悬停/自动攻击目标生命周期，改为 Mesh OverlayMaterial 开关；出生、移开和死亡清理叠加材质，死亡后拒绝重新高亮。正常路径关闭 CustomDepth，避免旧后处理描边叠加；原 stencil 字段及强制 CustomDepth 调试开关保留用于旧诊断，不是正式高亮配置。未更改商人/铁砧金色高亮或掉落物描边。

编辑器配置入口 `Scripts/configure_enemy_highlight.py`，PIE 验证入口 `Scripts/smoke_enemy_highlight.py`；报告/实际截图在 `Saved/EnemyHighlight/`。

### 金币实体配置修订（2026-11-23）

DefaultGame.ini 的 UmbraGoldPickup.CurrencyDefinition → /Game/Items/Currency/DA_Gold。模型选用tevy金币堆LOD1，WorldDropScale约0.299124（14cm宽），WorldDropOffset将最低点置于Actor根，落点高于地面0.5cm。金币数量存背包，不再存ProgressionComponent；经验条仅显示等级/经验。拾取音由DA_Audio_Default.GoldPickup配置，原始模型/许可/转换与音效来源见 [ProgressionAndGold](ProgressionAndGold.md)。旧CoinMesh配置不再使用。

### 六技能树配置（2026-11-23）

WBP_SkillTree 的原生父类为 UmbraSkillTreeView。Designer 可调整 BranchPlaceholderCanvas 中36个节点及30条线，Class Defaults 调整缩放参数；六个实际技能 Definition 来自 BP_UmbraPlayerState.InitialSkillSlots，迁移时写入节点引用。运行时详情观察对应 Definition。迁移脚本一次性重排且备份到 Saved/SixSkillTree，禁止文件系统覆盖回二进制资产。操作、命名契约及调试入口见 [ServiceUI](ServiceUI.md#六技能树修订2026-11-23)。

### 羊皮纸技能分页配置（2026-11-24）

`configure_skill_pages.py` 显式迁移原 WBP_SkillTree；SkillPageRoot 标记阻止重复重排，ParchmentSkillPages 阻止旧六技能迁移回退。SkillPageSwitcher 的六个子页顺序对应 SkillIndex 0..5；每页节点、连线在 Designer 独立编辑。右侧等级/提升预览/条件/技能点为 — 占位；禁止用角色等级或固定陈列值填充真实技能等级。背景 Brush 取自 WBP_AttributeMenu.Image_188，根 Canvas 令纸面铺满原技能页容器，内部 ScaleToFit 保持内容比例。操作及字段说明见 [ServiceUI](ServiceUI.md#羊皮纸独立技能页2026-11-24)。

技能页分区样式更新以 FramedSkillPages 为新幂等标记；纸面局限于设计坐标 (78,183,1020,526)。节点与所有 UI 框使用 Fantasy GUI 4 通用边框，数值的 *Frame/*Fill 和文本可分别编辑。规则/数值仍未接入升级系统，详见 ServiceUI 后续修订条目。

技能页最新迁移标记为 CompactSkillPanels。根 Canvas 约束实际菜单尺寸，内部 Fill 贴合背景边界；纸面仍仅在左分支区域。右侧不再包含预览数值或等级，原 SelectedSkillName/SelectedSkillIcon/SelectedNodeType 为可选绑定。旧 refine_skill_panel_spacing.py 明确拒绝处理新版；详情与操作说明见 ServiceUI“紧凑功能布局”。

最终紧凑技能页使用Class Defaults.LayoutReferenceSize=1695×900作为Designer坐标范围；FitLayout按菜单实际分配尺寸缩放ScreenCanvas，ViewportScale/DesignSize旧容器已移除。更改设计范围时同步修改此配置；子控件继续在Designer调整。旧ScaleBox Fill只填充布局、不缩放内容，因此不再用于最终技能页。

技能页三栏版本使用 Scripts/configure_skill_columns.py 一次迁移。Designer 中编辑 /Game/UI/Skills/WBP_SkillTree 的 LeftColumn/MiddleColumn/RightColumn；正文采用角色 StatValueText 字体的24号设计值。三列外框的运行时尺寸由 FitLayout 控制，避免在这些 Slot 上设置与运行时相冲突的固定宽高。验证入口 Scripts/smoke_skill_columns.py；不要使用旧布局校准脚本覆盖新样式。详见 ServiceUI“三栏技能布局”。

### 初始数值 V1 的编辑与再生成（2026-11-25）

内容浏览器 `/Game/Balance/V1` 编辑四张 CT、DA_GenerationBalance、DA_Affix_*、DA_AffixPool、DA_Generation_Equipment 和伤害／精英／Boss 配置；普通敌人仍从 `/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype` 进入。具名技能默认引用位于 `/Game/Skills/Greystone/DA_*`。详见 [BalanceV1](BalanceV1.md)。

`Scripts/balance_v1_data.py` 保存正式初始值，匹配引擎的 `UnrealEditor-Cmd.exe Umbra.uproject -unattended -nullrhi -nosound -ExecutePythonScript=<项目绝对路径>/Scripts/configure_balance_v1.py` 可重复创建／更新并保存实际资产。再生成会按该数据源覆盖这些配置；手工调参后须同步脚本再重跑。不要直接编辑 uasset 二进制。正式成长开启后，技能树主节点的学习按钮花费一点，六技能初始 1 级，点数仅用于后续升级，最高 5；角色面板主属性行有 [+] 时左键加一点。未设计的分支继续不可购买。

2026-11-25 原型规则调整：六技能初始 1 级、技能点仅用于后续升级；开局新增独立学派验证包。配置和验证见 [StarterPreview](StarterPreview.md)。

2026-11-26 漂字分量显示：TypedDamageExecution 保存各类型最终值，结算后一次批量 RPC 分发物理合计与各元素数字；仍只有一次 IncomingDamage／命中事件。元素色复用 UmbraSchoolStyle，间距在 WBP_DamageNumber.ComponentSpacing 调整。详见 [DamageNumbers](DamageNumbers.md#2026-11-26-同次命中分类型显示)。

## Dark Knight 恢复配置（2026-11-27）

`Content/Enemies/DarkKnight/BP_Enemy_DarkKnight` 的 CrowdControl.RecoveryProfile 指向 `DA_DarkKnightRecovery`；六段动画必须与角色同 Skeleton 且非 additive。派生动画位于同目录 Animation，原包保留在 Asset。独立地图 `L_DarkKnightRecovery` 放置被动测试靶；敌人 BP 默认启用 AI，放入正式测试关卡时需要现有导航。技能请求覆盖默认倒地停留，随后进行秒数/速度限幅。不要把 root motion 和实际击飞位移重复叠加。完整参数、来源及验证脚本见 [DarkKnightEnemyRecovery](DarkKnightEnemyRecovery.md)。


## 2026-11-27 角色加点默认值与按钮

新会话在 ProgressionComponent.InitializeGrowth 一次性发放主属性点99、技能点99；CharacterGrowth 可选行 InitialPrimaryPoints / InitialSkillPoints 优先，缺失时使用原型后备99。与逐级 PrimaryPointsAward / SkillPointsAward 分离，不因重新打开菜单或重新绑定角色补发。四项基础值继续由 CT_CharacterGrowth 的 Strength / Dexterity / Intelligence / Faith 行提供（各10），已分配点数叠加到 GAS 基值，装备仍走原有修正链。

角色 WBP_PrimaryAttribute 增加“可分配点数”栏，WBP_StatEntry 的 AllocateButton 独立加号消费一点；不再点击整行加点。StatsPanel 订阅成长变化，刷新余额及全部行，零余额禁用加号，升级奖励重新启用。服务端继续校验余额与属性枚举。技能页沿用既有 AvailablePoints 与学习按钮。可编辑布局由 Scripts/configure_primary_allocation.py 调用编辑器辅助函数保存，二进制只能由匹配编辑器改动。

验证入口：Scripts/smoke_primary_allocation.py（PIE初值、四按钮、余额、超额拒绝、耗尽禁用、升级刷新、技能扣点）；Umbra.Balance.V1 断言已同步99初始预算。实际执行结果见 Progress.md。


2026-11-27：已补齐42份现有武器的主属性补正，接入共享 DA_WeaponScaling 与 CT_AttributeScaling，并同步Tooltip评级和随机装备/学派武器生成作者源。原测试剑/锤旧补正保留，徒手不变。评级表、公式、参数覆盖顺序及PIE验证见 [武器主属性补正](WeaponAttributeScaling.md)。此项覆盖此前学派武器全None、评级尚未配置的历史记录。


2026-11-27 武器补正更新：独立 CT_WeaponAttributeBenefit 提供物理/魔法软上限；实例 UpgradeLevel 经 Equipment → DerivedStats → WeaponScalingRules 仅放大属性增量，主副手独立。参数、覆盖顺序、强化服务边界和验证入口见 [WeaponAttributeScaling](WeaponAttributeScaling.md)。本段取代此前线性收益/无强化收益说明。

## 2026-11-27 初始36件学派验证物品与拖放替换

初始背包由 BP_UmbraPlayerState.InitialInventoryItems 完整配置；Scripts/configure_starter_preview.py 通过 UE 编辑器将其替换为36件，不再追加旧赠品。技能1/2/3/4/5/6分别对应主手/副手/头/胸/手/腿，每个部位有火焰、雷电、寒冷、光耀、毒素、暗影六件。定义保存于 /Game/Balance/StarterPreview；武器用元素通道判学派，头/手/腿用正式 Balance/V1 元素增伤词条，胸用该元素抗性词条，统一经现有 SchoolRules 判定。每件限定一个部位，等级1、需求清零；生成Profile使用固定T3与单词条魔法品质（武器普通品质），实例仍走正式生成链。旧资产保留引用，新开PIE获得新背包。

背包拖入合法已占用装备槽会替换，旧装备回到拖出物品的原格；满背包也可替换。服务端保留完整实例及已生成属性；装备失败不提交背包变更，GAS回调期间封锁存储重入。四个遗物槽之间拖动可交换或移到空槽，不占用背包空间；实例和已有GAS句柄一起换位置。网络请求沿用修订号/所有者/实例校验；非遗物装备槽之间的直接拖动仍不开放。多位置物品双击仍优先选空位，无空位时可明确拖到目标槽。

验证入口：Umbra.Inventory.Transfer、Umbra.Inventory.InitialTestItems、Umbra.UI.Inventory.EquipInteraction、Umbra.Equipment.FourRelicSlots。PIE步骤：新开L_Prototype，确认背包36件；每个部位轮换六学派并观察技能学派；拖入占用槽检查旧物回原格；四遗物槽互拖，检查身份、属性和数量不变。

## 装备模板配置（2026-11-27）
[EquipmentProgression](EquipmentProgression.md)列出来源重量、模板阈值、覆盖顺序、攻速单位和编辑器迁移命令。完整BalanceV1作者脚本最后应用此层；已有导入配方冲突继续拒绝覆盖。
