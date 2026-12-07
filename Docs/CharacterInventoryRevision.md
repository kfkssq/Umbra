# CharacterMenu：分类、价值、角色资料与金币图标（2026-11-24）

本轮修改现有菜单资产，不新增交易结算、职业能力或锻造规则。交易／锻造的既有占位功能仍按 [ServiceUI](ServiceUI.md) 的边界运行。

## 分类与筛选

所有背包视图统一为「全部、装备、武器、饰品、材料、其他」。`UmbraItemClassification::DisplayCategory` 是共用显示分类入口：四件防具属于装备，主副手属于武器，遗物属于饰品，锻造石属于材料，金币属于其他。保留原枚举序号和 Currency／Consumable 身份，避免影响金币合堆、拾取和历史资产序列化；Consumable 在 UI 合并到其他。Tooltip 具体武器显示为「武器 · 单手剑」等。

`UUmbraInventoryMenu` 的六个原生按钮由名称绑定，真实筛选当前快照。筛选只压紧可见网格位置，保留 `SlotIndex`、实例 GUID、容量和存储顺序；全部恢复空格和原位置。筛选隐藏当前选中物品时取消选择并关闭悬停 Tooltip。CharacterMenu、交易双方背包和锻造背包复用这套逻辑。商人背包仍遵循原 `bBindInventoryData=false` 展示模式，没有虚构商品或价格结算。

## 物品价值

`FUmbraItemInstance::GetGoldValue()` → `UUmbraItemValueRules::Evaluate` 为唯一估值入口；Tooltip builder 写入 `GoldValue`，Widget 仅格式化整数。数值为**单件基础价值**，不是商人买入／卖出报价，也不乘堆叠数量。金币固定每枚 1。定义预览只计算实际固定属性，不预先随机生成词条；运行时读取实例真实等级、品质、强化次数和已保存的词条数值。

默认公式（向最近整数舍入，合法物品最少 1，最多 INT32_MAX）：

`(20 + 8 × (物品等级 − 1)) × 品质倍率 × (1 + 0.25 × 词条强度) × (1 + 0.15 × 强化次数)`

- 普通／魔法／稀有／史诗／传奇／独特倍率：1 / 1.5 / 2.5 / 4 / 7 / 10。
- 词条强度累加固定与随机词条。四维用数值 / 10；点数类用数值 / 50；比例类（攻速、暴击、闪避、格挡及护盾／治疗等）用数值 / 0.1；伤害 A 用比例 / 0.1，伤害 X 用 `(倍率−1) / 0.1`。使用实际数值，而非候选档位的百分位，所以更高阶词条仍能增加价值。该归一化仅供估值，不重复计算 GAS 战斗收益。
- 参数来源：C++ 默认 → `Config/DefaultGame.ini` 的 `[/Script/Umbra.UmbraItemValueRules]` → Unreal 常规平台／本地 Game 配置覆盖。参数名称为 BaseValue、ValuePerLevel、AffixStrengthWeight、UpgradeWeight、RarityMultipliers、PrimaryReference、PointsReference、FractionReference。当前无物品单独价格覆盖。
- `ValueSection` 是 WBP_ItemTooltip 最后一行，靠右，包含金币图标与 ItemValueText；无效数据清空并隐藏，避免复用残值。

## 角色资料

保留 `WBP_HeroInfo` 资产路径，父类改为 `UUmbraHeroInfo`。头像直接复制交易页 PlayerPortrait 的资源和 UV 裁切；现有四维 GAS 面板不变。版式按后续反馈改为头像框水平居中，姓名、职业、等级、经验数字与细进度条依次居中排在头像框下方；身份面板设计高度760，保留四维面板在其下方。

姓名读取 owning PlayerState.GetPlayerName；职业读取 PlayerState.CharacterClassName；按用户确认将 BP_UmbraPlayerState 默认职业设为「战士」。这是可配置身份资料，不据武器推断职业，也不添加职业玩法。等级、经验、本级所需经验来自现有 ProgressionComponent，满级显示「已达最高等级」。0.2 秒身份刷新容忍迟到／替换的 PlayerState，Destruct 清理计时器；没有 PlayerState 时显示空值，不展示虚构等级。

## 图标与来源

检索参考：[BG3 金币](https://bg3.wiki/wiki/Gold)、[神界原罪 2 界面](https://www.gamepressure.com/originalsinii/interface/z491a9)。实际采用 [drummyfish 的 Fantasy RPG Icons 2](https://opengameart.org/content/fantasy-rpg-icons-2) 中的 CC0 手绘金币，未导入商业游戏图标。原始 ZIP 和原图保留在 SourceAssets/DrummyfishFantasyRPGIcons2；通过内置 image_gen 去背景并生成透明衍生图 `icon_moneygold_transparent.png`，保留金色钱币构图及雕纹。

原包资产位于 `/Game/Asset/DrummyfishFantasyRPGIcons2/icon_moneygold`；现有共享 `/Game/Items/Currency/T_GoldPile` 通过 UE 重新导入同一透明图，原有交易金额／报价、锻造成本、金币物品等引用全部继续生效。新增背包和 Tooltip 图标使用同一图像。来源、许可、原图与衍生图哈希、编辑提示词见 [来源记录](CharacterInventoryIconSource.json)。旧 `render_gold_icon.py` 是历史 3D 金币预览工具；若重跑，必须再运行当前 `configure_character_inventory.py` 恢复 UI 图标。

## 复现与验收

关闭编辑器后完整构建 UmbraEditor Win64 Development；用关联 UE 编辑器执行 `Scripts/configure_character_inventory.py` 保存布局和素材。`Scripts/smoke_character_inventory.py` 在临时 PIE 中验证真实数据、筛选、Tooltip 和锻造，临时测试物品不保存至资产。

本轮完整构建通过；最终资产保存 0 error；新增估值及背包 UI 自动化 5/5 通过；PIE 56 项通过并检查四张截图。额外 Tooltip／物品回归有两项既有断言失败（旧测试剑类型、白色标题），以及共享预览 RT 警告；详情见 [Progress](Progress.md)。未验证多人、打包或其他分辨率。本地证据在 `Saved/CharacterInventory`。历史测试结果不代表当前验收。


## 装备面板底部负重（2026-11-24）

现有 WBP_Equipment 底部新增 EquipLoadFooter：白色秤砣图标、白色进度条和「当前 / 上限」数字。使用现有 EquipmentComponent 快照的 EquipLoad / MaxEquipLoad，由已有 OnEquipmentChanged、ASC 生命周期和玩家上下文更新刷新，UI 不重新统计物品重量，也不使用 Tick。数字最多一位小数；超重时数字保留真实值，进度条封顶100%；上限0时有负重显示满条、无负重显示空条；数据未就绪显示“— / —”并清空条。

负重仍是既有“已装备物品负重”，不把背包库存另行累加。重量和容量计算来源、属性规则保持不变。布局可在 Designer 的 EquipLoadFooter／EquipLoadIcon／EquipLoadBar／EquipLoadText 调整；图标和进度条为白色，深灰轨道用于空条对比。复用该装备 WBP 的界面沿用同一负重显示。

图标为 [Delapouite 的 Weight](https://game-icons.net/1x1/delapouite/weight.html)，CC BY 3.0，原始白色透明PNG未修改，署名及哈希见 [EquipmentLoadIconSource](EquipmentLoadIconSource.json)。资源位于 /Game/Asset/GameIconsDelapouite/T_Weight，源文件 SourceAssets/GameIconsDelapouite/weight.png；导入与布局脚本为 Scripts/configure_equipment_load.py，PIE验证脚本为 Scripts/smoke_equipment_load.py。

2026-11-25 验收：UE保存成功；PIE 21项通过并检查实际截图，覆盖初始、半负重、超重、卸下和重新打开。构建证据沿用11-24完整构建；未测试联机、打包、多分辨率、0容量或数据未就绪场景。详见 Progress 对应记录。

## 2026-11-25 堆叠与 Tooltip 可读性

- 参考 [Larian 发布的 BG3 背包截图](https://baldursgate3.game/news/community-update-29-playing-with-mods_124) 的格内数量位置，将背包、交易和锻造三种物品格的数量统一放到右下角，水平内缩格宽9%、垂直6%；使用项目已有思源宋体、米白文字和黑色描边。大格155单位字号38，小格字号18，均通过各自 WBP Designer 保存。
- 共用物品格视觉投影新增 bIsCurrency：货币图标居中缩放至62%，隐藏品质框及品质背景着色；替换成其他物品恢复100%。Tooltip 的货币稀有度为空并折叠，不套用品质背景。GoldValue 在 Currency.Gold 实例 Tooltip 中使用该堆 Quantity；底层 GetGoldValue 继续返回每枚1金币以维持交易单价契约，避免数量重复相乘。
- Tooltip 主体固定500设计单位并自动增高，移除800宽标题约束、标题最小高度80且支持换行；介绍文本显式换行宽418，移除倾斜溢出，正文按自然高度布局。主 Tooltip 和各动态行文本允许按字符换行，主体边框及文字启用裁剪兜底。现有视口适配继续负责长面板缩放。
- 可复现：完整构建后通过 UE 执行 Scripts/refine_item_readability.py；Scripts/audit_item_readability.py 只读检查原始属性；Scripts/smoke_item_readability.py 使用临时数据验证数量、金币整堆价值、品质隐藏、图标替换恢复及长介绍。

数量追加 StackCountFit/StackCountScale：占格宽82%、高度42%，仅向下缩放；保留右9%/下6%内边距，避免五位数或更长数字越过边框。Tooltip价值数字关闭自动换行，以完整单行显示。测试使用仅允许PIE且拒绝生成装备的 AddItemReadabilityFixture，经真实 AddInstance 入库，临时物品不持久化。

最终验收：完整构建通过，UE保存0错误，PIE16项通过并复核金币及长介绍截图；金币品质底图已折叠。未重跑完整自动化、交易/锻造整页PIE、多人、打包或其他分辨率。详见 Progress 对应记录。

## 2026-11-25 负重条与 Tooltip 填充修正

负重 EquipLoadFooter 更新为900设计单位宽（装备面板宽1300），整体水平居中，下方留白80（原24），条高16。轨道与白色填充使用 FSlateRoundedBoxBrush 按高度生成胶囊圆角，填充使用 Scale，以便半负重时填充端点也为圆角；保留快照数据绑定。更新逻辑对已有面板同样生效，可重复运行 Scripts/refine_load_tooltip_layout.py。

Tooltip右侧多余空缺根因为 Border_1 与其子 VerticalBox_0 的 BorderSlot 都保留 HAlign_Left。两处同时改为 HAlign_Fill，避免子插槽在重建时覆盖父控件设置。正文换行宽430，与500主体宽减左右各15边框内边距、各20正文内边距相符；不采用两端对齐拉伸文字，保留自然换行和边框裁剪。Scripts/smoke_load_tooltip_layout.py 验证原有金币/堆叠回归及本次圆角、居中、上移和父子填充。

## 2026-11-25 单行词条与稳定 Tooltip 尺寸

替代上一轮“所有文本开启换行”：只有名称/介绍/说明段落换行，基础伤害、词条名称、数值、范围和属性行均单行。动态词条移除旧430固定宽度，名称占剩余宽度、数值/范围按内容自动宽并保留14间距。主体统一650设计单位，正文580，外层宽520。KeyValue和Stat原生刷新不再重新开启换行。

内部ScaleBox改为固定UserSpecified=0.8，避免ScaleToFit以未缩放高度参与desired-size计算而触发不必要的外层缩放。视口适配使用真实内容尺寸，放得下时倍率1、宽度一致，仅内容真实超出屏幕时进行应急缩放。旧ViewportFitReferenceSize序列化字段保留兼容，但不再参与计算。长物品的面板高度随内容变化，不强行让短物品保留整块空白。

Scripts/smoke_singleline_tooltip.py 使用真实库存金币以及包含护盾生成加成、智力、资源恢复、打击伤害及范围的临时武器展示数据，检查单行属性、详细武器与短金币相同的期望宽度，并截图复核。测试展示名仿照用户截图；不修改实际装备定义或战斗数值。

## 背包分类与排序（2026-11-25）

- `UUmbraInventoryMenu` 的六种分类保留全部容量格；匹配物品按 tooltip 价值降序置前，后方继续显示空格。非当前分类的占用格仅作为不可交互占位，不会被当成空闲存储格用于拖放。
- `SortByValueButton`（整理）：金币优先，其余物品按价值降序；`SortByTypeButton`：金币优先，其余依次为装备、武器、饰品、材料、其他，同类按价值降序。同值保持原存储索引顺序。非金币使用单件价值，与 tooltip 一致；金币使用堆叠数量。
- 排列是客户端显示顺序，保留服务器存储索引、GUID、数量和穿戴协议。模式在该菜单对象存活期间保留，实时背包刷新继续应用；不写存档、不跨菜单同步排序偏好。分类筛选始终采用价值顺序。
- `FUmbraEquipmentItemDisplay` 通过已有分类函数和 `GetGoldValue()` 投影 Category/GoldValue，UI 不复制估值规则。
- 角色/锻造使用文字排序按钮；商店两侧复用六分类和两种排序的 native 点击绑定，以已有 fantasy_gui_4 图标和项目金币图标呈现，中文 tooltip 标明功能。商店预览格可独立筛选并恢复，不新增商人库存或交易系统。
- 布局入口 `RefineInventorySortingUI`，保存脚本 `Scripts/refine_inventory_sorting.py`；PIE 回归 `Scripts/smoke_inventory_sorting.py`，报告 `Saved/CharacterInventory/sorting-pie.json`。

## 议价交易与商人库存（2026-11-25）

交互参考《神界：原罪 2》的双方报价与天平补金币流程：[交易流程参考](https://cheerfulghost.com/Azurephile/posts/4378/divinity-original-sin-2-definitive-edition-review)。本项目按现有估值等价交换，暂不增加好感度、议价技能或买卖差价。

- `WBP_Shop` 继承 `UUmbraTradeMenu`。双方背包可拖入本方议价区，再拖回本方背包；双击也可添加/撤回。跨阵营拖放拒绝。默认拖动整堆；`SetOffer` 支持指定部分堆叠数量，当前未新增数量输入弹窗。
- 报价仅作显示预留，不改变权威库存；议价区最多每侧 18 格。两侧数字是物品和金币的总报价，非金币按现有单件 `GetGoldValue()` × 数量，金币每枚 1。天平重新计算净差并从价值较低一方的现有金币中补齐；金币不足保留原报价并提示。
- 确认必须为非空等价交换。`UUmbraTradeRules` 在服务器验证 GUID、正数数量、报价唯一性、双方库存 Revision 和容量；先在副本中同时移出、合并、放入，均成功后一次提交两边，通知期间两边禁止重入修改。失败不扣物品/金币，不产生半笔交易。重复请求因 Revision 失效拒绝。
- 非堆叠物品保留完整实例、品质、词条、强化和 GUID；拆分堆叠给转出的部分新 GUID，余量保留原 GUID；合并记录被吸收身份。显示预留、整理、分类不改变物品身份。
- RPC 由所属 PlayerController 发出，服务器检查所属 PlayerState、商人交易资格、交互距离和玩家可操作状态。商人快照按请求返回给当前交易会话，不广播玩家库存；过期会话回包不更新新界面。其他交易者改变商人库存时，旧报价在确认时拒绝并刷新。
- `BP_GideonMerchant.InitialStock` 是配置源，原型默认 5 把不同武器类型、5 件装备（覆盖四个部位）、5 个遗物、10,000 金币和原有全部 19 种锻造石各 20 个。`AUmbraServiceActor::BeginPlay` 仅在 authority 初始化一次；生成装备使用现有生成规则，等级取定义 ItemLevel（至少 1），存入 MerchantInventory。关闭/重开商店不会补货或重掷；关卡重启重建初始库存，尚无存档持久化/定时补货系统。
- 作者入口 `ConfigureTradeUI`；配置脚本 `Scripts/configure_trade.py` 在 UE 中保存 UI 与商人 BP，并导出 `Saved/CharacterInventory/trade-catalog.json`。结算回归 `Umbra.Trade.AtomicBarter`，真实 PIE 流程 `Scripts/smoke_trade.py`。

### 交易反馈改为音效（2026-11-25）

- 中间 `TradeStatus` 清空并 Collapsed，蓝图保存与运行时均不显示提示文字；`LastResult` 保留为程序状态。
- 天平：有效非空报价平衡成功调用现有 `GoldPickup`；金币不足、空报价等失败调用 `OperationFailed`。
- 确认交易：本地校验失败或服务器拒绝调用 `OperationFailed`，服务器确认成功调用 `PickupSuccess`。复用中央音频库、现有拾取资源及限流，不导入新音源。
- `bAwaitingTradeResult` 仅标记实际提交的交易；打开商店/获取库存不播放结果音，关闭会话后的旧回包不触发音效。
- 配置脚本 `Scripts/refine_trade_feedback.py`；验证脚本 `Scripts/smoke_trade_feedback.py`，通过日志分段核验 `AudioDispatch` 与实际音源路径。

## 2026-11-27 已穿戴负重与进度条中心对齐

- 统计范围经确认：仅已穿戴的全部十个有效槽位，包括主副手、四件防具和四个遗物；背包内装备不计入。沿用 `UUmbraEquipmentComponent::Refresh` 对每个实例 Definition.Weight 求和的权威快照，UI 观察 OnEquipmentChanged，不另算重量、不用演示常量。相同定义的不同实例各计一次，换装替换旧重量，卸下扣除。
- 重量配置源为 ItemDefinition.Weight（装备固定值，不随等级/强化/需求惩罚缩放）；正式生成模板来自 `Scripts/EquipmentImport/random_equipment_v2.json` 的 load，原生遗物来自导入源 raw_params.weight，StarterPreview 复制其源模板重量。容量仍为 EquipmentComponent.BaseCapacity（默认40）+ 当前 GAS Strength × CapacityPerStrength（默认0.5），由 PlayerState 组件 Blueprint Defaults 覆盖；无新增移动惩罚。
- `WBP_Equipment` 的 EquipLoadFooter 保持宽900、高64、底部留白80。EquipLoadRow 改为200/500/200三段，左右区域等宽使中间进度条自身居中。48×48图标右对齐，数字左对齐，距进度条两端均16设计单位；条高16，保留白色圆角样式、真实超重数字和填充封顶规则。
- Designer 为布局配置来源；`Scripts/configure_equipment_load_layout.py` 调用 C++ 作者入口并通过编辑器保存，重复执行会重设上述布局参数。`Scripts/smoke_equipment_load_real.py` 从实际初始背包和真实遗物掉落经 UI 转移穿戴十槽，核对逐次总重量、数字、比例、卸下归零、重开及布局属性，并用实际渲染截图检查中心和间距。
- 本次验证结果与证据见 Docs/Progress.md 对应日期条目。
- 补齐旧起始武器 `/Game/Items/Weapons/DA_Item_TestSword.Weight` 的缺失值：0 → 4，取现有 `weapon_types.OneHandedSword.load`。迁移仅修复0值，保留今后手工设置的正值；其余现役装备保留原重量，测试专用目录不批量改写。
