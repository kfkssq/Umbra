# 商店、武器强化与技能树 UI

2026-11-25 紧凑版更新：技能专精详情将冷却/消耗移到原“现有技能”行，正文采用 20 号紧凑行内数值；左栏改为“元素共鸣：”加现有学派纹章，详情/主节点/快捷入口使用共享学派配色。当前配置与脚本见 [SkillDescriptions](SkillDescriptions.md) 顶部，覆盖下文旧版布局说明。

## 古籍法阵完整版面（2026-11-25）

此前 M2 候选 A2 14r.svg 已确认并导入，背景保留外围文字/方框/四角符号，仅去白底。六技能分支页共用 WBP_SkillTree → BranchPlaceholderCanvas → AntiqueRuneCircle，深棕低透明度、不拦截输入、原图比例。来源、处理与可调参数见 [AntiqueMagicCircle.md](AntiqueMagicCircle.md)。此条替代历史“古籍法阵尚未选定”状态。

## 技能树联动验收（2026-11-25）

切换技能、节点或描述模式时正文滚动回顶；装备属性刷新保留阅读位置。真实 PIE 的六学派、占位节点、连续开关菜单及长描述滚动检查通过，见 [SkillDescriptions.md](SkillDescriptions.md) 的 M6 小节与 Progress；不新增美术、成长或升级规则。

## 技能树 M4 只读曲线预览（2026-11-25）

详细描述现在包含“下一级效果”；仅读取现有有效曲线覆盖范围内的下一等级基础伤害及持续附魔时间，不执行升级。当前六技能均未启用等级伤害，因此正式页面显示 `—`，不补造成长、上限或升级价格。普通模式及现有布局保持。范围检查、配置和验证详见 [SkillDescriptions.md](SkillDescriptions.md) 的 M4 小节。

## 技能树 M3 动态描述（2026-11-25）

右栏正文已接入 `SkillRichDescription`，提供普通/详细切换、现有参数、伤害通道、补正图标与数值/关键词 Tooltip。描述随技能选择、装备和相关 GAS/派生属性事件更新。保持 M2 三栏、旗帜、16/17 图标内边距、无框纯文字等级和隐藏缩放工具；分支及升级仍占位。

伤害明确为来源基础区间，不含 A/X、暴击及目标防御等最终结算因素。配置、覆盖范围、剩余边界及验证入口见 [SkillDescriptions.md](SkillDescriptions.md)。本节替代下文“M3 待实现”的历史状态，不改变其他服务界面。

## 商店 A 雕花框与留白修订（2026-11-24，当前版本）

最终入口为 `Scripts/refine_shop_heavy_frame.py` / `RefineShopHeavyFrame`；下方 GoldRow/Controls 是历史布局，不要重跑覆盖本版本。编辑资产仍为 `/Game/UI/Shop/WBP_Shop` 及三个 Trade 子 WBP。全部框、隔离带、头像和按钮为序列化 Designer 控件，未在运行时重建布局。

- 采用用户选定 A：Classic RPGUI `GUI_elements/big_bar` 的原色深棕暗铜雕花，顶部左右框和底部装饰框使用九宫格 + 双尺寸 SourceSize + ScaleBox。相邻外框共享边缘并重叠2设计像素，消除素材透明边的缝隙。
- 主布局在1920×1080画布的(284,24)，宽1352、高1018。顶部216高，金币栏y212、高56，库存与议价面板y266至972，纯装饰底框y970、高48。
- 库存格76×76，6列；左右库存从框内18设计像素处开始，内容464×670，保留8像素滚动条。玩家真实96格、商人独立78预览格不变。外侧分类按钮紧贴物品栏边缘，仍复用角色背包按钮。
- 中间每方仍固定2×9格，无ScrollBox；以0.90渲染缩放为确认按钮留空间，缩放锚点为左上。`PlayerOfferDividerScale` / `MerchantOfferDividerScale` 是14像素宽装饰隔离带。`ConfirmTradeButton` 在议价区内(514,902,324,60)，高度由38增至60，文字水平/垂直居中、内边距(8,6)，不会占用底框；未实现交易结算，仍禁用。
- 头像框放大至124×180。按用户最后指示，双方统一采用官方站立宣传图的头肩部，UMG Brush UV裁切，不加工原图片像素。Greystone来自Epic的Fab图库，Gideon来自Epic官方CDN，来源/原始哈希/资产路径见 `ShopPortraitSources.json`。未采用讨论过程中的动态封面图。没有队员数据的其他两个人物框默认Collapsed，不显示空框；目前原型没有队伍成员列表，未来接入队友时需同时配置头像和可见性。商店玩家/商人头像框分别复制当前对话WBP的PlayerPortraitFrame/PortraitFrame画刷及颜色，保留现有尺寸和ScaleBox。局部修订入口Scripts/refine_shop_portrait_frames.py，整体修订脚本也会调用此步骤。

调节：WBP_Shop Designer中选择各 `*Scale` 调整位置/尺寸；选 `*SourceSize` 调节边线缩放；Image Brush Margin调九宫格。头像Image Brush UV控制取景。库存滚动区域与金币文字在两个 TradeInventory子WBP中，公共格尺寸在WBP_TradeItemSlot中。真实玩家金币/物品由现有库存系统刷新，Designer示例文字不覆盖真实数据。

## 交易界面金币栏与细边框（2026-11-24，历史）

本轮以 `RefineShopGoldRow` / `Scripts/refine_shop_gold_row.py` 为最终修订入口，旧版迁移不要用于恢复当前布局。主框仍在1920×1080设计画布的(284,0,1352,1008)。面板和头像框由 `*Scale → *SourceSize → Image` 组成：SourceSize采用目标矩形两倍尺寸，再由 ScaleBox 等比缩回，保留面板占屏大小并收细边线。物品格的背景/稀有度/高亮层同样包在缩放框内。上半区重新选择 Fantasy GUI 4 的 `fg4_borders_leather` 和 `fg4_borders_leather_bg`，原棕色、白色Tint，左右各676×174。

新金币栏(0,174,1352,52)位于头像和库存之间，依次显示玩家持有金币、玩家议价金币、商人议价金币和商人持有金币。玩家数字来自真实 Currency.Gold 堆叠总量，随背包快照刷新；商人独立空库存的显示金币由 `WBP_TradeMerchantInventory` Class Defaults 的 `PreviewGold` 配置（默认0，仅显示，不能授予货币）。双方 `PlayerOfferValue/MerchantOfferValue` 当前为可编辑0占位，未计算物品报价或转移金币。

`BarterButton` 位于金币栏中心(654,178,44,44)，是可悬停/点击的 UButton，图案为在线取得的 Lorc 古典天平 PNG，金铜色Tint；Designer中可接 OnClicked。未实现议价算法、扣款或结算，底部确认仍禁用。图标来源、CC BY 3.0署名与哈希见 [ShopScalesSource](ShopScalesSource.md)。四处货币图片复用项目的 T_GoldPile。

为填满内框，物品格统一80×80、无额外SlotPadding：左右仍6列，面板宽500，格子从内缘6单位处开始，额外仅保留8单位滚动条；玩家真实96格与商人78预览格滚动查看。中间面板各176宽，固定2×9格（每方18格），无滚动，内缘8单位；此前2×12是旧版56像素格的布局。分类按钮、右上外置关闭和打开时隐藏HUD的规则保持。所有新增边框、按钮、位置和金币文本可在WBP Designer调整；实时玩家金币优先于Designer文字。

备份、布局报告和编辑器日志：`Saved/ShopGoldRow/`；实际渲染/PIE证据仍输出 `Saved/ShopReferenceA/`。验证步骤：打开Gideon交易，检查金币横栏和紧密格子；悬停/点击天平以检查按钮表现；增删真实金币，检查玩家金币行变化；关闭检查HUD恢复。当前运行验收由 `smoke_shop_reference_a.py` 覆盖，具体已验证与未验证范围见Progress。

## 交易界面控件修订（2026-11-23）

按后续六项要求调整现有 Shop：两侧议价 Grid 直接放在 ReferenceALayout，取消 ScrollBox，固定2×12格；左右各5个类型按钮从角色背包的 W_ButtonBrownSquare_1 实例复制，沿用其样式和悬停效果，清空文字改用已有类型图标，放在主框外 x=-58/1360。尚未增加类型过滤规则。关闭按钮移至右上框外(1356,4)。顶部背包图案改为 Designer 内可编辑的 BalanceIcon 天平几何图形，不引入外部素材。隐藏旅者、双方议价值、表头金币数字、商人说明及议价重复标签，保留真实商人名称和物品堆叠数量。

打开当前商人 TradeWidgetClass 配置的商店时，服务控制器沿用对话 HUD 可见性缓存，同时隐藏 CombatHUD 和 SkillBar；对话直接进入商店不提前恢复，关闭服务后恢复打开前状态。未改 Forge 的 HUD 策略。修订入口 `Scripts/refine_shop_controls.py` / `RefineShopControls`，会显式覆盖上述项，手动修改后勿随意重跑。旧 A 版初始化脚本不是当前修订的重建入口。结构检查与备份在 `Saved/ShopRevision/`；扩充后的 `smoke_shop_reference_a.py` 检查固定议价父控件与 HUD 隐藏恢复，画面/PIE JSON 仍在 `Saved/ShopReferenceA/`。以下 A 版禁用分类按钮、显示表头金币等说明为上一版本记录，以本节为准。

## 交易界面 A 版（2026-11-23）

用户选定神界原罪 2 图 A 后，`/Game/UI/Shop/WBP_Shop` 改为 1920×1080 设计画布；主窗口矩形 (284,0,1352,1008)，占宽70.42%、高93.33%。左右库存区各516宽，中间双方议价区各160宽。左右库存各6列，中间每方2列×12格。ScaleBox 等比缩放，非16:9视口保留余边。装饰使用已有 Fantasy GUI 4 原棕色纹理（白色 Tint），沿用角色界面按钮、字体和 Classic 物品格，非参考截图贴图。

`WBP_TradePlayerInventory` 与 `WBP_TradeMerchantInventory` 复用原生 InventoryMenu 和复制自玩家槽位的 `WBP_TradeItemSlot`（56×56）。玩家栏直接订阅拥有者 PlayerState 的 InventoryComponent，容量、物品实例、堆叠数量随真实快照刷新；金币文本汇总真实 Currency.Gold 堆叠。商人栏关闭玩家绑定，保留78个独立空格，未实现商人库存来源。空槽通过已有 ItemSlotVisual 隐藏 RarityFrame；有物品才显示其真实品质。中间议价槽同样使用该控件。

交易库存默认 `bAllowItemTransfers=false`，可查看和选中物品，禁止从此展示界面误触发装备或库存拖动；普通角色背包默认仍为 true。未添加价格、拖入议价、出售、结算或分类过滤规则；确认和分类按钮保持禁用。Gideon 既有服务入口继续打开原 WBP_Shop 路径并填入商人名，关闭按钮保留控制器绑定。

调整入口：主 WBP Designer 调整面板与栏位；两个库存 WBP 的 Class Defaults 调整 Columns、InventorySlotClass、数据绑定，玩家运行时容量以组件快照优先；物品格 WBP 调整图标和边框。不要在普通角色背包上关闭数据绑定。初始化脚本 `Scripts/migrate_shop_reference_a.py` 通过 UE 保存资产，原布局备份保存在 `Saved/ShopReferenceA/`。已有 A 标记时原生迁移保留树结构，但 Python 收尾仍显式应用棕色框、头像、标题字号与格子间距，手工调整后勿随意重跑；历史 refine 脚本跳过 A/B 布局，不再重新染黑。玩家格子从运行时快照构建，因此无玩家上下文的 Designer/离屏预览左栏为空，必须用 PIE 检查真实库存。

验证入口：`Scripts/smoke_shop_reference_a.py`，检查真实 Gideon 入口、容量与实例身份、空槽边框、临时背包增删刷新、关闭以及双尺寸渲染。自动化回归 `Umbra.UI.Inventory` 和 `Umbra.UI.Items.Presentation`。结果保存在 `Saved/ShopReferenceA/`。本节取代下方历史商店原型描述；实际验证结果见 Progress 当前条目。

## 对话框参考还原修订（2026-11-23）

2026-11-24 最新素材同步：`Scripts/sync_dialogue_shop_art.py` 从当前 `WBP_Shop` 的 `MerchantPortrait` / `PlayerPortrait` 复制完整 Brush（包括官方宣传图纹理和 UV 裁切），从 `PlayerHeader` 复制上半区 `big_bar` 深棕暗铜雕花框 Brush。对话主框仍1080×270、ScaleBox=0.5；头像高度84，宽度按商店头像比例缩放，头像装饰框随之收窄以避免拉伸人物。来源沿用 `ShopPortraitSources.json`，不新增下载或修改原图。下方模型拍摄头像记录为历史版本；当前显示采用交易界面素材。此脚本只保存对话 WBP，不改交易界面；紧凑迁移同步从商店读取这三项 Brush。

2026-11-24 头像框修订：商人和玩家不再使用 Classic `Frame_grey` 物品稀有度框，改为商店 `MerchantPortraitFrame` / `PartyPortraitFrame0` 同款 Fantasy `fg4_borders_tooltip` 棕色九宫格装饰框（Box，Margin=0.2）。头像仍为72×84；框为88×100、四周留8单位，框Z=0、头像Z=1，避免不透明框心覆盖头像。单项修订脚本 `Scripts/refine_dialogue_portrait_frames.py` 从当前商店复制 Brush/颜色，仅保存对话 WBP；紧凑布局迁移同样使用该装饰资源。

边框细化：Designer 中 `DialoguePanel/DialogueFrameScale` 使用 ScaleBox 的 UserSpecified 模式，`User Specified Scale=0.5`；内部 `DialogueFrameSourceSize` 为2160×540，缩放后仍覆盖1080×270面板，九宫格装饰边缘减为原来约一半厚度。文字、头像、按钮不在这个缩放框内。手动调节边框比例 s 时，同时把内部 SizeBox 的宽高设为1080/s、270/s，即可维持面板外形尺寸。`Scripts/scale_dialogue_frame.py` 会运行完整紧凑布局迁移并验证，可能覆盖上述紧凑布局字段，请勿用于保留尚未记录的 Designer 个性化修改。

追加修正：`DialoguePanelFill` 是通用面板生成器额外铺设的不透明深色矩形，现已在 WBP 中设为 Collapsed，保留原棕色 `DialoguePanelFrame`。`Scripts/remove_dialogue_backing.py` 仅修改这一显示属性并保存资产，再执行布局和服务 PIE 检查；`CompactMerchantDialogue` 同步保持该状态。对话期间控制器收起 CombatHUD/SkillBar，关闭或切换服务页面后恢复各自原有可见性。

按用户确认的神界原罪共同布局修订，四个回复不是四块实心按钮：原面板 1320×458 改为 1080×270，位于 1440×900 设计画布的 (180,600)，高度占设计画布30%，底部保留30单位。正文区与回复区左侧分别显示商人、玩家头像，保留场景视野。恢复 Fantasy GUI 4 原棕色面板（Frame 白色 Tint），去除原黑色染色、大身份栏、背包装饰及开发提示 Tooltip；选项正常态透明，仅悬停/按压有淡金背景。

用户授权使用已有模型拍摄静态头像。`UI/Dialogue/Portraits/T_GideonDialogue` 来自 `/Game/ParagonGideon/Characters/Heroes/Gideon/Meshes/Gideon`；`T_PlayerDialogue` 来自 `/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone`。均为 UE SceneCapture 生成的 512×600 Texture2D，不是新绘制人物，不依赖运行时捕获；许可继承原 Paragon 包，未下载头像。临时拍摄角色/灯光不保存到关卡。玩家头像当前固定为本项目 Greystone，未来换角色须在 Designer 更换 `PlayerPortrait`。

显式迁移函数 `CompactMerchantDialogue` 位于 `UmbraDialogueLayout.cpp`；此函数会改写列明的布局样式，后续手工调整后不要随意重跑。拍摄/初次迁移脚本为 `Scripts/capture_dialogue_portraits.py`，重跑会重新拍摄本轮两个头像；历史 `CreateMerchantDialogue` 仍仅创建缺失的初版，重建最终版需在拍摄头像后执行紧凑迁移。运行时既有 Heading、DialogueBody 与四个回复按钮名称保持不变，继续沿用 Gideon 服务控制器的交易/消息/强化/告辞绑定。清理初版已删除 Footer 的孤立 Widget GUID。

验证入口 `Scripts/smoke_compact_dialogue.py`：检查尺寸、两张头像引用和透明选项，双尺寸渲染，然后运行真实 Gideon 场景服务 smoke。截图与布局报告 `Saved/DialogueCompact/`；实际服务交互报告及画面 `Saved/GideonMerchant/`。下方初版尺寸与“未接入”记录是历史状态，以本节及 ServiceInteraction 为准。

本次最终验证：Editor 完整构建通过，双尺寸布局检查通过，启用音频的真实服务 PIE 23项通过。已查看最终对话截图，两个头像显示正常，正文无截行。未做联机、打包及物理鼠标逐条回复测试。静态头像导入源为 `Saved/DialogueCompact/Gideon.png / Player.png`，Saved 清理后需要通过拍摄脚本重建源图；游戏显示只依赖已保存的 Texture2D。

2026-11-23。范围为可编辑的 UMG 展示资产，不增加交易、强化、价格、材料消耗或技能加点规则。

## 在线参考

- [神界：原罪 2 商店截图 / RPGuides](https://www.rpguides.de/divinity-original-sin-2/fundorte/geomant-geomancer-fertigkeitenbucher.htm)：左右库存、双方金币、待交易物品与集中确认。Umbra 将结算清单放在两栏之间。
- [暗黑破坏神 IV 铁匠界面 / GamerSky](https://www.gamersky.com/handbook/202303/1577936.shtml)：选择装备、强化前后属性预览、材料与金币成本、独立确认区。
- [暗黑破坏神 IV 技能界面 / RPG Site](https://dev.rpgsite.net/news/14093-blizzard-shares-details-on-classes-and-skills-in-diablo-iv)：主节点、分支连线、可用点数与技能详情。这里只使用抽象布局，三个分支和六个变体均为占位，不代表已批准的技能设计。

参考图仅用于构图研究，未导入或复制到项目。成品引用项目现有素材与字体。

## 资产入口

| 资产 | 用途 |
| --- | --- |
| `/Game/UI/Shop/WBP_Shop` | 双方各 5×4 陈列格、各 4 个报价槽、中央明细与结算 |
| `/Game/UI/Forge/WBP_WeaponUpgrade` | 按用户选定 B 图：左侧精铸，右侧角色/装备及 11×3 背包，中间透出场景 |
| `/Game/UI/Skills/WBP_SkillTree` | 主节点、三个分支与六个变体占位、技能详情侧栏 |
| `/Game/UI/CharacterMenu/WBP_CharacterMenu` | 在原有 `SkillsPage` 中嵌入 `SkillTreeView`，原角色页与顶部按钮保留 |
| `/Game/UI/Dialogue/WBP_MerchantDialogue` | 下半屏商人对话框、头像位、正文、四条编号回复 |

商店与锻造为独立 WBP，可用 `Create Widget → Add to Viewport` 预览。本轮不修改 NPC、输入或 HUD 入口。技能树通过现有角色窗口顶部技能按钮打开。

## Designer 调整

- 三个根 WBP 均直接继承 `UserWidget`，控件实际保存在 WidgetTree；没有运行时重建、Tick 布局或强制覆盖样式。
- `ViewportScale` 使用 ScaleToFit；商店/技能树 `DesignSize` 为 1440×900，强化的 B 版为 1920×1080 Slate 单位；`ScreenCanvas` 内所有面板、图标、标题、连线、成本与占位行均可调整。宽高或比例改变时同时调整内部 Canvas Slot；根 ScaleBox 保持比例。
- `PlayerInventory`、`MerchantInventory`、`TradeSummary`、`ForgeWorkbench`、`UpgradePreview`、`SkillTreePanel`、`SkillDetails` 为可独立移动/缩放的命名容器。
- 商品/武器图标是陈列示例，不绑定真实背包。`*GridScroll` 下的 `*GridSize` 决定滚动内容范围；新增格子后需提高对应 Height Override。
- B 版强化背包改为固定 `ForgeWeaponGrid` Canvas（11 列×3 行）；格子为 55.09×80.67 的竖向矩形，保留原图格子比例，不使用原 4×5 的方格滚动布局。
- `BranchPlaceholderCanvas` 下 `Branch*Trunk / VariantLink*` 为独立 Image 连线，节点与变体为独立 Canvas/Image/Text，可任意改布局。移动节点后同步调整连线位置、长度与角度。本轮无解锁条件、加点、变体效果或树拓扑规则。
- `ConfirmTradeButton`、`UpgradeButton`、`LearnSkillButton` 为独立 Button，默认禁用。分类行是视觉文本占位，未接筛选；无物品点击/拖放交易功能。接入真实服务后由 C++ 提供数据、授权和状态，WBP 仅展示并派发用户意图。
- 金币、价格、强化数值、材料数量、可用技能点以 `—` 表示未绑定；禁止将陈列值当真实数据，尤其不在 UI 重算战斗数值。

配置优先级：创建工具的初始值 → 保存后的 WBP Designer 属性 → 未来显式运行时绑定（本轮无）。`configure_service_ui.py` 仅创建缺失资产，不覆盖已有三个 WBP；技能页只在空白时嵌入，发现其他内容会拒绝覆盖。`refine_service_ui.py` 是本轮视觉校准记录，会覆盖其列明的框体色调/陈列图标/提示文字；手工调整后不要随意重跑。

## 素材来源

- Classic RPG UI：`/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/SpecialFrames/` 中的 `Background_grey`、`Frame_grey/green/blue/purple` 和 `RoundFrame_grey`；保持现有库存品质框语言。
- Fantasy RPG UI（项目实际包名 Fantasy GUI 4）：`/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_tooltip`、`fg4_borders_simple`、`fg4_separator2`，以及 `textures/icons/items` 的背包、武器、铁砧和纹章。按钮完整样式复制现有角色菜单 `CharacterPageButton`，保留其四态 Brush 与声音引用。
- 底板 Brush 复制现有角色菜单 `Image_162`；字体复制现有物品说明 `ItemName` 的思源宋体，再按标题/说明设置字号。框体统一采用暗色染色，以匹配 Umbra。
- 未改变、移动或重新导入供应商资产。许可沿用项目已持有资产包的原始许可，不新增第三方图片依赖。

## 验证

- UE 安装位置来自 Epic Launcher 清单，版本 5.8.2；使用 `UmbraEditor Win64 Development` 完整构建，未对加载模块强行构建。
- `Scripts/configure_service_ui.py`：由编辑器创建、编译、保存并读取三张资产，报告 `Saved/ServiceUI/assets.json`。
- `Scripts/preview_service_ui.py`：Slate 渲染 1440×900 与 1280×720 六张图，输出到 `Saved/ServiceUI/`。
- `Scripts/smoke_service_ui.py`：PIE 打开角色页→技能页→返回→关闭，再独立实例化商店/强化页，验证占位、禁用按钮与装备页面生命周期。
- 原 `Scripts/smoke_ui_expansion.py` 中旧“技能页必须为空”断言已改为检查新占位树。
- 三张新 `.uasset` 均命中 Git LFS 的 `filter=lfs`；不提交 `Saved/` 渲染与日志。
- 本轮完整构建、六张双尺寸渲染与最终 PIE 均通过。三项相关 Automation（PageVisibility、PreviewLifecycle、CharacterMenuComposition）通过；PageVisibility 的空 fixture 有一条缺槽警告，详情见 Progress。Slate 离屏图用于布局检查，实际游戏色调以 `pie-shop.png / pie-forge.png / pie-skills.png` 为准。

最终验证结果在 [Progress](Progress.md) 本轮条目记录。未实现/未验证真实购买、出售、强化、扣款扣材料、技能解锁、保存、联机同步或 NPC 打开入口。

## 商人对话框（2026-11-23）

参考 [神界原罪 2 商人 Victor Voss 对话截图](https://www.rpgsoluce.com/soluces/ps4/dos2/cheminement/chap6p2.htm) 的保留场景视野、角色发言与编号回复布局，使用项目现有 Classic RPG UI 圆头像框和 Fantasy GUI 4 面板/按钮/通用头像标记；没有导入网络图片或虚构专属商人肖像。

`WBP_MerchantDialogue` 直接继承 UserWidget，设计尺寸 1440×900，`DialoguePanel` 位于 (60,402)、尺寸 1320×458，画面上方透明。`ViewportScale` 等比适配视口。`MerchantPortrait` 可换实际 NPC 头像，`DialoguePanelHeading` 为商人名字，`MerchantRole / MerchantLocation` 为身份与地点；正文 `DialogueBody` 放在 `DialogueBodyScroll`，可容纳较长文本。

四条选项为独立原生 Button：`TradeResponseButton / RumourResponseButton / UpgradeResponseButton / LeaveResponseButton`。按钮常态为暗色平面，悬停和按压沿用角色菜单的 Fantasy 按钮状态；文字、颜色、位置、Padding 可在 Designer 修改。编号仅作为视觉列表顺序，未绑定数字快捷键。选项目前仅有展示和原生悬停/按压反馈，**未接事件、对话分支、打开商店或关闭对话行为**；后续在商人交互控制层绑定按钮并驱动正文/商店页面。当前无 NPC 入口、镜头切换、任务判断或对话存档。

创建入口 `Scripts/configure_merchant_dialogue.py`，已有资产会跳过，避免覆盖手工调整。初始工具值 → WBP Designer 保存值；目前没有运行时样式覆盖。`Scripts/smoke_merchant_dialogue.py` 用于双尺寸离屏渲染和 PIE 实例化/移除验证，证据位于 `Saved/MerchantDialogue/`。离屏图检查布局，真实游戏色调以 `pie-dialogue.png` 为准。

## 场景交互接入（2026-11-23，后续更新）

上文“未接 NPC 入口/选项事件”描述的是 UI 初次创建时的边界。现已由 `AUmbraServiceActor` 和 `UmbraPlayerControllerService.cpp` 接入 Gideon 对话、交易/消息/强化/告辞选项及铁砧强化入口；这些绑定仅作用于运行时实例，没有更改 WBP 布局。交易与强化结算依然未实现。配置、输入门控、场景位置与本轮验证见 [ServiceInteraction](ServiceInteraction.md)。

## 强化界面 B 版比例修正（2026-11-23）

用户审查后选择 [Diablo IV 第四赛季精铸参考 B](https://www.gamewatcher.com/news/diablo-4-season-4-release-date)，原图 `Diablo-4-Season-4-3.jpg` 为 1920×1080。根据原图可见面板边界测量（装饰尖角允许数像素误差），以同尺寸设计画布重排已有 `WBP_WeaponUpgrade`，保留资产路径、服务对象类引用和 `UpgradeButton`。

| 区域 | 参考/实现设计矩形 X,Y,W,H | 视口占比 |
| --- | --- | --- |
| 左侧锻造 `ForgeWorkbench` | 8,62,684,966 | 宽35.625%，高89.444% |
| 右侧角色与背包 `ForgeInventory` | 1226,62,686,966 | 左边界63.854%，宽35.729% |
| 中间透明场景 | X=692..1226 | 宽27.813% |
| 右上角色/装备区 | 约X=1254..1890、Y=82..660 | 位于背包上方，左属性、右角色/装备槽 |
| 背包 `ForgeWeaponGrid` | 屏幕1266,724,606,242；父级内40,662,606,242 | 宽31.563%，高22.407% |

背包为11列×3行，单格55.09×80.67，改为原图的竖向格子。左侧从上到下是铁匠标题、精铸标签、物品槽、下一阶/成功率/效果区、材料和强化按钮、金币栏；右侧为角色信息/装备区域、背包标签、网格及货币栏。移除了旧版整屏背景、中央锻造柱及右侧独立预览柱。中心区域透明，服务打开时仍由原 Controller 门控玩家输入。

布局采用1920×1080画布和根 ScaleToFit，在1920×1080及1280×720按同一比例还原；非16:9视口会以完整16:9安全区等比显示，可能留边，避免拉伸格子和面板。不是任意宽高比下都铺满全屏。

当前验证：完整编辑器构建、两尺寸离屏渲染、33格与设计矩形校验通过；`smoke_forge_reference_b.py` 经真实铁砧入口检查运行时 Canvas slot、按钮禁用和关闭，共四项通过。截图 `Saved/ForgeReference/pie-forge-b.png` 已检查；非16:9编辑器视口可见两侧留边。自动化几何断言不依赖离屏 PIE 未填充的 cached geometry。未验证真实强化结算、库存/GAS绑定、联机或打包。

素材仍来自 Classic RPG UI / Fantasy GUI 4；参考图未导入 Content。右上角色预览是明确的可替换占位图，属性/金币/成本用“—”，没有绑定真实背包、GAS属性或3D角色预览；本轮还原的是相对位置、大小和布局层级，不增加精铸规则。原三张其他服务 UI 不改。

`Scripts/migrate_forge_reference_b.py` 仅进行一次显式迁移；检测到 `ReferenceBLayout` 后只校验，不覆盖 Designer 调整。迁移前原文件字节备份至 `Saved/ForgeReference/WBP_WeaponUpgrade_before_reference_b.uasset`，不可直接用文件系统覆盖回项目资产。初始布局源码 `UmbraServiceUIAuthoring.cpp::Forge` 同步到B版；旧 `refine_service_ui.py` 跳过B版，防止旧4×5格子脚本误写。具体矩形/格数校验证据 `Saved/ForgeReference/layout.json`；预览入口 `preview_forge_reference_b.py`。

## 强化右栏复用角色与背包（2026-11-23）

本节取代上文 B 版右栏的占位说明。左右外框仍使用 B 版位置，右栏内部按用户修订：`ForgeEquipment` 直接引用角色菜单的 `WBP_Equipment`，用 ScaleBox 保持原1300:1500比例（设计显示426×491.54）；角色预览、10装备槽、提示和穿脱交互复用原类。`ForgePrimaryAttributes` 使用 `WBP_ForgePrimaryAttributes` / `WBP_ForgePrimaryEntry` 紧凑布局，复用原 `UUmbraCharacterStatsPanel` / `UUmbraStatEntry` 类和源面板的四项标识、名称、描述、显示配置及提示类；每行188×44、字号22，左栏仅保留四主属性；移除姓名、身份、角色按钮、攻击/护甲/生命区以及旧装饰装备槽。

`ForgeBackpack` 引用新布局 `UI/Forge/WBP_ForgeInventory`，父类仍为现有 `UUmbraInventoryMenu`，直接观察玩家真实库存快照；容量来自 InventoryComponent，不以可见格数裁剪库存。10列、58×58格、滚动区626×244；超出可见行的物品通过滚动访问。`WBP_ForgeInventorySlot` 是原背包格子的编辑器副本，仅调整尺寸与堆叠字号。金币与容量使用同一库存快照；选中、提示、穿装备、拖放沿用现有系统。没有复制原背包蓝图的 `TestShowItem` 测试图，避免覆盖真实首格。

原“背包 · 装备”标题和装饰分类图标删除，原位置放全部、武器、装备、配件、消耗品、整理六个背包按钮（沿用原按钮类、文本与样式）。原 `WBP_Inventory` 的分类/整理按钮没有业务事件绑定，本次保留同等功能边界，未新增过滤或排序规则；“装备”分类按钮不是被删除的标题。

强化根 WBP 改为现有 `UUmbraCharacterMenu` 父类，服务 Controller 打开/替换/关闭时调用 `SetMenuOpen`；以同一可见性遍历激活或释放装备预览、背包提示。没有新建角色捕获规则，没有修改角色菜单源 WBP。配置顺序：源 WBP 类默认值→强化组合与背包布局保存值→运行时真实快照；布局不会被运行时重建。Designer 可直接调整三个复用控件的容器位置/大小；保持装备等比缩放。

一次性入口 `Scripts/configure_forge_reuse.py`，检测 `ForgeEquipment` 后跳过重排，原资产备份和源文件哈希记录位于 `Saved/ForgeReuse/`。验证入口 `Scripts/smoke_forge_reuse.py`。

强化右栏复用当前验证：UE5.8.2 完整编辑器构建与保存通过；真实铁砧 PIE 的四主属性、库存实例ID/容量、穿脱同步、预览关闭清理及返回原角色菜单检查全部通过，最终截图见 Saved/ForgeReuse/pie-forge-reuse.png。未验证真实鼠标拖放/悬停、手柄、联机、打包或新分类/排序逻辑；本轮没有新增强化结算。

## 精铸、回火与属性抽屉（2026-11-24）

本节取代前述强化右栏直接引用原装备 WBP 的几何配置。`WBP_ForgeEquipment` 通过编辑器从原装备页复制，保留装备数据、槽位交互、角色捕获类和预览设置；设计宽1300不变，高调整为1763.85，显示区域426×578，故缩放仍为426/1300。人物预览盒仍高1500并垂直居中，两侧五个装备槽在更高空间等分排布；原 `WBP_Equipment` 不改。

两侧外框 Brush 改为 Border，只绘制边缘；移除两张大面积实心黑底。左侧主体改为 `ForgePageSwitcher` 的 `MasterworkPage` / `TemperPage`，顶部真实 UButton 使用既有 Fantasy 按钮 Normal/Hovered/Pressed 样式。两页各有居中160×160方形物品框，边框采用通用 Fantasy 装饰框，不引用稀有度框。精铸页保留无底色等级预览；回火页显示词缀占位。删除要求移除的引导文字、成功率、下一阶标题、所有灰色文字背景和左底部金币余额。消耗区为三材料格加金币格，金币图标复用项目 `T_GoldPile`；未接入报价或扣除，数量为“—”。底部精铸按钮仅“强化”，回火页为“回火”，执行按钮仍禁用。

`UUmbraForgeMenu : UUmbraCharacterMenu` 仅负责精铸/回火切页、属性抽屉开关与人物名称/等级展示；名称优先 WBP Class Defaults 的 `CharacterNameOverride`，为空取 owning PlayerState 名称，再回退“旅者”；等级来自 ProgressionComponent。身份刷新计时器每0.25秒容忍延迟PlayerState和名称更新，Destruct清除，不计算游戏属性。`AttributesButton` 在姓名、等级下方，点击在右栏左侧展开 `SecondaryAttributesDrawer`（设计X704,Y62,W510,H966），内嵌原 `WBP_CombatInfo`，保留真实次要属性、攻防/通用折叠与滚动。再次点击或×关闭。

参考：[暴雪第四赛季 PTR 的回火界面](https://news.blizzard.com/es-es/article/24078324/el-rpp-de-la-temporada-4-de-diablo-iv-todo-lo-que-necesitas-saber)、[暗黑IV人物详情截图](https://www.trueachievements.com/n53998/diablo-4-impressions-xbox)。只参考切页与向人物栏左侧展开详情的布局，未导入网络素材或照搬锻造规则。

入口 `Scripts/polish_forge_screens.py`：检测 `ForgePageSwitcher` 后跳过重排，保护 Designer 修改；迁移前备份和原装备/CombatInfo哈希在 `Saved/ForgePolish`。`refine_forge_polish.py` 为本轮显式视觉校准：窄边框Margin=.025、文本阴影、隐藏装备页重复背景、清理装备槽外部留白。原 HeroName 仅有“名称 / Name”占位，因此当前 `CharacterNameOverride` 初始设为“旅者”，可在强化WBP默认值调整；清空该字段才取PlayerState名称。C++ 仅更改运行时页面状态与名称/等级文本，不重建布局。验证入口 `Scripts/smoke_forge_polish.py`，通过真实Button的OnClicked委托触发切页和抽屉开关；没有模拟鼠标硬件事件。

当前验证：完整编辑器构建和19项PIE检查通过；最终三张截图已检查，装备槽覆盖人物区全高、捕获缩放保持原值，黑色大底板与重复背景消除。Python语法、文本diff和资产LFS属性检查通过。未验证硬件鼠标/手柄、网络、打包或锻造结算。

## 强化共用交易框与原装备页（2026-11-24，后续修正）

本节取代上一节的透明窄框和装备派生页方案。两侧 `ForgeWorkbenchFrame / ForgeInventoryFrame` 读取当前 `WBP_Shop.PlayerHeader` 的完整 Brush、颜色和透明度，采用交易上半区相同的2倍来源尺寸ScaleBox方式；包括背景与边框，不再单独选择近似纹理。待强化/回火槽及两页各四个消耗槽，底图复制原背包 `WBP_InventorySlot.SlotBackground`，边框复制 `RarityFrame` 的默认呈现，未绑定稀有度变化。物品框尺寸仍为160×160、消耗格64×64。

`ForgeEquipment` 恢复**直接引用** `/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment`，整个原界面仅由外部ScaleBox等比容纳，内部控件、间距、背景、捕获和默认配置一律不改。之前 `WBP_ForgeEquipment` 副本不再被本界面引用，保留文件不删除。原装备、交易和背包槽源资产前后哈希一致。

`WBP_ForgeInventory` 底部新增独立 `InventoryFooterFrame`，使用交易金币行的框体样式；“金币”配 `GoldText`，“背包”配 `CapacityText`，值继续来自原库存快照。位置在背包格子下方，未改变库存容量或交互逻辑。

本轮入口 `Scripts/match_forge_shared_styles.py`，检测 `ForgeWorkbenchSharedFrameScale` 后跳过重排；原 `refine_forge_polish.py` 在新版布局上拒绝执行，避免旧透明框校准覆盖新选择。证据与备份 `Saved/ForgeShared/`；验证入口 `smoke_forge_shared.py`，额外检查原装备类精确一致、独立底框、真实金币和容量。

当前验证：完整构建、来源Brush逐项对照和源文件哈希检查通过；22项PIE检查通过，截图已检查。未验证硬件鼠标/手柄、网络或打包；没有修改原装备页内部元素，也没有新增锻造规则。

## 锻造词缀对比修订（2026-11-24）

`/Game/UI/Forge/WBP_WeaponUpgrade` 的精铸和回火页新增 Classic RPG UI `GUI_elements/info_window_2` 背景框，分别使用 `MasterworkAffixList` / `TemperAffixList` 滚动列表。新行模板 `/Game/UI/Forge/WBP_ForgeAffixRow` 保存词缀名、当前值、变化符号、后值的可编辑布局与字体；Class Defaults 的 Neutral/Improved/Reduced/ChangedColor 控制颜色。新增、移除、替换、提升、降低、未变化与待预览分别展示，不把随机结果伪装成确定提升。

UUmbraForgeMenu 观察原 ForgeBackpack 的选中槽与真实库存快照，经现有 TooltipDataBuilder 读取当前武器词缀；不计算战斗数值、不修改库存。每 0.25 秒与已有身份刷新一起检查，换物品、清空、筛选隐藏或快照失效会清除旧结果。两页共享选中武器，各自保留显示结果。空槽保留 Inventory SlotBackground，RarityFrame 和 ItemIcon 隐藏；有物品时使用现有 FUmbraItemSlotVisual 投影实际物品素材。

后续规则服务通过 `ShowAffixComparison(bTempering, ExpectedInstance, Changes, Status, bResult)` 提供已计算的预览/结算文本；输入 FUmbraForgeAffixChange 包含 Label/Before/After/Change，Change 类型为 EUmbraForgeChangeKind。接口拒绝无效或与当前选择不符的物品 GUID。未收到数据时显示“待预览”，未实现精铸/回火事务，因此按钮继续禁用。测试中的“显示测试”数据只在 PIE 验证脚本注入，不写入资产或装备。

右侧仍直接使用原 `/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment` 类。仅锻造内实例的根 SizeBox 高度由 EquipmentLayoutHeight 控制，默认 `578*1300/426`，宽度1300与外层426×578不变，缩放保持426/1300；人物预览区域保留1500原高度并居中。原装备资产、槽位、素材与交互未改。配置顺序为 C++ 初始默认值→WBP Class Defaults→实例布局应用；修改外层区域时应同步 EquipmentLayoutHeight。

作者入口 `Scripts/configure_forge_affix_comparison.py`；已存在 MasterworkAffixList 时不重复生成。仅首版 ComparisonFrame 的 y=318 布局会迁移为最终 y=252、560×304框体与512×206滚动区；其他手工位置保留。`refine_forge_affix_spacing.py` 调用相同的版本迁移入口；保存前通过 FullyLoad/ResetLoaders 释放本进程包文件占用。最终间距可同时显示多条词缀，超出可视区域的内容滚动显示。来源资产哈希、迁移报告和 PIE 证据保存在 `Saved/ForgeAffixes/`，验证入口 `Scripts/smoke_forge_affixes.py`。最新实际验证结果见 Progress。

## 六技能树修订（2026-11-23）

本节取代上文旧“三分支/六变体”和技能树直接继承 UserWidget 的说明。参考用户审查过的 [Diablo IV 技能树官方前后对照](https://news.xbox.com/en-us/2026/04/22/diablo-4-skill-tree-overhaul/)，使用现有 Classic RPG UI 方框、Fantasy GUI 4 石纹/边框与角色菜单字体；未导入参考图。

`/Game/UI/Skills/WBP_SkillTree` 现在继承 `UUmbraSkillTreeView`，保留角色菜单内原 `SkillTreeView` 入口。现有斩切波、环绕剑、跃击震地、坚盾防御、石化复苏、战意各自有独立分支：主技能→强化→两条变体→各自扩展，共36个树节点，底部另有6个快捷入口。五个后续节点均为占位，无加点、互斥、解锁或伤害计算。技能名称、图标、说明直接读取六个 Definition；展示说明不会重新推导战斗规则。

- 在角色窗口顶部进入技能页；滚轮以鼠标位置为中心缩放，空白处左键拖动，也可在画布内用右键/中键拖动。
- 底部技能图标聚焦对应分支；点击节点更新右侧说明，金色标识选中节点，红线标识当前浏览分支。总览/重置视图适配整个画布，不清除技能或消耗点数。
- Designer：`TreeViewport` 为裁剪窗口，`BranchPlaceholderCanvas` 为2200×1700画布；`SkillNode_i_k` 配置 SkillIndex/NodeKind/Definition，`BranchEdge_i_j` 为独立 Image 连线。移动节点后同步移动连线；不要重命名 BindWidget 控件和分支连线前缀。布局、字号、框体、节点图标均保存在 WBP。
- Class Defaults：MinZoom=.3、MaxZoom=1.25、FocusZoom=.85、WheelZoomStep=.12；全览允许低于最小手动缩放以容纳全图。运行时仅覆盖画布变换、详情与选中颜色，不重建 WidgetTree。缩放/位移以 TreeViewport 本地 Slate 单位计算。
- 配置顺序：作者工具初始值→保存的 WBP 布局/默认值→运行时浏览状态；Definition 名称/图标/说明是详情真源。入口 `configure_six_skill_tree.py` 检测 `SixSkillTreeLayout` 后跳过重排，保留 Designer 调整。`refine_six_skill_icons.py` 是一次性图标填充校准，手改后不要随意重跑。

验证入口 `Scripts/smoke_six_skill_tree.py`：完整 UE5.8.2 编辑器构建、保存后的 WBP 实例化、六入口/30占位选择、缩放上下界/平移边界、全览重置、角色/技能页切换生命周期；报告 `Saved/SixSkillTree/pie.json`。1440×900与1280×720离屏图及实际 PIE 全览/聚焦截图用于视觉检查。迁移脚本核对六个技能资产前后 SHA256 一致；资产 LFS 属性已验证。鼠标滚轮/拖动的真实硬件输入、手柄、打包和联机尚未验证；自动检查通过直接调用同一浏览方法完成。技能学习/变体效果未实现。日志包含既有引擎启动自检信息，不是全日志零错误。


## 羊皮纸独立技能页（2026-11-24）

本节取代上文六技能同屏全览。WBP_SkillTree 仍在原路径、通过角色菜单的技能按钮进入；纸面直接复用 WBP_AttributeMenu.Image_188 的 Classic RPG UI `GUI_elements/Paper_01` Brush。根 Canvas 的纸面锚点铺满角色菜单实际分配区域；1695×900设计内容在纸面内等比适配。内容与背景分离，避免 SizeBox 期望尺寸撑大父级，或露出两侧深色底板。非设计比例会在纸面内部留出边距，控件保持比例。

`SkillPageSwitcher` 保存六张独立 Canvas 页 `SkillPage0..5`。下方六个技能图标切换页面并选择该技能的主节点；页面内仍为主技能、强化、两条变体及两条扩展，共6节点。取消总览按钮和六分支同屏页面。重置本页视图仅适配当前页；角色/技能页往返保留当前技能页。布局和连线保存在 WBP，不由运行时代码生成。

### 升级信息规划与本轮展示边界

| 位置 | 显示内容 | 目前状态 / 后续真源 |
| --- | --- | --- |
| 下方技能标签 | 图标、技能名、Lv.等级 | 等级用 — 占位；未来读取技能成长数据，不能用角色等级冒充 |
| 主节点下方、右侧标题 | 当前等级 / 等级上限 | — / —；上限尚未设计 |
| 右侧上部 | 所选技能图标、名称、节点类型 | 已读取对应 Definition 和节点类型 |
| 当前说明 | 技能用途与现有效果说明 | 实际 Definition.Description，长文本可滚动；分支只显示占位说明 |
| 下一级预览 | 效果变化、冷却/消耗的当前值→下级值 | — → —；未来由权威成长/GAS预览结果提供，不在UI重算伤害 |
| 条件和消耗 | 升级要求、所需技能点 | —；未来显示未满足条件与不足原因 |
| 右下主按钮 | 升级技能 / 解锁节点 | 根据所选节点切换文案，目前禁用并标注待开放 |

后续接入时，已有技能使用“升级至 Lv.N”；未解锁分支使用“解锁节点”；达到上限显示“已满级”，条件不足禁用并显示具体原因。此次仅规划，不新增升级事务、技能点来源、成长曲线或解锁条件，不伪造等级/提升数值/价格。

Designer 中可调整每页的 SkillNode_i_k / BranchEdge_i_j；底部 SkillShortcut_i（实际命名 SkillShortcut0..5）配置相应 SkillIndex。BindWidget 名称与节点编号契约保留；不要改动 SkillPageSwitcher 页顺序。升级区文字块 SelectedSkillLevel、NextLevelValues、UpgradeRequirements、UpgradeActionLabel 均可编辑，运行时仅覆盖按钮文案、技能详情、选中状态和画布浏览变换。创建工具初始值→WBP保存值→运行时选择；升级数值暂无覆盖源。迁移入口 `configure_skill_pages.py` 仅在缺少 SkillPageRoot 标记时重排；旧六技能迁移遇到新标记会跳过。备份仅保存在 Saved/SkillPages，不能直接用文件系统覆盖回项目资产。

验证入口为 `Scripts/smoke_skill_pages.py`，覆盖六页独立切换、30占位节点详情、升级按钮禁用/文案切换、缩放边界、重置本页、角色页生命周期；最终结果见 Progress。真实硬件输入、打包、联机及升级效果不在本轮自动验证范围。

本轮几何验证限制：离屏 PIE 的 GetCachedGeometry/GetPaintSpaceGeometry 对图像控件均返回零；没有把零尺寸当成通过。最终布局通过纸面与内容根 Canvas Slot 的全铺满锚点/零边距断言，并另外检查 PIE 截图；没有获得像素边界相等的数值证明。分页测试通过实际 OnClicked 委托触发，鼠标设备命中区域/拖动手感仍需在编辑器手动检查。

### 技能页分区背景与数值框（2026-11-24，后续修订）

本节取代前述“整张技能页羊皮纸”的样式。羊皮纸 ParchmentSkillPages 仅位于设计画布 (78,183)，尺寸1020×526，覆盖左侧分支区域；位于导航栏、底部技能栏和右侧详情之外。FramedSkillPages 使用角色窗口既有背景 Brush 铺满菜单根容器；HeaderPanel、ShortcutPanel、DetailPanel 使用深色填充与 Fantasy GUI 4 的 fg4_borders_simple 通用框。分支节点（含菱形）、六技能入口、详情图标均使用同一通用框，不再引用 Classic RPG UI SpecialFrames 的稀有度框。

会变化的数值使用独立 Frame/Fill 和 TextBlock：AvailablePoints、ZoomLabel、SelectedSkillLevel、ShortcutLevel0..5、每页主节点 NodeCaption_i_0、PreviewCurrent0..2 / PreviewNext0..2、UpgradeRequirements、UpgradeCost。等级徽标将“Lv.”或“等级”与数值放在同一个小框内；效果、冷却、消耗分为三行，每行当前值/下级值各有小框，箭头和字段名称位于框外。数值仍为 — 占位，不增加成长规则。Designer 可分别调整每个 *Frame / *Fill 和文字控件。

configure_skill_pages.py 的幂等标记改为 FramedSkillPages，已有旧纸面版会进行一次显式布局更新，后续运行保留手工修改。脚本检查所有 Image/Button 的 Brush 均无 /SpecialFrames/ 引用、所有指定数值控件均有独立 Frame，六个 Definition 内容哈希不变。分区几何使用 Canvas Slot 断言并以两尺寸渲染/PIE截图复核；仍不使用离屏环境返回零值的缓存几何作为证据。

### 紧凑功能布局（2026-11-24，最新修订）

本节替代前述留边与右侧预览布局。根 Canvas 的背景与内容同用铺满锚点；ScreenCanvas 按实际分配宽高相对1695×900设计尺寸缩放；顶栏设计矩形(0,0,1695,110)，左分支纸面(0,110,1110,620)，底部技能栏(0,730,1110,170)，右侧详情(1110,110,585,790)。各外框到达共同背景边界，取消侧边空带；非设计比例下内容会随原菜单容器适配。

删除导航说明、分支流程副标题、当前说明标题、下一级预览、升级条件/消耗和“尚未开放”介绍段。该历史版本右侧仅保留滚动技能介绍与升级按钮，名称/图标/等级由左分支和底部标签承担。后续 M2 技能专精布局按新方案恢复详情头部，见下文；分支和升级仍为占位。

### 技能专精 M2 布局（2026-11-25）

后续用户修正：页面不再显示缩放比例和重置按钮，`SkillViewTools` 及相关控件设为 Collapsed（保留原生必需绑定，避免空引用）；鼠标缩放/平移和切页自动适配未变。顶部、右栏等级框隐藏，文本改为无框 `技能等级 —`，不显示最大等级或 x/x。六个底部技能图标使用16设计像素内边距、六个核心节点使用17像素，ScaleBox等比显示；按钮按下时保持相同填充。右侧图标采用72×72普通框、50×50内图。保存步骤为 `Scripts/refine_skill_icon_padding.py`，重新执行基础M2脚本后应再执行此修正脚本。无C++修改。

用户在旗帜动态换色完成后要求继续下一阶段，本次实现布局与基础视觉，不提前实现 M3 动态描述或 M4 成长预览。

- 顶部：技能专精标题、当前技能名、`— / —` 等级小框、技能点占位。技能点从左栏移至顶部；底部六个入口仍只显示图标和等级框，不恢复名称。
- 左栏：元素学派标题、共用母版动态旗帜、实际学派名/状态、学派效果占位、来源装备名称。来源读取与学派相同的技能装备槽快照，不推断具体是哪条词缀，也不虚构通用收益。未附魔显示中性旗帜、无元素学派及来源 `—`。
- 中栏：羊皮纸保留；缩放值和重置移到右下角独立 Canvas，位于可平移视口外。节点中心和五条分支连线拓扑保持不变，核心方形、强化圆形、变体菱形、扩展小方形锁标；复用 Fantasy GUI 4 slotBrown / slotBrownRound1 普通框，不使用稀有度框。连线为低饱和深棕色，选中节点为暗金强调。锁标表示占位，不能据此解读为已实现解锁状态服务。
- 右栏：图标、所选节点/技能名、等级占位框、节点类型、滚动正文；底部固定消耗占位和禁用升级按钮。正文仍使用原有 Description，动态伤害、附魔段落、富文本及二级 Tooltip 留到 M3。
- 文字沿用角色面板字体，除标题/名称外正文24号设计值、紧凑数字22号；屏幕整体等比缩放。1280×720、1920×1080、1000×1000 下三列仍铺满背景。
- 古籍符文阵尚未选定具体可导入资源，本轮未下载或生成替代纹理；扩展六边形美术也未引入，以已有小方框和锁标占位。

主要修改 `Scripts/configure_skill_specialization.py`、`Source/Umbra/UI/UmbraSkillTreeView.cpp`、`Source/UmbraEditorTools/UmbraServiceUIAuthoring.cpp` 和 `/Game/UI/Skills/WBP_SkillTree`。配置脚本保留六个 Definition 的 SHA-256；SaveAuthoredWidget 清理脱离控件树的旧对象/GUID再编译保存。旧旗帜配置函数识别 M2 标记并保留新版布局。运行时无新规则或伤害计算。

验证脚本：`Scripts/smoke_skill_specialization.py`。证据位置 `Saved/SkillSpecialization/assets.json`、`pie.json`、`pie_fire.png`、`pie_branch.png`、`pie_neutral.png`。完整构建通过；实际 PIE 验证六技能与30分支选择、标题/正文同步、禁用升级、无底部名称、装备来源与卸装回退、重置及菜单生命周期。未验证打包、联机、真实鼠标或实际升级；离屏预览首次加载可能未等到异步纹理完成，实际视觉验收以 PIE 截图为准。

边框组合：HeaderPanel 使用 Fantasy fg4_borders_simple，ShortcutPanel 使用 fg4_borders_leather 与 leather_bg；DetailPanel 使用商人对话框头像框同款 fg4_borders_tooltip；节点和等级小框保留通用 simple 框，均不是稀有度框。幂等标记为 CompactSkillPanels；后续不重跑旧 refine_skill_panel_spacing.py（该脚本只适用上一版）。配置脚本校验右侧字段移除、外框边界与多种框素材，PIE 检查保持六页切换与占位节点选择。

紧凑版最终适配使用 UUmbraSkillTreeView.FitLayout：LayoutReferenceSize（默认1695×900）为 Designer 坐标范围，NativeTick 以实际分配尺寸设置 ScreenCanvas 的二维 RenderScale。预览渲染工具也调用同一方法。移除不执行尺寸缩放的 ScaleBox Fill，避免内容右侧裁切；外框位置仍由 WBP 保存。更改整个设计坐标范围时同时调整 Class Defaults 的 LayoutReferenceSize。


## 锻造紧凑布局与角色身份（2026-11-25）

本节取代前述两行词缀和旧角色姓名/等级布局。右侧展示框由锻造自己的 ForgeEquipmentFrame 提供，Brush 复用 Classic RPG UI info_window_2；运行时仅隐藏嵌入装备实例的 Image_40，不改原 WBP_Equipment 资产及人物预览比例。新 WBP_ForgeHeroInfo 从当前 WBP_HeroInfo 复制头像/框体与字体资源，仍继承 UUmbraHeroInfo，真实读取 PlayerState 姓名/职业和 Progression 等级/经验。锻造侧栏紧凑排版保留头像在上、文字与经验条在下，长名称由 CharacterNameFit 只缩小适配；原隐藏姓名/等级控件保留绑定兼容。

左右操作按钮缩为180×36（切页）、180×40（加工）、140×36（属性），背包分类按钮96×32；使用角色界面同系列字体，身份标题21、职业15、等级14、经验12，正文/按钮14、四主属性16。角色原始大画布字体经过侧栏尺寸适配，不能将原模板52号等未缩放字号直接用于锻造小列。各值保存在WBP Designer，运行时不重设字号。

WBP_ForgeAffixRow 改为512×48单行，名称/当前值/符号/结果四列，字号14；四行总高192，小于列表可用206。ScrollBox隐藏滚动条且不消费鼠标滚轮，四条属性无需滚动即可完整显示；超长标签省略并提供全文提示。消耗四槽的CostFrame全部Collapsed，背景和金币图标保留。

WBP_ForgeInventory 底框使用 Fantasy GUI 4 textures/borders/fg4_borders_tooltip。金币、背包标题及容量值为14号，文字矩形留在650×42底框内并启用裁剪/省略，金币图标24×24。对应字段继续从真实库存快照更新。作者入口 configure_forge_compact.py 调用 CompactForgePresentation，已有布局只补齐长名称适配与分类按钮校准；手工修改后不要反复运行校准入口。验证入口 smoke_forge_compact.py，结果与截图保存在Saved/ForgeCompact。

### 三栏技能布局（2026-11-25）

本节替代紧凑版的左右两栏和非等比缩放。WBP_SkillTree 的 LeftColumn 放技能点、缩放值和重置按钮；MiddleColumn 放羊皮纸分支页及六个技能入口；RightColumn 仅放技能介绍和升级按钮。顶部 HeaderPanel 与中间底部 ShortcutPanel 使用 Classic RPG UI GUI_elements/info_window_2，左右框复用原详情的 Fantasy fg4_borders_tooltip。

技能节点和入口改用战斗栏同系列 quality/fg4_slotYellow 金色素材（依本次明确要求替代之前禁用稀有度素材的样式）。不显示技能名称，悬停保留名称提示。等级徽标直接复制 WBP_SkillSlot 的 border.Background，即 buttons/fg4_slotTooltip1 键位框；未实现等级仍显示 —。正文复制角色 WBP_CombatStatEntry 的 StatValueText 字体，40号按本设计画布尺度换算为24号，标题保留。没有引入真实升级或变体逻辑。

FitLayout 对 ThreeColumnSkillLayout 使用统一的 X/Y 缩放，多余宽度分配到左右列，多余高度扩展分支区；文字不做横向拉伸。设计尺寸1695×900，列宽300/1030/365，顶栏110、技能栏170。三列外框及视口尺寸由运行时 FitLayout 适配，其内部文字、Brush、技能节点位置仍在 WBP Designer 调整；更改列比例须同步 FitLayout 的基准常量。

迁移入口 Scripts/configure_skill_columns.py 调用 MigrateSkillColumns，只在缺少 ThreeColumnSkillLayout 标记时转换，保留再次运行后的手工调整。旧 MigrateSkillPages 遇到此标记跳过。验证脚本 Scripts/smoke_skill_columns.py，资产检查、PIE报告与截图在 Saved/SkillColumns。

### 锻造属性背景与预览切换修复（2026-11-25）

WBP_WeaponUpgrade 的 SecondaryAttributesDrawer 新增 SecondaryAttributesBackground：无纹理实心深色 Brush，alpha=1，四边内缩8，Z=-1；其上 SecondaryAttributesFrame 复用 info_window_2。边框素材内部透明，因此背景与边框分层，标题、羊皮纸外缘不再透出场景。颜色和边距可在 WBP Designer 调整。作者脚本：Scripts/configure_forge_attributes_background.py。

角色菜单和锻造嵌入装备页使用同一原始 WBP_Equipment、Idle 和 Blueprint Capture RT。此前关闭缓存菜单只暂停 Capture，保留 RT 占用，后开的锻造预览被重复目标检查拒绝。UUmbraEquipmentMenu::SetPageActive(false) 现在调用 ReleasePreview，重开重新创建；不修改原装备页资产、Idle、镜头或人物比例。预览组件本身的暂停语义不变。

回归入口 Scripts/smoke_forge_idle.py（默认验证修复；expect_fixed=False 用于旧版本复现）。检查角色菜单 → 铁砧锻造 → 属性 → 关闭 → 重开角色菜单，记录动画播放位置、头骨骼姿态、RT释放与背景层；证据位于 Saved/ForgeIdleFix。此检查不覆盖打包程序、多人或分屏。


2026-11-27：武器实例 UpgradeLevel 已接入战斗补正（详见 WeaponAttributeScaling.md），但本服务菜单的强化报价、材料扣除、按钮操作仍未实现。PIE强化数值验证使用编辑器测试实例，不代表铁砧服务已可用。

## 2026-12-02 精铸按钮接入0～25级真实升级

本节取代上面的精铸按钮占位说明，回火仍为占位。UUmbraUpgradeRules统一报价和服务端事务；UUmbraForgeMenu通过既有背包选择装备（武器、防具、饰品），UpgradeButton发送当前GUID及库存Revision，经PlayerController校验服务角色、人物状态和距离后原子扣费并升级。一次必定+1，最高25；旧报价重放、材料不足、非法物品、超距均不扣费。材料完全消耗后的GUID记入AbsorbedInstances，升级物品和剩余材料更新KnownInstances，不能重新导入旧载荷找回消耗或撤销升级。已装备物品本轮先在右栏卸下进入背包，再强化、穿回；没有宣称原位升级已穿戴装备。

费用初值：+1～+24每三档使用锻造石1～8，对应数量2/4/6；+25用古龙岩锻造石1个。六品质同规则，不使用失色石另一条升级线。金币=100×目标强化等级×内容档系数，物品等级1～10/11～20/21～30系数1/2/3。配置来源为UUmbraUpgradeRules CDO默认值→DefaultGame.ini→平台/运行配置；Materials软引用和StoneQuantities数组可通过同一Game配置覆盖。此为首轮经济调参，材料来自现有材料掉落表，没有改掉落权重。出售价值继续使用原始词缀和既有UpgradeWeight，不再次将有效词缀增幅计价。

Designer拥有现有框、背景、四行词缀区域、按钮和人物面板布局。仅定向作者Configure()恢复UpgradeRankPreview可见并放到物品槽下方空隙(42,226,560,24)，字体14，新增MasterworkMaterialIcon到现有MasterworkCostSlot0，隐藏精铸未使用的CostSlot1/2及数量；原框和角色资产不改。运行时覆盖UpgradeRankPreview的等级/主属性前后值、MasterworkAffixList的四条副词缀、MasterworkCostQuantity0/3消耗数量、材料图标/持有量提示、UpgradeButton可用性和状态文本。原始模板有超过四条展示项时仍受现有区域容量限制，不新增滚动布局。材料图标和金币保持无稀有度边框。

Scripts/configure_forge_upgrade.py通过UE保存目标WBP及九种实际使用锻造石的说明；Scripts/EquipmentImport/stone_grades.py同步未来导入说明。Scripts/audit_forge_upgrade.py仅回读材料。带渲染验证入口Scripts/smoke_forge_upgrade.py；Automation为Umbra.Forge.Values、Umbra.Forge.AtomicUpgrade，以及武器补正/Tooltip/Transfer回归。实际执行结果见Progress。

测试补给：在编辑器执行Scripts/grant_forge_test_materials.py，会为当前PIE角色将锻造石1～8补足至各120个、古龙岩锻造石补足10个、金币补足100万；未运行PIE时启动当前地图PIE。沿用GrantFixture→真实背包，重复执行仅补差额，不保存地图或改生产掉落。会话保持运行，停止PIE后临时库存随会话结束；下次测试可再次执行。结果回读Saved/ForgeUpgrade/player-materials.json。

2026-12-02 主属性对比移入框内并复用 tooltip：MasterworkPrimaryDamage 嵌入 WBP_TooltipDamageEntry，显示 TooltipData 的 TotalDamageText 当前→升级后伤害范围；MasterworkPrimaryArmor / MasterworkPrimaryResistance 嵌入 WBP_TooltipKeyValueEntry，读取 DefenseEntries 的标签与数值，复用其护甲、魔法抗性图标。三个同名加 Scale 后缀的 ScaleBox 在 Designer 中控制容纳区域（框内顶行，防具左右各一半），按需等比缩小。共享 tooltip WBP 拥有字体、图标、行内对齐；运行时仅覆盖标签、数值、图标选择及行可见性，不改共享资产。MasterworkComparisonStatus 仅无有效主属性时显示状态；UpgradeRankPreview 仅显示等级及不可升级原因。四条副词条位置、行高及框体保持不变。显式执行 Configure 作者工具会在首次添加行时设置容纳区域，已存在的行不会重置布局。此条覆盖上述旧主属性文本描述。

2026-12-02 三列排版（覆盖前述顶行缩放方案）：精铸主属性改用 WBP_WeaponUpgrade 内 MasterworkPrimaryDamage/Armor/Resistance + Table/Label/Before/After 命名的 Canvas 与文本；防具的 Icon 从现役 tooltip 图标 Brush 复制，字体同样取其字体族。旧 Scale 容器保持折叠。主属性17号、词条16号、表头14号、物品名称20号、按钮与消耗标题16号、数量与等级14号。512宽内容区列起点为0/224/368，数值列各144宽、右对齐；护甲与魔抗分为34高两行。表头在268，主属性296/330，四条副词条374起每行36高，框体不变；回火同步表头、字号、词条区域，逻辑仍占位。

Designer拥有上述文本字体、坐标、图标和列宽；运行时覆盖主属性文本/行可见性/升级后颜色以及词条内容颜色，不再按内容缩放文字。WBP_ForgeAffixRow 的 ChangeMarker 在 Designer 折叠，运行时仍维护其数据但不显示。显式执行 UmbraForgeUpgradeEditorLibrary.Configure 会应用这些排版参数并保存两个锻造资产，不修改共享 tooltip 资产与右栏。长文本仍保留现有词条 tooltip，当前数值显示范围需用实际装备持续检查。
