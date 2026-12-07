# 角色菜单与游侠 HUD 统一（2026-12-07）

用户授权实施七项菜单/HUD 改进，并允许添加一个占位威能测试效果。范围仅为表现和既有数据绑定，不新增传奇威能战斗系统。

## 主属性退款与次要属性测试（2026-12-07）

主属性条目新增减号，位于加号之前。`RefundPrimary` 只退回 `AllocatedPrimaries` 中已投入的点数，不能扣除成长基础值或装备属性。次要属性调整通过每个 PlayerState 独立的 `UUmbraStatTestingComponent` 和临时 GAS 效果实现；仅编辑器单机运行启用，切换角色各自保留，结束运行清除。Shift 点击调整十步；“重置测试”只清除此角色的测试效果，不退主属性点数、不修改装备或配置资产。重置属性不回滚期间发生的伤害、治疗或资源消耗。

依据现有 44 行配置核查后的单步：最大生命 50；最大资源、护甲、魔抗、技能急速 5；荆棘 1；生命/资源回复 0.5 点/秒；移速 25 cm/s；底层攻速倍率 0.05；暴击/闪避/格挡/幸运概率与九类抗性 1 个百分点；其余伤害、格挡减伤、护盾与治疗加成 5 个百分点。攻击力/法强调整对应 Bonus 5 个百分点，基础为零仍为零，只影响实际读取相应系数的伤害，不自动放大纯武器通道。基础武器伤害、当前负重、最大负重为派生只读项，按钮禁用。伤害 A 区减号仅撤回测试加成，沿用系统不接受负 A 加成的规则。其他属性按现有上下限限制。

暴击伤害改成倍率，例如 `1.50×`，读取当前普攻规则；桶模型显示 `BaseCriticalMultiplier × (1 + 暴击专属 A 加成)`，一次 +5 个百分点显示约 `1.58×`。这是独立参考值，不是所有技能/目标通用的最终暴击比值；其他 A 区、X 区及目标条件仍由原战斗公式结算，tooltip 明确说明。旧伤害模型读取 GAS 的 CriticalDamageMultiplier。没有改战斗倍率公式。

Designer 入口：`/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry` 与 `/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatStatEntry` 的 `AdjustmentControls`、`DeallocateSize/AllocateSize`、`DeallocateButton/AllocateButton`、`DeallocateIconSize/AllocateIconSize`。素材按钮 76×76、金色加减图标 52×52；尺寸、Brush、对齐和间距直接在 WBP 调整，运行时只更新数值、说明、可见及禁用状态。`WBP_CombatInfo.StatTestControls` / `ResetStatTestsButton` 控制重置栏外观。`Scripts/configure_stat_adjustments.py` 是显式配置及验证入口，重跑会重设这些按钮字段；不会重做用户手调的身份区、威能区或整个菜单布局。

验证：UE 5.8.2 UmbraEditor Win64 Development 构建通过，三个 WBP 经编辑器保存。`Saved/StatAdjustments/pie.json` 的 17 项检查通过，覆盖实际主属性增减/退款、真实移速、持续生命回复、倍率刷新、派生项禁用、角色隔离和重置；`Umbra.UI.StatAdjustments.Gameplay` 自动化通过，包含真实伤害增益/恢复、生命上限相反调整重置、概率边界及成长表退款。已查看次要属性实机截图，数值和按钮无重叠；`primary.png` 因延迟截图实际捕获了次要页，不作为主属性外观证据。未验证物理键鼠点击、Shift 实键、所有 44 项逐一战斗行为、联网或打包；既有动画蓝图除零与启动警告未清理。测试调用按钮委托及实际 GAS，不宣称物理鼠标验证。

## 后续五项修订（当前版本）

最新条目拆分：威能已迁入独立 `/Game/UI/CharacterMenu/StatEntry/WBP_LegendaryPowerEntry`。`WBP_PrimaryAttribute.CharacterStatusSection` 中使用 `LegendaryPowerEntry` 实例，Vertical Box Slot Padding 为左 40、上 20、右 40、下 24，提供条目与外侧面板及上下内容的空隙。独立 WBP 的 `PowerFrame` 保留深褐底框，内部 Padding 为左右 28、上下 20；`PowerRow` 内保留 `LegendaryPreviewIcon` / `LegendaryPreviewName` 单行结构和测试 tooltip。

自行调整：外侧留白在父菜单的 `LegendaryPowerEntry → Slot → Padding`；底框颜色/描边及内侧留白在独立 WBP 的 `PowerFrame → Brush / Padding`；图标与文字在同一独立 WBP 内。运行时不覆盖这些字段。`Scripts/extract_legendary_power_entry.py` 是显式迁移入口，重复执行只重设实例外距，不重写已有独立条目内部样式。旧 `PolishCharacterMenu` 检测到独立实例后跳过条目外观重写；旧按钮/底框脚本仍会明确修改底框，不应在手调后无意重跑。证据目录 `Saved/CharacterMenuPolishV4`。

本轮构建通过，独立 WBP 已由编辑器保存并符合 LFS 规则。首次整行复制残留旧 WidgetTree 私有引用，保存被引擎拒绝，未生成目标资产；改成逐叶控件创建后保存成功。旧全菜单检查随后碰到用户已手调的身份区 VerticalBoxSlot，原 Canvas 假设不再适用；未恢复旧布局，改用定向条目检查。最终 editor3.log / result.json 覆盖独立实例接入、单行结构、PIE 嵌套条目和角色切换；实机截图已确认四周留白，原手调身份区保留。未做打包、联网或真实威能逻辑验证，既有动画蓝图警告未清理。失败记录 editor.log / editor2.log 保留。

随后追加的尺寸/底框调整：`AllocateSize` 从 54×54 改为 76×76，`AllocateIconSize` 从 28×28 改为 52×52（均为 WBP 局部单位）。按钮所在 HorizontalBoxSlot 垂直居中、Padding=(12,0,16,0)，图标 ButtonSlot 水平/垂直居中且无 Padding；ButtonStyle 的 NormalPadding/PressedPadding 均归零，按下不再偏移图标。保留素材四态 Brush。`LegendaryPreviewCard` 改为不透明深褐底（Linear RGB .065/.036/.018）、细褐金描边（.32/.21/.105，宽 1.5），保留单行图标与名称、原内距及 tooltip。

这次只保存 `WBP_StatEntry` 和 `WBP_PrimaryAttribute`；执行入口 `Scripts/configure_entry_button_power_frame.py`，不会调用更大范围的布局迁移。作者工具的默认配置同步更新，运行时不覆盖用户手调的尺寸和背景。验证目录 `Saved/CharacterMenuPolishV3`。

本轮 UE 5.8.2 构建成功，18 项既有资产/菜单 PIE 检查通过（result.json、editor2.log）；已查看 Greystone 与 Sparrow 最终实机图，放大后的四行按钮居中，数值未重叠，深褐色单行威能底框正常。首次 Python 执行因对齐枚举拼写错误在保存前退出，修正后重跑；失败日志 editor.log 保留。未做真实鼠标悬停/按下逐帧、完整战斗、联网或打包验证；既有动画蓝图与启动警告未清理。

用户随后要求改为左右身份布局、素材加号按钮、带下划线的点数、单行威能及相同 separator。以下取代初版的上下身份布局、矢量加号、点数徽章和双行威能卡描述；HUD 与滚动条不变。

- `WBP_HeroInfo`：头像在左，名称/职业/等级/经验文字在右并左对齐。头像尺寸、纹理和 UV 保留；局部画布宽 1000、高 460，文字 X=340/344，Y=42/145/225/303。经验条仍删除。
- `/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry`：`AllocateButton` 直接复制素材 `W_ButtonBrownSquare_Icon` 的 ButtonStyle；`AllocateIcon` 使用 `fg4_iconsGold_plus`，嵌在 `AllocateIconSize` 中。按钮外部 `AllocateSize`、按钮各状态 Brush、图标 Brush 与尺寸均在这个 Entry 的 Designer 中调整。C++ 只绑定点击、控制可见/可用状态，不覆盖这些外观字段；非主属性仍隐藏加点按钮，零点禁用。
- `PrimaryPointsLabel` 为“可分配点数: ”，`PrimaryPointsText` 保留原动态数字绑定。移除徽章；`PrimaryPointsValue` 内数字下方是 `PrimaryPointsUnderline`，线宽随数字区域变化。Designer 的 99 仅为预览，运行时读取真实点数。
- `LegendaryPreviewCard` 取消可见底框和第二行说明，只保留同一横排的图标与“余烬回响 · 测试”。占位说明仍保留在 tooltip；没有战斗效果。
- `CharacterStatusSeparator` 复制主要属性下 `W_Separator_1` 实例及槽位对齐/间距，替换旧纯色细线。

仅显式运行 `Scripts/revise_character_menu_layout.py` 或旧迁移脚本才会调用 `PolishCharacterMenu` 重设本节字段；手动微调后不要重跑作者工具。日常运行游戏不会重设这些布局。针对性构建、资产和 PIE 验证结果记录于 `Saved/CharacterMenuPolishV2`。

截图复查发现切换后等级/经验文字仍有正确的 Text 和 Visible 属性，但相同值的字形漏绘；仅四项身份 TextBlock 在 Designer 中启用 Is Volatile，避开这部分字形缓存，不重建菜单。数字下划线厚度为局部 4 单位，约对应左侧面板缩放后 1 像素。

最终 final3.log 正常退出，result.json 的 18 项检查全部通过。已目视检查最终 Sparrow 截图：切换后的等级和经验完整可见，点数下划线可辨，素材加号、同款 separator 和单行威能均正常。截图为 `Saved/CharacterMenuPolishV2/greystone-menu.png`、`sparrow-menu.png`。

UE 5.8.2 UmbraEditor Win64 Development 构建通过。针对性检查覆盖 11 项资产结构/素材、真实加点与零点禁用、切换保留菜单和身份文本。一次诊断脚本使用未暴露的 SlateBlueprintLibrary Python API 失败，删除非必要的几何查询后重跑通过（final2.log）；失败日志仍保留。初次启动/切换的既有 Divide_DoubleDouble 警告仍存在，至少一条日志指向 Greystone_AnimBlueprint_C；本轮未修改动画蓝图。没有进行物理鼠标悬停逐帧、完整战斗、联网、打包或真实威能测试。

## 实际修改与配置入口

- `UUmbraSkillSlotWidget::ReadViewState` 移除 Greystone 资产目录限制；前八个有效技能/生存槽位使用同一套动态边框、遮罩和居中冷却数字。空槽仍不绘制状态。保留 `FrameTexture`、`RogueFrameTexture` 和 `ActiveFrameWidthFraction/ActiveFrameColor` 的现有配置，绿色游侠框不变。
- 快射/穿射读取 `IsPrimaryModeFor`，开启时持续闪动且互斥；资源不足不取消所选模式。零冷却不会伪造倒计时。其它真实持续时间与冷却仍来自 ASC/已有技能实体。
- 新的 `UmbraSkills::ReadResourceCost` 归并原 GAS 减耗公式；GAS 检查、扣费和技能栏显示调用同一函数，40% 上限与原规则完全一致。核心射击说明也显示此成本，数字继续走已有富文本格式。没有改快射五箭、25 基础成本或穿射 35 基础成本等资产参数。
- `WBP_HeroInfo.CharacterPortraitFrame` 复制 `WBP_MerchantDialogue.PlayerPortraitFrame` 的 Brush 和 ColorAndOpacity；不改人物图、裁切 UV、摄影棚或菜单外部布局。
- 删除角色菜单 `CharacterExperienceBar`，保留经验文字。C++ 绑定改为 `BindWidgetOptional` 并检查空值，仍支持保留该进度条的 ForgeHeroInfo。身份文字 Y 位置为名称 420、职业 508、等级 578、经验 650，单位为原 Designer 的 1000 宽局部坐标，非屏幕像素。
- `/Game/UI` 内竖直 `ScrollBox` 的 `WidgetBarStyle` 和 `ScrollbarThickness` 复制自 `WBP_AttributeMenu.HeroInfo`。不改变 Orientation、Visibility、ConsumeMouseWheel、Overscroll 或横向滚动条；具体迁移清单记录于 configuration.json。
- `WBP_StatEntry.AllocateButton` 改为深棕底、浅金边的矢量加号按钮，普通/悬停/按下/禁用外观齐全。保留原点击处理器和实际加点校验。
- `WBP_PrimaryAttribute.PrimaryPointsRow` 移到标题/分隔线之后、四项属性之前；`PrimaryPointsText` 放入 `PrimaryPointsBadge`。保留原 C++ BindWidget 和 PlayerState progression 数据源。
- 四项属性之后新增 `CharacterStatusSection`。`CharacterStatusHeading` 为“角色状态”，与主要属性同级。`LegendaryPreviewCard` 显示“余烬回响 · 测试”及“传奇威能展示占位”，悬停明确说明不产生伤害、属性或触发效果。图标复用现有 warrior_29。该条是 Designer 中可删除/隐藏的展示样本，不施加 GameplayEffect，不保存进角色战斗状态，也不假装已装备真实威能。将来替换这一卡片的数据源，不在本次建立完整装备威能系统。

## Designer 与运行时边界

外框、间距、滚动条、按钮 Brush、点数徽章和测试卡片都保存于 WBP Designer。运行时 C++ 负责人物图片/UV覆盖、名称/职业/等级/经验文字、属性值、点数值和按钮是否可用；不能仅改 Designer 文本来覆盖这些数据。动态技能边框由 NativePaint 绘制，其参数在槽位实例上配置。

明确执行 `Scripts/configure_character_menu_polish.py` 才会应用上述迁移；它调用 `PolishCharacterMenu`，不在运行时重复建界面。重复运行会重新设定本次列出的样式/坐标；后续手调这些字段后不要无意重跑。旧 `ReviseCharacterInventoryUI` 会恢复旧身份坐标，若必须运行旧流程，应最后重新应用本次迁移。头像源图、技能 DA 和摄影棚不得随菜单工具重写。

## 验证

编辑器只读审计：`Saved/CharacterMenuPolish/audit.json`。完整构建与补充增量构建均通过（UE 5.8.2，UmbraEditor Win64 Development）；已有弃用 API 与工具链版本提示未清理。

资产迁移：`Scripts/configure_character_menu_polish.py`，保存结果与受保护资产哈希在 `Saved/CharacterMenuPolish/configuration.json`。

资产回读 6 项检查通过：经验条已删除、头像框 Brush 与对话页逐字段一致、12 处竖直滚动条一致、点数在属性之前、状态区随外层滚动、R/space 键位一致。快射/穿射 DA 和两套摄影棚哈希不变。

PIE：`Scripts/smoke_character_menu_polish.py` 最终 31 项断言通过（pie4.log / pie.json），覆盖加点仅扣 1 点、数值与徽章刷新、零点禁用、角色往返切换不重建根 UI、游侠模式互斥及资源不足仍保持选择。已查看 Greystone/Sparrow 菜单截图，状态测试卡完整可见。

本次读到冲刺实际配置为 0 秒，按配置不显示倒计时，未将其恢复为历史 5 秒。早期冲刺用例错误假定有冷却，失败日志保留；另一次脚本使用了不存在的 Python get_pawn 接口，修正后重跑。首次作者工具路径错误在任何资产写入前停止；首次 Brush 包装对象相等比较误判，改为实际字段比较后通过。

额外箭雨 PIE 用例 5 项通过（cooldown.json）：读取现有 10 秒冷却、真实 GAS 施放、共享绘制生效、旧角落数字隐藏、剩余时间递减。已查看 arrow-rain-cooldown.png，居中数字及遮罩可见。此用例临时将 IgnoreCooldowns 从 1 调为 0，结束恢复为 1，未保存技能/配置资产。`Umbra.UI.SkillFrame` Automation 1/1 通过（cooldown.log），涵盖闪动明暗、逆向周长、倒计时格式和实际效果生命周期。

最终 tooltip 成本重复公式替换为已验证的共享函数后再次编译通过；该等价调用替换没有另做悬停 tooltip 的实机截图回归。切换测试日志出现一次 Blueprint Divide_DoubleDouble 警告，未使本轮断言失败，尚未定位此独立警告来源；不把本轮描述为无警告日志。

不包含完整战斗/伤害、音效、联网、打包和真实传奇威能触发验证。
