# 技能树 WBP 手动调整边界

适用：`/Game/UI/Skills/WBP_SkillTree`，2026-12-01。当前 WBP 是美术控件与 C++ 动态布局混合实现，Designer 里的所有数值并非都会在运行时保留。本次仅说明实际边界，没有擅自重构布局控制权。

## 可直接在 Designer 调整

| 对象 | 可手动修改并保留的属性 | 注意 |
|---|---|---|
| `AntiqueRuneCircle` 法阵 | Brush 纹理、颜色/透明度、尺寸、锚点、位置 | 运行时不写这些属性；保留原法阵，原透明度 0.38。节点配置工具已移除背景覆盖。 |
| `SkillNode_0_0..5`、`SkillNode_1_0..5` | 树内各节点的位置、大小、按钮 Brush、内边距、节点图标资源 | 整张树会缩放/平移；节点颜色与透明度由状态控制。基础技能图标可能按角色/学派更新。 |
| `BranchEdge_0_0..4`、`BranchEdge_1_0..4` | 连线位置、长度、粗细、旋转、层级 | 连线不会自动跟随节点，移动节点后需同步调整；颜色在运行时刷新。 |
| 分支 `NodeCaption_*_1..5`、`MutationChoiceLabel*` | 位置、大小、字体、颜色 | 节点名称和等级由程序写入；变异提示文本可在 Designer 改。 |
| 羊皮纸、面板边框、装饰图像 | Brush、材质、颜色等美术属性 | 下表中的布局尺寸仍会被程序覆盖。 |
| `SkillRichDescription`、`SkillMetadata` | 默认文字样式、字体、字号等 | 保留 `UmbraSkillDescriptionDecorator`；数值下划线/颜色由此装饰器提供。正文由程序生成。 |
| `ResetBranchesLabel`、`BranchInteractionHint` | 前者文字/字体，后者可见性 | 按当前要求使用“重置”，操作提示隐藏。不要改动绑定名称。 |
| `MinZoom`、`MaxZoom`、`WheelZoomStep` 等类默认值 | 缩放上下限与滚轮步长 | 概览会按画布自动适配；`FocusZoom` 在当前切页布局中不用于页面聚焦。 |

## 程序会覆盖的属性

| 控制点 | 实际覆盖范围 |
|---|---|
| `UmbraSkillTreeView::FitLayout`（每帧调用） | 三列宽高、顶栏、羊皮纸区、树视口、底部快捷栏、右侧说明滚动区、升级/重置按钮位置尺寸；学派旗帜和来源区位置尺寸；标题/数值/分隔线/共鸣图标位置。请直接查看该函数里的 `Rect("控件名",...)` 清单。仅在 Designer 修改这些 Slot 数值，PIE 会被覆盖。 |
| `NativeTick` | 可用点数、所有技能等级、分支名称/等级、升级按钮可用性、重置按钮可用性/显示、节点和连线的状态颜色、互斥节点透明度。基础等级字号固定 20，数字的位置/尺寸跟随对应 `...Frame`。 |
| `SelectNode` / `RefreshDescription` | 右侧标题、类型、当前/下一级说明、普通/详细模式、升级按钮动作文字。隐藏的 `SelectedSkillDescription`/`SelectedNodeType` 是兼容数据控件，实际显示 `SkillRichDescription`/`SkillMetadata`。 |
| `RefreshSchoolBanner` | 学派名称、来源装备名、共鸣状态/图标、学派颜色、基础技能图标着色、页面标题；隐藏顶栏旧等级显示。 |
| `ResetView` / `ApplyTransform` | 整张树的缩放与平移，适配视口。不会重新计算各节点及连线局部坐标。 |
| `NativeConstruct` | 按当前角色技能槽指定技能；非适用角色隐藏 Greystone 分支；绑定左右键和按钮事件。 |

技能效果、成长值、速度/范围等请修改对应技能 DA 的配置，例如 `DA_BreachSlash` / `DA_SwordStorm` 的 `BranchTuning`，不要靠更改 WBP 文本改变规则。名称/文案来自 `UmbraSkillBranches` 和 `UmbraSkillDescription`；伤害仍读取既有 GAS 来源。

## 手动调整时避免覆盖

- 保留现有控件名称、原生类型与绑定结构。不要重命名或删除 `BindWidget` 控件，否则可能编译失败或失去绑定。
- `Scripts/configure_skill_branches.py` 是主动运行的布局生成工具，并非启动时自动执行。再次运行会覆盖节点/连线布局、若干字体和按钮样式；手动调好后不要随意重跑。它现在不再覆盖法阵。
- `Scripts/configure_skill_description_formatting.py` 是本次定向修复工具：恢复法阵透明度、精简文字、配置两个富文本呈现控件；不是日常启动脚本。未来美术修改后也不要无故重跑。
- `WBP_SkillTooltip` 的 `RichDescription` 是技能栏悬停正文，可在 Designer 改文字样式；`DescriptionText` 保留为隐藏的兼容文本，内容由程序写入。边框、宽度、内边距沿用原资产。
- 修改后在 PIE 查看当前角色、分支节点和当前/下一级说明。若希望把 `FitLayout` 中某项控制权移回 WBP，应作为单独明确变更处理。
