# 技能树动态描述（M3）

## 确认稿落地（2026-11-27）

普通模式正文合并机制与伤害数值，删除“以上为来源伤害；增伤、暴击和目标减伤在命中时结算。”；口径仍保留在数值悬停提示。详细模式在完整正文后列出伤害/效果来源，使用基础值＋百分比攻击力/法强公式；不硬编码审阅稿示例数值。伤害来源仍读取 SkillPreview 的既有通道，未修改结算。护盾显示现有基础值/最大生命值公式及生成加成口径，不在 UI 复制最终护盾运算。

下一级每条完整词条使用独立富文本行，标签、当前值、箭头和下一等级值属于同一个不可拆分项。普通模式物理伤害显示当前→下一等级总值，详细模式拆成基础值/属性系数；附魔和熔岩列出法强系数。战意、守护每条增益独占一行。所有预览保留既有五级/曲线范围限制，未配置不外推。元素附伤与独立熔岩区分来源，零法强时仍保留已配置学派/熔岩的零值与时间说明。

共用 DamageName 中 Blunt 的中文名称由“打击”改为“钝击”，同步技能树与装备等使用该名称的界面；枚举和数值不变。顶部技能名 · 学派、真实节点等级与右侧 x / 5 已在既有代码接入，本次不重建 WBP。验证脚本 Scripts/smoke_skill_copy_revision.py；本轮结果见 Progress。


## 普通模式与百分比格式（2026-11-27）

本节覆盖下文历史模式说明。技能树普通模式隐藏“来源：基础 / 武器补正 / 攻击力补正 / 法强补正”；详细模式显示这些来源。两种模式均显示下一级预览，周期时长/间隔在普通模式保留。战意与学派守护补充曲线配置的当前值 → 下一等级值；仅读取已有曲线覆盖范围，5级、缺失曲线或注册表来源不外推。

百分比通过共用 Percent 格式化函数显示，完整 `x%` 放在现有富文本下划线项内，涵盖暴击、攻速、抗性、护盾/治疗及法强系数。暴击和抗性悬停提示解释“直接加到当前值”；攻速提示解释独立乘以 `1 + 此比例`。仅调整显示，未改变 GAS 数值及运算方式。技能栏 Tooltip 继续纯文本紧凑模式，同步使用百分比文案，不追加来源和下一级预览。

配置来源与优先级保持：实际授予技能等级、技能定义开关与对应 FScalableFloat 曲线 > 定义固定值；学派读取既有 Capture，伤害下级端点仍通过 ReadNextLevel 捕获链。战意/守护配置入口见 [SchoolBuffRevision](SchoolBuffRevision.md)。

验证入口：`Umbra.UI.SkillDescription.SourceEndpoints`，`Scripts/smoke_skill_description_modes.py`。当前实际结果见 [Progress](Progress.md)。

## 技能栏 Tooltip 同步（2026-11-26）

技能树与技能栏悬停提示共用 `UUmbraSkillDescription::BuildDescription`。技能树保留富文本、来源拆解和详细模式；Tooltip 使用纯文本紧凑模式，保留技能机制、当前基础伤害、学派附魔、独立熔岩、完整周期时长/间隔、护盾/治疗/增益及燃烧状态边界，不追加旧 `Definition.Description` 或下一级预览。顶部冷却复用 `GetHastedCooldown` 与冷却开关，消耗沿用技能树的 0–40% 减免范围。

Tooltip 只在悬停时通过已有技能槽刷新读取实际 Slot、ASC 和当前等级；不新增计时器，不改变伤害结算或资产布局。`WBP_SkillTooltip` 继续拥有文字样式、宽度和背景。`FUmbraSkillSlotView.Description` 保留旧静态字段兼容用途，实际悬停正文使用共享生成器。

验证入口：`Umbra.UI.SkillDescription.SourceEndpoints`（含纯文本、属性变更和独立持续伤害信息检查），`Scripts/smoke_skill_tooltip_live.py`（六技能光标悬停、空槽、离开隐藏与截图）。本次实际结果见 `Progress.md`。

## 紧凑技能专精描述（2026-11-25）

本节覆盖下文 M3/M4 的旧排版说明。右侧 `SelectedNodeType` 改为当前冷却/资源消耗行（冷却复用 ASC.GetHastedCooldown，消耗按施放端同样的 0–40% 减免边界；监听两项减免属性变化），删除“现有技能”；正文不重复冷却和消耗。右栏标题 24、正文及辅助文字 20（WBP 逻辑字号），技能机制与当前基础伤害合为连续段落，详细模式仅增加行内补正和单行下一等级预览，不追加可能含过时数值的 Definition.Description。

命中与附魔端点仍使用 `UmbraSkillPreview::Read/ReadNextLevel` → 现有 GAS 捕获链，不在 UI 重新实现结算。持续附魔标明完整周期；复苏的独立熔岩伤害按 `bUseLavaTotalGrowth` 选择当前等级总量公式或原 DPS 配置，注明区域时长/间隔；守护成长模式保留护甲、物抗与时长。伤害数值不是目标最终扣血，数值提示保留 A/X、暴击、抗性和格挡的边界。

左栏 `SchoolEffect` 显示“元素共鸣：”，后接 `DA_SchoolBannerStyles` 的现有 Emblem；无学派隐藏图标并显示 —。详情、主节点和六个快捷入口按各自装备槽读取学派，用 `UUmbraSchoolStyle` 共享配色，守护/战意及未附魔保持白色；锁定占位图形和边框不染色。选择/装备变更时刷新，无轮询。

配置脚本：`Scripts/configure_skill_description_compact.py`，仅由匹配 UE 编辑器修改并保存现有 WBP。验证脚本：`Scripts/smoke_skill_description_compact.py`；本轮验证结果见 Progress。


古籍法阵已于2026-11-25按用户确认接入完整外围版面，详见 [AntiqueMagicCircle.md](AntiqueMagicCircle.md)。下文 M6 中未导入法阵的说明为当时验收范围，当前以此更新为准。

## M6：联动与阅读交互验收（2026-11-25）

切换技能/节点或普通/详细模式时，右侧滚动框回到顶部；装备/属性变化的事件刷新保留当前阅读位置。修正在 `UUmbraSkillTreeView`，不重写 WBP 布局或素材。

`Scripts/smoke_skill_tree_acceptance.py` 在真实角色菜单 PIE 中依次装备六种元素测试物品，验证旗帜标题、描述伤害类型、动态材质实例复用；每种元素遍历六技能和30个占位分支，并检查守护/战意不显示学派。随后检查长描述实际滚动、切换回顶、连续五次关闭/打开菜单以及重新打开后卸装清除旧学派。所有装备 fixture 仅存在于 PIE，脚本不保存资源，并比较技能定义和技能 UI 资产运行前后的 SHA256。

手动调试：打开角色菜单→技能页→选择底部技能→“详细描述”；滚到正文底部后切换技能，正文应回顶。换装备时观察左侧学派与正文伤害类型同步。等级和分支保持占位，升级按钮仍不可用。需调整字体、图标、正文布局时打开 `/Game/UI/Skills/WBP_SkillTree`；配色与纹章调整 `/Game/UI/Skills/DA_SchoolBannerStyles`。

本阶段没有新增符文阵；现有旗帜与元素图标沿用已批准资源。真实鼠标 Tooltip、手柄、联机和打包仍需另行验证，不将自动按钮广播或程序滚动称为硬件输入测试。验收结果和截图位于 `Saved/SkillTreeAcceptance/`。

## M4：只读下一级曲线预览（2026-11-25）

详细描述增加“下一级效果”，普通模式保持紧凑。`UmbraSkillPreview::ReadNextLevel` 以当前实际授予 Spec.Level + 1 调用既有伤害捕获接口，装备与 GAS 属性不变；展示每个伤害通道的下一等级基础端点及持续附魔时长/间隔。两个伤害端点都不下降且至少一个增加时使用低饱和绿色，否则保持原伤害类型颜色。口径仍不含 A/X、暴击和目标减伤。

只对已启用 `bUseLevelDamage` 且当前生效公式至少包含一个有效 CurveTable 行的技能开放数值预览。所有参与公式的曲线必须覆盖当前等级和下一等级，至少两个键；拒绝缺行、不完整引用、注册表来源和范围外外推。固定数值可以与曲线共同组成公式，但全固定值不冒充成长数据。未配置时显示 `下一级效果 —`，不显示“已满级”——曲线末端不等于游戏等级上限。

本阶段不新建成长曲线、不修改六技能定义、不增加最大等级/技能点/扣点或升级事务。预览可用不代表允许升级，升级按钮仍禁用；等级仍为占位。守护和战意当前只有固定参数，没有可接入的等级效果曲线。实际升级事务的一致性验证仍待现有系统提供，当前只验证下一等级预览与技能伤害捕获接口结果一致。

验证：`Umbra.UI.SkillDescription.SourceEndpoints` 增加常量不伪造成长、曲线下一等级、Spec 等级不变、现有捕获结果对照、缺行及曲线末端拒绝；`Scripts/smoke_skill_growth_preview.py` 检查实际六技能详细模式占位及原布局约束。结果位于 `Saved/SkillGrowthPreview/`。

配置入口：`/Game/UI/Skills/WBP_SkillTree` Designer 的 `SkillDescriptionBody`、`SkillRichDescription`、`DescriptionModeButton`。保持 M2 三栏、旗帜、图标内边距、隐藏视图工具和无框等级占位。旧 `SelectedSkillDescription` 隐藏保留原生绑定兼容，不重复显示。

## 数据与展示边界

- `UUmbraSkillDescription` 使用 `URichTextBlock` 和 `UUmbraSkillDescriptionDecorator`。正文默认字体/颜色保存在 WBP；数值和关键词使用短行内控件，元素颜色读取 `UUmbraSchoolStyle`，下划线与 Tooltip 显示来源和计算口径。攻击力/法强图标从现有 HUD 对应属性 WBP 复制 Brush，保存在富文本控件属性中，不创建美术资源。
- 普通模式显示冷却、消耗、技能行为及基础伤害；详细模式增加已计入的补正系数、周期、武器倍率和原定义操作说明。操作说明复用 Definition.Description，不假定玩家使用固定键位。
- 运行时玩家 `InitialSkillSlots` 和实际授予的 GAS Spec 是权威读取入口；只有定义对象和 InputTag 都匹配时读取 Spec.Level。没有授予的技能、无效配置和无法推导的自定义旧 GE 显示 `伤害预览 —`，不凭空使用一级。
- 新的 `UmbraSkillPreview::Read` 是 Skills 层只读适配器。等级伤害先调用现有 `UmbraSkillDamage::Capture`；武器模型读取已发布的派生通道并验证 GAS AD/AP 与快照一致；显式模型读取现有通道。UI 只格式化输出，不实现伤害算式。
- **本次伤害数值是每次命中的来源基础端点**：包含技能基础值和 AD/AP 补正，或派生武器通道与技能倍率。未计 A/X 增伤、暴击、易伤、目标防御/抗性及格挡，不是最终扣血预测。持续附魔单独显示完整周期基础合计，不误标为每跳伤害；多段/多目标不相加。数值 Tooltip 明示此口径。
- Guard、BattleFocus 不伪造攻击伤害；护盾/治疗显示定义中的基础比例，最终治疗/护盾依然由 GAS 结算。BurningDuration 对应已有状态，不把它描述为额外 DOT。
- 选择技能、装备快照、派生属性快照、GAS AD/AP 变化触发刷新；销毁时解绑。没有描述 Tick。`RefreshDescription` 是后续技能服务可调用的显示刷新入口，目前不添加技能授予/升级机制。开发期修改定义或冷却 CVar 后可调用该函数或重选技能。

## 未扩展范围

技能等级、点数、升级收益、强化/变体/扩展仍占位；不添加成长曲线、预算或实际解锁。未改变学派判定、装备附魔、GAS 和伤害结算代码。完整 A/X 来源及条件目标预览未接入，本轮不把它包装成实际最终伤害。

## 验证入口

- `Scripts/configure_skill_descriptions.py`：只改现有技能树正文内容树，UE 编译保存；首次旧资产备份在 Saved，不能直接覆盖回 Content。
- `Scripts/smoke_skill_descriptions.py`：真实角色菜单 PIE，检查六技能两种模式、30 个分支、三种布局尺寸、装备/卸装刷新、等级/工具/图标 M2 约束和菜单生命周期。
- `Umbra.UI.SkillDescription.SourceEndpoints`：独立测试世界验证 GAS 属性变化、显式 AP 通道、未授予拒绝、无生命/效果副作用。
- 当前运行证据位于 `Saved/SkillDescriptions/`；最终结果见 `Progress.md`。未测试打包、多人或真实鼠标 Tooltip 操作。

### 2026-11-26 来源明细与对齐
普通描述按伤害通道换行，显示预览层返回的基础区间、攻击力和法强贡献；持续附魔时间与间隔不再只放在详细模式。熔岩保留独立来源说明。来源数值不包含增伤、暴击及目标减伤。等级小框使用统一22号字和框内偏移，元素共鸣图标下移4个布局单位。尚待编译和PIE验证：构建被活动Live Coding拒绝；未验证升级、学派切换与全部技能伤害来源覆盖。
