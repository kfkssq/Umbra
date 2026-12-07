## 2026-12-08 按选择精简本次上传资源 01、02

按用户明确选择，仅清理本次上传候选中的 HallowedDepths 与 Gideon 商人冗余资源。HallowedDepths 原目录 658 个文件移除，其中现有恢复版 Manny 依赖的 105 个资源经 UE 编辑器迁移至 `TeleportationFX/RecoveredManny`；Gideon 删除 1,831 个资源，商人所需 132 个资源保持原字节。净减少 2,384 个资源文件、4.788 GiB，其他编号资源未处理。保存了原文件备份及来源记录。

验证：UE 5.8.2 Editor 完整构建成功；全新注册表扫描 30,166 个包、0 缺失依赖；商人蓝图编译通过；28 个迁移动画的 220 帧、33,000 个骨骼变换与原文件一致；商人渲染 PIE 41 项交互检查通过。运行时 C++、Config 与清单外资产无变化。编辑器辅助代码增加受限迁移/删除入口，并修正三处 `Place` 调用的 Unity 编译命名歧义，无布局参数变动。未执行完整自动化套件、Cook/打包、多人或全部资源视觉验收。详细证据与交易验证见 [执行结果](ResourceReduction20261208/RESULT.md)。

## 2026-12-08 按用户要求移除历史测试

用户明确要求以现有游戏功能为准，删除上一轮讨论的 12 项历史测试。已删除 DebugInputAndWidget、EnemyDefenses、ProductionAssets、TransferAndEffects、Classification、Armor1730Definitions、LiveBinding、PreviewLifecycle、TooltipHover、TooltipLayoutStability、TooltipLifecycle、TooltipTitleColor 对应的完整测试注册与函数；其中 4 个仅含被删除测试的源文件一并移除，混合文件内其余测试保留。当前保留 112 项测试，WorldPresentation 保留。

本次仅移除测试代码，不修改现有玩法、UI、资源或配置，也不将删除测试记为修复功能缺陷。前文审计和依赖修复中的 124 项结果属于删除前的历史记录。逐项删除清单和原始文件副本保存在 `Saved/RetiredTests20261208/`。

验证：UE 5.8.2 `UmbraEditor Win64 Development` 编译成功；源码注册清单确认准确移除 12 项、保留 112 项，受影响混合文件中的另外 12 个测试代码块与删除前完全一致。本次未重跑完整自动化、PIE 或打包。

## 2026-12-08 缺失依赖逐项修复

已处理审计发现的全部 62 个缺失依赖资源包：修正旧预览路径和编辑元数据、清除不存在的动画编辑源链接及无效纹理流送缓存，并从工程内同来源资源补回兼容的 Manny 预览网格。UE 5.8.2 全新进程最终扫描 32,550 个包，缺失 `/Game` 依赖为 0；3 个兼容重定向器保留。62 份原始工作区资产备份及属性快照保留，未直接编辑资产二进制。

完整 Editor 构建成功；14 个动画、739 帧、69,188 个骨骼变换与原备份一致，12 个相关蓝图编译通过；Rogue 渲染 PIE 9/9、默认地图敌人攻击/受击/死亡蒙太奇、独立游戏世界 UI/视口测试通过。全套 124 项自动化与修复前逐项状态及错误数量一致，0 新增失败；排除已在渲染环境通过的视口项后，12 项既有失败仍在。

两次全量 SHA256 核验确认仅 60 个清单内已有资源文件变化，另新增 1 个预览网格；0 删除、0 清单外变化，运行时源码、配置及其他资源保持原字节。没有进行全量 Cook/打包、多人或所有资源人工视觉验收。逐包处理、保存副作用的拦截与恢复、验证范围和证据见 [缺失依赖修复](DependencyRepair20261208.md) 与 [结果清单](DependencyRepair20261208.json)。

## 2026-12-08 项目审计与安全清理

检查工程文件、源码/脚本结构、文档链接、Git/LFS 与 32,549 个资产包依赖。移除旧编译/派生缓存、Python 缓存、根目录临时文件和已完成的 THE DUNGEONS 导入暂存；共移除 17.51 GiB 逻辑文件，扣除重建缓存及小文件恢复副本后，清理目标范围净减少约 14.28 GiB。正式资源、玩法源码、未提交修改、创作源与恢复备份保留。

UE 5.8.2 完整重建成功，Python 64/64、默认地图 8 秒 PIE 启动通过。全套 Umbra 自动化 124 项初测 111 通过、13 失败；补测后视口测试在带渲染独立游戏通过，其余 12 项失败复现，未修改玩法或旧断言来消除失败。另发现 62 个包的缺失依赖（1 个包有缺失硬引用）、3 个兼容重定向器，均记录并保留。完整清单、失败定位、性能风险和验证限制见 [项目审计](ProjectAudit20261208.md)，本轮不代表全资产视觉验收、Cook/打包或全部玩法通过。

## 2026-12-08 Greystone 技能1移动锁敌与持续攻速

保留攻击时专用 BS_Greystone_CastMovement 的资产、样本和人工参数，将其接入正式图 Run 分支并恢复下半身状态机贡献；原220个节点全部保留。WASD保留锁敌/当前攻击，地面取消，换敌重起手，同敌不重启；Actor释放前重瞄，范围/遮挡等待且不追敌。连续周期改为绝对时间轴并去除过早的阶段硬下限，仅首次准备保留可读时间。资源/冷却及伤害快照未改。

完整构建、技能自动化15/15通过；实际站定1/2/4/8倍间隔中位数1.4122/.7232/.3935/.2214秒，最终图移动1/8倍1.3994/.2233秒。连续原速GIF、输入方法、配置覆盖、局部回退及全部限制见 [战士移动攻击](GreystoneMobileCombat.md)，证据 Saved/GreystoneMobileCombat。专用移动及游侠保护文件哈希一致。真实玩家眩晕来源未验证；标签注入通过不等于真实控制通过。取消后的原普通移动Stop较慢、最终起步状态未采到、低帧率移动及物理键鼠未验收；nosound无音效试听。以下12月7日固定阶段下限记录属于历史版本。

## 2026-12-07 Greystone 技能1攻速接入

斩切波按施放开始时的 GAS 攻速快照驱动准备、挥剑释放和收招；最低时长 .16/.06/.12 秒，最高理论循环约 2.94 次/秒。同步缩短蒙太奇混入/混出至 .06 秒，修复非弓锁敌被弓 Actor 校验拒绝的问题。保留零消耗、当前冷却策略、伤害/附魔/分支与官方 ABP。

UE 5.8.2 完整构建成功，Umbra.Skills 自动化 15/15、渲染 PIE 9/9；实测 1/2/10 倍发波 .621/.335/.238 秒，变速快照、前后取消、重复请求及 10 FPS 无额外波通过。原速连续 GIF 和失败/修复记录在 Saved/GreystoneCadence。测试使用直接处理器，不代表真实键鼠验收；移动、真实控制中断、多人、打包及音效试听未做本轮实机验证。配置、脚本入口和局部回退见 [Greystone 攻速时序](GreystoneCastCadence.md)。

## 2026-12-07 属性加减测试与暴击倍率

主属性新增已投入点数退款；次要属性新增素材加减按钮及本角色“重置测试”，按实际 44 行属性确定步长，经临时 GAS 效果影响真实行为，仅编辑器单机启用。派生武器伤害/负重项禁用。暴击伤害显示配置倍率及暴击专属加成参考值，例如 1.50×，tooltip 说明桶模型限制。按钮直接存在 Entry WBP，保留用户手调的其它布局。

UE 5.8.2 构建成功，17 项 PIE 检查及 Umbra.UI.StatAdjustments.Gameplay 自动化通过；真实移速、回复、伤害、退款和角色隔离有验证。未逐项验证全部属性战斗行为、物理点击/Shift、联网或打包。入口、限制和截图记录见 [角色菜单记录](CharacterMenuPolish.md)，证据 Saved/StatAdjustments。

## 2026-12-07 独立威能条目与四周留白

新增 `/Game/UI/CharacterMenu/StatEntry/WBP_LegendaryPowerEntry`，保留单行图标、名称与深褐底框；父菜单使用 LegendaryPowerEntry 实例。实例四周 Padding=(40,20,40,24)，内部 PowerFrame Padding=(28,20)，外距与内部排版分别可在 Designer 手调。原单行卡片从父树移除，未接入真实威能系统。配置及实机证据见 [角色菜单记录](CharacterMenuPolish.md)，Saved/CharacterMenuPolishV4。

## 2026-12-07 加点按钮放大与威能深褐底框

加点素材按钮改为 76×76、内部加号 52×52，内外槽位居中，右侧留白 16，取消按下图标偏移；仍直接保存在 WBP_StatEntry 供手调。单行威能增加深褐色底与细褐金边。局部脚本只保存 Entry 和 PrimaryAttribute 两个 WBP；构建通过，实机证据及限制见 [角色菜单记录](CharacterMenuPolish.md)，目录 Saved/CharacterMenuPolishV3。

## 2026-12-07 角色菜单五项布局修订

身份区改为左头像、右名称/职业/等级/经验；加点 ButtonStyle 和加号改用 Fantasy GUI 4 原素材，直接保存于 WBP_StatEntry 的 AllocateButton / AllocateIcon，支持 Designer 手调。点数改为冒号加动态数字，数字下划线；威能只显示图标与名称单行，角色状态标题下复用主要属性的 separator。仅改三个菜单 WBP 和显式作者工具；HUD、技能、头像 UV、背景保持。局部身份文字启用 Is Volatile，处理切换后同值字形漏绘。

匹配引擎构建通过；定向资产/PIE 检查与实机截图见 [角色菜单当前修订](CharacterMenuPolish.md)。既有动画蓝图除零警告未修；未做全战斗、联网或打包验证。

## 2026-12-07 角色菜单整理与游侠 HUD 统一

角色菜单复用对话头像框，移除经验进度条并保留经验文字，增加身份信息间距；统一 12 处竖直滚动条，调整加点按钮和点数徽章。在主要属性下新增“角色状态”和仅展示的“余烬回响 · 测试”卡片，不施加真实威能。Sparrow 与 Greystone 共用技能边框、持续闪动和居中冷却规则，保留游侠绿色框、现有技能资产与头像裁切。技能成本显示与 GAS 共用原有减耗公式，R/space 标记同步。

UE 5.8.2 构建成功，资产回读 6 项、菜单/模式 PIE 31 项、真实箭雨冷却 PIE 5 项及 Umbra.UI.SkillFrame 自动化 1 项通过。已查看两角色菜单和居中冷却截图。冲刺当前为 0 秒，按配置不显示倒计时。切换测试有一次未定位的蓝图除零警告；最后 tooltip 等价调用替换已编译，未单独重做悬停截图。未验证完整战斗、联网、打包或真实威能触发。配置入口、Designer/运行时边界及证据见 [角色菜单优化](CharacterMenuPolish.md)。

## 2026-12-07 游侠五箭核心射击与资源模式

用户授权后已将技能 1/2 改为无冷却的核心射击：快射 5 箭每轮基础 25 资源、穿射 1 箭每轮 35 资源，首箭扣一次。快射蒙太奇重排 5 次循环，基础约 1.2 秒、箭间 .24 秒，与攻速同步缩放。增加可调轻弧及横向路径差异，权威扫掠与箭体一致；普通攻击不受新增弧度影响。按 1/2 选择对应普攻替换模式，再按当前键回普通攻击；技能栏高亮对应槽位，详情显示核心分类与资源。没有重写官方 ABP、改魔法阵背景或 WBP 资产。

build6 完整构建通过。Take03/04/05 真实 PIE 已核对：普通/双倍攻速均完整 5 箭且只扣 25；穿射 1 箭扣 35；释放前取消 0 箭/0 消耗、释放后取消 1 箭/25；反复请求正常普攻入口不重置起手；切换时当前快射轮完成，随后发穿射。仅剩 25 资源时扣至 0 后仍发完 5 箭，随后不再施放。测试资源初值和攻速是 PIE 夹具；未取消冷却开关或无敌。输入验证调用现有处理器，不宣称物理键鼠验证。nosound 未试听；网络、复杂地形/移动靶与全部附魔变异组合未完整复测；弧度为首版调校，不宣称暗黑4逐帧一致。保留原单箭伤害，所以五箭总伤害比三箭增加 5/3。

入口、连续动图、失败记录、参数和局部回退见 [游侠核心射击](RogueCoreCombat.md)。以下三箭/冷却记录属于此前阶段。
## 2026-12-07 游侠快射可读性、发射修复与正式变异入口

已按本轮授权接入快射弹射/加速、穿射分裂/巨箭；取代下方历史条目的“巨箭仅候选、未接树”状态。普通快射改为细暖色可读路径，保留实体箭；穿射及附魔素材选择保持。施放捕获攻速/攻击属性/学派/分支，绝对时间安排后续箭，等待整轮发完；修复 GAS 内部锁期间结束能力导致 State.Attacking 残留的问题。保持一轮三箭、按下触发及原冷却。技能树沿用节点、技能点、互斥与重置，只展示获批的两个变异入口；WBP 资产 hash 前后相同，魔法阵背景/位置未改。

完整构建 build5 成功，现有分支自动化 1 项通过。Take08 连续 PIE 13 组箭数全部符合预期：冷启动三箭、弹射每箭追加一次、分裂两支、巨箭薄墙阻挡、取消后无后续箭、正常后续施放、攻速和学派快照；无残留尾迹。加速间隔约 .27 秒、普通约 .39 秒。UI 已验证节点处理器扣点/互斥/退款与实际显示，尚未可靠验证物理鼠标点击；nosound 未试听，分支伤害数值、移动靶/真实控制/多人未完成专项验证。失败 Take01～07 和限制均保留，不以录像替代伤害验收。入口、原速 GIF、参数与局部回退见 [游侠技能变异](RogueSkillVariants.md)。
## 2026-12-07 游侠箭矢尾迹与配色分阶段修正

已加入独立世界路径尾迹，正常快射/穿射各学派配置已保存；冰尾增强，毒快射与命中调整为绿系，毒穿射仍使用用户选择的 N。普通穿射使用原特效的项目材质副本去色、限制高亮，修复 Niagara Mesh 空覆盖回退导致的蓝紫原材质残留。巨箭仅为内存视觉候选：主体 1.7、长尾上限 750 cm、命中 .65，不接正式技能树，不改变伤害/碰撞/冷却。

UE 5.8.2 完整构建通过；TrailPolish02 十一组连续 PIE 与 TrailPolish07 最终四组未附魔复录完成，快射三箭、穿射单箭、2 cm 薄墙阻挡，各组恢复后无残留尾迹。普通尾迹最终改深灰、略加宽以区分浅灰箭体；深色关卡尚未验证。原速 GIF、连续帧、日志在 Saved/RogueArrowComparison 与 Saved/RogueTrailPolish。视觉仍待用户验收；nosound 未试听，目标生命保持 1000，不能作为伤害结算验证。冷启动首轮快射曾少发一箭，预热后正常，该队列问题未修。详细配置、失败记录、复录及局部回退见 [游侠箭矢对比](RogueArrowComparison.md)。

## 2026-12-07 Cave Troll 前掌与跪姿斧头接地

默认地图已更新为 FlatContact：待机和行走支撑期修正 foot/ball 角度与腿部高度；跪姿原躯干/腿部和手指保留，仅调整右臂让原装石斧前端接地，跪倒末段和起身开头平滑衔接。六招、五转身、武器尺寸与握持、无伤害 AI 不变。15 张 PIE 关键帧检查、非目标轨道回读及默认地图配置快照通过；完整行为回归已通过。待机前端约 0 cm，跪姿斧头前端约 0.38 cm；曲面左脚掌中部允许约 1.8～3.1 cm 入地，原始跪姿另一侧脚穿地保留。无 C++ 修改/编译，未验证复杂地形。来源、运行入口和验证范围见 [动画质量记录](CaveTrollAnimationQualityReview.md)。

## 2026-12-07 Cave Troll 原始跪倒/跪姿恢复与支撑足校正

用户否决外侧持斧样板。默认地图的跪倒/跪姿现采用原始 A_CT 重定向作为来源，只调整左支撑腿的 thigh/calf/foot；起身保持 Playable 身体动作，仅修左支撑腿，待机只校正双脚。其他招式、转身、握持和无伤害 AI 不变。新资产在 Boss/FootContact，活动路径与动画蓝图由 Scripts/CaveTrollPlayable.json 记录。

保存回读及非目标骨骼来源一致性检查通过；五张 PIE 关键帧脚底实测约 -0.08～+0.12 世界 cm（仅所修支撑脚）。原始跪姿另一侧脚的既有穿地保留。没有 C++ 变更/编译或复杂地形验证。范围、来源与验证证据见 [当前足部修正记录](CaveTrollAnimationQualityReview.md)。

最终默认地图 PIE 26 项行为回归通过：六招、五转身、失衡链、恢复攻击、脱战返回及重新索敌正常，双方生命全程不变（FootReview/behavior-pie.json）。

## 2026-12-07 Cave Troll 手指与跪地避让：静态样板（已否决）

针对用户新反馈，只制作握姿与外侧持斧跪地静态样板，独立地图 `/Game/Enemies/CaveTroll/Review/L_CaveTrollOuterKneel`。保留现有跪地身体姿势，把手/武器移离腿部，允许悬空；按柄轴分别拟合手指屈曲。保存回读与临时 PIE 五张关键图检查完成，视觉验收尚未通过。默认地图/Playable/无伤害 AI 未修改；足部高度和连续过渡留待静态样板评审后处理。详细范围与验证见 [质量记录](CaveTrollAnimationQualityReview.md)。

## 2026-12-07 Cave Troll 接受重定向观感：Playable 已接回默认地图

按用户最新标准保留重定向动作，限制明显腕部折扭，不采用被否决的 UprightKneel 姿态。17 段 Playable 动画已接回默认地图及 BP，原装石斧、六招、五转身和无伤害 AI 保留。双侧手腕相对绑定姿态的剩余摆动限制 35°，不改源模型比例或蒙皮。配置来源为 `Scripts/CaveTrollPlayable.json`，显式发布入口 `publish_cave_troll_playable.py`。

UE 5.8.2 保存回读、八张关键帧检查及默认地图 PIE 26 项行为检查通过；双方血量全程不变。用户视觉验收待进行，接地精度和动作自然度不是本轮通过条件，不能宣称全部姿态均无变形。未改 C++、未编译或重跑 GAS Automation，未验证复杂地形/联网/打包。详细来源、覆盖顺序和证据见 [当前 Playable 记录](CaveTrollAnimationQualityReview.md)。

## 2026-12-07 Cave Troll 分阶段重做：手部审计与隔离样板（历史）

源模型 29,003 顶点审计确认双手五指、每指三节均有实际蒙皮权重；右臂两根 twist 辅助骨也有显著权重。已制作握持、逐指活动、重砸/跪地静态接触样板，保存于 Boss/Study。独立地图 `/Game/Enemies/CaveTroll/Review/L_CaveTrollAnatomyStudy` 保存回读及 PIE 播放/三把石斧附着检查通过。默认地图和完整无伤害 AI 保持原样。

样板未通过视觉验收：跪地腕部轮廓仍不自然；四段连续候选存在不可达手部目标和较大的逐帧角差，未放入检查地图或发布到 AI。后续需重作身体和武器的分段轨迹，再评审完整跪地链。未改源蒙皮或 C++，未重跑完整 AI、伤害、打包测试。详见 [样板及未通过项](CaveTrollAnimationQualityReview.md)。下方技术测试为历史记录，不代表当前姿态合格。

## 2026-12-07 Cave Troll 胸肩支撑与挥击复修（历史，后续视觉复查未通过）

默认地图仍使用巨魔原装石斧与完整无伤害 AI。反复索敌改为持斧警戒 IdleRestless；挣脱铁链尚未接入。跪地三段改用 Support 专用动画，展开胸肩、平放石斧并在起身时释放支撑；五段持斧攻击保留原腕轨道，改用连续肩肘修正，消除重砸接触求解方向翻转。六招、五种转身和 F7 跪地测试保留。右脚原有穿地及复杂地形适配未处理，重砸仍需用户重点评审。

UE 5.8.2 保存回读 57 项检查通过：17 段武器几何 120 Hz 采样均在模型地面之上，跪地循环肘内角约 94–100°、肩高约 100–102 模型 cm，三段接缝小于 0.05°。本次只改资产、离线脚本和文档，没有修改 C++，未重编译或重跑 GAS Automation。配置与完整验证记录见 [本轮复修](CaveTrollAnimationQualityReview.md)。

最终默认地图真实 PIE 27 项通过，覆盖五转身、六招、跪地链、恢复攻击、返回/重新索敌与双方血量不变；实际混合中攻击武器最低采样 -2.17 世界 cm，在 -5 cm 容差内，跪地/保持/起身最低均高于地面。检查引擎关键帧与最终 PIE 重砸、跪地、起身截图，未替代用户视觉验收。证据 `Saved/TrollGolemImport/PoseFixesBake.log`、`PoseFixesBehavior.log`、`Repair/verification.json`、`Boss/behavior-pie.json`。未验证复杂地形、联网、打包或人工 F7 键盘操作。

## 2026-12-07 Cave Troll 原装石斧动作适配（历史，视觉复查未通过）

**后续用户视觉复查未通过，暂停将此版视为姿态合格。** 只读复查确认当前开场为重复索敌用 IdleRoar01，挣脱铁链未接入；跪地接地补偿保持肩位不变而抬高手约 47 世界 cm，将肘部内角从约 114°压至 74°，没有正确恢复落地支撑姿态。咆哮与大挥击仍有较大前臂/手腕改写。右脚穿地在干净重定向中已存在。本轮仅增加审计和问题记录，未保存修改动画/地图；详见 [复查根因和修复顺序](CaveTrollAnimationQualityReview.md)。下方测试通过不代表视觉验收通过。

用户要求替换为巨魔原装武器。默认地图 Boss 已换用 `SM_Stone_axe`，单位组件缩放、保留源几何；用原包四张石斧贴图补齐项目材质。重新校准握柄和斧刃方向，从干净 RamsterZ 重定向动作重建 17 段，通过有限腕部朝向与原肘平面内的手部抬升处理接地，停用旧棍棒的大幅抬肩补偿。六招、五段转身、跪地链和无伤害完整 AI 保留。

UE 5.8.2 保存资产回读 50 项、默认地图真实 PIE 27 项检查通过，覆盖原装网格/单位缩放/材质、右手刚性挂接、17 段关节连续性与调整范围、五段转身、六招、跪地打断/保持/恢复、脱战返回、重新索敌及双方生命不变。本次实际运行中石斧表面最低点均高于平地，最低约 1.52 cm。查看握柄两侧近景、跪地/起身与攻击关键帧及侧面；这不等同于用户视觉和手感验收。证据：`Saved/TrollGolemImport/AxeRepair2.log`、`AxeBehaviorPIE.log`、`Repair/verification.json`、`Boss/behavior-pie.json`。本次未修改 C++，未重编译或重跑 GAS Automation；未验证复杂地形、联网、打包及人工 F7 键盘操作（callable 已覆盖）。既有启动条件和 Greystone 除零警告仍存在。详情见 [当前石斧适配记录](CaveTrollAnimationQualityReview.md)。

## 2026-12-06 Cave Troll 武器、动画和转身修复版（历史，后续视觉复查未通过）

默认地图 `L_Prototype` 已保存修复版 Boss。保留握柄，将派生棍棒长轴从约 5.36 m 缩至 2.84 m；从干净重定向动画重建 17 段，保留原肘腕局部旋转，取消旧接地求解引入的突跳。接入五段原地转身、攻击根转角/水平踏步及 0.25 s 混合，修正跪地蒙太奇提前淡出导致的站姿闪回。完整无伤害 AI、六招和 F7 测试跪地保留。

UE 5.8.2 完整构建通过；保存资产重载 28 项检查、默认地图真实 PIE 27 项检查、三项 Automation 通过。PIE 覆盖五种转身、六招、跪地打断/保持/起身、恢复攻击、脱战回家、重新索敌及双方生命不变。查看实际 PIE 攻击/跪地姿势截图，未将状态机测试等同于用户视觉验收。最后行走混合仍测到棍棒最低点 -3.20 cm，在本次 -5 cm 容差内；其余采样状态最低点均高于平地。复杂地形、多人、打包和实际键盘 F7 未验证；F7 对应调用入口已验证。既有启动条件警告和 Greystone 动画除零警告仍在。

证据：`RepairMontageBuild.log`、`RepairDeliveryPIE.log`、`RepairAutomation.log`（均在 `Saved/TrollGolemImport/`），以及 `Repair/verification.json`、`Boss/behavior-pie.json`。配置、已知限制及修复细节见 [动画修复记录](CaveTrollAnimationQualityReview.md)。

## 2026-12-06 Cave Troll 无伤害 Boss 行为首版（历史）

**此首版后续用户视觉复查未通过，已由上方修复版替代。** 当时转向没有接入包内已有动作；保存动画只读采样确认后续接地校准引入严重关节突跳（横扫手腕相邻 60 Hz 样本差达 143.8°）及跪地右臂大幅改写。不得将下方历史行为测试作为视觉验收。

默认地图 `L_Prototype` 的 `Boss_CaveTroll` 保留完整 AI：发现/咆哮、追击、转向、六招选择、朝向锁定、收招、脱战返回及重新索敌。用户暂不认可战斗交互设计，当前启用 `bBehaviorTestOnly`，阻断双方伤害、相关命中状态与玩家攻击选中；普通敌人规则不变。F7 或 `TriggerTestStanceBreak` 独立触发中断攻击、跪下、保持 4 秒、起身、恢复 AI。未实现完全倒地或处决。

本次 UE 5.8.2 完整 UmbraEditor 构建通过；默认地图真实 PIE 的 15 项检查通过，覆盖六招选用、真实导航追击、跪地链与重复触发保护、恢复攻击、回家和重新索敌，全程断言双方生命不变；额外验证 legacy IncomingDamage 无法扣除 Boss 生命。`Umbra.Combat.TrollBoss.StanceSettlement`（含测试模式双向伤害拒绝/不可攻击断言）、`Umbra.Combat.EnemyPoise`、`Umbra.Damage.EntryCompatibility` 三项通过。BP 和地图已通过编辑器保存，二者 LFS 属性正确。

证据：`Saved/TrollGolemImport/BossBehaviorBuild.log`、`BossBehaviorConfig.log`、`BossBehaviorPIE.log`、`BossBehaviorAutomation.log`、`Boss/behavior-pie.json`。启动仍有既有 `LogAutomationTest: Condition failed`，PIE 玩家 Greystone 动画蓝图仍有除零警告，不声称日志无警告。F7 实际键盘操作、此次修改后的逐帧视觉效果、全地图复杂地形、多人和打包未验证；节奏、距离和玩家走位体验待用户检查。参见 [Cave Troll 配置和测试方式](CaveTrollGolem.md)。

## 2026-12-05 Sparrow 名称、头像裁切与切换 UI 稳定性

Sparrow 角色页补全名称，保留原带兜帽头像源图，通过 PlayerState.CharacterPortraitUV 放大头部，并按后续要求向画面右侧移动。切换角色保留 HUD、侧边栏、角色菜单和交易页实例，原位刷新角色数据；技能树重新绑定 ASC/装备并恢复分支可见性，Greystone 原始头像裁切可恢复。商人场景交互、对话与商店文字同步为“行商”。未改摄影棚、源图、地图或界面布局。

UE 5.8.2 完整构建通过；真实 PIE 152 项断言通过，覆盖角色/技能页四次切换、每次连续 8 帧根 UI 与侧边栏材质实例稳定、名称/技能定义刷新、交易页双向切换及头像恢复。检查实际 UI 截图，未运行完整战斗、联网、打包及全套 Automation。高频截图混入编辑器视口，不能当作连续动态视频验收。详见 [身份与切换 UI](IdentityUISync.md)。

## 2026-12-05 地牢技能与跨阶修复验证完成

恢复后完整 UmbraEditor 构建通过（`Saved/DungeonTraversal-ResumeBuild3.log`）。最终 `DungeonTraversal-Smoke5.log` / `Saved/DungeonTraversal/smoke.json` 11 项 PIE 检查通过：技能 3 室内外落地、技能 5 低顶飞升/落地治疗/取消/室外原 4200 cm 高度及地面镜头、真实洞内冲刺、20/35 cm 台阶、普通行走跨阶、墙体与坑洞阻挡。冲刺保留 DA 的 500 cm 与 MaxStepHeight 45 cm；较早测试受鼠标朝向影响，不作为最终冲刺证据。技能 5 另修复胶囊斜面偏心接触被误当作落错点的问题。既有 Automation `Survival.Definitions`、`GreystoneExpansion`、`LeapRockSmash` 三项通过。

后续门口实测：10 个入口采样，2 个未找到适合测试的落脚点；其余 4 个开放入口通过，4 个被作者关闭的铁栅门 `SM_MetalFence_02` 阻挡，低角度截图与 `BP_MetalFence_01` 空事件图确认无开门逻辑。没有拆门、关闭其碰撞或声称全图可通行。两处导航抽样点仍与岩石简单碰撞相交；完整敌人伤害链、全图导航、多人、打包和性能未验证。地图、网格、材质、导航与技能数值资产均未保存修改。详见 [地牢镜头与导航](DungeonCameraNavigation.md) 最后的验证记录。

### 先前暂停记录

用户已接受遮挡样板，新增技能 3/5 施放失败、冲刺卡脚和后续门槛问题。只读 PIE 已确认低顶阻挡跳跃/飞升、小斜坡被冲刺水平扫掠截断，以及简单/复杂地面投射差异。共享净空/跨阶规划、技能落点投射与飞升时地面镜头锚点修正已写入源码，但尚未构建、尚未实机验证；具体门口碰撞仍待定位。用户要求优先让技能 5 牵引时序及巨魔任务完成，当前停止占用编辑器和构建。详见 [地牢镜头与导航](DungeonCameraNavigation.md) 的待验证记录；不要把此条视为功能已修好。

## 2026-12-05 初始地牢防遮挡实机样板

直接在现有 `LV_Dungeon_Main` 起点至低顶洞窟添加可撤回的 `Umbra_Cutaway_EntranceCave_Sample`。明确顶棚区域渐隐，普通石壁/横梁局部开窗；保留原源材质与物理碰撞，运行时材质副本和鼠标裁切查询独立处理。原大范围高度裁切暴露空背景，已否定并保留对照证据。

UE 5.8.2 完整构建和最终 PIE 基础验证通过：五个位置、固定 -55° 俯角的三档共 36 个水平朝向、过渡中间值、边界滞回、碰撞不变及 981.9 cm 洞内寻路。前几轮旋转参数错误已更正，不能作为水平旋转验收证据。最终视觉仅部分通过：低顶遮挡改善，但部分洞壁仍露灰色外景、裁切边缘有颗粒，不推广全图。完整战斗、交互、性能、多人和打包未验证。入口、证据及剩余问题见 [地牢镜头与导航](DungeonCameraNavigation.md)。

## 2026-12-05 地牢三档镜头、防遮挡与导航

新增控制器 CameraPresentation 组件：滚轮近/中/远，默认保留角色当前实际距离为中档（验证 675/900/1170 cm），0.2 秒切换；本地隐藏遮挡视线的天花板、檐口和立柱，0.35 秒延迟恢复，鼠标地面/拾取/服务/技能落点射线忽略已剖切组件，真实碰撞不变。未替换原材质或全局渲染设置。

THE DUNGEONS 主图新增 4 个导航刷体，保留原 2 个，异步加载完成后正式构建静态导航。完整编译、真实滚轮输入、遮挡恢复、画面对照、约 6.5 米 PIE 寻路行走及新进程保存回读通过。最终 20 组路径抽样 15 完整、5 局部，全图不保证连通；未验证大体型 Boss、多人与打包，未重跑全部 Automation。地图主图及含原导航 Actor 的 LV_Cinematic 已保存，测试屋顶未保存。配置与证据见 [地牢镜头与导航](DungeonCameraNavigation.md)。

## 2026-12-05 Greystone角色页名称与切换镜头

角色页通过PlayerState的CharacterDisplayName显示Greystone，未配置者保留会话名回退；保持职业和布局。角色切换在Possess前传递绝对CameraBoom旋转，修复新角色重置默认镜头朝向。UE5.8.2完整构建及34项独立PIE检查通过，四次真实中键旋转/往返切换的弹簧臂、CameraComponent与PlayerCameraManager朝向一致；最终角色页截图已核对。未验证多人、打包、多DPI或重跑完整Automation/锻造专项。配置入口和证据见 [名称与镜头修复](CharacterIdentityCameraFix.md)。

## 2026-12-05 巨魔握持校准已应用

按 14 个指节地标拟合 Club 的局部尺寸、位置和方向，替换旧经验偏移；更新预览 BP、默认地图和评审图共七个实例，角色位置与体型不变。下砸/跪地新增 60 FPS 独立右臂校准副本，保留原 85 段动画；只修改三根右臂骨骼旋转。保存后重载验证通过，其他 69 根骨骼九时刻与源姿态一致；240 Hz 武器包围盒采样在平地均不穿地（最小 7.920 / 9.999 cm）。其他招式逐帧、根运动接入、地形与战斗验收仍未完成；无 C++ 改动、未提交或推送。配置、证据、覆盖规则见 [Cave Troll 校准](CaveTrollGolem.md)。

## 2026-12-05 巨魔武器绑定复核

只读检查七个场景实例、原包对照、85 段动画，并完成六组 PIE 截图。确认 `hand_r` 挂接对象正确、无同名 Socket 冲突，但旧握持补偿与巨魔手部比例不匹配，当前握柄/手掌错位，下砸和跪地穿地复现。另有 41 段根骨采样位移跨度超过 20 cm，源和目标 Root Motion 均关闭，需在接入角色移动前处理。骨架引用与源时长匹配，不代表逐帧美术验收通过。没有修改场景或 BP；证据与限制见 [Cave Troll 复核](CaveTrollGolem.md)。

## 2026-12-05 默认地图巨魔预览

按用户要求在 `L_Prototype` 的出生点右侧约 7.5 米处新增 `Review_CaveTroll_Golem`，2.5 倍缩放、循环待机、无 AI/碰撞。只保存该地图的预览实例；现有 Actor 变换检查不变。UE 5.8.2 重载、玩家出生、PIE 待机骨骼变化及实际视角截图验证通过。默认镜头会裁掉部分巨魔身体，走近检查；未修改相机，也未验收战斗与逐招穿插。详见 [Cave Troll 适配报告](CaveTrollGolem.md)。

## 2026-12-05 游侠技能图标与绿色快捷栏

游侠三技能根据暗黑4原图构图，以战士实际 `flat_skills_icons_no_color/warrior` 资产风格重绘并替换Icon。整条游侠快捷栏复用同套 `fantasy_gui_4/fg4_slotGreen`，包含血瓶、冲刺和空格；切回战士恢复原框。未修改技能数值、动作、冷却和其他UI布局。完整构建、作者资产变化范围、LFS及47项实机HUD/往返切换检查通过，已目视检查截图；未验证多DPI、多人、打包、tooltip/技能树实机或重跑完整Automation。来源、配置覆盖关系和证据见 [游侠技能图标](RogueSkillIcons.md)。

## 2026-12-04 Cave Troll / Giant Golem 导入与动作适配

用户提供的 Giant Golem 与 Troll Collection 导入至 `Asset/GiantGolem`、`Asset/TrollCollection`。为 Cave Troll 生成 85 段专用动画、IK Rig/Retargeter、表现 Blueprint 和独立评审地图 `Enemies/CaveTroll/Review/L_CaveTrollGolemReview`。通过 UE 修复临时项目重定位与 17 个演示 PoseAsset 旧软引用；原正式战斗配置不变。

UE 5.8.2 正式工程新进程确认 632 主体资产无缺失项目依赖、无 redirector；85 段动画目标骨架与时长匹配，五时刻髋部采样数值有限。实际 PIE 确认六个评审实例及动画骨骼持续变化；新增资源使用 LFS。木棒握持作了体型校正，但下砸/跪地仍有穿地，尚需逐招修正，不能称整套成品验收。尚未接入 Boss AI/GAS、伤害判定或配对抓取，未完成全部片段逐帧精修、导航、多人和打包验证。无 C++ 改动，未提交或推送。入口、来源及详细验证见 [Cave Troll 适配报告](CaveTrollGolem.md)。

## 2026-12-04 THE DUNGEONS 导入

用户提供的新 `Content.rar` 识别为 Meshingun THE DUNGEONS，迁入 `Content/Asset/TheDungeons_MGS`，共 1,108 个资产。UE 5.8.2 暂存修复 14 处旧软引用，排除无人引用的缺 Hospital 地图拍摄序列和无关外部 Actor 残留；将两个非分区模块的 Actor 内置保存。迁移后恢复主图原有 7 个 AlwaysLoaded 子关卡关联，启用作者渲染队列需要的 MovieRenderPipeline 插件，未改默认地图或战斗设置。

正式项目新进程 NullRHI 验证通过：1,108 资产加载、45 蓝图编译无 ERROR、项目包依赖无缺失；主图 4,991 Actor、子图 743、总览 603、两模块 72/22，与源审计一致。LFS 逐文件检查通过，原压缩包存在。未进行渲染、PIE、导航或战斗验证，未构建 C++、提交或推送。打开路径及修复细节见 [THE DUNGEONS 导入报告](TheDungeonsImport.md)。

## 2026-12-04 清理 Lordenfel 与 Castle of Eternal Mist

用户确认整包移出项目、保留原压缩包。删除前 UE 注册表检查 11,794 个包，没有其他项目资源引用；源代码和配置也无相关引用。通过 UE 5.8.2 DeleteDirectory 删除两套主体资产和外部 Object 目录。UE 留下 9,271 个已无所属地图的外部 Actor 文件，资产 API 因无法加载已删除所属 World 而拒绝清理；确认无编辑器运行、无外部引用并核对精确文件清单后，仅删除这一孤立目录。清理三个 Stage/Recovery 临时项目，撤回本次导入新增的四个 PCG/Volumetrics 插件条目，未更改现有地图、角色或默认启动配置。

新 UE 进程复查通过：剩余包数 0，其他资产对已移除包的依赖 0；日志 `Saved/RetiredEnvironmentPacks-Verify.log`，报告 `Saved/RetiredEnvironmentPacks/audit.json`。历史来源、截图、报告及作者脚本保留。无 C++ 变化，未执行构建、PIE 或完整 Automation。未提交或推送。

原压缩包状况：开始时两份指定文件存在，末尾普通及提权只读复查均显示原路径不存在。本次所有删除目标均限定在 Umbra 的上述 Content/Saved 目录，没有操作 `C:/baidunetdiskdownload`；文件为何消失未确认，已向用户说明，不能称保留状态验证通过。

## 2026-12-04 Castle of Eternal Mist 导入与流程核验

按用户指定 `Content.rar` 导入至 `Asset/CastleofEternalMist`。纠正普通目录搬迁漏掉分区 Actor 的问题，改用 Unreal WorldPartitionRenameDuplicateBuilder 搬迁 25 张地图，保留 9,296 个外部 Actor；隔离 3 个无人引用的缺依赖函数，修复演示角色和工具预览软引用，启用所需 PCG/Volumetrics 插件。原有默认地图和战斗配置未切换。

正式项目新进程加载 1,662 个资产、编译 48 个蓝图类无 ERROR，主图 7,181 Actor、Crypt 169 Actor 与源包一致，10,962 文件 LFS 检查通过。PIE 原配角色正常出生并局部移动约 0.79 米，截图已保存，主图文件哈希不变。初次直行走出高塔平台，完整路线未验证；未验证战斗、导航、打包、声音或全套 Automation，无 C++ 构建。结论：作者搭建的城堡环境及基础墓室组件，不含完整敌人—Boss—奖励流程。路径、源包问题与日志限制详见 [导入报告](EternalMistImport.md)。

## 2026-12-04 Sparrow 转身中真实普攻/闪避与改点验证

独立候选完成真实敌人点击普攻、技能输入闪避、短距离及连续四次改点，185 帧约 14.34 秒游戏时间，正常退出。普攻播放原 Montage、生成玩家箭矢并记录目标碰撞；目标 Health 1000 未变，伤害结算未验收。闪避约 500 cm 后停稳，无旧目标续跑；连续改点停在最终目标约 18.38 cm 内。

发现项目全局默认忽略冷却为 1，第一轮前置检查终止；有效测试仅在独立进程临时设为 0，完成恢复，不改项目配置。实际闪避资产冷却当前为 0，未改其数值，不声称验证非零冷却拒绝。正式资产哈希未变，代码/技能资源本轮无改动；收放弓细节、披风、伤害结算和试听仍待处理。记录与连续录像见 [SparrowTravelTurnState_2026-12-04](SparrowTravelTurnState_2026-12-04.md)。

## 2026-12-04 Sparrow 低速转身状态已实现为独立候选

新增 opt-in 原生子类 AUmbraTravelTurnCharacter，UE 保存 Review/BP_SparrowTravelTurn。角色侧状态在移动组件消费输入前协调低速转向和位移，以原包转角曲线驱动已有 Montage 通路；官方 EventGraph 和地面状态机未改。仅 Standalone 候选启用，正式角色保持原类。完整构建通过，实际候选 Pawn 连续路线记录 157 帧，转身采样零位移，对齐后起步；并完成 15 FPS 上限下松开、改目标及九种合成状态标签中断断言，242 帧/18.66 秒，正常退出。

这是可运行候选，尚未推广或宣称视觉完美。披风、初始化警告、真实技能/闪避和网络验证仍待处理；标签夹具不等同技能全流程。录像、参数、状态边界和回退见 [SparrowTravelTurnState_2026-12-04](SparrowTravelTurnState_2026-12-04.md)。

## 2026-12-04 Sparrow 真实候选 Pawn 与转身素材核实

已保存 BP_SparrowTravelMotion 真正作为玩家 Pawn 完成独立 PIE：160 帧、约 12.27 秒游戏时间，未临时覆盖玩家动画/移动参数，正常退出，正式哈希不变。实际速度向量确认低速反向仍有 134°→88°→43° 朝向差，尚未修复。重读真实 Greystone/官方 Sparrow 图，两者并无“转完再起步”状态；Greystone 另有速度条件和 Idle→Run 捷径。

实际逐帧读取四个 TravelMode 转身和一个 Sprint Pivot；TravelMode 有 −90/−180→0 曲线，根骨朝向不变且左右有效区间不同，Pivot 曲线是另一数值范围。后续应验证曲线匹配的低速转身与位移协作，不能只延迟动画或按文件名接入。当前普通 UE 窗口保持未操作，未进行反射/模块构建，转身状态尚未实现。详见 [SparrowStartTurnReview_2026-12-04](SparrowStartTurnReview_2026-12-04.md) 的后续审计。

## 2026-12-04 Sparrow 低弓起步与转向对照

沿用 Step6 ABP，未改 EventGraph、动画时序或布料。四轮相同实际输入路线逐项测试加速度和地面转向摩擦：1200 加速度减轻脚部发力前快速位移；摩擦 3 转弯拖尾过长，改以 6 保存独立 Review/BP_SparrowTravelMotion 候选。保留最高速度 500、转向 600°/s、独立制动和兜帽。实录含 90°/180°、短距离与短停重启，各约 12.5 秒，均正常退出；采样未再发现高速倒滑，但仍有低速朝向差和披风翻动，不能称最终视觉通过。

正式角色、正式持弓 ABP、Greystone 哈希未变；候选未推广。实测为等值 PIE 实例参数，保存 BP 另做新进程默认值重读，不混称完整候选 Pawn 验收。记录、录像与回退见 [SparrowStartTurnReview_2026-12-04](SparrowStartTurnReview_2026-12-04.md)。

## 2026-12-04 Sparrow 低弓循环与停步候选实录

主项目空闲后完成编辑器工具完整构建，通过 UE 分别生成 Step5 循环播放率和 Step6 停步相位候选。保留官方 EventGraph 节点及连线，只在末尾追加项目 Run 播放率读取；实际 Run 约 .6024 倍，物理最高速度仍 500 cm/s。停步入口 .85、出口 1.50、混合 .20 秒；速度归零时源时间约 1.15 秒。原始两轮实录后，再加载候选完成 15 FPS 上限、约 19.3 秒/245 帧长按及快速重启记录，最后一轮正常退出；前两轮退出崩溃及初始化零除警告仍记录为未解决，不能宣称稳定性修复。

正式角色、正式持弓 ABP、Greystone 哈希未变。披风反向翻动仍明显，尚未推广；未接射击或改布料。连续录像及验证边界见 [SparrowTravelReview_2026-12-03](SparrowTravelReview_2026-12-03.md)。

## 2026-12-03 Sparrow 放低弓移动候选

按用户“开始”继续收弓移动阶段。读取官方低弓待机、Sprint 起步/循环/停步及官方 SprintFwdSlopeLean，逐项创建 Review 候选并录制实际 PIE。保留官方 EventGraph；修正替换不同长度动画时自动退出阈值未换算的问题，起步从错误的约 .08 秒恢复到约 .35–.4 秒。Step4B 保存 208 帧、约 15.6 秒游戏时间的完整路线；仍发现循环脚速及停步相位不匹配，不能称完成。正式 BP、正式持弓 ABP 和 Greystone 哈希未变。

Run 播放率和停步入口的两项独立修正已准备，尚未构建/执行：另一个聊天的城堡 UE 验证仍占用项目，未关闭其窗口或绕过 Live Coding。部分已有录制会话在退出编辑器时崩溃；保留日志，不称稳定性通过。范围、证据和继续步骤见 [SparrowTravelReview_2026-12-03](SparrowTravelReview_2026-12-03.md)。

## 2026-12-03 Sparrow 持弓移动正式接入

用户要求直接接入。BP_Sparrow 已指向正式 ABP_SparrowGroundOfficial（保留官方 EventGraph 的已测持弓候选），启用独立制动及角色级到点预测。完整构建通过，新会话 PIE 确认读取正式配置，无临时 AnimClass/制动覆盖；共享控制器预测开关仍为 false，Greystone/共享控制器资产哈希未变。普攻成功启动原 Montage、生成箭矢且日志记录碰撞目标；目标 HP 未下降，未确认伤害结算，不称完整战斗验收。极短间隔重启异常仍列已知问题；尚未接收弓或披风。正常打开 L_SparrowPrototype 后 Play 即可验证。见 [正式接入与回退](SparrowGroundIntegration_2026-12-03.md)。下方候选阶段记录保留为历史。

## 2026-12-03 Sparrow 制动同步候选：默认关闭，尚未正式切换

实读 Greystone 与 Sparrow 七项移动参数相同。独立制动摩擦单项对照让 JogStop 与减速重叠，但 15 FPS 上限时短点按/重启越界约 19/22 cm，未应用。随后增加默认关闭的地面点击到点预测，完整构建通过。按游戏时间运行的低帧率复测四条路线误差约 13/54/43/19 cm，未越界且在原 60 cm 范围。首次极短间隔快速重启异常仍保留，未完全确定原因，不宣称全面验收。正式资产哈希不变，未接收弓或披风；见 [SparrowBrakingReview](SparrowBrakingReview_2026-12-03.md)。

## 2026-12-03 Sparrow 保留官方 EventGraph 的独立持弓对照

按用户后续“开始”指令执行前，系统级查询确认已无 UE 窗口或构建进程，没有保存或关闭用户窗口。新增独立编辑器工具并完整构建，创建 Review/ABP_SparrowEventGraphControl；保留全部官方节点和原配持弓地面链，只断开四个示例事件入口。正式 BP_Sparrow、官方源和 Greystone 资产未切换或改写。

原配链已完成实际 PIE 连续录像及 30 FPS 上限三轮路线记录，发现起步和停步各约 1.4 秒的时序与快速位移不匹配。另建 StartExit，仅调整起步出口，实录起步状态约 0.4 秒后进入 Run；独立 StopExit 候选停步约 .60–.62 秒回待机，实录仍有速度先归零再收势的错位。未声称最终动作质量通过，不接收弓、不调制动或布料。完整证据和限制见 [SparrowEventGraphControl_2026-12-03](SparrowEventGraphControl_2026-12-03.md)。下方旧记录属于此前暂停阶段。

## 2026-12-03 Rogue 起停／披风复核：候选准备，尚未正式应用

实际重读正式ABP，确认它保留官方姿态图主体，但官方62个EventGraph节点已移除，地面动作、起步时序与循环速率均被项目适配，不能称原样官方行为。新实录抓到短停步重入时从旧3.27秒继续播放；另有高摩擦瞬停与后续收势不同步、动画披风基姿态和物理叠加的问题。已保存独立动画/R1布料候选并完成部分对照；Motion试验因EditDefaultsOnly实例写入失败，脚本已修正但未重跑，R2尚未创建。

用户明确要求保留当前UE窗口的未保存工作，只继续准备候选。之后未再操作UE或构建，正式BP文件SHA256与审计前一致。候选验证、应用前冲突检查和增量回退脚本已准备；未宣称修复完成。详见 [RogueMotionRepair_2026-12-03](RogueMotionRepair_2026-12-03.md)。
## 2026-12-03 玩家护盾覆盖、回复文字与状态到期闪动

用户确认图片样例后，护盾单独改为冷银灰高覆盖、极淡静态斜纹和清晰消耗边缘，保留原血条/蓝条及数字样式。UE保存和UI资产哈希检查通过，仅护盾材质变化；移动消耗PIE通过，约7.1秒实机GIF见 `Saved/VitalsSilverPreview/vitals-motion.gif`。无C++改动，未重建或重跑全套回归；多DPI/多人/打包未验证。

最终组合回归：移动数字修复后，灰盾/回复/受损高光及静止衰减的15项PIE检查通过（`Saved/GreyShield/pie.json`）；最新半盾截图文字无重叠。当前轮未重跑状态到期专项或完整Automation套件。

后续修订：护盾改为石墨灰哑光覆盖与像素细边缘，保留独立 `+护盾` 数字和回复预留区。修复50ms刷新反复重启原血条边缘高光，初始化/自然回复不激活高光，兼容模板UE5双精度Real。另复现并修复移动时生命/资源数字被动态材质绘制层遮盖的问题：数字沿用原字体/位置，在材质之后独立绘制。完整构建和移动采样通过，44张有效固定尺寸画面数字无缺失；详细证据、Designer覆盖规则及限制见 [玩家生命条表现](PlayerVitalsPresentation.md)。下方白色初版记录保留为历史。

底部角色生命条接入白色护盾薄膜，以实际剩余盾量/本次生成盾量显示；生命和魔法条未满且有自然回复时显示每秒速率，与次要属性共用GAS数据及最多两位小数格式。玩家状态栏新增技能4护盾图标；战意、护盾及敌人燃烧/冻结/中毒在最后2秒闪动，到期移除。Designer与C++覆盖入口见 [玩家生命条表现](PlayerVitalsPresentation.md)。

验证：UE5.8.2完整构建、编辑器资产保存、5个授权UI资产变化范围及LFS核验通过；正式HUD渲染PIE 26项检查通过，包含真实回复量、次要属性/HUD一致性、满/半/过期护盾、玩家及敌人头顶状态到期闪动。已目视检查回复与护盾截图。测试结束恢复设置并退出。未验证多人、打包、多DPI、悬停、详细目标栏实机闪动及多实例状态刷新，未跑完整Automation；细节和早期失败修正见上文文档。

## 2026-12-04 牵引迟缓步态临时版

按用户反馈制作临时 `Review/Pull/ABP_PullSluggish`（骑士/骷髅）：脚步倍率0.65，最高原速1.25倍，进入/退出混合0.2/0.25秒。使用原有Alert方向素材及其骷髅副本，不新增后仰或受击姿势。C++提供动画倍率/上限配置，默认1/3保留正式行为；正式动画类、技能牵引数值、断环材质均未改绑。配置与覆盖入口见 [RecoveryLava](RecoveryLava.md)。

验证：完整UmbraEditor Win64 Development构建成功；UE作者命令退出0并保存两份临时ABP。独立渲染PIE `-SluggishPullSmoke` 的前/后/侧/斜向与取消5场景通过，覆盖普通/精英骑士与骷髅：正式默认仍1/3，临时倍率0.65/上限1.25，实际牵引位移和控制释放正常，无缺失动画资源错误。证据 `Saved/RecoveryPullReview/sluggish-assets.json`、`sluggish-integration.json`、`Saved/SluggishPullSmoke.log`。首次多场景夹具未还原临时动画类导致断言失败，修正夹具后重新通过。未验证多人/打包；迟钝感与拖步接受度待用户在30FPS循环预览中审核，本轮无录像/截图。

## 2026-12-03 牵引脚下断环审核通过并接入

用户批准实机预览后，四种普通/精英骑士、骷髅正式绑定 `M_PullIndicator`：沿用获批冷蓝断环，世界半径45cm，牵引期间跟随脚下，每敌人最多一个Decal；重复牵引复用，退出控制0.2秒淡出，死亡和EndPlay立即销毁，不叠加独立减速属性。配置入口和覆盖关系见 [技能5](RecoveryLava.md)。

验证：UE5.8 UmbraEditor Win64 Development完整构建成功；`-PullIndicatorSmoke` 独立渲染PIE的5场景全部通过（四种敌人的跟随/尺寸/单实例、重复牵引、取消中间淡出强度、韧性免控、死亡清理），报告 `Saved/RecoveryPullReview/indicator-integration.json`。无截图或录制；未验证多人、打包、坡面。EndPlay销毁经代码核查，未单独做游戏中Actor销毁测试。

修正上一轮资产持久化遗漏：正式骷髅BlendSpace引用的8个方向动画复制后未保存到磁盘；补存并修正作者脚本，最新独立进程日志无对应缺包/无效动画样本错误。初次断环配置命令虽已保存绑定，但因该缺失报错退出1；补存后的作者命令退出0，随后独立PIE通过。启动日志仍有既有Automation Condition failed及第三方警告，不能称整个日志零错误。

## 2026-12-03 技能5平滑牵引与方向步态

正式技能 DA 牵引最高速度850→500cm/s、加速度3500→1400cm/s²；持续1秒、范围750cm、停止半径150cm保留。普通/精英骑士与骷髅开启平滑起止，现有恢复ABP增加八方向Alert步态，骷髅使用既有重定向器生成的正式 Animation/Pull 副本；攻击与倒地恢复分支保留。脚下低亮冷蓝断环仅制作 Review 材质和单图预览入口，未绑定正式技能。详见 [技能5配置与验证](RecoveryLava.md)。

验证：最终 UmbraEditor Win64 Development 构建成功；正式资产通过UE保存，LFS规则核验。`Scripts/smoke_recovery_pull.py` 最新报告 `Saved/RecoveryPullReview/integration.json` 为 passed，10场景：前/后/侧/斜向、取消、墙体、晚进入、韧性免控、默认空手完整技能、100AP火学派完整技能；均使用真实槽位5输入，四种敌人验证位移/步态/控制释放，完整流程验证落地伤害、喷发、岩浆与恢复清理，无截图或录制。

当前实际 DA 的岩浆基础值为0，仅按AP结算；空手AP=0没有持续扣血，有100AP测试武器时确认扣血。本轮没有更改伤害数值或结算逻辑，诊断时的来源快照试改已经撤回并重建。早期夹具失败已修正：避开原点铁砧及拥挤碰撞、用技能取消接口清理前一施法、按实际AP配置判断持续伤害；不以历史失败报告当作验收。一次最终链接受本任务残留编辑器阻塞，关闭自己的实例后重新构建成功。脚下断环单张实机图已生成并检查：`Saved/RecoveryPullReview/pull-ring-review.png`，骑士/骷髅各一个半径45cm贴地断环；未录制，未验证跟随/淡出动态生命周期。未测试打包、多人客户端方向步态和其他敌人骨架；动画自然程度和脚下标记仍需用户视觉反馈。

## 2026-12-02 角色生命采用LoL成长、核验生命回复

按用户要求以盖伦690基础生命、98成长系数及LoL非线性公式更新共用 `CT_CharacterGrowth.MaxHealth`；1级690、2级760.56、18级2356，保留30级上限并同式外推至4128.82。19级以上为Umbra适配。仅替换生命行，其余成长行逐项比对不变；同步作者源、缺行后备值和现有BalanceV1测试断言。详见 [BalanceV1](BalanceV1.md)。未改敌人、装备、技能比例或回复预算。

验证：关联UE5.8.2完整UmbraEditor Win64 Development构建通过；UE编辑器保存曲线，独立进程重载后 `Umbra.Balance.V1`、`Umbra.Attributes.SecondaryGameplay` 两项Automation均Success。主地图渲染PIE九项检查通过：真实开局Health/MaxHealth=690、实际经验升级至760.56；默认HealthRegen=0，缺血3.019秒恢复0；仅测试世界临时设10生命/秒，2.993秒恢复29.924，封顶及零生命不复活通过。已有回复机制接入，当前开局没有非零回复配置。证据：`Saved/PlayerHealthGrowth/{authoring.json,pie.json,Automation/}` 和 `Saved/Logs/PlayerHealth*.log`。资产LFS过滤属性核验通过。

限制：未做多人、打包、全角色切换或全技能平衡验收。按最大生命比例计算的技能自然随新生命基线变化。日志仍有原有Paragon输入绑定、Python同名暴露和渲染变量警告；Automation启动阶段记录Condition failed，但两项正式测试结果及事件均通过。首次作者/PIE脚本尝试因Python接口不匹配停止，修正后重新执行成功；未用失败尝试的数据作结论。

## 2026-12-02 Lordenfel 原作者环境导入

用户指定的 Lordenfel 7z 已经隔离项目审计、UE 重定位/修复引用，并迁入 `Content/Asset/Lordenfel`。832 包（532 网格、24 蓝图、2 张地图），全部读回与 LFS 核对通过，蓝图全部 UpToDate，无缺失项目依赖/旧根引用/重定向。原作者主图 `Maps/MP_Overgrown_Ruins_01` 4,854 Actor；资源总览 `MP_Overview_Map_01` 543 Actor。已渲染检查两图，打开主图供用户浏览；不修改默认地图或战斗系统。

这份压缩包没有商品更新说明中的 CompleteRooms/32 房间；主图没有 PlayerStart。未做 PIE、玩家导航或俯视战斗适配，烘焙光照与项目 Lumen 设置的差异仍需后续评估。来源哈希、导入流程、截图和共享工作区并行变动记录见 [Lordenfel 导入](LordenfelImport.md)。

## 2026-12-02 项目废弃文件清理

2026-12-02：旧地牢8张样本地图和6个专用材质已退役，历史样本入口不再可用；本地导入副本和历史构建产物清理详见 [项目清理审查](ProjectCleanup.md)。默认地图仍为 L_Prototype。

## 2026-12-02 Greystone 技能框状态视觉

按确认样板接入宽外圈：斩切波开启时整圈闪动，环绕剑/护盾/战意按真实效果持续时间逆时针消退，冷却遮罩和居中数字独立显示。运行时叠加绘制，未保存或替换原WBP、图标、原框、键位和技能树背景。完整构建与 `Umbra.UI.SkillFrame` 自动化通过；正式PIE复测结果见 [SkillFrameRuntime](SkillFrameRuntime.md)。多人、多DPI、打包尚未验证。

## 2026-12-01 HallowedDepths 线性战斗展示空间初版

新增独立 `L_HallowedDepths_CombatShowcase`，准备房、基础厅、群体厅、精英厅、Boss 前厅、Boss 场地沿 +X 连通，默认画面向上；复用原作者石室与走廊组合。准备房放现有商人/铁砧蓝图，装备箱仅预留位置。原素材与 CombatLab 哈希一致，旧地图和启动设置不变。

新增局部 `AUmbraDungeonCutaway`，只隐藏新图显式标记的遮挡结构，保留碰撞/导航；当前不是渐变材质。Win64 Development 构建通过。最终 PIE 21 段连续实走通过，10 张截图检查，左右贴墙隐藏 3/2 个组件，回全景恢复，碰撞模式不变。尚未验证物理鼠标、交易/升级和技能战斗；装备箱存取、遭遇、Boss、奖励及最终装修未完成。源包材质日志问题保留。详情与复现入口见 [展示地图记录](HallowedDepthsShowcase.md)。

## 2026-12-01 Rogue 按官方基线重新逐项适配

用户否决上一版ABP_SparrowOfficial的视觉效果后，重新从原包完整图建立官方对照，分别记录仅改待机、完整收弓移动、起步时机、循环步频四步变化，并用当前Greystone图录制同路径比较。正式BP_Sparrow已接ABP_SparrowLocomotion；不再使用加速裁剪的起停序列，起步自然播放并在源.60秒开始.25秒混合，停步使用原包收势位置，保留775cm/s循环校准。没有改游戏移速、GAS、Greystone资产、头像或Studio。

最新完整构建通过；约12秒三栏对照和各阶段原始帧在Saved/RogueOfficialBaseline。正式接线237帧行为回归通过（长路线覆盖Run，短路线覆盖移动/实体箭/释放前后取消）；未称视觉最终验收。完整Sprint直接套Jog时机的失败对照及旧短路线覆盖断言失败均保留。披风急转、脚相、低帧率等矩阵仍待后续。详见 [RogueOfficialBaseline](RogueOfficialBaseline.md)，旧V2文档已标注否决和替代关系。
## 2026-12-01 Rogue 官方动画图接入

BP_Sparrow 已使用原包 Sparrow_AnimBlueprint 派生的 ABP_SparrowOfficial；参照 Greystone 实际结构保留地面起停、缓存姿态、真实上下身分层与 LegIK，替换为已预览的收弓片段，基础射击缩短无效拉弦保持段，前摇内平滑转向。未修改原包、伤害规则、头像或 Studio。完整构建成功，默认、30FPS和15FPS同路径真实输入PIE行为检查通过，默认239帧约12秒连续实录已复核；30FPS及配置进程退出异常返回码仍需定位。披风急转横摆、脚相/Pivot及更大验证矩阵未完成，不能称最终视觉验收。最新细节、证据和回退见 [RogueOfficialAnimation](RogueOfficialAnimation.md)。
## 2026-12-01 保留用户美术与说明数值格式

已将用户要求加入 `AGENTS.md`：只改明确要求范围，保留手调美术与法阵；技能说明的数值统一使用已有下划线富文本；界面文字从简；明确 WBP 的手动/程序控制边界。法阵颜色恢复 `.065/.035/.015/.38`（此前擅自淡化为 `.06`），移除节点作者工具对法阵的覆盖。“重置分支”改为“重置”，隐藏加点方式文字。通过匹配 UE 保存，只改 `WBP_SkillTree`、`WBP_SkillTooltip` 中本次指定的呈现内容，没有修改战斗规则。

`UmbraSkillDescription::FormatNumericText` 补齐当前/下一级、持续时间、数量、百分比和冷却等数字的现有下划线样式，保留已有富文本颜色与来源提示，重复格式化不嵌套。技能树正文和新 `SkillMetadata` 使用同一格式；技能栏新 `RichDescription` 保留原字体/颜色/宽度，并在 `SetSkillText` 接收原有实时说明后格式化。原纯文本控件隐藏保留以兼容已有绑定。

验证：编辑器关闭后的完整构建成功；`Umbra.UI.SkillDescription.SourceEndpoints` 成功（包含新增小数、百分号、已有富文本元数据保留、幂等性检查）。UE 定向配置成功。PIE 45 项检查通过：六个基础技能、十个分支的说明/元信息数值格式，法阵透明度、精简文案与左右键扣/退点；已检查真实页面截图。证据在 `Saved/SkillDescriptionFormatting` 的 `assets.json`、`ui.json`、`automation.log`、`tree-wave.png`、`tree-orbit.png`。`ui.json` 同时明确记录未验证项，不能视为技能栏悬停通过：离屏与普通窗口 PIE 的技能槽/子控件缓存几何均为零，悬停测试未完成。技能栏已完成代码/资源配置，但不能声称已验证实际悬停展示；未验证手柄、多人或打包。此轮无伤害机制变更，未重复战斗回归，无声音运行。

手调控件、每帧覆盖清单和脚本覆盖边界见 [技能树编辑指南](SkillTreeEditingGuide.md)。资源修改前备份及 SHA256 在 `Saved/SkillDescriptionFormatting/before_*`（首份是本轮真实基线）；按 UE 中对应控件增量恢复，不以旧文件整体覆盖其他工作。

## 2026-12-01 技能树排版、逐节点退款与连续命中修正

按用户八项反馈更新现有 WBP：学派来源居中；三枚圆形增益／两枚方形变异围绕中央技能排列，沿用羊皮纸、铜金边框和现有图标，连线提高对比；等级、变异名称和按钮文字留出上下空间，纠正底部裁切与根节点等级层级。右栏显示当前与下一级配置数值。悬停查看、左键升一级、右键退一级；每级花费／退还 1 点，基础等级最低 1，快捷栏只切页。详细入口与回退见 [技能分支实现](SkillBranchesImplementation.md)。

剑气首次接触改为横向前排伤害带，纵深默认 120 cm，逐目标检查墙体，保留三锋同次施放去重和贯穿衰减。环绕剑原先共享与转速无关的冷却，且只扫局部点；现改为每把剑独立接触，覆盖剑身到剑尖，重复频率跟随实际转速。坚韧／护盾吸收伤害时也触发现有命中表现；GAS 伤害与权威音效链不变。

验证：匹配 UE 5.8.2，编辑器关闭后的 `UmbraEditor Win64 Development` 完整构建成功；`Umbra.Skills.Branches.PointsAndSnapshots` 通过（含新增逐节点退款、基础等级下限和当前／下一级文案检查）。UE 资产配置保存成功，原始本轮资产备份为 `Saved/SkillBranches/author_20261201_000822`，最终配置报告为 `author_20261201_002430`，三项 uasset 仍受 LFS 管理。最终源码增量通过 diff 空白检查，脚本语法检查通过。

渲染 PIE `Saved/SkillBranchesRevision/pie.json` 共 24 项检查通过；保持正常冷却、敌人保留坚韧／护盾。错位并排前排敌人实际总防御／生命损失 44、44，后排 0；基础环绕剑命中中位间隔 1.052 秒，三级迅旋 0.809 秒，多剑 0.350 秒；距离圆心 350 cm 的剑尖目标持续命中，中位间隔 1.052 秒；无逐帧重复结算，整组收回通过。已检查多帧动作截图与连续属性采样。最终 UI 单独复验 `ui.json` 9 项通过，包含实际 Slate 路径的左键扣点、右键退款、圆形资源和来源居中；已查看最终 `tree-wave.png`、`tree-orbit.png`，文字和根等级完整显示，五条连线可读。

额外接触回归 `Saved/SkillBranchesRevision/contacts.json` 四例通过：基础伤害 44，近距离三锋重叠仅 28.6（65%），贯穿遇墙 0，横向带中无遮挡前排 44、局部掩体后目标 0。首轮新增墙体夹具距首排太近，剑气本体先撞墙，已把墙移到首排接触后、伤害带内再复验；没有更改伤害规则来迎合断言。最终接触 PIE 正常退出。

限制：使用静止敌人夹具、输入注入与 Slate 事件路由；没有实体鼠标／手柄、多人、打包、所有元素学派外形和长时间平衡验收。无声音运行，未试听。加速和多剑现在确实提高实际输出。早期验证脚本曾使用不含虚拟指针位置的 UE 5.8 导航路径导致编辑器崩溃，已改为完整指针路径；最终两轮 PIE 正常退出，未把早期失败记为通过。

## 2026-11-30 技能分支：三锋/贯穿、多剑/巨型剑

已按用户最新要求实现技能 1、2 分支及六个增益节点；每级增益、变异解锁和基础技能升级均消耗 1 个现有技能点。增益各 3 级、变异二选一；重置仅退还该技能分支点数。沿用现有羊皮纸、节点边框、图标、按钮及学派旗帜，右栏使用简短玩家说明，清除相关占位工具提示。入口为角色菜单 → 技能 → 前两项技能；操作、配置来源与回退见 [技能分支实现](SkillBranchesImplementation.md)。

验证：UE 5.8.2 `UmbraEditor Win64 Development` 完整构建成功；`Umbra.Skills.Branches.PointsAndSnapshots` 成功，覆盖扣点、互斥、上限、退款、基础等级保留、旧快照、范围边界和源公式缩放。通过 UE 配置保存两项 DA 与既有 WBP，最后作者日志 `Saved/SkillBranches/author-clean.log`，原始资产备份/hash 在 `author_20261130_231306`，最终作者报告在 `author_20261130_232626`；三个资源均受 LFS 规则管理。

渲染 PIE 共 26 项检查通过，证据 `Saved/SkillBranches/pie.json`、`pie-verified.log` 及 `tree-wave/tree-orbit`、`spread/pierce/multiple/giant-0..3.png`。已查看页面与连续动作图：三锋三道、贯穿三目标后停止、三剑相位间隔 120°、巨型剑模型 1.5 倍、共享命中间隔与整组收回。贯穿实测防御/生命损失为 44 / 35.2 / 26.4 / 0。额外 `contacts.json` / `contacts.log` 通过：近距离三锋三道重叠只结算一次 65% 源伤害；贯穿被墙阻挡。两个 PIE 进程正常退出。正常冷却开启；敌人仍保留坚韧和护盾，观察全部损失层，不以生命值不降误判未命中。

限制：使用既有静止敌人夹具和输入注入，未验证实体鼠标/手柄、多人、打包、所有元素学派组合、长时间平衡、各增益满级的完整实战覆盖。音频运行使用 `nosound`，未试听。分支为本局进度，没有新增存档。初轮失败已分别定位为测试夹具未初始化属性、射线被场景铁砧遮挡、仅观察生命值遗漏坚韧吸伤；上述最终报告均为修正后的实际运行，不沿用初轮结果。

## 2026-11-30 六学派彩绘纹章

已将批准的中世纪手抄本彩绘圣徽配置到现有学派旗帜，保留原旗布与共享学派强调色。六张透明源图/提示词/哈希在 SourceArt/SchoolEmblemsPainted，纹理在 /Game/UI/SchoolEmblemsPainted，统一配置仍在 DA_SchoolBannerStyles。新增 UseOriginalEmblemColors 开关，避免原色纹章被二次染色且不影响雷电UI。旧资源保留；配置/回退及参数优先级见 [SchoolBanners](SchoolBanners.md)。

UE5.8.2 UmbraEditor Win64 Development 完整构建通过；通过UE导入保存、独立回读及六学派PIE验证。六技能切换、装备同步刷新、卸装中性回退、MID与菜单生命周期通过；已查看最终实际六旗截图。证据：Saved/SchoolEmblemsPainted/readback.json、pie.json、PIE-filtered.log、all_schools_pie.png。最终缩小采样使用512构建尺寸、平均mip与三线性，解决初次截图颗粒感。未验证打包、多人、其他DPI/分辨率或实体鼠标；技能图标未替换。

## 2026-11-30 角色切换恢复完整原版（当前）

用户否定0.3秒裁剪听感，当前CharacterSwitch已改回SFXMint `SW_TransitionWhoosh87` 完整原版，约1.179秒，不裁剪/不变调，音量0.65。配置通过UE保存，导入配置进程退出0；独立PIE读回原版路径和时长，19项检查通过，日志恰好3次成功切换均播放原版（Q、菜单、商店）。证据：Saved/CharacterSwitchAudio/restore-original.log、smoke-original.log、feedback-result.json。注意本次PIE报告通过后，进程关闭返回-1073741819，尽管日志已记录LogExit/关闭；不能宣称退出验证通过，退出异常未在本次音效配置范围内定位。未做打包/主观听感验证。短版仅保留为候选，其加工脚本不再覆盖当前配置清单。

## 2026-11-30 角色切换魔法短音效（历史）

已将用户下载的 SFXMint transition-whoosh-87 原件通过 UE 5.8 归档，并制作 0.30 秒、不变调的魔法掠过版，配置至中央音频库 CharacterSwitch。来源、CC0/AI生成声明、原件/派生哈希与裁剪参数见 [来源清单](CharacterSwitchAudioSource.json)，处理与配置入口见 [角色切换](CharacterSwitching.md)。旧 Kenney 音效保留，当前事件仅使用新音效。

本次验证：UE 导入保存成功；独立渲染 PIE 读回新路径、0.30秒、UI/2D、音量0.65、固定音高1.0及原件存在性；19项切换检查通过，覆盖 Q、角色菜单保持开启、商店头像切换、无效/当前角色/死亡拒绝及Psionic回收。日志确认恰好3条成功切换 AudioDispatch 均指向新音效，报告 `Saved/CharacterSwitchAudio/feedback-result.json`，日志 `smoke-magic.log` 正常关闭。UE导出与加工WAV均为44.1kHz/16bit/双声道/13230帧，PCM最大差值1（导入导出量化舍入），并非字节完全一致。LFS规则已验证。本次仅音频资产和脚本配置变更，未编译C++；未做打包与主观听感验收。

## 2026-11-30 敌人受击震退重设计

定位旧片段截在半倒姿态、2.3倍压缩播放、长距离脚底滑动与动画退出清空问题。改为包内完整四方向受击、200cm/s和0.16秒短冲量（16cm），骷髅匹配原生佝偻待机，保留混合退出姿态。完整构建通过；最终渲染32组/346项震退检查通过并干净退出；四类型完整控制链163项断言通过，发现并修正旧测试脚本同帧EndPIE/Quit退出竞态；EnemyDefenses/EnemyPoise两项自动化通过。配置、精确验证边界与日志见 [敌人受击震退](EnemyRecoil.md)。

## 2026-11-30 骑士与骷髅四种敌人方阵

已按用户后续明确授权接入普通/精英骑士与普通/精英骷髅，放入 L_Prototype 四个3×3方阵，共36只，AI默认关闭。精英1.2倍、额外1层生命；普通无额外层。完整构建、四种渲染PIE恢复/追击伤害/死亡、真实受击破条、骷髅冻结恢复检查通过，EnemyDefenses/EnemyPoise两项自动化通过（Poise有音频映射警告）。未验证多人、打包、全部技能组合及36只同时AI群战。配置、截图证据、原包边界和复现步骤见 [骑士与骷髅敌人](KnightSkeletonEnemies.md)。

## 2026-11-30 角色条闪动与玩家HUD配色

修复侧栏角色条0.2秒重复设置相同数值而重启边缘高亮的问题；保留材质流动及实际数值变化反馈。主CombatHUD生命条恢复绿、资源条恢复蓝，作者工具同步。根因和当前验证见 [CharacterSwitching](CharacterSwitching.md) 顶部。

## 2026-11-30 角色切换音效与Psionic

接入用户选定的 NS_Blink_Psionic 与授权在线下载的 Kenney CC0 confirmation_001（0.29秒UI提示）。仅切换成功触发一次；音频由中央库 CharacterSwitch 行控制，Controller蓝图配置脚底Niagara及缩放0.65。下载来源与哈希、配置及本轮验证见 [CharacterSwitching](CharacterSwitching.md) 与 [CharacterSwitchAudioSource](CharacterSwitchAudioSource.json)。

## 2026-11-30 Q切换与角色菜单保持

默认切换按键更新为Q。角色菜单中切换后维持开启并保留角色/技能主页面，重新绑定当前角色数据；拒绝切换保留原菜单，关闭状态也保持。实现与本轮验证见 [CharacterSwitching](CharacterSwitching.md) 顶部。

## 2026-11-30 商店原样式双角色点击入口

按用户澄清，旧版商店外观保留，增加 Rogue 静态头像框，与 Greystone 头像均可点击切换购买角色。使用原竖框画刷及尺寸，选中金色边框，不使用HUD的C卡片；交易会话与独立购买沿用原规则。当前实现与验证见 [CharacterSwitching](CharacterSwitching.md) 顶部；下方恢复单头像的记录已被覆盖。

## 2026-11-30 商店恢复上一版（历史误解，已纠正）

按用户后续要求恢复商店原玩家头像及装饰框，移除商店C卡片；左侧C模板双动态头像保留。作者工具已限定为仅处理HUD，切换与购买底层逻辑保留。恢复入口及本轮验证见 [CharacterSwitching](CharacterSwitching.md) 顶部；下方商店双头像记录为恢复前历史。

## 2026-11-30 双角色动态头像与商店切换

按用户确认的 Fantasy GUI C 完整模板 W_Nameplate_4，新增左侧双角色栏与商店玩家区双头像；两人继续使用动态摄影棚，选中项金色名称并标注“当前”。点击切换实际角色，商店维持同一商人、清空旧报价并绑定当前角色背包和金币；两人独立购买。完整编译、54项渲染UI/捕获生命周期检查、26项双角色购买检查及 Umbra.Trade.AtomicBarter 自动化通过。已看HUD与商店截图，uasset匹配LFS。部分编辑器进程日志关闭后返回异常退出码，未定位退出阶段问题；未做实体鼠标手动验收、全地图/分辨率、Cook或多人验证。音效与特效只生成候选，待用户把关后接入。实现、配置和证据见 [CharacterSwitching](CharacterSwitching.md)。

## 2026-11-30 编辑器构建修复

- `UmbraBowDownAuthoring.cpp` 遍历 `UEdGraph::Nodes` 时误用 `auto*` 推导 `TObjectPtr<UEdGraphNode>`，导致 C3535/C2440；改为显式 `UEdGraphNode*`，保持原有图节点查找行为。
- UE 5.8.2 `Build.bat UmbraEditor Win64 Development -WaitMutex` 增量编译及链接通过，最终 `Result: Succeeded`；日志留存 `Saved/Logs/BuildFix_2026-11-30.log`。首次链接遇到后台 UnrealEditor 占用 DLL，进程自行退出后重试成功。MSVC 非首选版本警告仍存在，不是此次失败原因。
- 本次未运行动画资产生成、PIE、自动化测试、打包或清理重建；未修改二进制资产，保留工作区已有改动。

## 2026-11-30 中键镜头旋转

按住中键左右拖动旋转当前角色的俯视镜头，保持俯角/距离/角色朝向；菜单与调试面板阻挡旋转。灵敏度控制台变量默认0.3度/鼠标输入单位。编辑器完整构建通过，真实渲染PIE通过13项输入/菜单/导航检查，并检查旋转180度后路线朝屏幕上方的截图。地图未旋转；实体鼠标手感、窗口边缘/失焦、Sparrow专项、多人/Cook未验证。见 [CameraOrbit](CameraOrbit.md)。

## 2026-11-30 HallowedDepths 线性地图第一阶段

用户取消探索式关卡，改为作者场景优先的单路线战斗演示。新增独立 L_HallowedDepths_LinearDemo，保留原墓穴走廊与牢室，末端整组复制并扩宽原牢室作为Boss场地，修复连接封墙与壁龛地面、增加中央补光。真实UE5.8.2离屏PIE完成16段连续路线和32条无遮挡镜头采样；原包与CombatLab共659文件哈希未变，新地图使用LFS。当前交付空间与视觉检查，尚无遭遇/Boss/奖励接入，未验证技能战斗、音效、多人/Cook/性能；无C++修改或新构建。入口、脚本、参数和证据见 [HallowedDepthsLinear](HallowedDepthsLinear.md)。

## 2026-11-30 HallowedDepths 模块拼装样板

新增独立地图 L_HallowedDepths_ModularSamples：直廊、L形转角、四向交叉口、小墓室、宽厅，保留源壁龛组合比例和高度，待用户视觉验收。最终UE5.8.2离屏PIE完成15段样板内导航行走，40条镜头采样射线无遮挡，并输出十张1600×1000截图；原包658文件哈希未变。未验证敌人/技能战斗、门框精细碰撞、多人/Cook/性能/音效，原包材质兼容错误仍保留；没有修改C++或进行新构建。入口、参数和证据见 [HallowedDepthsSamples](HallowedDepthsSamples.md)。

## 2026-11-30 同场景角色切换

F6 在 Greystone / Sparrow 间切换，各自保留本次游玩的 PlayerState，世界不重载。配置、限制及当前验证见 [CharacterSwitching](CharacterSwitching.md)。

## 2026-11-30 独立守夜地牢与夜间整合

- 新增独立Greystone/Rogue演示地图L_AshenVigil_Demo、L_AshenVigil_Rogue，复用灰盒导航与碰撞并铺设现有石制模块。五组遭遇含可选支路、两波增援、临时最终精英；一次性护甲神龛、有限药水补给、石箱奖励、明确出口与死亡/完成后Backspace重开。原地图、默认角色和Rogue头像/Studio不改；未新增完整Boss/存档/装备系统。
- B四批和C三批均已审查应用；箭矢安全/离弦节奏、实际弓口发射表现、网格尖端朝向及规模调整完成；毒火Reaction仍复用GAS，霜壳/短爆发材质修正为Substrate，保留原身体材质/Overlay。
- 最终Build10完整UmbraEditor Development通过；29项自动化27通过、2失败（Maintenance、Armor1730Definitions，原因和不确定性保留）。真实Greystone通关318.152秒、Rogue通关248.826秒，均含支路；Rogue满背包奖励GUID/词缀保留、腾一格拾取与重复开箱拒绝通过。真实Cold冻结/活敌自然解冻/Poison剑气后Fire环绕剑/清理通过，并检查了连续画面。
- 15–25分钟目标尚未达成，当前为4–5分钟脚本操作的短演示。所有运行nosound，未试听；多人/Cook、所有薄墙/低帧率/布料变体未穷尽。真实敌人击杀后Backspace重开、神龛死亡清理/不重复激活、实际鼠标点地通过；直射/箭雨方向采样通过，箭雨视觉偏细仍待改善，见[夜间验收](NightAcceptance_2026-11-30.md)；入口、装备、按键、完整证据和回退见[演示说明](NightDungeonDemo.md)。D的四份文档仅方案，链接在验收记录中。未commit/push/reset/clean。

## 2026-11-29 Sparrow 游侠首版制作

- 新增独立 Sparrow Pawn/PlayerState/GameMode/地图、移动/死亡动画、重定向闪避和三项获准弓箭技能；HUD/角色面板使用 Sparrow 模型头像，三枚技能图标为项目自有单色射击符号。保留 Greystone 默认入口。没有实现灌注或额外技能。
- 真实箭矢碰撞、穿透去重与挡墙、延迟箭雨、分箭取消、GAS 发射快照；技能树改为读取角色实际槽。追加 Arrow 伤害音频形式及原包声音、角色语音、练习弓。
- 当前已通过 UE5.8.2 Editor 构建、末次22项伤害/技能/音效自动化、最终9个射击 PIE 场景、49个共享药水/闪避检查，以及58个装备/升级/角色界面检查。结果与限制见 [SparrowImplementation](SparrowImplementation.md)；多人、打包、听感和最终数值尚未验收。全局 IgnoreCooldowns=1 调试偏好保留。

## 2026-11-29 Sparrow 第一批动画审查

- 读取155项动画（152序列、3蒙太奇），错误0；UE5.8.2离屏渲染24项预览，涵盖普攻、移动、RMB/Q/R/Cast及Bound单帧姿势。Q瞄准叠加姿势不作为完整动作播放。用户明确要求停止computer-use，最终通过脚本完成，详见 [SparrowAnimationReview](SparrowAnimationReview.md)。
- 最终证据位于 `Saved/RogueReview/Final/`，旧父目录帧为失败调试结果。检查源时长、同骨架、手部位置变化、帧数和多时刻画面；动图按源时间轴20fps展示，短动作末帧等待整组循环。预览脚本未调用资产/地图保存；没有实施技能设计或角色接入。
- 未构建C++、未运行PIE战斗、多人或Cook。未验证叠加动画实际混合、离弦事件、攻击碰撞与最终材质；用户视觉验收待定。初轮动画编辑器崩溃、姿势未刷新及Python设置访问问题已在最终离屏流程中绕开/修正；保留失败日志，不宣称全日志无警告。

## 2026-11-29 Sparrow 远程游侠方案（待审核）

- 用户已导入 `/Game/ParagonSparrow`，指定参考暗黑4游侠，本轮仅编写 [SparrowRoguePlan](SparrowRoguePlan.md)。方案覆盖远程普攻交付、动画监督节点、技能候选、通用功能对齐、参数来源与分阶段验收，未批准任何具体技能或数值。
- 已检查素材文件清单、普攻直接结算与技能投射物源码、Bow/Crossbow分类、箭矢音频类别缺口及主模型LFS规则；文档本地链接和差异空白检查通过。未加载资产/观看动画、未执行UE审计、构建或PIE，没有修改运行时代码或资产。

## 2026-11-29 Rogue 第二角色规划与素材候选

- 用户要求对齐 Greystone 已实现功能，技能必须观看实际动画后由用户监督决定。素材尚未导入，英雄待用户选择；候选、功能矩阵与分阶段实施见 [RogueIntegration](RogueIntegration.md)。
- 新增只读 `Scripts/audit_rogue_animations.py`，用于选定包导入后的动画清单导出，不修改或保存资产，不推断技能。
- 已核对相关 C++ 配置入口、项目素材目录和官方候选页面；使用本地 UE Python 完成脚本语法检查，文档本地链接检查通过。未执行 UE 审计、构建、PIE 或动画预览；Rogue 尚未成为可玩角色。原有大量工作区改动保留。

## 2026-11-29 药水与普通冲刺表现修订

- R药水保留4瓶、35%最大生命GAS治疗及30秒补瓶；新瓶形网格、Substrate红色材质、短抛落与拾取收缩，分离喝药/拾取微粒及项目合成音。HUD保留瓶形图标，冲刺改为靴子图标并增加次数/冷却完成脉冲。
- 普通冲刺500cm/.32秒/5秒，使用Greystone重定向全身蒙太奇、快起步缓收尾曲线、短尘土及起落音效；动画锁根，只有移动组件执行位移。火系继续按第一件仍装备饰品的装备先后选择，缩小特效并取消终点爆闪，不增加伤害。
- 完整UmbraEditor构建通过（SurvivalPolishBuild3.log），Umbra.Skills自动化13/13与渲染PIE行为49项通过；实际位移500cm，中断后0cm。独立普通/火系慢放34项通过，最终保存/重新加载画面证据见Saved/SurvivalPolish/Visual。具体日志、配置、参考与边界见[SurvivalSkills](SurvivalSkills.md)，声音配方见[SurvivalPolishAudio](SurvivalPolishAudio.md)。
- 材质经历灰色默认输出/微粒遮罩问题，已重建直接Substrate输出并使用渲染编辑器编译保存；早期截图不作为美术验收。当前仍为近似表现：药瓶无真实液面/折射，使用既有图标和通用重定向动作；未验证人工音频试听、多人、打包、复杂坡地与性能。未提交/推送。

## 2026-11-29 HallowedDepths 可玩战斗副本

- 新地图 `/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab` 复制原主场景，使用正式 GameMode/角色/俯视镜头，走廊与长室各放两名现有骑士。局部剖顶、门洞碰撞代理、曝光和动态导航只保存在副本，658个供应商文件哈希不变。配置与限制见 [HallowedDepthsGameplay](HallowedDepthsGameplay.md)。
- UmbraEditor Development构建通过；最终带渲染PIE通过11段连续导航、实际地面点击、12点24条镜头射线、剑气命中及房间两敌同时攻击/范围技能结算。已查看最终画面，`Umbra.Skills`自动化13/13通过；新地图LFS、5脚本语法和相关文本空白检查通过。证据 `Saved/HallowedGameplay/`。
- 当前为固定剖顶玩法样板；未验证全牢房/墙角、技能3–6、多人、打包、性能或四敌同时全图追击。剩余ORM采样兼容错误及VSM光源溢出告警已记录，未宣称美术验收完成。未做Boss/奖励或提交推送。

## 2026-11-29 HallowedDepths 地牢资产导入

- 用户提供的 `HallowedDepths.rar` 通过隔离 UE5.8.2 项目和 AssetTools 迁入 `Content/Asset/HallowedDepths/`：656 个资源、2 张完整地图。主地图 `Levels/LVL_HallowedDepths_Main`，展示地图 `Levels/LV_HallowedDepths_Showcase`。来源、哈希、排除项、工具和边界见 [HallowedDepthsImport](HallowedDepthsImport.md)。
- 原包附带的 ThirdPersonMap 缺外部 Actor，留在隔离目录；17 个 PoseAsset 的旧模型软引用修到包内模型；两张石墙纹理的 VT 标记通过 UE 修正，保留像素与材质图。没有替换项目默认地图或接入正式战斗。
- 最终新进程验证：658 包逐个加载，无缺失项目依赖/旧根依赖/迁入重定向；19 个 Blueprint 编译 UpToDate；两图带渲染检查、主图供应商第三人称角色约15秒 PIE 通过，已查看实际画面。124 个网格读取碰撞统计：87 个有简单碰撞、37 个无简单碰撞，未据此宣称全部角色碰撞合格。证据 `Saved/HallowedDepthsImport/VerificationAccepted.log`、`verification.json`、`texture-flags.json`、截图、`scope.json`、`lfs.json`。
- 全部658包命中LFS；28,285个原有Content文件大小/修改时间不变；原RAR哈希复核一致。没有C++改动或完整构建，没有提交/推送。
- 保留边界：未使用的 `MI_Displace_TimSheet` 有源包材质编译问题，演示PoseAsset有源动画GUID警告；未验证俯视遮挡/全图导航/正式技能群怪/多人/打包/性能，未调整原包曝光与浓雾。早期重命名、软引用和测试回调问题的失败记录保留，不算成功验收。

## 2026-11-28 治疗药水与火系闪烁冲刺初版

- 正式技能栏新增R药水和空格冲刺：4瓶容量，35%最大生命的GAS瞬时治疗，每30游戏秒补1瓶；敌人独立概率掉落可拾取药水，满瓶保留、喝药后可原地拾取。冲刺默认5米/0.18秒/5秒冷却，带墙体和地面检查。火系使用已导入BlinkAndDashVFX原资产，无额外伤害。
- 按用户确认的装备先后读取第一件仍装备的饰品，与槽位无关；换槽保序，卸下顺延，重装排末。首件无学派不跳过，非火学派和无饰品保留基础位移。
- UE5.8.2完整UmbraEditor Development构建成功；Umbra.Skills自动化13/13通过；渲染单人PIE49项通过，覆盖输入、药水闭环、真实30秒补充、饰品排序、冲刺距离/冷却/阻挡/中断/清理/死亡门控。火系独立慢放6帧通过并查看起步、移动、收尾画面；药水地面模型及8格HUD已查看。新增6份资产符合LFS规则。
- 边界：未验证多人、打包、人工音频试听、全Umbra.*与复杂坡地/悬崖、隔墙拾取专项；图标、地面瓶和声音属初版表现。未新增Boss药水阈值、治疗井、其他元素表现或火系伤害。未提交或推送。
- 配置入口、覆盖顺序、测试夹具修正与准确证据见 [SurvivalSkills](SurvivalSkills.md)。最终构建Saved/SurvivalBuild7.log，行为Saved/SurvivalPIE7.log，视觉Saved/SurvivalVisual.log，回归Saved/SurvivalAutomation.log。

## 2026-11-27 技能1火焰与暗影剑气

- 已通过UE5.8.2保存DA_BreachSlash的Fire/Shadow表现及4份派生资产。火焰使用Barbar完整火星/熔岩/烟雾波，暗影使用原紫黑EzrealSlash03；冰霜、毒素、闪电、光耀与无学派回退原EzrealSlash02。复用施放快照，不改运动、碰撞、射程、速度、冷却、GAS和音频。
- 完整UmbraEditor Win64 Development构建成功；Umbra.Skills自动化12/12成功。慢放渲染11例及原速行为11例通过，覆盖两派静止/移动/反向、命中/到期、换装快照与全学派回退；已查看真实飞行与清理截图。新进程核对34项原字段和源资产哈希一致，新增资产LFS检查通过。
- 边界：移动是临时PIE脚本平移角色，不冒充实际移动输入手感；无学派首例已有角色附近扇形阴影残影，未定位其来源。新飞行Actor清理及路径无粒子残留已检查，未宣称全场景无残影。未验证多人、打包、全Umbra.*、人工音频或完整伤害平衡。日志保留既有启动和第三方警告；未提交或推送。
- 配置、选材与排除理由、早期测试夹具失败、截图和完整证据见 [Skill1SchoolVisuals](Skill1SchoolVisuals.md)，证据目录 Saved/Skill1Schools。
- 最终原速脚本11例、194项通过，新增核对实际Niagara激活、供应商移动关闭和均匀尺寸；慢放截图11例、161项通过。最终日志 PIE-normal-complete.log 与 PIE-visual-checked.log，原包和配置重新读盘 verification.json 通过。

## 2026-11-27 场景敌人血条边框与屏障薄膜

- 观察Diablo IV敌人Barrier实机参考后，将覆盖层改为能透出红血的冷蓝薄膜和蓝白亮边；血条增加项目自有空心金属细框、尖角端帽。外框144×18、内层132×10；坚韧规则、英雄HUD与上方详细UI保持不变。配置和来源见[EnemyToughness](EnemyToughness.md)。
- UE5.8.2保存最终0错误、2条既有警告；带渲染PIE通过62项检查，已查看满层、半层放大细节和破层实机图。全UI哈希仅场景WBP及两个项目材质变化。证据Saved/ToughnessPolish下ConfigureAccepted.log、PIEAccepted.log、pie.json、final_scope.json。
- 本轮无C++变化，未重跑完整构建/原战斗自动化；未验证多人、打包、所有DPI。既有启动Condition failed保留；未提交或推送。

## 2026-11-27 敌人统一坚韧吸收层

- 用户确认双计数条改为一至多层额外生命：默认1层、每层100%重置时最大生命；按实际结算伤害吸收，保留原护甲/抗性，耗尽后才允许控制和元素异常。恰好破层当次可触发效果，跨层溢出扣生命；不再定时自动回满，出生/明确重置恢复。规则和配置见[EnemyToughness](EnemyToughness.md)，覆盖下方历史“按命中计数韧性”的描述。
- 仅场景敌人WBP改为银蓝动态材质覆盖层，维持144×12暗铁细框；最终全UI哈希只变更该WBP和新材质。英雄CombatHUD、资源条、上方详细UI未随本轮保存。
- 完整构建成功；5项针对性自动化最终通过，带渲染PIE通过58项检查并查看半层/破层实机截图。证据Saved/ToughnessOverlay下BuildFinal.log、BuildTestFix.log、Automation/index.json、AutomationFinal/index.json、pie.json、final_scope.json和截图。
- 未验证多人、打包、全技能组合、实战平衡或AI回家路径；既有启动Condition failed仍在。本次没有提交或推送。

## 2026-11-27 暗黑式新敌人分阶段实现

- 韧性正值保护攻击，破韧当次击退；技能阶段配置/施法快照控制技能 3、5 的击倒接续击飞，纯护盾与未破韧目标不被硬控。新规则仅对选择加入的骑士启用。
- 新增独立暗黑式追击 AI、三类 EnemyDefinition、五部件装备与六种项目材质组合、种子生成器。测试 `/Game/Enemies/DarkKnight/Maps/L_DarkKnightEncounter`（3 固定 + 6 随机）；原单人恢复靶场保留。配置与覆盖顺序见 [ARPGEnemies](ARPGEnemies.md)。
- 本轮完整构建通过；韧性 PIE 16 项、技能六场景 54 项、群怪最终 63 项通过；EnemyPoise/EnemyDefenses/ElementalStatuses 三项自动化通过。导航加载重建问题已修复，观察到三人同时攻击与返回、遮挡后重新发现。跨 PIE 种子复现、模块化敌人破韧后恢复 AI 通过，已查看三类装备近景；证据 `Saved/EnemyDevelopment/stage34-pie.json`、`modular-closeup.png`。脚本语法、空白、文档入口及 LFS 规则检查通过。
- 未验证打包、多人、长时/大量怪物压力及全部不可达地形；精英多玩家范围结算、女骑士仍待专项验证。没有改换主地图敌人或扩展完整装备/掉落系统。

## 2026-11-27 CombatHUD资源条恢复动态材质

- 仅恢复WBP_PlayerResourceBar的原包W_ProgressBar_Red_C与Mat_GUI_ProgressBar_Red动态材质，保留原槽位、零Padding和GAS更新连线；本次UI资产哈希仅该资源条变化。英雄血条及其他界面未由本次恢复入口修改。配置与范围见[StaticProgressUI](StaticProgressUI.md)。
- UE 5.8.2完整构建及编辑器保存成功；带渲染PIE验证控件/材质类型与资源25%、60%、空、满四状态的动态材质Value，全部通过。证据Saved/ResourceBarRestore/configure.json、pie.json与Saved/ResourceBarRestorePIE.log；脚本语法及LFS检查通过。
- 未验证人工目视、打包、多人及其他UI回归；日志仍有既有启动Condition failed。本次不实施待确认的敌人详细UI/场景辅助条修改。

## 2026-11-27 静态进度条与纵向敌人三条

- 当前敌人头顶改为120宽、6/2/2高的红/黄/紫纵向三条，等宽紧贴、无边框和黑背景。现用敌人、玩家生命/资源/经验、角色/锻造经验、负重和技能冷却统一静态UI包贴图/UMG填充；冷却改用已有原生遮罩。配置与资产来源见 [StaticProgressUI](StaticProgressUI.md)。
- UE 5.8.2完整构建成功、10个WBP保存0错误；带渲染PIE通过76项检查，覆盖敌人扣血/破条/恢复、玩家生命/资源、经验成长与实际技能冷却；已查看实机截图。证据 Saved/StaticProgressUI/pie.json、Saved/StaticProgressPIEAcceptance.log、Saved/StaticProgressCloseup.png。
- 未验证：打包、多人、全技能组合和全菜单交互。原角色动画除零及原包输入映射警告仍存在；本次没有进度条运行时错误。

## 2026-11-27 战意原包手持附魔与同帧拖尾

## 2026-11-27 六技能确认文案与钝击名称

- 普通正文合并机制/数值，删除“以上为来源伤害……”固定说明；详细模式在正文后列伤害或效果来源公式，百分比系数显示准确保留185%等配置值。战意/守护/伤害下一级每条完整词条单独一行，标签和数值作为同一富文本项避免拆开。附魔与熔岩展示独立系数和时序，零法强仍保留有效来源说明。
- Blunt 共用中文名改为“钝击”，同步技能与装备提示；未修改枚举、伤害结算、平衡或 WBP 资产。已存在的顶部技能名 · 学派、真实小框等级和右侧 x / 5 保留。文案配置和口径见 [SkillDescriptions](SkillDescriptions.md) 顶部。
- 本轮验证：UE 5.8.2 UmbraEditor Win64 Development 最终完整构建成功；`Umbra.UI.SkillDescription.SourceEndpoints` 成功；`Scripts/smoke_skill_copy_revision.py` 的六技能普通/详细文案、移除说明、钝击名称、系数格式、战意下一级完整词条检查通过；已查看实际战意、斩切波详细和火焰石化复苏截图，滚动区承载长描述。证据 Saved/SkillCopyRevision/result.json、tree_*.png，Saved/SkillCopyRevisionPIE.log、SkillCopyRevisionTests.log。
- 未验证：打包、联机、硬件悬停 Tooltip、实际伤害施放、新一轮升级事务或全等级/全学派组合；本轮未重建资产。运行截图确认现有等级显示，未声称本轮新增等级系统。


- 先完成火焰完整预制件及独立 NS_SlashTrail_Fire 项目副本，再复用冰霜/毒液，最后通过真实原地图审计接入Electric闪电和Dark暗影。五学派由DA_BattleFocus.FocusSchoolVisuals配置，保留原模型、材质、粒子及组件实例配置，整组拟合手持剑。辉光未找到明确对应原包组合，保留中立底层，没有把红蓝Mystic直接当作辉光。详见 [FocusOriginalEnchantment](FocusOriginalEnchantment.md)。
- 手持剑每帧实际端点/局部位移驱动刀光，不套圆形运动。首轮传入位置检查通过但渲染前端落后；查明Niagara批处理不使用Actor tick前置依赖，改为ForceTickLast消费PostPhysics剑姿后，快速挥剑实际刀光衔接修正。保留NoInterpolation、SpawnScript Usage及每帧双样本契约，不改材质图。
- 本轮验证：UE5.8.2 UmbraEditor Win64 Development完整构建与时序修复构建成功；匹配Editor保存、原素材包前后SHA-256不变。火焰渲染PIE及其余六选择（含无学派/辉光隔离）通过，已查看五学派挥动和移动截图，检查前端衔接及剑尖外缘。冰霜CPU Ribbon最多24样本，前端误差低于0.001cm；其余GPU历史未读回，仅以实际渲染核查。
- 真实混音器生命周期8案例通过：现有火焰/寒冰/毒素循环层数与其他学派隔离、换装快照、刷新不累计、到期，以及额外毒素死亡清理。毒素14/12短音不重叠，测得静默间隔0.175–0.375秒。两技能音频引用、音量与0.15–0.5秒配置经新进程读回通过；未新增音效候选或重复播放入口。
- Umbra.Skills.SchoolBuffGrowth 1/1 Success；新增七个uasset的LFS、文本差异、脚本语法及文档链接检查通过。证据 Saved/FocusOriginal 下 TimingBuild.log、FireTimingPIE.log、FinalElementsPIE.log、fire_pie.json、other_pie.json、LifecyclePIE.log、lifecycle.json、readback.json、ReadbackVerified.log、Automation.log及截图。
- 未验证多人/中途加入、Cook/打包、低帧卡顿/压力性能和全部普攻动画组合；最终游戏混音未完成用户听感验收，本轮未跑完整Umbra.*。快速挥动使用既有技能1 Montage，渲染烟测上限30FPS。日志仍含既有启动Condition failed/第三方警告；早期脚本接口错误已修正，不把失败轮次算通过。没有提交、推送、删除或清理用户文件。

## 2026-11-27 毒素附魔短音间隔缩短

按试听反馈，将DA_SwordStorm和DA_BattleFocus的Poison.IntervalMin/Max从0.8–2.4秒缩短为0.15–0.5秒；时间仍从前一条短音结束计算，首次同样随机等待。声音选择、音量和不重叠逻辑不变。导入脚本、试听生成脚本与现有PIE检查期望值已同步，防止后续重跑恢复旧值。UE5.8.2编辑器保存及属性读回通过，证据Saved/EnchantmentAudio/IntervalTuning.json；本轮仅调整资产参数，未改C++或重新编译。


2026-11-27间隔微调验证：UE5.8.2保存并读回两技能0.15–0.5秒配置通过（Saved/EnchantmentAudio/IntervalTuning.json）；重启真实混音器PIE两项毒素案例通过，检查底声、短音不重叠、换装快照、战意刷新和结束清理（IntervalPIE.json、IntervalPIE.log）。环绕剑测得静默间隔0.175–0.418秒，战意0.459秒及刷新边界0.600秒，运行采样允许帧/回调延迟；首次播放还含技能生成延迟。测试期间系统音频设备发生切换，未据此宣称听感验收或设备稳定性。本轮无C++改动，未重新编译、运行完整自动化或验证多人/Cook。

## 2026-11-27 寒冰与毒素附魔音频接入

- 已将审批的寒01+仙01、涌01+sizzle14/12接入环绕剑及战意。寒风/仙尘/液体底声循环；14/12不循环，完成后随机等待0.8–2.4秒，DA可调上下界，弃用1。来源、许可证、哈希、导入和配置说明见 [EnchantmentAudio](EnchantmentAudio.md)。本轮不包含战意火焰视觉改造。
- 已验证：UE5.8.2完整构建、编辑器导入与保存、真实混音器PIE六案例通过；覆盖两技能两学派、换装快照、收回/到期清理、战意刷新不叠音、随机短音不重叠与间隔、火焰和中立隔离。证据Saved/EnchantmentAudio/Build.log、FinalBuild.log、imported.json、PIE_Final.log、PIE.json。新资产LFS及文本差异检查通过。
- `Umbra.Skills.SchoolBuffGrowth` 自动化回归Success（Saved/EnchantmentAudio/Automation.log，1项）。未验证最终游戏混音的人工听感、多人/中途加入、死亡、Cook/打包及完整自动化套件；运行时IsPlaying不等于听感验收。日志仍有既有启动Condition failed、Niagara/动画警告和音频缓冲欠载，详见专题文档。

## 2026-11-27 技能4按学派选择FANVFX原包护罩

- 无学派仅缩放0.8的双盾；六学派使用FANVFXCollection2/Shield_01原始色版：火焰01红、冰冷02蓝、圣光03金、毒素04绿、雷电/暗影05紫。原始材质/粒子参数不改，护罩缩放2.5、Z=-114cm。新增 `DA_Guard.GuardSchoolEffects` 映射，优先使用施放快照对应的Cascade；正式DA清空旧Niagara护罩。配置及生命周期见 [NeutralVFXImport](NeutralVFXImport.md)。
- 本轮已验证：UE5.8.2 UmbraEditor Win64 Development完整构建成功；UE保存DA成功；`Umbra.Skills.SchoolBuffGrowth` 自动化Success；新进程读盘真实渲染PIE无学派+六学派7/7通过，包括原包色版、双盾缩放、正确层数、护盾/护甲存在、施放后卸除学派仍保留本次护罩、位移后组件跟随、4秒仍有活跃粒子、到期护盾/护甲与两层视觉全部清理。已查看无学派及红/蓝/金/绿/紫的实际技能截图。十个原包护盾文件SHA256均未变，DA仍命中LFS。
- 证据：`Saved/GuardFAN/Build.log`、`Configure.log`、`Automation.log`、`PIE.log`、`vendor-check.json`；`Saved/GuardFANPIE/result.json`及截图。预览脚本最初因Python组件销毁/停用接口不匹配而退出，修正后十素材只读预览完成（`Saved/GuardFAN/preview.json`）。日志仍有既有启动Condition failed、第三方/引擎弃用警告。未验证多人/中途加入、Cook、压力性能、重复刷新和受击破盾/死亡的实际视觉；未运行完整Umbra套件。

## 2026-11-26 环绕剑拖尾前端与剑身衔接修正（火焰/冰霜/毒液）

- 修复此前仅校验输入位置、未校验真实刀光前端导致的视觉空隙。30FPS基线中冰霜最新Ribbon点落后剑身最多13.9cm；UE5.8的RunUpdateScript仍按spawn remainder对uniform位置插值。改用NoInterpolation并同步SpawnScript Usage，GPU仍执行生成帧更新；Ribbon的SpawnRate通过正确内部输入名绑定User.OrbitRibbonSpawnRate=2/帧时长，避免高帧率下固定生成率漏帧。只有刀光几何采样改变，原材质、纹理、装饰粒子生成率/寿命、剑尖外缘和角色局部圆弧逻辑保留。详见 [OrbitTrailFrame](OrbitTrailFrame.md)。
- 已验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/OrbitTrailJoinRateBuild.log），UE Editor统一保存三种拖尾（Saved/Logs/OrbitTrailJoinRateConfigure.log）。重启真实渲染PIE十案例全部通过：三学派分别静止30FPS上限、移动60FPS上限、收回120FPS上限，加无学派；检查剑尖外缘、圆心、CPU刀光前端、快照和到期/收回清理。冰霜前端最大距离小于0.00001cm，圆周半径误差小于0.00003cm；火焰/毒液GPU前端未数值读回，已人工检查三学派实际截图，确认刀光接上剑身。证据 Saved/OrbitTrailJoin/baseline.json、Saved/OrbitTrailJoinFinal/result.json及截图；日志 Saved/Logs/OrbitTrailJoinRatePIE.log。
- 差异检查、三资源LFS属性及第三方素材未改检查通过。未验证多人、Cook/打包、完整自动化套件、压力性能、死亡/眩晕；FPS为测试上限，不宣称压力情况下持续达到120FPS。早期两次构建因未导出的Niagara接口链接失败，最终改用已导出API；高帧率首轮发现SpawnRate内部输入名错误，已修正并以同一2cm前端阈值复测通过。日志仍有既有启动Condition failed及第三方Niagara警告。

## 2026-11-26 毒素环绕剑：Water原包轻量配色候选

- 按用户“不要大幅改动原材质”要求，以Overview的原版Water剑身及拖尾为基础接入Poison.SourceVisual。只重排已有颜色参数RGB→GBR，保留峰值亮度/透明度、材质图、纹理、折射、完整发射器、生成率和寿命；空间与持续发射沿用火焰/冰霜的统一逻辑。新增项目副本，不修改第三方原件，视觉待用户验收。配置入口、颜色及来源见 [OrbitPoisonWater](OrbitPoisonWater.md)。
- 已验证：UE5.8.2 UmbraEditor Win64 Development完整构建成功（Saved/OrbitPoisonBuild.log）；UE Editor保存4个新资源及DA的Poison引用（Saved/Logs/OrbitPoisonConfigure3.log）。原素材包333个uasset前后SHA256一致。重启读盘后真实渲染PIE七案例全部通过：毒液/火焰各静止、移动、收回，以及无学派；检查原网格/项目材质/系统引用、毒液参数、剑尖外缘、圆心跟随、卸装快照、粒子持续和清理。已查看毒液移动截图，保留液态纹理并呈黄绿色圆弧。证据 Saved/OrbitPoisonWater/configuration.json、result.json、poison_moving.png；日志 Saved/Logs/OrbitPoisonFinalPIE.log。新增资源LFS及相关差异检查通过。
- 未验证GPU历史轨迹数值、多人、Cook/打包、卡帧/压力性能、死亡/眩晕及逐次伤害数字；本轮未运行完整自动化套件。所有Water拖尾发射器为GPU，空CPU读回不算轨迹验证。日志仍有既有启动Condition failed及第三方Niagara警告。早期配置脚本长路径/返回值断言、测试脚本颜色读取接口错误已修正，最终保存与重启验证成功。

## 2026-11-26 元素异常状态与中毒特效

- 接入魔法耐受为空时的冻结/燃烧/中毒：真实结算后触发，三个 GAS 状态独立刷新；冻结中断移动和攻击，死亡/重置清理。燃烧和中毒按用户决定复用现有周期附伤。
- 扩展敌人顶部状态栏的 GAS 标签监听和既有三个槽位。中毒图标复用毒素学派液滴；按用户决定仅绑定 `BuffLoop/NS/Vfx_GpuVolumetricPoison`，冻结/燃烧特效为空。通过 UE 从原始包恢复此前导入丢失的 NiagaraFluids 数据与材质依赖；敌人蓝图使用脚部原点，保留原色和模拟参数。
- UE5.8.2 UmbraEditor Win64 Development 编译成功；此前 `Umbra.Combat.ElementalStatuses` 1/1 成功（Saved/ElementalStatusTests.log）。本轮重新读盘后的实际渲染 PIE 十项检查通过：引用、脚部偏移、标签驱动特效、五秒持续、图标及清理。已查看绿色毒雾和清除截图；证据 `Saved/PoisonStatus/pie.json`、`pie-final.log`、`poison_1.7.png`。本轮标签生命周期测试不替代真实伤害自动化；未验证多人、移动跟随、Cook/打包、多敌人性能。日志仍有既有启动与第三方 Niagara 警告。
- 规则、参数来源、待验证清单见 [ElementalStatuses](ElementalStatuses.md)。

## 2026-11-26 火焰/冰霜拖尾外缘对齐剑尖、统一角色局部圆形轨迹

- 两种原包拖尾复用同一适配入口，全部发射器改为角色圆心 Local Space；历史粒子随角色平移，刀光不再留在地面。按实际子预制件网格端点定位剑尖，刀光中心线向内偏移半个原素材宽度，使外缘对齐剑尖。火焰宽80cm、冰霜宽135cm；保留原材质、颜色、发射密度、寿命及碎片自然消散。空间采样、配置优先级见 [OrbitTrailFrame](OrbitTrailFrame.md)。
- 已验证：UE5.8.2 UmbraEditor Win64 Development 构建成功（Saved/OrbitTipFrameSamplingBuild.log）；Editor保存两份项目拖尾，确认火焰4/冰霜3个发射器全部Local Space（Saved/Logs/OrbitTipFrameConfigure2.log）。重启后真实渲染PIE七案例全部通过：两学派静止、约300cm/s斜向移动、主动收回及无学派；检查剑尖外缘、组件圆心、卸装快照、持续粒子和到期/收回清理。冰霜CPU刀光32–33个历史样本，最大半径误差0.088cm，移动案例0.085cm以内。已查看两学派移动截图，圆弧随角色移动、外缘位于剑尖。证据 Saved/OrbitTipFrame/result.json、fire_moving.png、ice_moving.png；日志 Saved/Logs/OrbitTipFrameMeasuredPIE.log。
- Umbra.Skills自动化12/12成功（Saved/Logs/OrbitTipFrameAutomation.log）；相关差异检查、LFS属性和第三方原件未改检查通过。火焰GPU历史未进行数值读回，使用参数几何检查和渲染截图验证。早期测试截图读回停顿后冰霜出现2.49cm瞬时半径误差；最终数值检查与截图分开，未放宽2cm断言，不宣称已验证卡帧稳定性。未验证多人、Cook/打包、性能压力及死亡/眩晕专例。日志仍有既有启动Condition failed及第三方Niagara警告。

## 2026-11-26 移除 DarkKnight01 角色资源

- 按用户要求移除 `/Game/Asset/DarkKnight01` 及其 `__ExternalActors__` / `__ExternalObjects__` 演示附属数据，保留 BlinkAndDashVFX、原始下载文件和历史审查记录。使用 UE5.8 Editor API 删除，先检查硬/软引用和管理引用。历史角色预览脚本增加缺失包前置保护。
- 验证证据：`Saved/ImportDarkKnightBlink/removal.json` 与 `removal.log`；检查包外引用、删除后残留及 BlinkAndDashVFX 全文件 SHA-256 不变。未做构建、PIE或性能测试，本次无游戏逻辑修改。详见 [导入与移除记录](DarkKnightBlinkImport.md)。

## 2026-11-26 冰霜环绕剑原包附魔与持续拖尾

- 按火焰的原包复用原则接入 Cold：从 Overview 的 SkeletalMeshActor_14 / NiagaraActor_7 复制 SK_Dual_Blade_Talon、M_Weapon_Ice、完整 NS_Sword_Ice，创建 BP_OrbitSword_OriginalIce；NS_OrbitSword_OriginalIceTrail 保留源 NS_SlashTrail_Ice 的刀光、冰片、雾气及材质/颜色/生成率/单粒子寿命。仅适配挂接与发射生命周期：原单次短挥击约1秒停止，改为随环绕持续发射，仍用原世界空间位置/速度/方向采样。配置入口、优先级与边界见 [OrbitOriginalIce](OrbitOriginalIce.md)。
- 已验证：UE5.8.2 UmbraEditor Win64 Development 当前完整目标构建校验成功（Saved/OrbitIceLifecycleBuild3.log）。UE Editor 保存新预制件、拖尾及 DA 的 Cold 引用；新进程读盘确认资源路径、4处Infinite节点和3.2秒清理配置（Saved/OrbitIceOriginal/readback.json）。实际渲染 PIE 四案例通过：无学派、冰霜静止、冰霜移动、主动收回；检查原运动框架、模型/材质、无火焰声音与视觉泄漏、卸装快照、到期/收回清理。连续Ribbon历史明确排除残留碎片，静止/移动采得33/32个刀光点；近景与移动截图已检查。证据 Saved/OrbitIceOriginal/result.json、ice_close.png、ice_moving.png；日志 Saved/Logs/OrbitIceFinalPIE.log。
- 回归：原火焰无学派/静止/移动三案例 passed（Saved/OrbitFireTrail/result.json；Saved/Logs/OrbitIceFireRegression2.log）；Umbra.Skills 自动化12/12成功（Saved/Logs/OrbitIceAutomation.log）。新资产 LFS 属性、第三方原件未改、源码及文档差异检查通过。
- 未验证多人、Cook/打包、压力性能、死亡/眩晕专例及逐次伤害数字。日志仍有既有启动 Condition failed 与第三方 Niagara 警告，不宣称全日志无错误。早期“有粒子”检查未覆盖短挥击刀光停止的问题，已通过仅Ribbon历史与截图校正；构建期间的并行敌人防御参数命名错误已由该并行改动修正，本轮未修改敌人防御源码。

## 2026-11-26 火焰环绕剑接回原包连续拖尾

- 修复原预制件分支跳过拖尾的问题。新增 DA 的 OrbitFireTrail，使用 NS_SlashTrail_Fire 项目副本，四个发射器、材质、颜色、生成率及寿命保留，只适配圆心局部采样、剑方向与相对偏移。修复首轮 EndParticle_Position 被当成绝对位置造成的外扩轨迹。现有运动、剑身预制件、伤害及音效不变。配置与边界见 [OrbitOriginalFire](OrbitOriginalFire.md)。
- 已验证：UE5.8.2 UmbraEditor Win64 Development 完整构建通过（Saved/OrbitFireTrailOffsetBuild.log）；UE Editor 保存新拖尾及 DA 引用，重启读盘后真实渲染 PIE 无学派/火焰静止/火焰移动三案例通过。检查原运动框架、原剑身资源、实际拖尾粒子、卸装快照、到期清理；近景与移动截图已检查连续火焰轨迹及偏移修正。证据 Saved/OrbitFireTrail/result.json、fire_close.png、fire_moving.png；日志 Saved/Logs/OrbitFireTrailFinalPIE.log。Umbra.Skills 自动化12/12成功（Saved/Logs/OrbitFireTrailAutomation.log）。新 uasset 的 LFS 属性、源素材未改及源码差异检查通过。
- 验证限制：现有 CPU Position 读取器未返回原系统历史样本，未将其当成通过的轨迹数值测试；连续轨迹以渲染截图确认。未验证多人、打包、性能压力、死亡/眩晕专例和逐次伤害数字。日志仍有既有启动 Condition failed 与第三方 Niagara 警告，不宣称全日志无错误。前两次 DA 保存遭遇文件占用，第三次保存及最终重启读盘成功。

## 2026-11-26 技能4缩小双盾、恢复素材包原始护罩

- `DA_Guard.GuardOrbitScale` 由1.2改为0.8（整体缩小约三分之一）。学派护罩直接引用 `BuffLoop/NS/Vfx_DiamondShield`，取消旗帜染色绑定；六学派共用原包蓝色多边形罩，无学派仅双盾。原包哈希未变，旧染色副本保留但不再由该技能引用。配置及覆盖关系见 [NeutralVFXImport](NeutralVFXImport.md)。
- 已验证：UE5.8.2 UmbraEditor Win64 Development构建成功；UE保存DA成功；新进程读盘后真实渲染PIE无学派+六学派7/7通过，检查0.8缩放、原包引用、无染色绑定、层数、护盾/护甲存在、4秒仍有粒子及到期清理。已查看无学派和火焰学派实际截图。证据：`Saved/GuardOriginal/Build.log`、`ConfigureFinal.log`、`ReadbackFinalPIE.log`、`vendor-hash-check.json`、`Saved/GuardOriginalPIE/result.json`及截图。LFS属性已核对。
- 首次保存因UE自身加载器持有文件句柄（错误32）失败，新增编辑器专用 `SaveGuardVisualDefaults`，FullyLoad/ResetLoaders后由UPackage保存，最终成功；最初启动受其他构建影响、截图脚本路径转义错误亦已修正。日志有既有Condition failed及第三方Niagara警告，不宣称无错误。未运行完整Umbra自动化套件，未验证移动跟随、受击破盾/死亡、多人及Cook打包。

## 2026-11-26 技能栏 Tooltip 同步技能树描述

- 技能树与 Tooltip 共用描述生成器；Tooltip 保留当前机制、基础伤害/附魔/独立熔岩、持续时长与间隔、护盾/治疗/增益，增加当前冷却和消耗；省略来源拆解、富文本标签及下一级预览。仅悬停时沿现有刷新读取实时数据，不修改 WBP 或伤害规则。见 [SkillDescriptions](SkillDescriptions.md)。
- 已验证：UE 5.8.2 的 `UmbraEditor Win64 Development` 完整构建成功；`Umbra.UI.SkillDescription.SourceEndpoints` 成功，包含纯文本输出、GAS 属性变化后数值同步、熔岩独立来源与周期信息断言；变更文件差异检查。日志：`Saved/Logs/SkillTooltipAutomation.log`。日志仍有既有启动 `Condition failed`，不宣称全日志无错误。
- PIE 已启动并读取当前六技能及 Tooltip 类，但悬停脚本因技能栏及子控件的绘制几何尺寸均为零而未能进行鼠标定位；实际悬停显示、视觉裁切、移出/空槽清理尚未通过本次验证。记录：`Saved/SkillTooltipLive/skill-tooltip-pie.json`，脚本 `Scripts/smoke_skill_tooltip_live.py`。未验证多人、打包及全分辨率。首轮编译的成员遮蔽命名错误已修正；旧脚本的十槽断言已按六槽布局更新。

## 2026-11-26 火焰环绕剑按素材地图完整预制件重做

- 用户确认素材地图为默认标准，不再重复确认目标效果。本轮仅重做火焰，其他学派仍待逐项处理。配置与实现见 [OrbitOriginalFire](OrbitOriginalFire.md)。新 `BP_OrbitSword_OriginalFire` 从地图原组件复制，保留 SK_Dual_Blade_Talon、M_Weapon_Fire、完整 NS_Sword_Fire 和原实例参数；技能挂接预制件，旧火焰覆盖层/参数覆盖/宽Ribbon全部绕过。
- 已验证：最终 UmbraEditor Win64 Development 构建成功；UE Editor 创建/保存蓝图和 DA 引用；重启后再次读盘运行 PIE 三案例（无学派、火焰静止、火焰移动）全部 passed。检查实际原模型/材质/系统引用、粒子生成、旧组件未激活、卸装快照保持和到期子Actor清理。Saved/OrbitFireOriginal/result.json、configuration.json；日志 OriginalFireOrbitReadback.log。近景与移动截图已视觉检查；拍摄进程临时关闭运动模糊以便观察剑身，没有写项目渲染配置。
- 未验证：多人复制、压力性能、真实敌人逐次伤害数字、死亡/眩晕专门案例及其他五学派新外观；本次没有改变伤害公式和数值，没有运行完整自动化套件。日志含既有启动 Condition failed/第三方警告，不宣称全日志无错误。首轮编译复制工具的 TObjectPtr 推导错误已修正，最终构建成功。新蓝图已核对 LFS 属性。

## 2026-11-26 环绕剑视觉验收退回，改为逐学派确认

用户明确指出火焰及五元素均未还原原包，旧“完成”仅是运行检查，不能视为视觉验收。暂停其他学派推进，先火焰原包基准→环绕适配→用户确认。已只读加载原包 Overview，确认独立火焰剑为 SK_Dual_Blade_Talon + 直接使用 M_Weapon_Fire + NS_Sword_Fire（场景数据 Saved/OrbitFireReview/original_scene.json）。当前旧实现关闭部分发射器、改写发射/寿命/形状参数、改材质混合与发光链路，后五学派共用改造拖尾，缺少原包对照是直接原因；没有证据判定 Greystone 模型不兼容。

原包实际 PIE 参考截图 Saved/OrbitFireReview/OriginalFireSword.png 已检查，中央独立剑为本次基准。预览仅添加未保存相机，没有保存原包地图/修改正式技能。旧截图接口及临时相机接口失败后已修正并实际输出截图。本阶段未重建 C++、未验证新环绕适配；等待用户对火焰基准把关。

## 2026-11-26 技能4两面环绕盾与元素护罩

- 按用户明确选择改用 ProtectionFX 的 NS_DoubleShields 两面实体盾。默认只显示双盾，有学派时保留双盾并叠加旗帜配色的元素护罩。配置在 DA_Guard/Guard/Visual，详见 [NeutralVFXImport](NeutralVFXImport.md)。供应商原包保留，使用技能副本。
- 完整构建及 `Umbra.Skills.SchoolBuffGrowth` 自动化回归通过；无学派+六学派共7个真实PIE案例通过层数、盾值/护甲、后段粒子和到期清理检查。默认双盾与学派叠加截图已人工检查。记录 Saved/GuardLayersPIE/result.json。
- 未在本轮实测多人/中途加入、受击破盾/死亡的视觉及Cook打包。最初三盾选择已按用户纠正替换；最初渐显过慢已修复并复测。期间其他任务的编译及编辑器文件占用导致链接/保存失败，等待退出后重试成功，未终止其他任务。

## 2026-11-26 环绕剑剩余五元素特效

- 新增 `DA_SwordStorm.OrbitSchoolVisuals` 的 Lightning/Cold/Radiant/Poison/Shadow 五项；15个派生资产（各一套拖尾、剑身Niagara和覆盖材质）由 UE Editor 保存。配置、来源与覆盖顺序见 [OrbitSwordSchools](OrbitSwordSchools.md)。雷电颜色复制自旗帜 EmblemColor；无学派与火焰配置保留，战斗公式不改。
- `VisualSchool` 复制施放学派快照，驱动独立视觉引用；换装不改变已施放效果。非火焰不播放原火焰循环声。编辑器临时装备夹具支持六元素，实际比较解析后的元素而非只检查有无学派。
- 已验证：最终 UmbraEditor Win64 Development 构建成功；重启后回读已保存资产；真实 PIE 无学派+六元素七案例全部通过（Saved/OrbitSchools/result.json）：引用选择、实际粒子数、火焰循环声门控、施放后卸装备快照保持、到期Actor清理。五种新学派实际游戏截图已逐一检查，保存在 Saved/OrbitSchools/Lightning.png、Cold.png、Radiant.png、Poison.png、Shadow.png。新资产 Git LFS 属性已检查。
- 未验证：多人复制、多人性能压力和逐目标元素命中特效；本次新增的是剑身/拖尾/覆盖层，非火焰没有借用火焰命中火花。未运行全套自动化。启动日志仍有既有 Condition failed 和第三方资源警告；测试期并行编辑器占用导致的链接/首次资产保存失败已在占用解除后重试成功。初次夹具遗漏非火焰参考元素已修正，最终报告为 passed；SHOWUI曾捕获编辑器视口，已改为游戏渲染截图补拍。

## 2026-11-26 战意原色腰环与学派叠加

- 按用户更正恢复原色 Vfx_BraveryRing，所有学派共享基础冲击波和勇气环；火焰在其上叠加原火焰表现。环跟随pelvis腰部位置并保持水平，实际偏移(0,0,0)。其他学派尚无指定额外素材，显示共用基础层。旧白色环副本保留但不再引用。
- 本次UmbraEditor编译成功；UE保存DA_BattleFocus成功。最终真实PIE无元素/火焰两案例通过，共用环存在、正确火焰叠加、腰部跟随、刷新不叠加、到期清理及属性检查；两种截图已人工视觉检查。证据 Saved/NeutralFocus/PIE/result.json 和 slot6_neutral/fire.png。未验证其他元素PIE、多人、打包；战斗数值未改。首次资产保存因另一编辑器占用失败，等待其退出后已重试成功。

## 2026-11-26 战意无元素版开启冲击波＋白色勇气环

- 新增独立 Focus|Neutral 资产引用及持续环偏移/尺寸；实际资产 `NS_BattleFocus_NeutralStart`、`NS_BattleFocus_NeutralRing` 通过UE编辑器派生、改白并保存至 Skills/Greystone/FX。原供应商素材与火焰版本不变，战斗数值不变。入口及来源见 [SchoolBuffRevision](SchoolBuffRevision.md)。
- Win64 Development UmbraEditor 全量构建成功。真实PIE无元素/火焰两案例通过：开启爆发组件生成、正确持续特效、无元素无火焰拖尾/循环音效、暴击与独立攻速、移动跟随、重复施放不叠加且延长、到期表现与属性清理。Saved/NeutralFocus/PIE/result.json 为结果；白色持续环已截图检查。短爆发已验证组件生成，但补拍部分帧落在编辑器视口，未将这些图片作为冲击波外观验收；持续环的游戏截图有效。最终脚本按游戏时间采样，两案例通过。
- 未验证：本次多人复制、死亡/驱散的独立PIE场景、Cook/打包、性能和完整自动化套件。未把历史自动化结果计入此次验证。启动日志仍有既有Condition failed、Python同名字段和第三方资产警告，不宣称全日志无警告。

## 2026-11-26 导入 Protection FX 与 BuffLoop

- 两套用户提供素材经 UE5.8 临时工程重定位及引擎迁移，进入 `/Game/Asset/ProtectionFX`、`/Game/Asset/BuffLoop`。来源哈希、演示地图、筛选结果见 [NeutralVFXImport](NeutralVFXImport.md)。
- 正式项目263资产加载成功，缺失硬引用0、旧根目录引用0；两种二进制扩展沿用LFS。8个候选实际PIE截图已检查重点候选；推荐技能4 DiamondShield、技能6 BraveryRing，原色需改白，暂未接入技能定义。
- 未做全部特效性能、Cook/打包、多人或技能生命周期验证；未改C++，未构建。GPU毒雾有源包枚举引脚警告，不作为候选。完整记录在 Saved/NeutralPacks。

## 2026-11-26 学派附伤、护盾、战意与环绕剑逐次命中

- 实现及配置入口见 [SchoolBuffRevision](SchoolBuffRevision.md)。六实际技能资产由 UE Editor 保存，成长参数在 `/Game/Balance/V1/CT_SchoolAPGrowth`。环绕剑不再使用整次伤害预算：每次命中独立物理+学派AP结算，旧总量选项对环绕剑隐藏并在运行时忽略；保留每目标间隔和持续时间。
- 最终 Win64 Development UmbraEditor 完整构建成功。自动化 `Umbra.Skills.SchoolBuffGrowth`、`Umbra.Skills.LevelDamageSnapshot`、`Umbra.Skills.PeriodicEnchantment`、`Umbra.UI.SkillDescription.SourceEndpoints` 全部 Success（Saved/SchoolBuffTests，Saved/Logs/SchoolBuffTests.log）。
- 真实 PIE 六案例通过：环绕剑/护盾/战意各无学派与火焰；检查环绕剑火焰Niagara和循环声门控、护盾池与护甲、战意独立攻速与暴击及火焰视觉、全部到期清理。结果与截图在 Saved/SchoolBuffPIE/result.json、slot2/4/6_neutral/fire.png；无学派环绕剑截图已视觉检查。
- 未验证：多人复制、每个技能每个等级的完整实战、石化复苏完整火焰/中性视觉序列、战意附伤端到端伤害数字。自动化覆盖的是其快照暴露/移除及公共伤害解析。日志仍有启动阶段已有 Condition failed、第三方蓝图轴事件及引擎弃用警告，不宣称全日志无错误。测试读属性接口最初漏 AttackSpeed 导致一次假失败，补齐后最终六案例通过。

## 2026-11-26 敌人悬停详情顶部居中与状态框裁剪

- 已通过 UE 5.8.2 保存 `WBP_CombatHUD.EnemyTargetPanel`：顶部居中锚点/对齐、顶部间距24、槽位360×160。保持按宽度缩放与原视觉尺寸；配置脚本同步更新，详见 [BurningStatusUI](BurningStatusUI.md)。
- 根因由实际资产和引擎源码确认：旧100高槽位不足，`ScaleToFitX` 在 `Inherit` 下仍自动裁剪。PIE 临时切回100高复现状态框下沿缺失，恢复160高后四边完整，截图 `Saved/EnemyLayout/old-height-observed.png`、`restored.png` 已人工检查。
- 已验证：编辑器资产编译/保存、重启后槽位回读、实际敌人鼠标悬停显示、顶部居中、状态子树显示的视觉对照、移开鼠标隐藏；结果 `Saved/EnemyLayout/result.json`。状态图标由验证脚本临时显示，本次不代表真实燃烧 GE 触发/到期验收。几何缓存返回0，未作为尺寸验收证据；截图是有效的视觉证据。
- 未验证：其他分辨率/DPI、多人、真实燃烧生命周期、完整自动化套件；未修改 C++，未运行 C++ 构建。已检查日志：UI保存无错误；PIE启动前已有通用 `LogAutomationTest: Condition failed`、Python字段同名、Gideon Rig加载警告，本次未处理，也不宣称日志完全无错误。首次脚本接口名失败已修正，最终悬停/隐藏检查通过。

## 2026-11-25 Tooltip词条单行与稳定比例

## 2026-11-25 技能专精紧凑描述与学派图标

- 原“现有技能”行改为冷却/消耗，包含当前冷却与资源消耗减免；右栏正文/辅助文字 20、标题 24，机制与数值连续行文，详细模式用行内补正及单行下一等级效果。删除旧静态说明的重复追加。
- 左栏“元素共鸣：”后复用既有学派纹章；详情、主节点、底部快捷图标和共鸣图标读取共享学派色。各技能独立读取其装备槽；未附魔/守护/战意保持中性。当前平衡允许有学派但零附魔伤害，描述不虚构元素增伤。
- 描述继续使用 GAS 捕获的命中/持续附魔端点，补齐守护成长模式的护甲/物抗百分点/持续时间，以及复苏独立熔岩的现有总量或 DPS 公式。未修改战斗规则、技能定义或平衡数据。配置入口见 [SkillDescriptions](SkillDescriptions.md) 顶部。
- 已验证：UE 5.8.2 UmbraEditor Win64 Development 最终完整构建成功；`Umbra.UI.SkillDescription.SourceEndpoints` 成功；匹配 UE 保存 WBP 成功，LFS filter 属性确认；真实渲染 PIE 的六技能两种模式、30 分支、三种尺寸布局约束、六学派四处图标颜色、装备/卸装刷新、页面生命周期通过。已人工查看 `Saved/SkillDescriptionCompact/pie_fire.png`；资产和 PIE 结果在同目录 assets.json/pie.json，日志为 Saved/SkillDescriptionCompactAuthor.log、SkillDescriptionCompactPIE.log、SkillDescriptionCompactTests.log。
- 未验证：打包、联机、硬件鼠标 Tooltip、所有技能实际施放伤害、减免数值与升级事务的专项 PIE。初次作者脚本与旧测试断言失败后已修正并重跑；旧断言错误地假定升级未开放和任意火焰学派必有非零火伤，最终检查以现有平衡规则为准。


- 修复基础伤害/数值竖排及词条名称、范围换行：结构化行关闭换行，动态词条移除430固定宽，名称Fill、数值与范围Auto并留14间距；介绍文字仍正常换行。统一主体650、正文580、外层520宽。
- 内层ScaleBox使用固定0.8设计比例，修复ScaleToFit上报未缩放高度导致外层误判溢出的问题；外层仅按实际内容与视口进行应急适配，放得下时倍率1。旧参考尺寸字段保留序列化兼容但不参与计算。
- 完整UmbraEditor Win64 Development构建通过，UE资产保存0错误、2项既有Python命名警告；最终PIE30项通过。临时展示数据复现截图四类词条和30–40伤害范围，截图确认单行且未越框；金币和详细武器期望宽均520，高分别331.61/876.87，显示比例一致。该测试展示名为葛孚雷的王斧，底层沿用临时测试剑数据，不是对实际斧头配置的修改或完整装备回归。
- 证据Saved/CharacterInventory/singleline-build.log、singleline-save.log、singleline-pie.json、11-singleline-weapon.png、12-consistent-gold.png。相关代码diff --check通过；未验证打包、联机、多分辨率及极端超长单行/大量词条组合，未跑完整自动化。未提交/推送。实现与复现见CharacterInventoryRevision.md。
## 2026-11-25 法阵加深与羊皮纸居中

- AntiqueRuneCircle 改为 MiddleColumn 下的固定背景，中心锚点(0.5,0.5)、偏移(0,-85)，精确对齐扣除底部170高度技能栏后的羊皮纸中心。保留完整外围及1280:1316比例；深棕RGBA改为(0.065,0.035,0.015,0.38)，此前透明度0.23。背景不随节点画布平移而偏离纸面中心。
- UE保存及现有技能树PIE检查通过，已查看实际截图确认加深、居中与节点可辨。证据 Saved/AntiqueMagicCircleCentered/assets.json、pie.json、pie_fire.png、EditorRetry.log。首次保存因文件占用失败，重试成功；未改C++，未重跑构建、打包或联机。Designer入口和脚本见 AntiqueMagicCircle.md。

## 2026-11-25 古籍法阵完整版面接入

- 找回之前候选 M2 / Commons A2 14r.svg，用户要求接入并明确保留外围版面。原 SVG/栅格来源和来源页许可状态保存在 SourceAssets/AntiqueMagicCircle/source.json；详见 [AntiqueMagicCircle.md](AntiqueMagicCircle.md)。仅去白底，保留中央圆阵、外围文字/方框/四角符号，不重绘。
- 新纹理 /Game/Asset/AntiqueMagicCircle/T_AntiqueMagicCircle；WBP_SkillTree 的 BranchPlaceholderCanvas 下新增 AntiqueRuneCircle，按原比例显示，深棕23%透明度、ZOrder -10、HitTestInvisible。Designer可改颜色、透明度与几何。无C++或技能数据改动。
- UE5.8.2导入、WBP编译保存成功；真实PIE通过六技能普通/详细模式、30占位节点、三尺寸布局约束、装备/卸装刷新、菜单生命周期；查看实际pie_fire.png确认完整外围保留、无白色底板、节点可辨。证据 Saved/AntiqueMagicCircle/assets.json、pie.json、Editor.log。纹理/新WBP资产匹配LFS。
- 本轮资产改动未重跑C++构建、伤害自动化、真实硬件输入、联机或打包。旧文档“符文阵待确认”属于历史状态，以本条为准。未提交/推送。

## 2026-11-25 技能树联动验收与滚动位置修正

- 修正切换技能/节点、普通/详细模式后保留旧正文滚动位置的问题；这些操作回到顶部，装备/属性刷新保持阅读位置。仅改 UUmbraSkillTreeView，不改变布局或玩法。
- 完整 UmbraEditor Win64 Development 构建通过。新增 Scripts/smoke_skill_tree_acceptance.py，在真实角色菜单 PIE 中通过15项检查：六种学派即时更新正文/旗帜、同一个MID复用、每种学派下六技能及30占位分支、守护/战意排除学派、升级禁用、真实滚动区间、切换回顶、五次开关菜单、重开后卸装清除旧学派。技能定义及技能UI资产前后SHA256一致。
- 证据 Saved/SkillTreeAcceptance/Build.log、PIE.log、pie.json；保存六种学派页面截图 school_0..5.png、长描述底部 detail_bottom.png、neutral_final.png。人工查看寒冷/神圣页面及长描述底部：文字未溢出，挂杆/镶边保留金色，长描述可滚动且普通模式按钮可达。
- 此轮未重跑伤害自动化（未改伤害读取/公式），未验证真实鼠标Tooltip、手柄、多人、打包或所有DPI；已有多尺寸数学布局检查属于前轮结果。符文阵仍无最终确认素材，不导入。成长和升级事务边界保持前节说明。未提交或推送。

## 2026-11-25 技能树 M4 只读成长预览

- 详细描述接入“下一级效果”，通过现有技能伤害捕获接口读取 Spec.Level + 1；禁止缺行、未配置成长及超出曲线范围时外推，不修改 Spec、装备、技能定义或伤害结算。升级按钮和等级仍占位，无新资产。配置见 [SkillDescriptions.md](SkillDescriptions.md)。
- 真实 PIE 确认六技能均 `bUseLevelDamage=false`，因此正式页面显示 `下一级效果 —`；没有为了演示而开启等级伤害或添加成长参数。六技能两种模式、30 分支、三种尺寸约束、装备/卸装刷新和菜单生命周期通过；实际截图已查看。证据 Saved/SkillGrowthPreview/pie.json、pie_fire.png、PIE.log。
- 完整 UmbraEditor Win64 Development 构建成功；扩展的 `Umbra.UI.SkillDescription.SourceEndpoints` 自动化通过，验证有效曲线下一等级、现有 Capture/Sample 结果一致、等级不变、无成长/缺行/越界拒绝。证据 Build.log、Automation.log、Automation。尚无实际升级事务，不能验证扣点/升级后结算一致性；未验证联机、打包或真实鼠标悬停。未提交或推送。

## 2026-11-25 技能树 M3 动态描述

- 已保存 WBP_SkillTree 富文本正文、普通/详细切换、下划线数值和关键词提示；攻击力/法强图标复用现有属性资源。六技能参数、来源基础伤害与持续附魔读取现有定义/授予 Spec/GAS/派生快照；选择、装备和相关属性事件刷新。详细配置和明确口径见 [SkillDescriptions.md](SkillDescriptions.md)。不改伤害结算、学派规则、装备机制或成长规则。
- UE 5.8.2 UmbraEditor Win64 Development 最终构建成功（Saved/SkillDescriptions/Build.log）；UE 资源保存成功；PIE 验证六技能普通/详细模式、30 个占位分支、三种尺寸布局约束、装备/卸装正文与旗帜同步、禁用升级、无底部名称、无框等级、隐藏视图工具、图标填充和菜单生命周期。实际截图 pie_fire.png / pie_branch.png / pie_neutral.png 已检查，结果 pie.json。
- Automation `Umbra.UI.SkillDescription.SourceEndpoints` 最终通过，覆盖 GAS 属性变化、AP 通道、无效系数拒绝、未授予拒绝及无伤害/效果副作用；证据 AutomationFinal.log / AutomationFinal。首次保存遇其他 UE 进程文件锁，退出后重试成功；第一次 C++ 编译错误已修正，不计作最终验证。
- 未验证打包、多人、真实鼠标悬停 Tooltip、所有元素/持续附魔的逐一页面截图或完整回归。数值是来源基础区间，A/X、暴击、目标状态/防御及格挡不计入；已在 Tooltip 标明，不能称为最终伤害预测。等级/升级收益/分支仍占位。无新美术资源，未提交或推送。

## 2026-11-25 负重条缩短居中与 Tooltip 右侧空缺

- 负重区域900/1300设计宽度，整体水平居中，下留白80，条高16；白色填充及暗色轨道采用原生胶囊圆角画刷。Tooltip Border及子BorderSlot同步横向Fill，正文有效宽430，修复右侧多余空白，保留对称内边距和自动换行。
- 完整UmbraEditor Win64 Development构建通过；UE保存0错误、2项既有Python命名警告；PIE 24项通过。人工检查短金币Tooltip、长中英文介绍和半负重截图，右侧空缺已消除，圆角负重条居中上移。证据Saved/CharacterInventory/layout-build.log、layout-save.log、layout-pie.json、09-centered-load-tooltip.png、10-filled-tooltip.png。未验证多分辨率、打包、联机或重跑完整自动化。未提交/推送。详情见CharacterInventoryRevision.md。
## 2026-11-25 堆叠数量、金币与 Tooltip 可读性修复

- 背包/交易/锻造物品格数量改为思源宋体、米白黑描边、右下角内缩，并在固定留白内仅向下缩放。金币图标62%，无品质框、品质文字和蓝色品质底图；Tooltip金币价值使用真实堆叠数量，交易每枚单价维持1。
- Tooltip取消过宽标题和固定高度，长名称/介绍/动态行可换行，边框内裁剪兜底；价值完整单行。实现、配置、参考来源和脚本见 CharacterInventoryRevision.md。
- 最终完整UmbraEditor Win64 Development构建通过；UE保存0 error、2项既有Python命名警告。PIE最终16项通过，覆盖真实库存12345金币、99材料、项目字体、对齐、缩放、品质隐藏、整堆价值、介绍换行和替换恢复。人工复核07-readable-gold.png和08-wrapped-tooltip.png，长中文及无空格英文均在框内。测试的GetCachedGeometry对文字返回零尺寸，未将其用作通过依据；长文本排版以实际截图复核为准。早期测试脚本接口错误及首次截图发现的挤出/断行均已修正。
- 证据Saved/CharacterInventory/readability-build-final.log、readability-fixture-build.log、readability-save.log、readability-pie.json与上述截图。相关代码diff --check通过，资产匹配Git LFS。未重跑完整自动化、交易/锻造整页PIE、多人、打包或其他分辨率；三种物品格资产均已保存。未提交/推送。
## 2026-11-25 装备面板负重条

- 在 WBP_Equipment 底部加入白色秤砣、白色进度条与当前/上限数字；直接观察既有 EquipmentComponent 快照，显示已装备负重，穿脱与上下文刷新自动更新。超重保留真实数字并将条封顶；布局和资源来源见 Docs/CharacterInventoryRevision.md、Docs/EquipmentLoadIconSource.json。
- 完整 UmbraEditor Win64 Development 构建已于 11-24 通过；11-25 UE 资产保存成功、命令退出0。PIE 21项检查通过：初始0/45、装备22.5/45及50%填充、超重90/45及100%填充、卸下与重开恢复0/45。已人工检查实际截图，底部控件不遮挡装备槽。日志含既有 Niagara/资源警告，并非零警告验收。
- 证据：Saved/CharacterInventory/load-build-final.log、load-author.log、load-pie.json、06-equipment-load.png。相关源文件 diff --check 通过，新增uasset匹配Git LFS。未重跑完整自动化、联机、打包、多分辨率或0容量/数据未就绪的运行时场景。未提交或推送。
## 2026-11-24 商店头像框统一

- 无角色数据的两个队友占位框默认Collapsed；玩家/商人头像框复制当前对话WBP对应画刷及颜色（fg4_borders_tooltip）。局部迁移仅保存Shop，不覆盖其他布局。当前没有队伍成员列表，未实现未来队员增删联动。
- Win64 Development构建、最终资产保存、Python语法和PIE 32项检查通过；人工查看真实截图确认空框消失与新边框显示。证据Saved/ShopHeavyFinal/portrait-frame-pie.png、portrait-pie.json、portrait-frame.json。首次保存文件句柄冲突已由原生FullyLoad/ResetLoaders修复。未验证打包、联机或未来队友动态变化。未提交/推送。

## 2026-11-24 角色头像居中调整

按用户反馈将 WBP_HeroInfo 的头像框水平居中；姓名、职业、等级、经验数字和经验条依次置于框下居中排列。面板设计高度改为760，主要属性面板顺延，真实数据绑定保持不变。同步创作代码和 `Scripts/center_character_identity.py`。本轮完整构建通过，UE资产保存0 error，PIE检查及截图复核通过，未见与主要属性重叠；证据 `Saved/CharacterInventory/center-build.log`、`center-save.log`、`centered-hero.json`、`05-centered-character.png`。仅布局调整，未重跑完整自动化、多人或其他分辨率。

## 2026-11-24 CharacterMenu 分类、价值、真实角色资料与金币图标

- 修改现有 CharacterMenu／交易／锻造背包：全部、装备、武器、饰品、材料、其他，接入真实筛选；保持存储索引与实例身份不变。Tooltip 显示统一 C++ 单件估值，并在最后一行右侧显示透明金币图标。四种估值输入为实例等级、品质、真实词条强度及强化次数。
- WBP_HeroInfo 使用交易头像及同样 UV，布局为头像、姓名／职业／等级、经验数字和进度条；数据取 PlayerState 与 ProgressionComponent，按用户确认职业配置为战士。长名称省略，四维 GAS 面板保留。
- 采用 drummyfish CC0 手绘金币并用内置 image_gen 生成透明衍生图；通过 Unreal 重导入共享 T_GoldPile，交易报价／余额、锻造成本、金币物品及新增 Tooltip／背包图标使用一致图像。全部资产由 UE 编辑器保存。
- **已验证**：关联 UE 5.8.2 UmbraEditor Win64 Development 完整构建成功（`Saved/character-build.log`）；最终资产脚本 0 error，2 条既有 Python 重名导出 warning（`Saved/CharacterInventory-configure.log`）。新增 `Umbra.Items.ValueAndCategories` 与 `Umbra.UI.Inventory` 四项共 **5/5** 通过（`Saved/CharacterInventory/InventoryAutomation/index.json`）。实际 PIE **56 项通过**：职业、等级和经验更新；五类筛选、全部恢复、实例不变；真实 Tooltip 价值57及金币图；真实商人交易双方筛选独立；铁砧锻造真实背包和材料筛选。截图 01-character／02-tooltip／03-trade／04-forge-materials 已逐张复核（`Saved/CharacterInventory/`）。新增 uasset 和共享金币资产的 LFS filter 已检查。
- **已有回归差异**：额外物品／Tooltip 套件21项中18无警告通过、1带警告通过、2失败（`Saved/CharacterInventory/Automation/index.json`）：Classification 的旧测试剑 WeaponType==Unknown 假设与现有资产不符；TooltipTitleColor 期待品质色标题，而现有实现为白色。这两项此前已有记录，本轮未为满足旧测试改变测试剑或标题配色。最终 PIE 有既有完整人物预览共享 RT_CharacterFullBody 的占用警告；实际锻造预览仍可见。启动日志还包含引擎 UnifiedErrorTest 自测输出、Paragon 旧输入轴和动画除零等既有警告；不声称日志完全无警告。
- **未验证**：多人、打包、其他分辨率、真实交易结算或锻造执行（后两者仍未实现，本轮不扩展）。没有提交或推送。
- 参数／配置覆盖顺序、资产契约、复现步骤见 [CharacterInventoryRevision](CharacterInventoryRevision.md)，许可、哈希和透明图编辑提示词见 [CharacterInventoryIconSource](CharacterInventoryIconSource.json)。

## 2026-11-24 确认交易按钮加高

- 确认按钮从38增至60设计像素，位置y902，文字居中且上下内边距6；固定议价网格缩放0.90，为按钮让出空间，仍位于议价区内而非底框。只通过编辑器保存WBP_Shop，并同步创作工具默认值。
- 本轮Win64 Development编译通过，PIE 30项通过；人工复核实际截图，文字无挤压且按钮不与格子/底框重叠。证据：Saved/ShopHeavyFinal/confirm-height-pie.png、confirm-height.log、confirm-pie.log。未运行打包/联机或库存自动化套件。

## 2026-11-24 商店 A 雕花框最终布局

- 已在编辑器保存4个Shop WBP：外框连续衔接，库存内边距18设计像素，格子76；头像框124×180并按用户最后决定统一采用官方站立图头肩部；侧按钮贴边；增加两条议价隔离带和纯装饰底框。确认交易按钮位于议价区内部下方，不占底框。配置/调整方法见[ServiceUI](ServiceUI.md)，原图来源及哈希见[ShopPortraitSources](ShopPortraitSources.json)。未实现新增交易业务。
- 本轮最终 UE5.8.2 UmbraEditor Win64 Development构建通过；最终UE保存及Python语法检查通过，新增图片与uasset LFS属性正确。最终PIE 30项通过：真实96格背包/金币增删刷新、78格独立商人预览、18格固定议价、空槽无稀有框、HUD关闭恢复、确认按钮高于底框、隔离带存在。实际PIE截图已人工查看；1920与1280离屏渲染完成。证据 `Saved/ShopHeavyFinal/shop-final-pie.png`、`pie.json`、`create-final.log`、`pie-final.log`。
- 未重跑库存自动化套件，未验证打包/联机/手柄及结算业务（仍禁用）。启动日志含已有自检Condition failed和动画警告，不声称全日志无错误。临时测试物品已清理，关卡未保存；未提交或推送。
## 2026-11-24 商店细边框、金币横栏与天平图片

- 主面板/头像边框采用ScaleBox包双倍SourceSize缩回，格子背景/品质/高亮层增加缩放框；上半区更换为现有Fantasy棕色皮革框和背景。统一80×80格填近内框：左右6列，中间每方固定2×9（18格）且不滚动。保留真实玩家96格库存、独立商人78格预览、外置分类与关闭按钮及HUD策略。
- 新增头像/背包之间的52高金币横栏：玩家持有金币实时读取Currency.Gold，商人PreviewGold默认0可在WBP配置，双方议价金额当前0占位。中央44×44 BarterButton使用线上Lorc古典天平PNG（金铜Tint），保留可绑定OnClicked接口，未实现报价/扣款/议价算法；底部结算仍禁用。原图、CC BY 3.0署名和SHA256见 [ShopScalesSource](ShopScalesSource.md)，布局、配置优先级与迁移入口见 [ServiceUI](ServiceUI.md#交易界面金币栏与细边框2026-11-24)。
- 本轮UE5.8.2 UmbraEditor Win64 Development构建通过；编辑器保存4个Shop WBP并导入T_Scales；最终保存无Widget GUID ensure。结构检查通过；1920×1080及1280×720离屏渲染完成，人工复核1920与实机截图；PIE 27项通过，包括真实金币获得/移除即时刷新、实例身份、固定议价父控件、空槽品质框和HUD恢复。库存/物品呈现自动化5/5通过。3个Python脚本语法、相关文本diff、PNG/uasset LFS属性检查通过。
- 证据：`Saved/ShopGoldRow/layout.json`、`Automation/index.json`及日志；实际截图与PIE报告仍为`Saved/ShopReferenceA/pie-shop-a.png`、`pie.json`。测试临时金币与物品已移除，关卡未保存。未验证人工点击天平的后续业务（无业务实现）、联机、打包、手柄；日志仍含项目既有启动自检/动画警告，不声明全日志零错误。未提交或推送Git。

## 2026-11-23 交易界面六项控件修订

- 取消双方议价 ScrollBox，保留固定2×12格；主框外两侧复用背包棕色方形按钮 WBP，文字换分类图标；顶部改为可编辑 UMG 天平；关闭按钮移至右上框外；隐藏旅者和表头占位/数字文字。商人名称、真实背包和堆叠数量保留。商店按 ActiveService.TradeWidgetClass 判断并隐藏战斗 HUD，关闭后恢复之前状态；内嵌技能栏随父 HUD 隐藏。配置见 [ServiceUI](ServiceUI.md#交易界面控件修订2026-11-23)。
- 本轮 UE5.8.2 Win64 Development 构建通过；通过编辑器保存三个 Shop WBP；结构校验通过，最终保存日志无 Widget GUID ensure。1920×1080与1280×720渲染完成，人工检查1920及真实PIE截图；扩充后的商店PIE 17项全部通过，包括固定议价父控件、HUD隐藏/恢复、96格真实背包与增删刷新。证据 `Saved/ShopRevision/layout.json`、`Saved/ShopReferenceA/pie.json`、`pie-shop-a.png`。3个Python脚本语法及相关LFS属性检查通过。
- 未重跑上一轮库存自动化测试，未验证联机/打包/手柄；分类过滤与交易结算仍未实现。本轮无需新增交易规则。未提交或推送 Git。

## 2026-11-23 交易界面参考 A 与真实背包

- 最终自动化回归5/5通过：Inventory.CharacterMenuComposition、EmptyGridLifecycle、EquipInteraction、LiveStorage，以及 Items.Presentation。只读转移测试放入已建立 Slate 视图的 EquipInteraction 夹具，覆盖禁止拖动/装备、实例不变以及恢复普通拖放；报告 `Saved/ShopReferenceA/Automation/index.json`。

- 按用户批准的神界原罪2图A重排 `UI/Shop/WBP_Shop`：1920×1080画布，主窗口(284,0,1352,1008)，左右6列库存，中间双方议价区各2列×12格。Fantasy 原棕色 simple 框使用白色 Tint，复用已有 Greystone/Gideon 头像和角色界面物品格。新增三个可调 WBP 位于同一 Shop 文件夹，具体契约见 [ServiceUI](ServiceUI.md#交易界面-a-版2026-11-23)。
- 玩家订阅真实 InventoryComponent 快照及 Currency.Gold 数量；商人复用控件并保持独立78空槽。已有原生空槽逻辑隐藏稀有度框。服务库存增加只读转移开关，普通角色背包默认仍可拖放和装备；议价和结算不执行。
- UE5.8.2 UmbraEditor Win64 Development 完整构建通过。布局/配置校验通过；1920×1080、1280×720离屏渲染完成并检查1920画面；真实 Gideon 入口 PIE 13项通过，包含96格真实容量、逐项实例身份、空槽/议价框、临时增删即时刷新、关闭；实际截图已人工检查。证据 `Saved/ShopReferenceA/layout.json`、`pie.json`、`pie-shop-a.png`；迁移前备份同目录。4个相关 Python 脚本语法、文本 diff 检查、4个 Shop 资产LFS属性通过。
- 验证不包括真实交易结算、商人货物生成、分类过滤、联机、打包和手柄。测试期间临时物品移除、PIE关闭，不保存关卡。日志仍有已有引擎启动自检和 Greystone 动画除零警告，不声明全日志零错误。编译过程中顺带修复共享工作区技能树/升级反馈局部变量遮蔽与 TObjectPtr 推导错误，未改其玩法。未提交或推送 Git。

## 2026-11-24 对话同步交易界面最新素材

- 通过 UE 编辑器将当前 WBP_Shop 双方官方宣传图头像（完整 Brush 含 UV）同步到对话，将上半区 PlayerHeader 的 Classic big_bar 雕花框同步到对话主框；保留1080×270、0.5边框缩放及HUD显隐。头像高度84，按商店比例调整宽度及头像框，避免人物拉伸。仅修改对话资产，来源沿用 ShopPortraitSources.json。
- Editor 完整构建通过；素材/UV序列化内容一致检查、双尺寸渲染和28项真实商人PIE通过。已检查实际画面 `Saved/DialogueCompact/shop-art-pie.png`，日志 `shop-art-verified.log`，报告 `Saved/GideonMerchant/pie.json`。即时离屏渲染的框体纹理尚未完全驻留而模糊，实际PIE截图已清晰；交付采用实际截图。
- 初次测试因 Python Brush 对象比较失败，改为 export_text 内容比较后通过；退出仍有工具连接 Invalid socket handle 消息。未测试打包、联机；未提交推送。同步入口 `Scripts/sync_dialogue_shop_art.py`，紧凑迁移同步读取商店三项 Brush。

## 2026-11-24 对话头像改用商店装饰框

- 对话的 `PortraitFrame` / `PlayerPortraitFrame` 改用当前商店商人/玩家头像框的 Brush 与颜色，取消 Classic 稀有度边框；使用 Fantasy 棕色九宫格装饰，88×100框内保留72×84原头像。设置框和头像层级，避免不透明框心挡住头像；其他对话布局和0.5外框缩放不变。编辑器迁移源码同步更新。
- UE5.8.2 Editor 构建通过；通过编辑器保存 WBP，双尺寸渲染完成，真实商人 PIE 28项通过并检查最终截图。既有服务冒烟测试的商店 HUD 断言同步至当前商店隐藏 HUD 的已实现契约。证据 `Saved/DialogueCompact/portrait-frames.log`、`Saved/GideonMerchant/pie.json`、`03-dialogue.png`。退出时工具报告 Invalid socket handle、进程码1，PIE 报告本身通过；不宣称编辑器退出零错误。未测打包、联机；未提交推送。

## 2026-11-23 对话边框缩放

- 按用户要求新增可编辑 `DialogueFrameScale`（ScaleBox，UserSpecified=0.5），将2160×540边框缩至1080×270，使九宫格边缘厚度约减半；文字、双头像、回复按钮保留原尺寸。调节方法见 ServiceUI。
- UE5.8.2 Editor 完整构建通过，WBP 经编辑器保存；1440×900、1280×720离屏渲染及真实商人 PIE 28项检查通过，已检查边框和实际场景截图。证据：`Saved/DialogueCompact/frame-scale.log`、`dialogue_1280.png`、`Saved/GideonMerchant/pie.json`、`03-dialogue.png`。未验证打包、联机和其他缩放值；未提交或推送。

## 2026-11-23 对话 HUD 与背景修正

- 对话打开时收起 CombatHUD 和可选独立 SkillBar，关闭、自动结束或转入其他服务页面时恢复此前各自的可见性；不强制显示原本隐藏的 HUD。对话 WBP 的额外深色 `DialoguePanelFill` 已通过编辑器设为 Collapsed，保留原棕色框与双头像，紧凑布局迁移同步保持此状态。
- UE5.8.2 Win64 Development Editor 完整构建通过；1440×900、1280×720 布局/背景检查通过，真实地图商人 PIE 28项通过，包含 HUD 隐藏、再次打开、关闭恢复和转入商店恢复。已查看最终 `Saved/GideonMerchant/03-dialogue.png`，确认无外露 HUD/黑色矩形。报告 `Saved/GideonMerchant/pie.json`，日志 `Saved/DialogueCompact/hud-backing-verified.log`。
- 首两次验证因 Python 属性名称/私有属性访问失败，已改用实际顶层控件检查；最终通过。日志仍有既有引擎启动自检 Condition failed，不宣称全日志无错误。未验证联机、打包、物理鼠标逐条点击及独立 SkillBar 配置变体；当前地图使用 HUD 内嵌技能栏。未提交或推送。

## 2026-11-24 强化共用样式与原装备页恢复

- 按后续修订，两侧框/背景使用当前交易上半区 `PlayerHeader` 完整样式；待强化/回火与消耗槽使用原背包的背景和默认边框。`ForgeEquipment` 恢复直接引用原 `WBP_Equipment`，内部元素、背景、排布和捕获均不改；旧派生副本保留但不再使用。背包底部新增独立金币/容量框，沿用真实库存绑定。
- UE5.8.2 完整编辑器构建通过；资产通过编辑器保存。原交易、装备和背包槽文件哈希未变，框体Brush与来源逐项匹配验证通过。验证报告和截图位于 `Saved/ForgeShared`；配置与覆盖顺序见 [ServiceUI](ServiceUI.md#强化共用交易框与原装备页2026-11-24后续修正)。
- 当前22项PIE检查全部通过，包含原装备类精确引用、独立底框、真实金币/容量、精铸/回火按钮事件、属性展开与数据、预览释放及重开；最终截图已检查。Python语法、diff与资产LFS检查通过。本轮无运行时逻辑变更，未重跑额外Automation套件。
- 未新增锻造结算或扣费，未验证硬件鼠标/手柄、联机及打包，未提交/推送Git。

## 2026-11-24 强化界面精铸/回火与属性抽屉

- 按九项修订更新 `UI/Forge/WBP_WeaponUpgrade`：移除实心黑底、灰色文字带和指定提示；中央160×160通用方框，消耗区含金币格，精铸执行按钮只显示“强化”。真实素材按钮切换精铸/回火两张独立页，执行规则仍未接入。
- `WBP_ForgeEquipment` 从既有角色装备页经编辑器复制，保持原缩放，增加布局高度及装备槽可用空间，人物捕获大小不变；角色名/等级/属性按钮位于四维上方，属性按钮向右栏左侧展开原 `WBP_CombatInfo`。原HeroName仍是名称占位，因此强化名初始“旅者”可调，等级读取真实ProgressionComponent。真源、覆盖顺序及参考见 [ServiceUI](ServiceUI.md#精铸回火与属性抽屉2026-11-24)。
- UE5.8.2 完整编辑器构建通过，资产通过编辑器编译保存，原装备/次要属性资产哈希未变。PIE通过真实按钮OnClicked委托验证精铸/回火切页、次要属性开关与真实数据、等级/四维/背包连接、预览清理及铁砧重开；证据 `Saved/ForgePolish/pie.json`、`migration.json`、`refine.json`、`final.log` 和三张页面截图。
- 未验证物理鼠标/手柄输入、网络或打包；没有新增精铸/回火规则、材料金币扣除、背包分类或整理。日志仍有既有引擎自检/材质与字体告警，未声称全日志零错误。未提交或推送 Git。

## 2026-11-23 强化右栏复用角色装备与真实背包

- `WBP_WeaponUpgrade` 直接嵌入原 `WBP_Equipment`，保留1300:1500比例和真实角色捕获；左栏仅显示力量/敏捷/智力/信仰，使用现有 GAS 属性面板/条目类的紧凑布局。下方使用现有库存类、格子样式和真实96格容量快照，10列滚动显示；六个原背包按钮替换旧标题行。原角色装备/背包/四维源资产哈希不变，所有新布局放在 `UI/Forge`，Designer 可调。详见 [ServiceUI](ServiceUI.md#强化右栏复用角色与背包2026-11-23)。
- 当前验证：UE5.8.2 UmbraEditor Win64 Development 完整构建通过；通过编辑器编译/保存资产。真实铁砧 PIE 检查通过：角色预览和装备数据激活、四主属性真实值、容量与实例ID对应、标题删除、六按钮存在、穿脱装备双向刷新、关闭释放捕获、返回原角色菜单仅激活一个正确预览。最终截图已人工检查。证据 `Saved/ForgeReuse/migration.json`、`pie.json`、`final.log`、`pie-forge-reuse.png`；Python语法、diff与新增资产LFS属性通过。
- 原背包分类/整理按钮没有业务事件，本轮复用其按钮呈现，未新增过滤或排序。未验证真实鼠标拖放/悬停、手柄、网络或打包，穿脱检查调用同一UI操作方法；未运行额外 Automation 套件。强化结算仍未实现。日志仍有引擎启动自检及既有字体缺字提示，未声称零告警。未提交或推送 Git。

## 2026-11-23 强化界面参考 B 比例修正

- 按用户选定的 Diablo IV 第四赛季精铸参考 B 重排 `UI/Forge/WBP_WeaponUpgrade`：1920×1080 设计画布，左锻造 684×966、右角色/背包 686×966，中间透明宽534；背包为11×3竖格。继续使用已有 Classic/Fantasy 素材，全部控件可在 Designer 调整。具体矩形、迁移入口及覆盖顺序见 [ServiceUI](ServiceUI.md#强化界面-b-版比例修正2026-11-23)。
- UE5.8.2 UmbraEditor Win64 Development 完整构建通过；资产通过编辑器保存；设计矩形、33格、禁用强化按钮校验通过，1920×1080及1280×720离屏渲染完成。证据 `Saved/ForgeReference/layout.json`、`render.json`；迁移前备份同目录。Python语法、文本diff及LFS属性检查通过。
- 本轮只修改强化展示布局，角色预览、属性/金币/材料仍占位；未实现或验证真实强化结算、库存绑定、联机、打包或手柄操作。未提交或推送 Git。
- 真实铁砧入口 PIE 四项检查通过：打开同一资产、运行时 Canvas 矩形符合参考、强化按钮仍禁用、关闭正常；人工检查 `Saved/ForgeReference/pie-forge-b.png` 确认两侧布局和中央场景。测试角色临时设为 Flying 防止传送后跌出范围，不保存场景。离屏 PIE 的 cached geometry 返回0，故数值断言针对运行时 Canvas slot，最终画面另以截图确认。日志仍包含既有引擎启动自检及商人 `DialogueFooter` GUID ensure，未修改商人资产；不是全日志零错误。

## 2026-11-23 对话框按神界参考修订

- 用户确认两张参考为同一布局后，改为底部紧凑棕色对话框：1080×270（原1320×458），保留场景，回复为透明底编号文本。商人发言与玩家回复旁分别显示 Gideon/Greystone 静态头像，均由项目现有模型经 UE 拍摄为 Texture2D；用户已明确授权模型拍摄。现有四个按钮名称与服务绑定保留。
- 完整 UE5.8.2 Editor 构建通过；1440×900、1280×720 布局/头像引用/按钮正常态检查通过，已查看两尺寸渲染和真实对话截图。启用音频的真实 Gideon 服务 PIE 23项通过；关闭音频的首次回归停在语音播放断言，不算通过。最终证据 `Saved/DialogueCompact/validation-final.log`、`layout.json`、`Saved/GideonMerchant/pie.json`、`03-dialogue.png`。最终日志不再出现旧 DialogueFooter GUID ensure。
- 新头像与 WBP 均命中 LFS，Python 语法与文本检查通过。未验证物理鼠标逐条点击、人工语音听感、联机和打包；未新增交易/强化结算。迁移会覆盖指定布局字段，使用边界及模型来源见 [ServiceUI](ServiceUI.md)。未提交或推送 Git。

## 2026-11-23 商人对话框 UI

- 新增 `/Game/UI/Dialogue/WBP_MerchantDialogue`，参考神界原罪系列的场景内对话与编号回复布局；下半屏深色框体、商人头像位/姓名/身份、可滚动正文及四个回复按钮均可在 Designer 调整。引用既有 Classic RPG UI 与 Fantasy GUI 4 素材，未导入网络图。
- 当前为 UI 展示原型，四条回复为“查看货物 / 询问传闻 / 询问强化 / 离开”，仅有原生按钮视觉反馈，尚未接点击事件、NPC 入口、真实对话分支或商店导航。详见 [ServiceUI](ServiceUI.md#商人对话框2026-11-23)。
- 本轮 UE5.8.2 `UmbraEditor Win64 Development` 完整构建通过；WBP 编辑器编译/保存与控件类型检查通过；1440×900、1280×720 渲染及 PIE 实例化/移除通过。检查了实际截图中的中文正文、选项完整性与上方场景可见性；移除会压住底部 HUD 的装饰文字。证据 `Saved/MerchantDialogue/assets.json`、`pie.json`、`final.log`、`pie-dialogue.png`。Python 语法、diff 和 LFS 属性检查通过。
- 未进行鼠标悬停/按压人工验证，未实现/验证对话执行、键盘快捷键、商店切换、任务/存档、联机及打包；本轮无运行时逻辑修改，未重跑前轮角色页 Automation。未提交或推送 Git，未改已有三张服务 UI。

## 2026-11-23 商店、武器强化与技能树 UI

- 根据神界原罪 2 交易布局及暗黑 IV 铁匠/技能树界面创建 `UI/Shop/WBP_Shop`、`UI/Forge/WBP_WeaponUpgrade`、`UI/Skills/WBP_SkillTree`。实际引用项目 Classic RPG UI、Fantasy GUI 4 与现有角色菜单/Tooltip 样式；可在 Designer 调整完整控件树，未导入网络参考图。
- 技能树嵌入角色菜单原 `SkillsPage`；分支、节点、变体、点数全部占位。商店/强化为独立展示 WBP，未接 NPC 入口、真实库存/价格/强化服务；确认按钮禁用。使用方式及配置覆盖顺序见 [ServiceUI](ServiceUI.md)。
- 当前验证：UE 5.8.2 `UmbraEditor Win64 Development` 完整构建通过；三张 WBP 编辑器编译/保存成功，1440×900 与 1280×720 共六张 Slate 渲染检查通过；PIE 四项检查全部通过（技能页展示与禁止加点、装备页返回/关闭生命周期、商店实例化、强化实例化）。证据 `Saved/ServiceUI/assets.json`、`render.json`、`pie.json`、`pie-final.log` 及 `pie-*.png`。
- 三项现有自动化通过（命令行执行）：`Umbra.UI.Equipment.PageVisibility`、`Umbra.UI.Equipment.PreviewLifecycle`、`Umbra.UI.Inventory.CharacterMenuComposition`，0失败。PageVisibility 的临时空测试控件产生一条 `0/10 unique slots` 警告，不是实际角色资产缺槽；报告 `Saved/ServiceUI/Automation/index.json`。六个相关 Python 文件语法检查与文本 diff 检查通过，新增资产均命中 Git LFS。
- 日志中引擎启动阶段原有 `UnifiedErrorTest / Condition failed` 自检输出及退出时 editor-server socket 提示仍存在；本轮新 WBP 无 Blueprint/Python runtime error。不要把这些启动输出误记为已运行的 Umbra 自动化失败或声称全日志零错误。
- 未验证真实购买/出售、材料金币扣除、升级属性结算、技能解锁、联机、打包或手柄操作。未提交或推送 Git。保留工作区原有未提交改动，生成截图与日志仅存 Saved。

## 2026-11-22 金属钝击音量微调

- 统一库DamageImpact/Blunt/Metal音量由1.1降至0.88（降低20%），保留5个Metal_Armour变体。其他音效行未调整。全量配置及阶段配置脚本同步0.88，避免重跑覆盖。
- UE保存成功，脚本检查唯一匹配行、5个素材及音量值；证据Saved/RockCrackAudio/volume.json、Saved/BluntMetalVolume.log，保存前备份同目录BeforeVolume_*。Python语法与文本检查通过；本轮仅调参数，未运行PIE、自动化或人工试听，未改C++。

## 2026-11-22 技能3裂隙燃烧音与金属钝击素材调整

- DA_LeapSlam仅将RockCrack覆盖为Burn/Any；RockImpact/RockBurst保持Blunt/Rock。燃烧主音色按该阶段实际有效伤害触发，不要求Fire数值通道；可选附加Fire层仍要求正Fire分量，伤害公式不变。
- DA_Audio_Default的Blunt/Metal行改用BattleSoundLibrary/Battle/Breaks/Metal_Armour/Metal_Armour_Break_1..5；共享该行的技能3中心/外环、技能5下砸均生效。其他材质、挥砍、技能表现音保持原配置。保存脚本configure_rock_crack_audio.py及全量配置脚本已同步，备份/配置报告位于Saved/RockCrackAudio。
- 当前验证：UE5.8.2 UmbraEditor Win64 Development完整构建通过；Umbra.Audio.Damage与Umbra.Damage共7项Automation通过，包含物理数值裂隙使用Burn音色。技能3三阶段×Metal/Flesh/Wood独立9例真实PIE全部通过，verify_damage_delivery_audio.py --rock-only核对实际素材/phase及旧入口互斥通过。证据Saved/RockCrackAudio/Automation/index.json、pie.json、verification.json、Saved/RockCrackAudioPIE.log。脚本语法、文本diff与资产LFS检查通过。
- 全技能21例重跑在技能5后下一次普通攻击未造成伤害而中止，不能标为本轮全套通过；中止前日志已确认技能5金属下砸使用Metal_Armour、周期Burn仍正常。该轮证据Saved/DamageAudioPIE.log及pie.json；此前21例通过属于上次版本。未做人工听感、多客户端和打包验证。本轮未改变伤害数值或提交Git。

## 2026-11-22 伤害音效架构接入完成（第一版）

- 新增DamageImpact与Form/Style/Phase描述。技能DA配置DamageAudio/阶段覆盖，随既有施放快照传入投射物、飞剑、岩石、岩浆；统一GAS结算输出主层/Fire有效分量，护盾后门控一次多播。普通剑改用Slash/Sword；技能1 MagicBurst；技能2 Slash/Sword＋真实Fire分量时Burn；技能3三阶段Blunt/Rock；技能5 Landing为Blunt/Rock、LavaPeriodic为Burn。Erupt仍仅为现有击飞和表现，不增加扣血或命中音。
- DA_Audio_Default新增10行：剑/钝击各默认、血肉、金属、木材4行，每行5变体；Burn3变体；MagicBurst保留SW_EpicSpellImpact完整原版及旧混音。四个技能资产只保存新增描述字段；挥剑、飞行、砸地、裂缝、喷涌/场地循环等技能表现入口保留。新命中不再走旧SkillHit/Hit或FocusVisual重复火焰音；无描述保留兼容路径。
- UE5.8.2 UmbraEditor Win64 Development构建通过。22项Umbra.Audio/Umbra.Damage/Umbra.Skills Automation通过，0失败：含材质库路由、快照、真实GAS双层/零Fire/零伤害/全吸收与部分护盾/燃烧去重/限频。证据Saved/DamageAudio/Automation/index.json与Saved/DamageAudioAutomation.log。首轮新测试夹具重复初始化已修正；引擎启动自身Condition failed日志仍存在，最终测试项均通过。
- 带渲染和音频的真实Enhanced Input PIE共21例通过：Metal/Flesh/Wood × 普通剑、技能1、技能2、技能3中心/裂缝/外环、技能5。逐目标/时间窗核对DamageImpact实际素材族与phase，技能5下砸/周期分别出现Blunt/Burn，未出现旧Hit/SkillHit重复，未出现Missing DamageImpact；岩石表现日志仍存在。证据Saved/DamageAudio/pie.json、verification.json、Saved/DamageAudioPIE.log；复现脚本Scripts/smoke_damage_delivery_audio.py与verify_damage_delivery_audio.py。
- Python语法、文档链接、文本diff与5个保存资产LFS属性检查通过。配置备份Saved/DamageAudio/backup_*，配置报告configuration.json。没有新增下载或处理音频波形，没有更改伤害计算；保留工作区既有伤害重构与其他修改，未提交/推送。
- 未验证：人工主观听感/最终混音、远端多客户端/专用服务器、打包运行。第一版不启用目标燃烧状态循环；当前技能2状态标记本身不代表Fire伤害，额外燃烧受击音只由实际正Fire结算触发（双层已在GAS自动化验证）。ProfileOverride/任意元素映射和额外施放GUID未扩展，当前统一族满足现有技能。配置和边界见[DamageAudioArchitecture](DamageAudioArchitecture.md#第一版已落地)。

## 2026-11-22 伤害音效架构方案与项目规则

- 用户确认本轮只做方案和规则。新增[DamageAudioArchitecture](DamageAudioArchitecture.md)，AGENTS、Architecture、EditorSetup同步“伤害形式×受击材质”纲领；明确技能表现、伤害反馈、状态声音三种入口。
- 基于当前工作区源码核对统一DamageRequest、正在重构的SkillDamage快照、AttributeSet护盾门控、SkillId旧音频匹配、Burning状态与RecoveryLava.Burn/Erupt。技能1为MagicBurst，技能2Slash＋有条件Burn，技能3Blunt，技能5Landing为Blunt、周期伤害为Burn；当前Erupt只击飞，不虚构喷发伤害。
- 文档给出拟新增类型/配置、Spec数据传递、结算分量门控、统一库优先级、混合层/周期限频、旧入口去重和分阶段验收。已核对本地文件引用与候选路径；新增候选音色/二进制内容待编辑器确认和试听。
- 本轮无C++或资产修改，不覆盖进行中的DamageDesignMigration。未构建、运行PIE/Automation或宣称架构已接入运行时。

## 2026-11-22 零散下载音效归档

- 18个零散网络音效目录通过UE5.8.2迁入Content/Asset/DownloadedAudio，保留来源子目录。完整音效包及技能派生版不迁移；DA_Audio_Default、DA_Guard、DA_StoneRecovery引用已重存。AGENTS与EditorSetup统一以后规则，32份相关脚本/来源文档更新路径，清单及许可索引见[DownloadedAudioOrganization](DownloadedAudioOrganization.md)。
- 独立UE读回验证通过：18个磁盘SoundWave，旧目录及旧硬/软引用为空，无残留重定向器；全部时长与迁移前导出WAV SHA256相同。来源许可记录保留。证据Saved/DownloadedAudioOrganization/validation.json，备份同目录Backup-*；迁移映射保存在Docs/DownloadedAudioOrganization.json。
- 导出器会生成临时SoundWave对象，初次目录迁移误包含的临时对象已通过UE删除，确认无引用后清理其未跟踪磁盘残留；最终18个资产计数已复核。迁移脚本已改为先审计、另一进程迁移，避免导出临时对象混入。导出期间存在原审计阶段即有的WAV data chunk解析错误日志，最终18份导出文件均可读取且前后哈希相同；不能称命令行日志零错误。
- 有音频PIE使用现有攻击模式测试普通/保证暴击两例通过，均真实命中并派发新路径SW_EpicSpellImpact，挥剑与剑气释放同步、模式切换静默通过。证据Saved/DownloadedAudioPIE/pie.json和Saved/DownloadedAudioPIE.log。旧quick-cast测试不适用于当前技能1攻击模式，最终使用攻击模式测试重跑。
- 检查了Python语法、更新JSON、文档链接、文本diff、18资产LFS和Git状态；未改C++，未构建或运行全套自动化。未做所有技能逐项PIE、人工试听、多人或打包验证。

## 2026-11-22 剑命中按敌人材质分流，移除慢挥动声

- 普通剑Hit按受击Surface选择BattleSoundLibrary的Flesh/Flesh、Metal/Metal、Wood/Wood原始五变体；单手剑/双手剑/刺剑各有三种材质及Default血肉回退，共12行。BP_Enemy_Melee_01机器人AudioComponent.HitSurface=Metal。音量1.1、Pitch 0.98～1.02和已有触发/衰减保持；不修改供应商音频。配置入口与优先序见[AudioRefinement](AudioRefinement.md)。
- Player.Greystone / AttackSwing移除swordswing_slow，仅保留swordswing_fast_02；技能1StrikeSound及SkillHit、Critical不改。相关重建脚本同步；最终执行configure_sword_metal_hit.py恢复本轮材质选择。
- UE5.8.2保存并由独立编辑器读回验证12行及玩家挥动列表。smoke_sword_surface_audio.py与verify_sword_surface_audio.py通过：机器人Metal、临时Flesh、临时Wood、Default回退各6次实际伤害/命中音；观察到5/4/4/4个命中变体，无连续重复。24次玩家挥动均为fast_02。证据Saved/SwordSurfaceAudio/pie.json、validation.json、Saved/SwordSurfaceAudioPIE.log；配置备份/原音时长见Saved/SwordMetalHit/configuration.json。
- 首轮测试遇到HitSurface禁止实例编辑及未导出的生成API，已改用已有测试生成函数和不保存的CDO材质配置，结束恢复CDO。上述通过结果来自修正后的完整重跑。脚本语法、diff检查、资产LFS与Git状态已检查；未做人工试听、多人/打包、物理材质HitResult分支或全套自动化；无C++修改，未重新构建。

## 2026-11-18 技能1恢复原始命中音（最新覆盖）

- 用户最终要求保留原有音频未处理版。已通过UE5.8.2把SkillHit/BreachSlash恢复为SW_EpicSpellImpact，完整2.112秒，音量仍0.42；不再引用短尾副本。源资产保存前后SHA256一致，未修改原始波形；挥剑fast_01及其他音效参数不改。重建入口与来源见[爆炸音效](EpicSpellImpact.md)。
- 独立编辑器读取磁盘并运行有音频PIE：普通命中与保证暴击两用例通过，两次命中各派发一次原版SkillHit，暴击另有MagicalCritical；模式切换静默、挥剑/投射物同步、实际伤害检查通过。证据Saved/Skill1OriginalImpact/restore.json、pie.json及Saved/Skill1OriginalImpactPIE.log。
- 未做本轮人工试听、多人或打包验证；未改C++，未重新构建或运行全套自动化。下方短尾记录为历史，不代表当前配置。

## 2026-11-18 技能1命中后的异常尾音（历史）

- 用户试听导出的爆炸原音后确认异常尾音位于EpicSpellImpact自身后段，纠正此前“fast_01挥剑拖尾”的错误归因。普通/暴击PIE追踪及动画Notify审计排除了再次触发挥动事件与飞行声未停止；证据Saved/Skill1Tail。
- 技能1命中行改用SW_SwordWave_ImpactShort：保留爆炸前0.55秒，末尾0.18秒淡出，前0.37秒PCM逐字节不变，末帧为零。原音和许可保留，挥剑、飞行、语音、暴击提示不改。配置/重建说明见[爆炸音效](EpicSpellImpact.md)。
- 当前有音频PIE普通/保证暴击两用例通过，日志分别仅派发一次短尾SkillHit，无原版爆炸；暴击仍派发MagicalCritical。原挥剑与投射物释放同步、实际伤害、切换模式静默通过。证据Saved/Skill1ImpactShort/pie.json与Skill1ImpactShortPIE.log。
- 已验证新资产UE保存/独立读回、WAV长度/淡出、脚本语法、LFS属性和Git状态。无C++改动，未重新构建或跑全套自动化；最终短尾听感、多人、打包未验证。原音异常来源已由用户试听确认。

## 2026-11-18 技能1接入 fast_01 挥剑声

- DA_BreachSlash.StrikeSound 从SW_WaveRelease改为swordswing_fast_01，随实际挥剑/剑气释放播放；普攻仍排除此变体。其他音频和玩法字段通过修改前后快照核对保持一致，配置源见[斩切波](SlashWave.md)。
- 独立进程读回并进行有音频PIE：声音和剑气首次出现均为施放后0.60056秒（理论0.59375秒），同帧采样；蒙太奇位置0.18011秒，贴近既有StrikeTime=0.175秒。真实命中生效，模式切换无声音，0.1秒前摇取消无声音/剑气，两用例通过。证据Saved/Skill1Swing/pie.json及Skill1SwingPIE.log。
- 编辑器保存、Git状态/LFS属性和脚本语法已检查。没有C++修改，未重新构建或重跑全套自动化；未做人工试听、多人/打包验证。截图捕获到编辑器视口而非角色画面，不作为视觉验收证据；同步结论来自实际动画位置及AudioComponent/投射物采样。

## 2026-11-18 移除偏高挥动声变体

- 玩家AttackSwing移除swordswing_fast_01，仅保留fast_02与slow；原声音资产未删，音量、Pitch和衰减未改，重建配置脚本同步。依据与配置见[音频修正](AudioRefinement.md)。
- 当前最小音频PIE通过：5次挥动只派发剩余两种素材，无连续重复、无fast_01；同时观察到4次真实剑命中。Saved/AttackSwing/pie.json、validation.json、Saved/AttackSwingPIE.log现为本轮记录，上一轮三组结果以上述历史记录为准。
- 已检查编辑器保存、运行日志和Git状态。本轮未重新运行完整音频自动化、装备三组测试或C++构建；未做人工试听、多人、打包验证。

## 2026-11-18 普攻挥动声与装备后音色差异

- 玩家普攻接回现有 fast_01、fast_02、slow 三种剑风，保留随机不连续重复；衰减改为适合俯视的 ATT_DamageImpact。配置与原因见 [音频修正](AudioRefinement.md)。
- UE确认直剑、晨星锤及两个旧随机测试剑的 WeaponType 缺失；装备后 Unknown 覆盖角色单手剑默认值，导致剑命中声消失。四个资产已通过UE修正并备份；独立进程回读359个带Weapon定义，Unknown由4降为0。
- 修复后有音频设备的PIE三组通过：空主手、直剑、晨星锤各10次真实攻击，三组均派发10次挥动且覆盖全部3变体、无连续重复；空主手/直剑各10次剑击，晨星锤0次剑击，真实伤害均生效。证据 Saved/AttackSwing/pie.json、validation.json、Saved/AttackSwingPIE.log。
- 现有 Umbra.Audio 自动化6/6通过；日志包含引擎启动自测Condition failed及既有资产警告，不声称零错误。LFS属性已检查。只改资产/配置脚本/文档，没有修改C++，未重新构建。
- 未验证：人工听感、玩家真实背包操作、多人及打包。非剑武器专属命中音仍未配置，挥动仍共用角色音色。早期PIE脚本Guid调用及随机装备旧接口不适配已修正，不将那些失败运行计入通过结果。

## 2026-11-16 Battle Sound Library导入

- Unity包内4145个WAV通过编辑器导入 Content/Asset/BattleSoundLibrary，全部SoundWave重新加载和实际源数据时长检查通过；源包2975个文件的长度声明异常已记录。未绑定正式技能或逐条试听，详见 [导入记录](BattleSoundImport.md)。

## 2026-11-16 Stylized Slashes Vol.1导入

- 155个资源迁入 Content/Asset/StylizedSlashesVol1，含34个Niagara系统与5张地图。全部加载成功，缺失硬依赖0；1条源包缺失软引用和验证边界见 [导入记录](StylizedSlashesImport.md)。未替换正式技能，未做PIE或打包验证。

## 2026-11-16 Slash Trail Elemental导入

- 334个兼容资源迁入 Content/Asset/SlashTrailElemental，包含27个Niagara系统。全部加载成功，缺失硬依赖0；旧Rig跳过及源包缺失软引用说明见 [导入记录](SlashElementalImport.md)。未替换正式技能，未做PIE、画面或打包验证。

## 2026-11-16 AOE与野蛮人VFX导入

- 两个资源包迁入 Content/Asset，共630个实际资源，未替换正式技能。来源、演示地图及验证边界见 [导入记录](AoeBarbarianImport.md)。

## 2026-11-16 特效目录整理

- 四个已导入VFX包统一迁入 Content/Asset，更新技能和脚本引用；未来第三方资产默认使用 Asset。具体路径、证据和验证边界见 [特效资产目录整理](VFXAssetOrganization.md)。

## 2026-11-15 剑光标与地面点击反馈

- 已完成：敌人悬停使用现有Classic RPG UI剑贴图；移开/菜单/技能瞄准恢复默认光标。地面短按接受移动指令时播放官方UE5.8 Top Down箭头点击Niagara，连续点击替换旧实例、结束清理；资源引用和大小/缩放保存于正式Controller BP。[配置、来源与验证步骤](PointerFeedback.md)。
- 本轮验证：UE5.8.2 `UmbraEditor Win64 Development`编译成功；编辑器迁移4项模板资源、保存并在独立PIE回读Controller配置成功；导出并查看剑贴图；`Umbra.Combat.Maintenance`通过（1项，带既有动画除零/高速Montage上限/测试世界无导航告警，0失败）。报告`Saved/PointerFeedback/Automation/index.json`。
- 带渲染`L_Prototype` PIE检查8项通过：真实敌人、已保存贴图、敌人悬停剑状态、地面恢复默认、有效点击仅1个活动Niagara、短效清理、角色移动、菜单默认光标。`Scripts/smoke_pointer_feedback.py`、`Saved/PointerFeedback/pie.json`及`pie.log`为本轮证据。Python验证脚本的属性访问问题已修复，最终运行通过。
- 验证边界：离屏`Shot`截图取到了编辑器视口，未作为箭头动画/剑光标在实际游戏画面的视觉验收；未做实体鼠标操作、连续点击/长按/攻击排队/技能瞄准交互的人工复验、多人、Cook或打包验证。代码检查与Git LFS属性检查通过，未提交或推送。
- 构建顺带修正已有`UmbraAbilitySystemComponent.cpp`的对应头文件首位include顺序；不改技能逻辑。保留工作区其他技能/VFX改动。

## 2026-11-12 可控制Manny与原生冲击弹实验场

- 已保存`/Game/SkillLab/Maps/L_MannySkillLab`，地图级GameMode绑定独立BP_MannyLab/PlayerState；WASD/方向键移动、鼠标方向+数字5释放第一格技能，三个静止Quinn靶子和阻挡墙供PIE操作。新增原生动画实例提供移动状态，编辑器创建可编辑ABP的待机/跑步混合及全身Slot，原生MM_ChargedAttack制作Montage。正式Greystone、项目默认GameMode及辉石魔砾配置未替换。入口与参数见[路线图](SkillImportRoadmap.md)。
- DA_MannyArcBolt连接四阶段Niagara：右手施法、0.55秒释放、飞行、命中；7资源、1.8秒冷却、24点Cold伤害沿用GAS。实验PlayerState资源回复10/秒，伤害无暴击/AP系数；当前使用引擎测试模板，无配置音效，是可玩技术样本，非最终法术动作/特效美术。
- 本轮UE5.8.2 UmbraEditor Win64 Development构建成功，Rider工程文件刷新成功，Umbra.Skills六项Automation成功（`NativeBaseline/PlayableAutomation/index.json`）。最终带渲染PIE通过真实Enhanced Input注入移动与技能：移动约276.5cm、回到待机、头脚垂直差151.9cm；六条命中/撞墙/前后取消/空放/资源不足路径成功，观察实际Montage、施法Niagara、飞行启停、一次24伤害/一次7费用与短效清理。报告`Saved/SkillImport/NativeBaseline/manny-pie.json`。
- 独立编辑器回读地图、角色/动画/技能引用、三个靶子、WASD/数字5映射与正式资产隔离成功（`manny-audit.json`）。慢速带渲染PIE及三阶段截图通过（`manny-visual.json`、`manny-*.png`）；发现并修正Python位置式Rotator参数造成的初始朝向问题，新增明确Pitch/Yaw/Roll与站立高度检查，已查看修正后角色和施法画面。
- 未进行实体键盘/鼠标人工操作、完整动作美术验收、多人、Cook或性能压测；无NavMesh场景的左键寻路不在验收范围。存在历史启动Condition failed，不声明整份日志零错误。相关资产LFS属性与文本空白检查通过；未提交/推送，保留其他工作区改动。

## 2026-11-12 UE原生角色与Niagara工程基准（前一阶段）

- 用户选择Manny／Quinn兼容角色、免费素材优先。通过匹配UE5.8.2编辑器导入128份Characters模板资产（97段动画序列，不是97段施法动作），建立隔离检查地图和两份引擎Niagara测试系统。来源、分工、入口及后续八类样本见 [路线图](SkillImportRoadmap.md)。用户报告Niagara Examples Pack与5.8兼容提示，该外部包尚未导入/验证，改为可选项。
- C++增加施法/释放/飞行/命中四阶段Niagara配置，禁止同阶段与Cascade双配；沿用GAS伤害/资源/冷却，补齐取消、命中和结束清理。释放与命中资产必须自行有限结束；不自动判定任意Niagara图的生命周期。
- 本轮UmbraEditor Win64 Development构建成功；Umbra.Skills六项Automation成功。带渲染PIE在Niagara测试配置与原有正式配置下各六条路径成功：命中、墙阻挡、释放前/后取消、空放、资源不足。Niagara另采样飞行启停、施法组件清理和短效系统8秒内结束；测试通过真实Enhanced Input注入，不是实体键盘操作。报告分别为 `Saved/SkillImport/NativeBaseline/niagara-pie.json` 与 `Saved/SkillImport/GlintstonePebble/skill-pie.json`。
- 独立编辑器回读确认两个人体共享骨架/所需骨骼存在、十段原生动作结构有效；渲染三组姿态截图，已查看蓄力姿态的双角色正面斜视截图。这是基础结构与静帧检查，未验收完整动作自然度。回读确认正式Player仍为Greystone，辉石魔砾四个新增Niagara引用均为空，临时测试未保存到正式定义。
- 尚未制作正式Manny玩家动画蓝图、施法动作库、八个完整技能或最终美术；未完成法环FXR复现。未验证多人、Cook、性能预算或原版逐帧对比。日志仍有既有启动Condition failed，不声明全日志零错误。新资产LFS属性通过；保留原脏工作区，未提交推送。

## 2026-11-07 辉石魔砾FXR审计（完整视觉与姿态修复未完成）

- 固定官方@cccode/fxr32.1.3，解析510010/523000–3及嵌套430/440；七份语义往返比较通过，源资源依赖齐全，报告 `Saved/SkillImport/GlintstonePebble/FxrAudit/manifest.json`。法阵位于510010，两层引用s60130纹章；430/440为风场。飞行19节点配置、施法17、命中11，不等价于之前的少量Cascade发射器。
- 源523001仅有声音而无appearance，已通过UE编辑器移除DA的自制释放闪光并保留原声；bootstrap同步修正。其他旧视觉仍待替换，未把审计结果冒充已还原特效。UE原生材质/渲染基元映射、TAE37/行为切换、法杖挂点、多帧原版对照尚未验收。
- 独立UE动作诊断完成，保存参考姿态offset及源/目标七个时间点变换。旧测试只检查高度/时长，不覆盖歪头或左右协调；当前未修复姿态，也未新增法阵。详细证据、局限和UE原生素材发展路线见 [导入记录](GlintstonePebbleImport.md)。
- 提取器.NET构建与补提取通过；FXR语义检查通过；实际编辑器资产保存/回读通过；UmbraEditor Win64 Development构建检查通过（0编译动作，`fxr-audit-build.log`）；本轮带渲染和音频的六路径PIE通过（`fxr-verified-pie.log`、`skill-pie.json`）。未重新跑Automation、未进行原版视觉/音频A/B、多人/Cook验证。未删除旧资产、未提交或推送。

## 2026-11-07 辉石魔砾原版三阶段音效

- 从本机游戏 `sd/sd.bdt` 的 `/enus/cs_main.bnk` 提取原媒体；FXR action75 → Wwise事件/容器 → WEM对应已核实。发射524617251、飞行1040010023、命中82601330/164447618/123415567。正式DA已换原声，移除合成施法音；旧合成资产保留但不被技能引用。
- 飞行音按原44100Hz的[0,18687)采样区间循环，AudioComponent附着弹体，命中停止，EndPlay停止。命中Cue接三种原变体；事件默认音量保留，UE空间衰减/随机袋/混音属于适配，未移植原Wwise全部RTPC及环境总线。
- 本轮UE5.8.2 Win64 Development构建通过；Umbra.Skills五项Automation全部通过，新增PebbleOriginalAudio验证来源、循环、音量、三变体。带音频PIE六路径全部通过，观察到飞行播放及命中停止。报告 `Saved/SkillImport/GlintstonePebble/OriginalAudioAutomation/index.json`、`skill-pie.json`、`OriginalAudio/configuration.json`。常规生命周期测试关闭耗时截图，避免短飞行阶段被截图卡帧跳过。
- 未做人工试听、原游戏同步A/B、多人/Cook/全套Automation。本轮没有修复VFX保真：现有Cascade仅复用两张原贴图，其发射器、曲线、时序是人工搭建，不能称原FXR复现。细节见 [导入记录](GlintstonePebbleImport.md)。未提交/推送，保留其他工作区变更。

## 2026-11-06 辉石魔砾可释放适配版（历史记录，音效已被上文替换）

- 已接入第七技能格/数字5，鼠标方向施法；7资源，0.35秒释放，1.8秒冷却（服从既有全局开关）。原动画V4制作正式Montage，原图标与两张原DDS贴图导入，重建施法/释放/飞行/命中Cascade，自制三段声音。不是FXR无损导入或原声还原，保留当前武器、无新增法杖要求；参数、来源及差异见 [完整记录](GlintstonePebbleImport.md)。
- C++新增服务器单次命中投射物，扫掠阻挡、有限追踪、寿命清理；伤害走既有GAS ExplicitChannels（Cold 24＋0.7 AP）。沿用既有技能执行器与UI状态，不新增独立伤害计算或技能系统。
- UE5.8.2 UmbraEditor Win64 Development构建通过；Umbra.Skills四项Automation通过。真实Enhanced Input注入的6条PIE路径通过：命中、墙阻挡、释放前取消、释放后取消、空放、资源不足；正常命中仅一次24伤害，消耗7且不重复扣费，冷却/状态/粒子/弹体清理通过。慢速视觉PIE另通过，已查看飞行拖尾、命中闪光及第七格HUD截图。
- 未测试实体键盘、人工声音试听、多人/丢包、移动目标追踪、Cook或全套Automation；原版视觉/音频保真未验收。启动日志仍有既有Condition failed，不声明整份日志零错误。新资产LFS已确认，测试地图未保存，未提交推送。

## 2026-11-06 辉石魔砾首段动画导入与重定向

- UE 5.8.2 已保存候选 a401_045010（1.5秒）及 Greystone 重定向输出；当前候选为 `/Game/Skills/Staging/GlintstonePebble/SourceV4`、`RetargetV4`。使用厘米数据和动画首帧参考姿态解决早期倍率/整体翻转，20条重定向链。源 c0000 FLVER 无网格，诊断代理不是角色美术。脚本、旧候选状态与后续步骤见 [导入记录](GlintstonePebbleImport.md)。
- 源/目标骨架、时长、动作变化及四采样时刻的站立高度检查通过；独立带渲染PIE四样本/四截图通过，已查看整体站立、抬手和收手变化。保留现有剑盾；法杖对位、手指、脚底贴地及原游戏逐帧一致性未验收，不能称辉石魔砾已完整复现。
- 未接入正式技能/地图/角色配置，没有本任务C++改动或构建/Automation；尚未实现释放事件、投射物、Niagara、原声音，未测伤害、多人或Cook。资产通过编辑器生成，LFS属性已检查，原工作区变更保留，未提交或推送。

## 2026-11-06 辉石魔砾源资源提取与动画转换

- 用户选择辉石魔砾并补齐 sfx/sound 导出。已读取实际源包，提取150骨玩家骨架、a401事件、a9x包内12段候选动作及 compendium、5组 FXR/资源表、25贴图与3模型；缺少的 s00002_m 从 DLC02 公共包补齐。脚本、来源、报告和下一步见 [辉石魔砾导入记录](GlintstonePebbleImport.md)。
- 隔离使用官方 Soulstruct 3.2.1 与 Blender 5.2.3，12段动作转换到原骨架 FBX；逐帧矩阵检查通过，独立进程重导12份FBX的骨数/Action/时长检查通过。尚未做源动作视觉比较或 UE 重定向，不能称技能已复现。
- TAE bank37 尚缺适配模板，事件保留原始数据；实际音频主体仍在独立 sd 档案中，sound 目录的7个文件不足以证明音效已齐备。未执行 UE 构建、Automation、导入、PIE、试听、多人或Cook，未修改Content及玩法。原有工作区变更保留。

## 2026-11-06 技能导入、自定义与变异规划

- 新增 [技能导入路线图](SkillImportRoadmap.md)：单个法环参考投射物技能盘点与复现 → 动画/逻辑/表现解耦 → 原创“幽焰裂矢” → 多弹、穿透、墙反射及敌间跳弹组合。明确清单管线、强化来源/覆盖顺序、服务器权威、去重、取消清理和分阶段验收。
- 状态为规划，下一步从 M0 单技能源资源与依赖盘点开始。现有图标导入不代表动画/VFX/SFX已经可用；原始技能资源与转换工具未核实，资产内部待编辑器确认。
- 本轮对照源码与现有文档，检查文档链接/空白；没有编译、Automation、导入、PIE、试听、多人或 Cook。未修改 C++ 或 Content，保留已有工作区改动。

## 2026-11-06 法环图标导入与技能UI接入

- 检查本地战技联系表和两张原PNG，选择08314近身剑姿给Q横扫、08309宽挥斩轨迹给E广域横扫。UE编辑器导入为 `/Game/UI/Icons/EldenRing/T_Skill_Sweep_ER08314`、`T_Skill_WideSweep_ER08309`，1024×1024，UI/EditorIcon/sRGB/NoMipmaps/NeverStream。来源、SHA256、选择依据与未核实的版本/许可见 [HUD图标说明](SkillHUDLayout.md)。
- 替换DA_Sweep/DA_WideSweep.Icon及技能栏前两格、技能格默认Designer PreviewIcon。编辑前后布局参数比较通过，技能半径/角度/伤害/费用/冷却/动画/VFX快照一致。经验条、血蓝条、两侧框和其他资产未写入；原PNG未修改。工具为Scripts/import_skill_icons_er.py，报告Saved/SkillHUD/er-icon-import.json。
- 独立编辑器重新加载后，数据定义、WBP预览引用和纹理设置回读通过。带渲染PIE确认Q/E实际材质IconTexture分别引用两张新纹理；真实ASC横扫激活、资源100→85、目标10000→9985、冷却文本出现与结束隐藏通过（er-icons-pie.json）。已查看ScreenShot00022/00023.png，图标在既有边框内，冷却与经验条正常显示。
- 本轮只改资产引用、导入与报告脚本、文档，无C++改动，因此未重编译C++或运行全套Automation。技能通过ASC测试，未重新执行实体键盘Q/E输入；未验证多人或Cook。导入命令let零错误、两条既有Python命名告警；新uasset的LFS属性和文本空白检查通过，未提交推送。

## 2026-11-06 紫色经验条显示占位

- 新增普通UserWidget `WBP_PlayerExperienceBar`，复制现有资源条的控件树和进度条子WBP；高度14、无数值文字，材质使用Violet的项目子实例 `MI_ExperienceBar_Preview`，固定50%填充。放在蓝条下方，Vitals容器高80→84；保留用户最新1332总宽、800中列宽及201.33中列高度、两侧框、技能栏与原条Slot配置。没有经验/等级/GAS绑定。配置入口见 [HUD布局](SkillHUDLayout.md)。
- UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/SkillHUD/experience-build.log）。创建与回读完成（experience-created.json），事件图只有未连接的默认事件。最初材质设置的断言依赖UE5.8.2始终返回false的setter，已改为实际参数回读验证；最终保存成功。
- 带渲染PIE脚本通过：唯一经验条实例、位置层级正确、实际动态材质Value持续0.5、ValueText折叠（experience-pie.json）。已查看ScreenShot00021.png：紫色细条位于蓝条下方，半满显示，两侧框及现有布局保留。没有执行技能按键、经验增减、升级、多人或Cook测试，也未运行全套Automation。日志启动阶段存在LogAutomationTest Condition failed信息（脚本执行前），不宣称整份日志零错误；经验条脚本及运行阶段没有发现新增蓝图报错。
- 新增uasset的LFS属性已确认，未提交或推送。修改仅涉及经验条相关资产、HUD挂载、编辑器创建工具、脚本和文档。

## 2026-11-05 ActionbarDemo 技能格与键位

- 检查样品W_Window_ActionbarDemo / W_Window_Actionbar / W_Actionbar_Item_Slot实际层级与画刷，技能格使用fg4_slotBrown，键位底框fg4_slotTooltip1；沿用现有同系列石纹连续背景。WBP_SkillBar左对齐，子格间距0；WBP_SkillSlot布局宽64、画框宽72，以透明边重叠实现可见边缘贴合，Q/E位于图框下方。保留现有图标、成本、冷却及用户此前移除的名称/状态控件。
- UE5.8.2编辑器保存成功；带渲染PIE通过ASC激活横扫、单次命中、资源扣15、冷却文字显示及结束隐藏（Saved/SkillHUD/pie.json）。截图ScreenShot00015.png已查看，框从左紧密排列、键位底框可见。离屏几何返回零、未做运行时坐标断言；本轮未验证按键输入、多人、打包或声音。未修改C++，未提交推送。

## 2026-11-05 Fantasy GUI 4 技能栏风格

- 按用户参考图通过UE编辑器将WBP_SkillBar的连续框改为 fantasy_gui_4/textures/borders/fg4_borders_stone，Box画刷Margin 0.04；WBP_SkillSlot的底框改为 fantasy_gui_4/textures/quality/fg4_slotGreyLight，原Img_Frame折叠避免遮挡图标。保留血条上方原位置、两技能格、图标、按键与GAS冷却连接。素材和人工调整入口见 [连续框技能栏](SkillHUDLayout.md)。
- UE5.8.2保存成功，数据记录Saved/SkillHUD/fantasy-style.json。带渲染PIE验证单个嵌入栏、一次横扫与冷却文字出现/结束隐藏，资源100→85、目标生命10000→9985；通过ASC接口激活，不是键盘输入。已人工查看Saved/Screenshots/WindowsEditor/ScreenShot00011.png：石纹连续底框、方形技能框和冷却可见。离屏缓存几何仍为零，未做坐标断言；未验证多人、Cook或声音。仅编辑WBP画刷及文档，没有新增C++编译需求。

## 2026-11-05 连续框技能栏与本地图标盘点

- 用户要求由我们先制作UI再自行修正：UE编辑器保存WBP_PlayerHUDGroup、WBP_SkillBar、WBP_SkillSlot与控制器配置。连续skill_bar现有纹理作为500×112整框，两个92×96技能格居中在框内；嵌于原500宽生命/资源条列上方，独立SkillBarClass清空。现有头像、生命条、资源条、右侧属性面板及其内部布局保留。结构、参数、人工调整入口见 [连续框技能栏](SkillHUDLayout.md)。
- 本地只读盘点173张6000段魔法/祷告与91张8300–8499动作候选；08309为横挥候选，08303更接近旋转斩；Goods CSV+中文文本可核实6000辉石魔砾、6014辉石弯弧、6050卡利亚大剑、6052卡利亚贯刺。缺少Gem/SwordArts参数表，动作图标不猜正式名称；源版本与许可未核实。没有导入或切换法环图标，继续使用现有warrior_12/48。来源、SHA256及联系表见Saved/SkillHUD。
- 本轮UE5.8.2 UmbraEditor Win64 Development构建通过；编辑器回读确认完整树与独立挂载关闭（Saved/SkillHUD/configuration.json）。首次保存出现新增控件缺少GUID的编辑器ensure，已补注册并重编译重保存，最终migration-final.log无该错误。两项Umbra.Skills自动化通过（Saved/SkillHUD/Automation/index.json）。
- 带渲染PIE通过单实例、所属玩家、ASC真实激活、资源100→85、目标10000→9985、真实冷却数字出现并结束隐藏（Saved/SkillHUD/pie.json）。截图ScreenShot00009.png已人工查看：连续框位于血条上方，两格在框内，显示3.3秒冷却。离屏CachedGeometry返回零值，未通过程序化坐标断言；实际对齐以截图观察及Designer配置为准。本轮通过ASC接口激活，不冒充键盘验证；此前键盘测试见上一条记录。未验证多人、Cook打包和声音听感。
- 保留现有图标及相关项目改动，未提交或推送；用户可按指南调整位置、框体和图标。

## 2026-11-05 横扫技能管线与技能栏接口

- 用户最终明确：WBP配置/接线由用户完成，视觉以用户HUD为准。已提供 [完整手工接线指南](SkillBarBlueprintGuide.md)：HUD → WBP_SkillBar → WBP_SkillIcon，自定义控件名、OnSkillViewUpdated各引脚、冷却遮罩/数字/状态、输入和排错。未替用户创建新命名WBP_SkillIcon或完成其最终HUD。此前演示WBP_SkillSlot/WBP_SkillBar保留；用户接入HUD前需把BP_UmbraPlayerController.SkillBarClass清空，防止独立演示栏重复挂载。
- 新增UUmbraSweepDefinition和一个UUmbraSweepAbility模板。DA_Sweep/DA_WideSweep共享独立AM_Sweep；Q/E，消耗15/25，冷却4/6秒，250cm/120°与350cm/170°，武器通道倍率1.5/1.0。服务器GAS扣费/冷却与现有伤害链、单次扇形/高度/遮挡、动作完成/移动与死亡眩晕中断；未接法环技能资产。
- Greystone动画和Cascade资产通过编辑器加载确认，同骨架PrimaryB序列1.4秒；技能Montage从PrimaryB_Montage复制并去除原Notify。初期独立AnimationEditor打开曾触发访问冲突，后续使用PIE观察角色动作。现有warrior_12/48与ClassicUI灰框用于演示，不更改第三方原资产。
- UUmbraSkillSlotWidget提供ReadViewState/OnSkillViewUpdated，每0.05秒读取当前玩家ASC真实Active GE冷却，没有UI独立倒计时。可选BindWidgetOptional自动表现与用户自定义蓝图表现两种接法详见指南；新增UmbraEditorTools仅供编辑器创建演示资产/临时测试，不属于游戏运行模块。
- 本轮UE5.8.2 UmbraEditor Win64 Development最终构建成功（Saved/SkillPrototype/build-final.log）；项目文件已刷新。实际PIE发现SetPositionInViewport重置Anchor，已修正顺序并再次构建。Independent readback通过：Q/E唯一正确映射、技能定义费用/冷却/icon、角色输入引用和已保存WBP层级；Saved/SkillPrototype/readback.json。5.8读取DefaultKeyMappings而非弃用Mappings，FKey使用自定义token导入，已修正配置脚本并通过回读。
- 自动化：Umbra.Combat.Maintenance、Umbra.Damage.EntryCompatibility、Umbra.Damage.TypedChannels在本轮automation.log中通过；初次CooldownView测试错误尝试实例化abstract控制器导致测试崩溃，修为普通APlayerController后，Umbra.Skills.CooldownView和SweepSector重跑2/2无警告通过（Saved/SkillPrototype/SkillRetest/index.json）。这是本轮执行结果，非引用历史通过。
- 实际键盘PIE记录：首个Q资源100→85、目标生命10000→9985；首个E资源85→60、生命9985→9975，每次Start后约0.4秒各一次Strike且targets=1。真实控件读回冷却3.9、3.8…及另一格约6秒递减；观察到演示栏在现有生命/资源条上方。保存Saved/SkillPrototype/keyboard-first-pass.json与keyboard-first-pass.log。随后还有额外空挥测试，不能把最终资源5当作第一次施放成本。首两次冷却结束/动作非Active状态在连续记录中可见。
- 截图HighresScreenshot00001/00002包含动作场景但不包含UMG，不能作为冷却UI视觉截图。已经查看初始技能栏画面，冷却文字通过真实控件读回；连续特效表现/声音听感、多人、Cook打包和用户最终手工接线的HUD未验收。用户提出自行接WBP后停止代改UI；配置脚本已移除UI创建与控制器挂载写入，该脚本调整后未再执行资产写入。
- 免费icon推荐已核对CraftPix两款官方页面/Freebie许可与Game-icons的CC BY页面，见指南；未下载导入。文本空白与新资产LFS属性检查通过，未提交或推送，保留其他已有改动。

## 2026-11-04 左侧防具与右侧四遗物栏

- 按用户新要求直接修正WBP_Equipment布局：左侧头/胸/手/腿，右侧护符/护符/戒指/戒指，主副手仍在两列底部。通过UE重排现有VerticalBox子控件，保留名称/引用和原有间距；SlotType及空栏背景逐格核对。新要求覆盖此前保留用户自行排版的安排。规则与脚本见 [四遗物栏与布局](RelicSlots.md)。
- Accessory类别统一显示为“遗物”，运行时GetAllowedEquipmentSlots/CanEquipInSlot允许全部四个右侧栏；服务器装备、背包指定格/空位选择、Tooltip和词条槽位过滤同步。116件护符及导入配方同步四栏。类别以外的装备仍用原AllowedSlots；同实例不能占多格，品质、词条、等级要求和堆叠规则不变。
- 本轮UE5.8.2 UmbraEditor Win64 Development构建通过。通过UE保存WBP与116件定义，独立回读布局/背景/116件配置通过，Saved/RelicSlots/configuration.json与readback.json；完整135件导入readback零保存通过，Saved/RelicSlotsImportReadback.log。
- 本轮27项自动化全部通过（24无警告、3带警告），包括Equipment、UI.Equipment、Inventory、UI.Inventory、Items.Generation、Items.Tooltip.Classification；新增FourRelicSlots验证旧护符/戒指配置均映射四格、四件同时装备及防具/武器槽拒绝，NativeAccessoryAssets逐件覆盖四栏。报告Saved/RelicSlots/Automation/index.json、日志RelicSlotsAutomation.log。
- 真实PIE通过：加载保存布局、核对两列子控件顺序和实际空栏画刷；四件敌人掉落护符经背包UI分别装备四个遗物栏，目标Tooltip有效且类型为遗物；四件同时生效，全部卸下保持实例快照。报告Saved/RelicSlots/pie.json，最终日志Saved/RelicSlotsPIE-final.log。已查看穿戴截图ScreenShot00003.png及布局稳定后的空栏截图ScreenShot00006.png（均在Saved/Screenshots/WindowsEditor），确认左侧头胸手腿、右侧双护符双戒指。
- Python语法、文本diff空白和资产LFS属性检查通过。首次配置脚本调用模板运行时视觉事件产生未构建HighlightFrame警告，后改为直接设置编辑器属性避免后续重跑触发；真实PIE未见此绑定问题。保留既有启动Condition failed、Paragon输入/动画及导航告警；未验证多人、声音、Cook打包。未提交或推送，保留已有改动。

## 2026-11-04 锻造石同种同品质堆叠

- 19种原生锻造石启用显式bStackableMaterial，服务器按物品定义+实例品质合并；不同种/品质分格。Quantity默认1，随实例记录和OwnerOnly背包快照保留；满包先尝试合并，合并退休源GUID以拒绝重复提交。拖动整堆保留数量，拖入兼容堆合并，其他格继续交换。规则、int32上限、配置与接口边界见 [锻造石堆叠](SmithingStoneStacks.md)。
- WBP_InventorySlot使用已有StackCountText显示数量，包括单件1；空格/非堆叠物品清空隐藏。仅C++投影实例数量，无蓝图合并逻辑。通过UE5.8.2保存19件定义及配方/说明迁移，更新可重复导入脚本；完整135件独立readback通过且零保存，Saved/SmithingStacks/migration.json、Saved/SmithingStacksReadback.log。
- 本轮UmbraEditor Win64 Development最终编译通过。18项相关自动化最终全部通过：首轮17通过（15无警告、2带警告），RequestProtocol因旧测试用1级角色装备10级物品失败；仅补齐该测试的CharacterLevel前置条件并重新编译，单独重跑1/1通过，不改变生产等级规则。报告Saved/SmithingStacks/Automation/index.json及ProtocolRetest/index.json。覆盖Inventory/Inventory UI、Generation、Presentation；新增SmithingStacks含满包合并、类别/品质隔离、不同等级合并、重复GUID、移除返回、移动合并/交换、溢出拒绝、记录恢复及真实WBP数量显示/清理。
- 真实PIE最终通过：实际敌人生成4颗测试石头，经拾取成为3格（2+1+1）；已打开菜单即时显示数量；整堆移动后数量2保留、源格数字清除，正常EndPIE。Saved/SmithingStacks/pie.json与SmithingStacksPIE-final.log；首轮玩法检查已通过，仅截图接口名错误，修正后完整重跑成功。离屏渲染截图Saved/Screenshots/WindowsEditor/ScreenShot00001.png已查看，当前可见的单件数量显示；数量2移动到第90格，文字由真实控件读回验证。
- Python语法、文本diff空白、文档链接和uasset LFS属性检查通过。日志保留既有启动Condition failed、Paragon输入/动画等信息；未验证双人网络、声音或Cook打包，也未实现拆堆/消耗/强化/磁盘存档。未提交或推送，保留先前用户改动。

## 2026-11-04 开局额外随机护符与锻造石

- L_Prototype出生点附近新增BP_StartupAmulet和BP_StartupSmithingStone，每次开始各等概率选一件，再沿用SourceRarity品质限制和晋升规则；物品等级1，可拾取。保留原六品质测试装备。配置入口、实例覆盖顺序及开发构建边界见 [开局试玩掉落](NativeAccessoriesImport.md#开局试玩掉落)。
- AUmbraLootTestSpawner新增bRandomSingleItem，默认false，不改变原批量或六品质模式；六品质模式优先。Blueprint和地图由UE5.8.2编辑器保存，脚本configure_native_startup.py可重复配置而不增加重复Actor。记录Saved/NativeStartup/configuration.json。
- 本轮UmbraEditor Win64 Development构建通过；真实两次PIE离屏渲染通过：每次各一件、种子/身份刷新、等级1、品质限制、正确词条数、Niagara激活和拾取快照，原六件仍存在。两次抽到不同护符及锻造石，重复种类本身也属于合法随机结果。报告Saved/NativeStartup/pie.json、日志Saved/NativeStartupPIE-render.log。
- 首轮NullRHI模式的VFX激活断言失败，改用RenderOffscreen后完整重跑通过。检查脚本语法、C++文本diff空白、资产LFS属性；日志仍有既有Paragon/启动警告。未运行完整Automation、多人、Cook打包或人工视觉/声音验收；未提交或推送。

## 2026-11-04 原生护符与锻造石导入

- 用户补齐Accessory/Goods两表后，按本地CSV的iconId精确匹配图标：导入116护符、19种锻造石及135独立图标；39件缺图护符与2件无名占位排除。独立目录NativeAccessoriesV1共280个资产，保留源行、中文文本、原始rarity、源文件/图标哈希及版本未确认信息。流程与调参入口见 [原生护符与锻造石](NativeAccessoriesImport.md)。
- 两类均沿用现有SourceRarity品质限制/晋升规则；护符使用独立复制的公共/防御词条池，可装备Amulet/Amulet2；材料复用品质抽取但无词条、无装备槽、无战斗特效预留文案。共用Engine Sphere缩放0.12作掉落占位。未实现原作护符专属效果、同族互斥、材料堆叠/消耗/强化，未引进其他消耗品或戒指/遗物。
- DA_Loot_Prototype引用原V2的580模板，加135件新物品。分类权重暂设武器32/防具48/护符10/材料10，保留旧武器防具2:3比例，不宣称是法环掉率。通过UE保存BP_Enemy_Melee_01的新默认表；关卡7个同类敌人检查继承新表，无需重存地图，未移动任何UI栏位。
- 本轮UE5.8.2 UmbraEditor Win64 Development构建通过（包含新增测试）。小批量12件导入、全量导入和独立进程135件回读均通过，回读零保存；报告 `Saved/NativeAccessories/import_smoke.json`、`import.json`、`readback.json`，激活记录 `activation.json`。所有二进制由匹配编辑器保存。
- 本轮自动化9/9通过（7无警告、2带警告）：DamageSnapshot、Lifecycle、MaterialRarity、NativeAccessoryAssets、ProductionAssets、ProductionLoot、Rules、SixRarities、StagedEquipment。新增测试覆盖源0..3各1000种子的品质限制/记录恢复、135件各24种子的生成、物品背包Tooltip、双护符槽装备和2000次分类抽取；原V2生成测试同时回归。报告 `Saved/NativeAccessories/Automation/index.json`，日志 `Saved/NativeAccessoriesAutomation.log`。
- 真实单机PIE最终通过：原型敌人/新生成敌人的已保存掉落表引用；两护符和两锻造石经实际死亡掉落/拾取/Tooltip/实例快照检查；双护符同时穿戴再卸下；材料空栏装备拒绝且背包不变；打开/关闭菜单并EndPIE。记录 `Saved/NativeAccessories/pie.json`、`Saved/NativeAccessoriesPIE-final.log`。首轮测试在已占用护符栏请求装备材料，返回SlotOccupied导致断言失败；修正为先测试空栏，未改变生产拒绝规则，重跑通过。
- 检查135张源图联系表、脚本语法、文本diff空白和新增uasset的LFS属性。日志仍含原有Paragon输入轴/动画除零、GameplayCue路径、启动Condition failed等警告/错误文本；测试报告中的警告为无上下文测试World销毁和HTTP探测超时，不声称日志完全干净。PIE使用NullRHI/nosound，未人工验收渲染/声音、多人、Cook打包；未提交或推送，保留原工作区改动。

## 2026-11-04 鞋子栏替换为第二护符栏

- 用户确认保持十栏：Legs 覆盖裤靴，Feet 隐藏停用，新增 Amulet2；保留旧序列化编号，防止旧鞋子自动变成护符。有效槽位检查同步装备、背包转移、Tooltip、防具掉落类型与菜单。
- UE 编辑器已保存 WBP_Equipment 和 WBP_EquipmentSlot，原鞋子控件 SlotType 映射到 Amulet2，使用已有 neck_background 图标；未移动控件或修改布局坐标，最终位置由用户在 Designer 配置。回读十个唯一槽位通过，记录 `Saved/SecondAmulet/assets.json`，迁移日志 `Saved/SecondAmuletMigration.log`。隐藏旧枚举的迁移由编辑器专用桥处理。
- 本轮 UmbraEditor Win64 Development 最终构建通过；10项自动化全部通过（9项无警告、1项带警告），覆盖 RequirementsAndLifecycle 中双护符独立穿脱/同实例拒绝重复占槽/Feet拒绝，以及 FixedAffixesAndDamage、EmptySlotIcons、LiveSnapshot、PageVisibility、PreviewLifecycle、SlotBindings、SlotContract、EquipInteraction、TooltipHover。报告 `Saved/SecondAmulet/Automation/index.json`，日志 `Saved/SecondAmuletAutomation.log`。不是仅引用历史验证。
- 本轮未导入护符、戒指/遗物、消耗品或配置其公共占位模型：本机缺少 EquipParamAccessory.csv 与 EquipParamGoods.csv，用户确认暂无；现有文本不能替代 iconId 映射。外部图标仅核查产品资料，未购买、未逐图验收。素材比较、消耗品优先级与导入边界见 [双护符与素材计划](AccessoriesAndConsumables.md)。
- 真实 L_Prototype PIE 通过：独立进程加载保存后的 WBP，打开角色菜单，回读十个唯一有效槽位及两护符空栏图标，关闭菜单并正常 EndPIE。记录 `Saved/SecondAmulet/pie.json`、`Saved/SecondAmuletPIE.log`。脚本初次两轮因 Python 接口差异失败，修正为 GameplayStatics/ObjectIterator 后重跑通过；不视为玩法失败。
- 已检查日志：PageVisibility 测试的空测试菜单有0/10槽位警告；编辑器启动阶段仍有 LogAutomationTest 的 Condition failed 文本及 Paragon 旧输入轴警告，不能称全日志零警告/零错误。指定十项测试报告均通过，真实菜单未出现缺槽警告。未进行双人网络或人工视觉验收。

## 2026-11-03 高品质统一红框

- 按用户要求，五套V2 Profile的Legendary/Unique边框统一为ClassicRPGUI/SpecialFrames/Frame_red；通过UE5.8.2编辑器保存，同步rarity_palette.py六档映射和生产配方。颜色、背景和概率不变。
- 独立编辑器进程回读全部5套×2档引用通过：Saved/HighRarityFrames/verified.json，保存明细assets.json。diff空白检查与既有LFS规则通过。
- 仅资产配置/脚本调整，无C++修改，未重新编译、运行自动化或PIE，未人工确认渲染；无提交或推送，保留既有改动。
## 2026-11-03 紫色与金色品质明度

- 史诗紫6B30B7→B070FF，独特金A88732→FFD34D（sRGB）；五套V2 Profile的Color、生产配色脚本及无Profile词条默认色同步。品质标签与对应梯度词条共用新色；背景、边框、掉落概率不改，已有物品可读取新色。Scripts/brighten_rarity_colors.py通过编辑器保存五个资产并同步配方。
- UE5.8.2 UmbraEditor Win64 Development构建通过（Saved/RarityBrightness/build.log）；独立进程回读五套两档颜色通过（verified.json），真实WBP AffixRollColor自动化1/1通过（Automation/index.json）。diff空白检查通过。
- 未人工检查游戏内渲染效果，未重跑战斗PIE、多人或打包；本轮使用nullrhi/nosound。保留既有修改，无提交或推送。
## 2026-11-03 品质晋升概率与高品质预留标记

- 规则版本6：源0仍普通/魔法/稀有；源1普通/魔法/稀有/史诗权重50/30/15/5；源2按用户最终指定为史诗75%、传奇25%；源3传奇/独特各50%。SourceTwoLegendaryChance独立配置源2概率，五套Profile均保存0.25；未将源3的1:1权重误用为源2概率。高档仍4条普通词条。
- 实例通过HasSpecialEffect()/IsUnique()从持久化品质派生预留身份，Tooltip公开bHasSpecialEffect/bIsUnique；传奇显示“特殊效果待实现”，独特另显示“独特物品”。不新增GE、传奇威能或独特技能；切回低品质清除标记。已有实例保留原品质，高品质已有实例也能显示标记。
- UE5.8.2 UmbraEditor Win64 Development最终构建通过：Saved/SourceRarityPromotion/build-final.log。用户在初次编译期间调整为25%，已重新完成最终编译。Python修改脚本语法和diff空白检查通过。
- 自动化12/12通过（10成功、2带警告）：Saved/SourceRarityPromotion/Automation/index.json。580模板×各允许品质×4等级×8种子，共60736次正式生成；另验证源1/2各2000种子的5%/25%概率、0/1边界、非法概率、品质标记记录恢复与UI重用清除。原有标题颜色测试不在本次范围，不宣称已修复。
- 真实单机PIE40/40通过：Saved/SourceRarityPromotion/pie.json、pie.log。含14件传奇、4件独特，已检查死亡/掉落/拾取/Tooltip标记、可用装备穿脱和等级/未开放类型拒绝。源3/2/1分别14/19/7件。未人工验证渲染/声音、多人或Cook打包，本轮使用nullrhi/nosound；保留既有启动警告。
- 独立进程回读580件来源及五套Profile的25%概率通过：Saved/SourceRarityPromotion/verified.json；完整生产管线重复执行580件、零保存、无冲突：Saved/RandomEquipmentV2/source-rarity-promotion-repeat.json。
- 通过匹配编辑器保存V2配置/配方版本，未修改Library；不重掷已有实例，不提交或推送，保留先前未提交改动。配置来源和覆盖顺序见RandomEquipmentExpansion.md、EditorSetup.md。
## 2026-11-03 原始稀有度约束正式随机掉落

- V2 580 件定义导入 SourceRarity：369件原始1、190件原始2、21件原始3，无原始0模板。源0/1仅普通/魔法/稀有，源2固定史诗，源3仅传奇/独特；服务器在抽品质前过滤，零合法权重拒绝生成，不降级。-1保留旧规则。来源逐件来自 Library 的 UmbraItemImport.Source.item.raw_params.rarity，未修改 Library。
- 低档权重50:30:15在合法集合内归一化，传奇/独特默认1:1，两者各4条普通随机词条；史诗4条，普通至稀有1/2/3条。未新增传奇威能/独特效果，也不改类型和模板选择概率。V2规则版本5，来源与覆盖顺序见 RandomEquipmentExpansion.md。已有实例保持生成快照，新掉落生效。
- UE5.8.2 UmbraEditor Win64 Development最终构建通过：Saved/SourceRarity/build-final.log。编辑器保存625个V2包的规则/配方版本，后续清理580个配方中的已废弃required_level引用；独立回读580件源值与5个高档配置通过（verified.json）。物品等级继续采用既有实例等级。
- 自动化8/8通过（7成功、1带警告）：Saved/SourceRarity/AutomationFinal/index.json。ProductionAssets覆盖580个模板、1339个允许品质组合，每组合4等级×8种子，共42848次生成；ProductionLoot另覆盖源0..3、禁止品质、全零合法权重、完整词条与旧规则。首轮两项生命周期/GAS测试被角色默认等级1拦截，已将测试角色等级设置为生成物品等级后重跑通过，未放宽生产等级门槛或原有断言。
- 生产管线重复执行通过：Saved/RandomEquipmentV2/source-rarity-repeat.json，580件符合条件、零保存，verify-final.log无Python错误。首次重复执行暴露旧required_level导入引用，移除过时字段并迁移配方后完整重跑通过。
- 真实单机PIE 40/40通过：Saved/SourceRarity/pie.json、pie.log，32类型定向+8正常表掉落，源3/2/1分别14/20/6件。覆盖死亡/掉落/拾取/Tooltip、可用装备穿脱和等级/未开放类型拒绝，全部满足源品质限制。
- 未验证人工视觉/声音、多人或Cook打包；本次PIE与自动化为nullrhi/nosound，仍有既有启动警告，不宣称全项目日志无错误。diff空白检查及uasset LFS规则通过；保留先前改动，无提交或推送。
## 2026-11-03 词条六档稀有度着色

- 六候选值词条的 SelectedTier 0..5 映射白/绿/蓝/紫/粉/金，词条名、数值、区间同时着色，独立于物品品质。优先使用物品 GenerationProfile.Rarities.Color，缺项回退既有六色。固定词条、预览、无效索引及非六候选区间为白色；生成和 GAS 规则不变。已有实例直接读取保存的梯度，无需重新掉落。
- 新增 RollColor 展示字段，真实 WBP 与原生回退行统一使用；复用时清除旧色。配置来源与覆盖顺序见 ItemTooltipUI.md；无需改 WBP 资产。
- UE5.8.2 UmbraEditor Win64 Development 构建通过：Saved/AffixRollColor/build-final.log。首次测试代码使用了不存在的 Cyan 常量，已改用显式颜色并重新构建通过。
- 自动化 8/8 通过（7 成功、1 带警告）：Saved/AffixRollColor/Automation/index.json。新增 AffixRollColor 验证六档、独立于物品品质、不等距数值、配置覆盖、真实 WBP 三文本控件及复用清色；同时运行全部 Items.Tooltip、TooltipLifecycle 和 TooltipLayoutStability。
- diff 空白检查通过，保留既有未提交改动。未运行人工渲染/交互 PIE、多人、全量测试或打包；本轮自动化使用 nullrhi/nosound。既有 TooltipTitleColor 测试不在本轮范围，不宣称该问题已修复。无提交或推送。
## 2026-11-03 武器伤害明细恢复原字号

- 新增可选 DamageKeyValueEntryClass，仅武器 DamageRows 使用；未配置则回退 KeyValueEntryClass。UE 编辑器创建 WBP_TooltipDamageEntry 并将词条名、数值恢复 24；基础伤害汇总行与防具主要属性保留 30。脚本 Scripts/configure_damage_row_font.py 可重复应用，字体仍由 WBP Designer 配置。
- UE5.8.2 UmbraEditor Win64 Development 构建通过（Saved/DamageRowFont/build.log）。首次编译发现重复属性声明，修正后重建通过。独立编辑器回读验证伤害明细 24/24、防具 30/30、汇总 30/30（verified.json）。
- TooltipLayoutStability、TooltipLifecycle、TooltipViewportFit 自动化 3/3 通过（2 成功、1 带警告），Saved/DamageRowFont/Automation/index.json。未再次运行战斗 PIE、全量测试或人工渲染检查；本次使用 nullrhi/nosound。原有标题颜色测试不在本次范围，不能据此宣称已修复。
- diff 空白检查通过，新 WBP 符合 LFS 规则；保留既有改动，无提交或推送。
## 2026-11-03 物理词缀、初始背景与主属性字号

- V2 斩击/打击/穿刺三个增伤资产全部层级改为 AttackSource=Any，生成脚本同步；按伤害类型匹配普攻和技能。已有实例保留生成时快照，新生成物品使用新配置。
- 初始 DA_Item_TestSword、DA_Item_TestMace 补齐三种背景引用，普通品质使用 fg4_glowGreyLight，关闭二次染色。WBP_ItemTooltip 的基础伤害标题/总值和 WBP_TooltipKeyValueEntry 的词条名/数值字号从 24 增至 30；后者共同服务武器分项和防具主属性。
- 特殊效果栏不再插入需求失败或惩罚提示；需求行与等级标记继续反馈不足，实际惩罚规则不变。脚本 Scripts/fix_item_presentation.py 通过 UE 编辑器保存资产，未手改二进制。
- **UE5.8.2 UmbraEditor Win64 Development 构建通过**：Saved/ItemPresentationFix/build.log。独立编辑器进程回读 3 个物理词缀资产、2 件初始装备、4 个字号通过：verified.json；资产保存明细 assets.json、assets-final.log。
- **自动化 10/11 通过**（9 成功、1 带警告、1 失败）：Saved/ItemPresentationFix/Automation/index.json。包含 Damage.BucketsAndMigration、TypedChannels 和全部 UI.Items；唯一失败仍为已知 TooltipTitleColor（白色实现与品质色断言不一致），未放宽断言。初次将回读脚本与自动化合跑时脚本结束使编辑器提前退出，已单独重跑并取得上述完整报告。
- **真实单机 PIE 40/40 通过**：Saved/ItemPresentationFix/pie.json、pie.log；32 类型定向 + 8 次普通掉落，死亡/拾取/Tooltip/可用装备穿脱，以及等级或未开放类型拒绝穿戴；本次生成的 5 条物理增伤全部验证来源 Any。
- Source/Scripts/Docs diff 空白检查通过，所改二进制沿用 LFS。未验证人工渲染效果、声音、多人或打包；本轮 PIE 使用 nullrhi/nosound，启动仍有既有警告/条件错误，不宣称项目全日志无错误。保留既有改动，无提交或推送。
## Tooltip WBP 配套 C++、需求等级与强化名称（2026-11-03）

- 接入用户新增 DefenseSection / DefenseRows，防御值与基础伤害区彻底分离。要求栏只显示非零属性需求，不足追加红色“不满足”，无需求整栏折叠；等级不足改为上方红色“物品等级 N ×”，复用时恢复原始颜色。未开放穿戴/惩罚说明转入特殊说明区。风味隔断由用户 WBP 控制，本轮未保存/修改 WBP 二进制。
- 需求等级统一为实例 GetItemLevel：实际 EquipInstance、需求查询、快照刷新与Tooltip一致。旧 Definition.RequiredLevel 仅保留序列化兼容，停止编辑和运行判定；不会将旧值写入物品等级。CharacterLevel仍是原型固定配置，新增所属客户端复制。新增非负实例 UpgradeLevel，默认0，只用于名称 +N，记录往返保留；Tooltip、装备显示和地面标签共用 GetDisplayName。未实现强化玩法/数值加成。
- **构建通过**：UE5.8.2 UmbraEditor Win64 Development，Saved/TooltipCompactFix/build-final.log。**自动化19/20通过**（18成功、1带警告），AutomationFinal/index.json；真实用户 WBP 的 TooltipCompactContract、防御分栏、精简行、红色/×恢复、实例等级拒绝/允许穿戴、记录强化字段往返、背包转移均通过。唯一失败为既有 TooltipTitleColor（测试期望品质色，现有标题白色），未放宽该断言。
- **真实单机 PIE 两组各40/40通过**：原型等级组 pie.json（24等级不足拒绝、9未开放类型拒绝、7穿脱成功），临时高等级默认值组 pie-high.json（达标装备穿脱、未开放类型拒绝）。均验证死亡/掉落/拾取/需求文本/实例等级一致/基础防御行及实例保留。脚本不保存地图或角色资产，高等级测试结束恢复默认值。首次旧脚本假定全可穿戴失败，第二次尝试编辑实例 EditDefaultsOnly 属性被编辑器拒绝；最终脚本按实际等级分支，另用临时CDO默认值验证达标组，没有放宽游戏规则。
- **未验证**：nullrhi/nosound，无人工渲染/声音验收、多人等级复制实测、Cook/打包；启动日志保留已有条件错误/第三方警告，退出有编辑器服务通信错误，不宣称全日志无错误。源文件/文档/脚本 diff 空白检查通过。用户 WBP SHA256 保持 BCBF72F29A829A0B5F54CCAEBA0D2E7D2FA648703CE4B31764B8A631383B7EB8。无提交/推送，保留原有工作区修改。
## 六档品质 icon 背景配置（2026-11-03）

- 已按用户所示素材，将 V2 Armor/Weapon/Shield/Ranged/Catalyst 五个生成配置的全部六档背景保存为 fg4_glowGreyLight/Green/Blue/Violet/Pink/Yellow；共30行、90个背景引用。背包格、Tooltip icon、Tooltip标题背景同步使用原色光晕，TintBackgrounds=false。边框引用不变；本节覆盖此前“背景留给用户配置”的待办。
- 已验证：UE5.8.2 编辑器脚本保存成功，并在独立进程回读全部30行、90个引用与关闭染色状态；Saved/TooltipDefenseFix/backgrounds.json、backgrounds-verified.json、backgrounds.log、backgrounds-verify.log。命令0错误，2条既有Python暴露字段同名警告。脚本/文档 diff 空白检查通过，.uasset沿用Git LFS。
- 未验证：本次没有重新构建C++、运行自动化或PIE人工视觉检查；这是贴图引用配置修改，先前测试结果不算本轮验证。未提交/推送，保留原有工作区修改。
## Tooltip 基础防御与品质素材修正（2026-11-03）

- 基础护甲/魔抗单独投影至 DefenseEntries，显示在独立“主要属性”区；固定/随机防御词缀仍在物品属性，保留实际值与范围。原始 Stats 与 GAS 数值未改变，复用现有 WBP 主数值区，无 WBP 二进制修改。
- UE5.8.2 编辑器 Python 修正 V2 五个 DA_Generation_* 的魔法/稀有/史诗边框引用，使用 Frame_green/blue/purple 原色；普通保留 Frame_grey。脚本仅修复灰色默认引用，保留其他手工配置；后续新建默认配置也使用对应贴图。证据 Saved/TooltipDefenseFix/frames.json、frames.log。
- 用户要求**全部六档**均配置：五个 Profile 已各有完整六行。传奇粉色与独特金色的同系列透明边框尚未找到，待用户指定资产；不以带不透明底板的 fg4_slotPink/Yellow 覆盖图标。没有改动掉落品质概率。
- 已核对：所有六档当前 SlotBackgroundTexture=Background_grey，TooltipIconBackgroundTexture/TooltipTitleBackgroundTexture=fg4_glowGreyLight，TintBackgrounds=true。按用户要求留给用户手动配置彩色背景，不宣称背景配置完成。路径与开关见 [ItemTooltipUI](ItemTooltipUI.md)。
- **最终 UmbraEditor Win64 Development 构建通过**：Saved/TooltipDefenseFix/build-final.log。**自动化 12/13 通过**：AutomationFinal/index.json，DefenseSeparation、TooltipLifecycle、Presentation、Hover、LayoutStability 等通过；唯一失败为已有 TooltipTitleColor（期望品质色，现有标题固定白色），未放宽该断言。保留工具链非首选版本与引擎弃用警告。
- **真实单机 PIE 40/40 通过**：Saved/TooltipDefenseFix/pie.json、pie.log。32 类型定向 + 8 正常掉落，检查死亡/掉落/拾取/Tooltip、基础防御行数量与不混入词缀、可用装备穿脱、未开放类型拒绝穿戴及实例保留。nullrhi/nosound，未验证人工视觉、悬停高亮遮挡、声音、多人或打包；日志仍有已知启动 AutomationTest 条件错误，不能称全日志无错误。
- Source/Docs/Scripts 的 diff 空白检查通过；所改 Profile 沿用 .uasset LFS 规则。保留先前未提交代码/资产，无提交/推送。
# Umbra 进度与验证状态

## 剩余150件接入与特殊装备规则 V2（2026-11-03）

- [全类型掉率、词条与盾/远程/施法规则](RandomEquipmentExpansion.md)：580件全部投放（204近战、62盾、24远程、6施法器、284防具）。新增150件中58件近战可走现有穿脱/GAS，另外92件可掉落拾取且显示词条，按“先规划战斗规则”暂不开放穿戴；服务端门禁在库存/GE修改前拒绝并返回明确反馈。
- 武器40%/防具60%不变。武器内部近战70%、盾15%、远程10%、施法器5%，28个具体武器类型逐项设计权重，4防具部位各占总装备15%；不从资产数量推导类型概率。名称、分类、Requirements/RequiredLevel原样保留。纠正此前V1汇总笔误：430件实际146武器+284防具，而非153+277。
- UE5.8.2创建V2独立625包（580定义及规则/战斗配置），位于`/Game/Items/GeneratedEquipment/V2`；首次清单`Saved/RandomEquipmentV2/initial-apply.json`。新进程回读580件及重复生产零保存，`apply.json`。近战敌人BP已改用V2，L_Prototype四个敌人均继承正确表，本轮激活仅保存BP，没有再次保存地图。
- **UmbraEditor Win64 Development构建通过**，`Saved/RandomEquipmentV2/build.log`。**自动化27/28通过**（25成功、2带警告、1失败），`Automation/index.json`；ProductionAssets验证580模板每件128次，共74240次生成；ProductionLoot验证资产数量不影响类型选择；新增StagedEquipment验证拒绝穿戴不创建GE、不改变背包Revision及明确Tooltip状态。唯一失败仍是原有TooltipTitleColor白色实现与品质色断言不一致，未放宽断言。
- **单机PIE 40/40通过**：32类型定向覆盖+8次正常随机，真实Health归零/死亡/掉落/拾取；可用装备穿脱、完整实例和Tooltip保持，特殊类型穿戴拒绝且物品留包。证据`Saved/RandomEquipmentV2/pie.json`、`pie.log`。测试夹具使用临时400cm散落区域，不保存地图，不改变正式落点参数。
- 生产脚本默认V2，显式`-Config`可选择V1；原Library与V1共9900个包SHA256保持不变，`preservation.json`。新资产符合既有LFS规则，原有未提交修改保留，没有提交/推送。
- **未验证/未实现**：格挡、远程投射物/装填、施法器技能行为仍仅为文档规则，专属动作/攻击距离/双手占用未实现；本轮未做人工渲染/声音、多人PIE、Cook/打包或大规模加载性能验证。PIE使用nullrhi/nosound，启动日志既有AutomationTest条件错误/第三方蓝图输入警告仍存在，不宣称整个项目日志无错误。

## 导入资产随机装备 V1（2026-11-03）

- [规则、配置与工具](RandomEquipmentProduction.md)：新模式按 1/2/3/4 条词条确定普通/魔法/稀有/史诗；默认数量权重 50/30/15/5。保留旧品质先行算法，传奇威能和独特专用生成尚未实现，正式表不投放这两类。
- 分层掉落：武器40%/防具60%，10种近战武器各占总装备4%，头/胸/手/腿各15%；类型内模板等权，新增模型不增加类型总概率。当前原型每次死亡尝试掉1件，落点失败仍可能没有实物。数量、权重和基础战斗值均有独立配置来源。
- UE5.8.2实际创建430件独立玩法定义（153武器、277防具），总计455个新资产包，位于`/Game/Items/GeneratedEquipment/V1`。读取现有名称/分类/图标/模型，四维Requirements与RequiredLevel原样保留；原型基础伤害/防御另配，不导入原游戏攻击数值或补正系数。150件尚无V1玩法调参的草稿明确排除。
- 已将`BP_Enemy_Melee_01`及L_Prototype里两个原先显式使用Armor1730表的敌人接入新表；通过编辑器保存BP和地图，其他测试夹具不改。写入前引用见`Saved/RandomEquipment/initial-activation.json`。
- **构建通过**：UmbraEditor Win64 Development，`Saved/RandomEquipmentBuild.log`；VS工具链非首选版本警告仍存在。初次受限运行因本机构建/缓存权限退出，使用允许访问引擎缓存的执行方式后完成构建及编辑器验证。
- **相关自动化26/27通过**（24成功、2带警告、1失败）：`Saved/RandomEquipment/Automation/index.json`。范围Umbra.Items、Inventory、Equipment、UI.Items、Loot.DropPhysics。新ProductionLoot与ProductionAssets均通过，430模板每件128次，共55040次生成；29:1模板数量下2000次类型选择序列不变。旧TooltipTitleColor仍失败：现有代码固定白色，而断言期待品质色；本轮未修改该UI代码或放宽断言。
- **真实单机PIE 22/22通过**：14类型定向覆盖+8次正常表选择，Health归零→死亡→分层掉落→拾取→穿戴→卸下，完整实例与Tooltip品质校验通过。`Saved/RandomEquipment/pie.json`、`pie-final.log`。首次同位置/原半径22次中1次无合法落点，测试改用分散位置/400cm临时散落半径后通过；正式落点算法与半径未改。
- **独立进程回读及重复执行零保存**：`Saved/RandomEquipment/repeat.json`；正式`PrepareRandomEquipment.ps1 -Apply -Activate`入口再次完成，创建/激活均零保存（最新apply.json/activation.json），首次455包清单保留于initial-apply.json。原有9445个Library包SHA256全不变，`library-preservation.json`；新资产使用既有Git LFS规则。本轮文档本地链接及diff空白检查通过。原先未提交的分类、属性需求脚本/代码/资产修改全部保留，没有提交或推送。
- **未验证**：430件逐项人工材质/图标/落地外观、鼠标交互和耳听、角色穿戴外观、对应武器动作/投射物、多人PIE/独立客户端、Cook/打包与大规模加载性能。本轮PIE为nullrhi/nosound；启动日志仍有既有AutomationTest条件错误、第三方蓝图输入警告，不能称整个项目日志无错误。传奇/独特、连续数值采样、技能/存档不在本轮实现范围。

## 导入武器正式属性需求及补正来源（2026-11-03）

- 296份Library武器定义采用源力量/敏捷/智力/信仰需求作为正式Requirements；不引入感应属性，不配置伤害系数或曲线。完整补正原值和相关参数引用另存SourceScaling元数据，供未来曲线制作。新导入与分类补建入口同步采用规则。
- 预检无手工冲突，295份数值更新、1份数值一致，296份保存需求基线和来源元数据。已有手工需求与基线不一致时保留并报冲突；等级、模型、材质、战斗配置、装备槽不改。
- 55项Python测试通过，包含需求与补正字段区分、弹药排除、手工保护和补正原值/引用保真。实际UE执行报告在`Saved/EquipmentImport/WeaponRequirements/`。本次没有C++更改，未重编译或运行PIE；不宣称新增玩法链路完成验收。
- 独立UE进程回读296份全部通过，重复执行零保存。打刀实测Requirements为力量11/敏捷15/智力0/信仰0，SourceScaling保留力量36/敏捷55及引用编号，未赋Umbra伤害曲线。

## 装备分类补齐与弹药排除（2026-11-03）

- 追加23种展示武器类型及中文名，旧枚举0–14不变；补齐对应法环类别映射。箭/大箭/弩箭/弩炮箭不属于本项目装备定义范围，显式排除，12件已有弹药模型/icon保留。详见[批量导入分类说明](EquipmentBulkImport.md)。
- 通过UE补建127份缺失分类草稿，复用已有模型/icon，不设置战斗、穿戴槽或生成配置。新进程127件回读与复跑通过、零保存；正式库现有580份展示草稿。报告`Saved/EquipmentImport/ClassificationBackfill/`。
- UmbraEditor Win64 Development（UE5.8.2）构建成功；52项Python回归通过。构建暴露既有Unity文件内Nonnegative辅助函数重名，将装备模块局部函数改为IsEquipmentNonnegative，逻辑不变。保留编译器非首选版本及引擎弃用警告。未做PIE、掉落物理或穿戴测试。
- 最终UE自动化`Umbra.Items.ImportedClassification`和`Umbra.Items.Tooltip.Classification`均通过（2成功、0失败），报告`Saved/Automation/ImportedClassificationFinal/index.json`；覆盖新增中文类型、旧数值兼容、无效类型回退及分类不生成战斗配置。

## 装备全量队列入口（2026-11-02）

- [ImportAllEquipment.ps1](../Scripts/EquipmentImport/ImportAllEquipment.ps1)提供一次启动、固定清单、顺序分组导入/回读和断点续跑。失败材质单独记录、不循环重试；环境故障停止并保留待处理项。细节见[批量操作教程](EquipmentBulkImport.md)。
- 51项Python回归通过（含模拟中断/恢复/完成后零启动）；实际PowerShell Dry Run固定剩余857件，29批/143组。默认队列Equipment_All_001，清单与状态位于Saved，不入Git；正式目标为Library。
- 本次只交付脚本并生成计划，未启动全量UE导入，未运行C++构建或PIE。此前Equipment_001真实导入验证继续有效，但不等同于新总队列已全量验收。

## 首批正式装备资源导入（2026-11-02）

- 新增显式Library目标，默认Staging行为不变；模型、材质、icon与展示草稿统一使用清单中的目标位置。Library可进入Git/LFS，不依赖被忽略的测试目录。正式入口见[批量导入](EquipmentBulkImport.md)。
- Equipment_001按每进程6件处理30件：24件资源成功、214个资产包，其中13份展示草稿、11件现有类别尚未映射的仅资源；6件特殊材质隔离（鳞甲、黑王大剑、诺克斯流体剑、铁头盔、蒙格温圣矛、皮革长裤）。资产位于`/Game/EquipmentImport/Library/Equipment_001`。
- 最终45项Python测试通过；独立UE进程24件回读全部通过，检查模型、骨架、材质/父材质/贴图、icon和草稿引用均在本批目录，以及实际纹理设置和参数。未做本批逐件视觉验收、PIE、掉落物理、穿戴验证或C++编译；没有提交或推送。
- 本机结果：`Saved/EquipmentImport/Bulk/Bulk_9e73885b/report.json`、`report.md`、`verification.json`、6项`retry.json`。排除本批所有已尝试模型后，第二批30件计划已生成于`Saved/EquipmentImport/Bulk/Equipment_002_39cc5630/selection.json`，尚未执行；续跑使用该固定清单，不能重新从第一条自动选样。

## 装备批量管线修正（2026-11-02）

- [正式入口、边界与实测](EquipmentBulkImport.md)：一键选样/Dry Run、分块执行、失败隔离、缓存与增量重试；补齐MATBIN精确默认引用、共享贴图、主/细节法线区分、裁切/双面规则，修复布料次级POSITION误追加及多静态部件WorldDrop导入。
- 最终BatchReady42_03实际42件：33件资源成功（23份展示草稿、10件分类待映射的仅资源），9件特殊/常量材质隔离；保存311包。新UE进程33件回读通过，7件14张高清预览生成、进程正常退出。基础外观不等于完整原版着色器还原。
- 成功33件复跑保存0、失败0；6938个既有资产包、42件源模型/icon、311个本批资产包哈希不变。最终44项Python回归通过；材质索引辅助C#工具正式入口构建成功且索引重建一致。
- 未验证PIE、穿戴、掉落物理或Unreal C++构建。预览启动阶段仍有13条AutomationTest条件错误（在Python运行前），未定位；不宣称项目整体日志无错误。详见上述实测文档和本机Saved报告。

## 18件跨类型导入测试（2026-11-01）

- [逐项结果与限制](EquipmentBatchCoverage18.md)：18件均满足模型/icon存在门槛；7件成功导入，6份草稿+1件盾资源，保存68包。11件因模板/Alpha/detail法线/贴图命名被拒绝；不能声称当前规则覆盖大多数装备。
- 两个新UE进程回读7件通过，生成28张光照/BaseColor预览；33项Python回归通过；6870个既有资产包导入后哈希零变化。未运行PIE/穿戴/原版外观还原验收。

## 普通模板直接法线（2026-11-01）

- [匕首验证与默认规则](DaggerNormalValidation.md)：_n原PNG以Normalmap/sRGB=false接入，真实帧渲染对比观察到细节响应。普通metal/leather/fabric/belt模板采用RG约定与引用/缩放/保真检查；未知B/A及_m不接线。
- ItemNormalAuto01默认一站式成功19包，三处法线绑定回读通过，重跑零保存；33项Python测试通过。未声称原版逐像素还原或全库逐件视觉验收。

## 小批物品一站式导入（2026-11-01）

- [入口与验证](EquipmentItemImport.md)：ImportItems.ps1 接通源资料门槛、DCX/Blender、UE 模型材质、UI icon、独立 ItemDefinition 展示草稿。匕首+旅行手套共18包成功，既有配置不覆盖，不自动赋战斗/生成配置。
- 实际RHI材质编译与新进程回读通过；重跑零保存，85个包哈希不变。27项Python测试及4项实际输入负向检查通过。
- 未验收：最终材质外观、匕首特殊法线、PIE/掉落物理/穿戴适配；1140仍为限定候选规则，不能推广全库。

## 装备源资料关联（2026-11-01）

- 新增模型+icon同时存在且对应明确的资源入选门槛：3391条入选、1083条排除；6项测试通过。多模型变体待选择、缺失或重复icon不进入候选清单。只验证源文件与编号，未执行UE导入。

- [使用与验证](EquipmentItemCatalog.md)：BuildItemCatalog.ps1 只读两张 CSV、中文 JSON、icon 和 parts，输出源物品目录、资源去重索引及异常报告；不写 UE/ItemDefinition。
- 实测 4474 条记录，4151 条匹配名称、4308 条找到模型候选、3623 条所需 icon 按编号找到。5 项边界测试通过；全量重复构建结果一致、输入哈希未变、建议枚举与当前头文件一致。
- 待确认：数据版本一致性、icon 视觉对应、男女/骨骼适配；UE icon/资料导入及 ItemDefinition 补全尚未实现。本次未编译 C++ 或运行 PIE。

## AM_M_1140 材质通道审计（2026-11-01）

- [证据、候选规则与复验](Material1140Audit.md)：读取实际Test01确认仅BaseColor接线；DDS仅_a/_n，没有_m。新增单模板+源哈希限定的RG法线重建及1-B粗糙度候选，输出到Material1140Review，默认规则和Test01不改。
- Blender通道转换7测试、纯Python回归21测试通过；实际候选7包导入、回读配置、重复零保存与Test01哈希保护通过。视觉、绿色方向、Alpha用途和原版材质还原未验收，不能推广为所有法环贴图规则。
- 显式AllowCommandletRendering后D3D12/SM6实际编译通过，0编译错误、4采样器；原Test01和候选包哈希保持不变。该结果不是人工视觉验收。

## DCX源资源导入入口（2026-11-01）

- [流程与当前限制](EquipmentDcxImport.md)：ImportDcx.ps1接通原DCX→Witchy→Blender插件→FBX/PNG→UE，默认只列计划，Apply执行，缓存与失败报告在Saved。
- 新武器wp_a_0100（两个模型）与新防具am_m_1130端到端成功；后者重复运行缓存复用、UE零保存；19项Python测试通过。am_m_1140仅转换通过；四种贴图/Alpha/特殊材质异常真实触发并保留失败报告。
- 未运行全部3046包、GPU/PIE视觉或穿戴验收。未知法线/遮罩不连接，Hair/crystal等特殊模板不自动猜测；规则扩展仍需验证。未接Icon/params或修改Definition。

## 模型与材质批导入 M1（2026-10-31）

- [流程、配置和验收](EquipmentAssetImportM1.md)：独立 EquipmentImport 脚本，FBX/PNG、三类基础Master/MI、精确槽绑定、隔离输出与增量保护；不改Icon/Definition。
- UE 5.8.2六件真实样品导入23包、三个材质探针15包；独立重载与重复零写入、手改保留、冲突拒绝通过；标准库13测试通过。最终目录M1Validated/M1Probes，早期M1Samples失败诊断包不作交付样品。
- NullRHI验证不代表视觉验收；源FBX绑定姿势/平滑组有告警。未执行Blender、PIE视觉、穿戴适配、GPU着色或生产规模测试；未改C++，未重新编译。本次止于M1，DDS/特殊编码转换和Icon参数匹配未实现。

## 六品质、掉落音效与客户端Tooltip修复（2026-10-31）

- [修复契约和复验步骤](SixRarityRepair.md)：Common白、Magic绿、Rare蓝、Epic深紫、Legendary玫红、Unique暗金。生成校验支持全部六品质；RandomMVP扩为六行、规则版本2。实际实例品质驱动标题、品质文字、槽位背景/边框和Tooltip背景；物品图标本体不染色。
- UE保存6个固定定义和2个测试生成配置，清单在 `Saved/SixRarityMigration.json`；音效库迁移前后SHA256相同。保留既有地图、音效和其他未提交修改，本轮未保存地图、未提交/推送。
- 修复客户端时钟暂不可用时过早消耗生成音、落稳状态导致新物品静音、不同品质共享全局冷却互相压制。仍保留同品质冷却和超过1秒历史掉落不补播规则。
- **UE 5.8.2 UmbraEditor Win64 Development编译通过**，`Saved/Logs/SixRarityBuild.log`。**相关自动化22/22通过**（20成功、2带警告、0失败），`Saved/Automation/SixRarityFinal/index.json`；范围 Umbra.Audio、Umbra.Items、Umbra.UI.Items、Umbra.Loot.DropPhysics。旧标题固定白色断言按本轮品质色要求更新后重跑通过。未重跑旧Armor1730Definitions，不宣称历史差异已解决。
- **真实Health归零→敌人死亡→掉落单机PIE通过**：六品质各1件，逐件拾取和Tooltip品质/颜色/背景开关校验通过，`Saved/SixRarityDeathPIE.json`。`Saved/SixRarityAudioDispatch.json`按Actor逐件匹配日志，六件各有且仅有1次LootSpawn，分别使用库中六种正确音源；同帧掉落均触发。脚本首次受UE Python接口限制及Guid包装对象比较影响，修正测试适配后最终通过；以最终报告为准。
- **专用服务器+客户端网络PIE通过**：3个World、100ms延迟/10%丢包；远端背包和装备Tooltip均有效，详细需求保持未知，已装备需求状态来自服务器。复制、穿戴/卸装/移动RPC、实际GE伤害快照同轮通过。证据 `Saved/TooltipNetworkDedicated.json`、`Saved/Logs/TooltipAfter.log`；修复前 `TooltipBefore.log`实际复现 ContextUnavailable。
- **未验证**：真实鼠标悬停视觉、六色屏幕观感、耳听音量/设备输出、打包独立客户端。死亡PIE启用音频但使用nullrhi，日志只证明播放API请求；网络PIE使用nullrhi/nosound。当前测试不替代人工视听验收。

## M5 批量资产管线：核心实现与样品闭环已验证（2026-10-30）

- [管线契约与运行方法](EquipmentPipelineM5.md)：清单驱动来源/hash/类型/生成池校验，默认 dry-run/CreateMissingOnly；UpdateManagedFields 以同包基线进行三方比较，保留锁定字段，冲突全批停止，支持选中ID、失败报告和已保存包续跑。未新增运行时全库加载。
- 本轮 UE 5.8.2 UmbraEditor Win64 Development **编译通过**，日志 EquipmentM5Build.log；未改模块/Target。新增 TryFitWorldDropPhysics 可观测拟合成功/失败，保留原 Blueprint void 入口。首次编译发现不可达返回语句，已修复。
- **9/9 Python测试通过**：源hash/路径/来源、预检不写、重复零写、手改/锁/选中ID、提交后恢复。**Umbra.Loot.DropPhysics 1/1通过，无警告**，证据 Saved/Automation/EquipmentM5/index.json。本轮未重跑M4全套37项；旧 Armor1730Definitions 差异没有修改，不宣称已解决。
- UE 实际导入保存 10定义+10静态网格+10透明图标，另一个测试生成器，共31包：/Game/Items/Tests/PipelineM5。全部 .uasset 和 PNG 使用既有 LFS 属性；OBJ 是自有文本几何且已从编译器 .obj 忽略规则中精确豁免。来源 Scripts/EquipmentPipeline/PROVENANCE.md；样品不是正式美术。
- 初次导入遇到 DataAssetFactory Python 属性访问错误，仅保存2个依赖包；修正后新进程复用依赖并完成其余28包。Saved/EquipmentPipeline/apply.json 与 apply-resumed.json 记录这次真实恢复。未覆盖已有导入。
- 独立编辑器重载、原生DataValidation、物理拟合参数和注册表依赖通过；两种模式再次执行0保存且包哈希不变。Saved/EquipmentPipeline/audit.json、CreateMissingOnly.json、UpdateManagedFields.json；Saved/Logs/EquipmentM5Verify.log。最初30包218682字节，首次独立验证进程峰值物理内存1734MB含整个编辑器，暖加载计时不能当作冷加载或运行时性能。
- **单机PIE 10/10模板通过**：Saved/EquipmentM5PIESmoke.json、Saved/Logs/EquipmentM5PIE.log。真实拾取→穿戴→卸装，完整实例字段保持；显式设单机并恢复原播放设置，干净EndPIE。仅临时放置Actor，不保存地图。运行使用nullrhi/nosound，未验收真实视觉/音效。
- 最终编辑器适配器验收通过：临时手改重量触发冲突且0保存；单ID修改显示名仅保存1包，通过管线恢复原值后全清单再次0保存。证据 manual-conflict.json、selected-update.json、selected-restore.json、final-noop.json。最终 audit.json 包含31包244531字节，验证进程峰值1702MB；这些文件位于 Saved/EquipmentPipeline。
- **Windows Cook通过，退出0、0错误/0警告**：Saved/Logs/EquipmentM5Cook.log，334.41秒；614包烘焙、7包平台跳过，共621包，包含引擎/插件公共资源；峰值物理内存4227MB。原生 AssetRegistryDump 解码 DevelopmentAssetRegistry.bin 后验证31个样品包及武器/生成配置直接引用均有非零Cook包数据，Saved/EquipmentPipeline/cook-audit.json 与 CookRegistryFirst/AssetRegistry。不是只Cook30包，也不是打包客户端运行验收。Cook后进行过显示名更新/恢复测试，内容恢复但编辑器包序列化字节不保证与Cook前完全相同。
- 未验证：正式美术质量/真实UI可读性、骨骼FBX/材质槽分支、Blender实际运行（未安装）、穿戴外观、打包独立客户端冷加载和大规模性能。未更改正式地图/掉落表；未提交/推送，用户已有改动保留。M6尚未开始。

## 随机装备 M4：实现、真实网络 PIE 核心闭环已验证（2026-10-30）

- 公共池支持 Damage A/X，沿用原条件过滤和 TypedExecution。装备 GE 使用可复制 `FUmbraEquipmentEffectContext` 保存伤害快照；旧内嵌随机伤害和公共池伤害统一读取，不再根据当前模板重建随机条件。每件装备仍只持有一个 GE，卸下准确撤销。配置/序列化边界见 [M4实施说明](RandomEquipmentM4.md)。
- 拥有者 Controller 新增穿戴/卸装/移动 Reliable RPC。请求仅含 GUID、槽位、操作和预期 Revision；服务端固定操作自身 PlayerState，校验请求序号、所有权与快照版本，复用原事务。客户端一次一个挂起请求，按请求号处理反馈，不预测修改背包；菜单与拖拽已接入。
- **最终编译通过**：UE 5.8.2 UmbraEditor Win64 Development，`Saved/Logs/RandomM4Build.log`；保留既有引擎弃用/非首选编译器警告。未改模块依赖或 Target。
- **最终相关自动化36/37通过**：32无警告、4带警告、1失败；`Saved/Automation/RandomM4Verified/index.json`、`Saved/Logs/RandomM4Verified.log`。新增 `Umbra.Items.Generation.DamageSnapshot`、`Umbra.Inventory.RequestProtocol` 通过，覆盖位流往返（含条件TagQuery）、深拷贝、真实扣血、模板变更隔离、单句柄/撤回、重复/过期/越权请求。旧内嵌 A/X、转移失败回滚与UI回归通过。
- **唯一保留失败仍为 `Umbra.Loot.Armor1730Definitions`**：和M0/M1–M3相同的5条资产固定值差异；未覆盖用户资产或放宽旧断言。
- **Listen Server + 远端客户端通过**：`Saved/RandomM4NetworkListen.json`、`Saved/Logs/RandomM4NetworkListen.log`，2个PIE世界。实际 `PktLag=100`、`PktLoss=10` 设置有引擎日志；服务器拾取后完整实例复制到拥有者，远端穿戴RPC成功，客户端实际活动GE收到2条伤害快照；远端卸装后快照移除，移动至第23格并保持全部实例字段。
- **编辑器内专用服务器 + 客户端通过**：`Saved/RandomM4NetworkDedicated.json`、`Saved/Logs/RandomM4NetworkDedicated.log`，3个PIE世界，同样100ms延迟/10%丢包，以上闭环通过。属于同进程多World网络PIE，不能称为打包独立服务器或跨机器测试。
- 网络脚本为 [smoke_random_m4_network.py](../Scripts/smoke_random_m4_network.py)。首次运行发现编辑器设置未导出到Python，且Python执行保护将Actor RPC强制本地；新增Tests下适配器恢复真实网络callspace并在结束还原播放设置。生产权限检查未放宽。仅最终两个JSON作为通过证据。
- **6个独立M4资产**：`/Game/Items/Tests/RandomM4`，UE保存、LFS属性确认。创建日志 `Saved/Logs/RandomM4Assets.log`；ItemDefinition原生DataValidation最终退出0，`Saved/Logs/RandomM4Validation.log`。原模板、正式地图、正式掉落表与Config无新增改动；用户已有音频及拖拽修改保留。未提交/推送。
- 自动审批曾因服务用量限制中断一次最终回归启动，该命令当时未执行；用户要求继续后审批成功，最终回归和专用服务器PIE已完成。
- **未验证/待人工验收**：真实视听和鼠标菜单操作、双玩家实际拾取RPC竞争、网络满包失败场景、断线重连/晚相关、打包独立服务器与跨机器。原生测试覆盖事务满包和同物品重复拾取，但不能替代以上网络场景。运行采用 `-nullrhi -nosound`；M4核心实现已交付，路线图人工验收未全部关闭，M5当前状态见顶部条目。

## 随机装备 M1–M3：实现与单机自动验证已交付，人工验收待完成（2026-10-30）

- M1：版本化实例携带稳定定义 ID、等级、品质、seed、规则版本及完整词缀；背包/装备统一 SetInstance/GetInstance；保留 Blueprint 旧字段投影、版本0适配与旧固定装备入口。内存 DTO 序列化往返已验证，不包含完整存档系统。
- M2：新增 AffixDefinition、AffixPool、GenerationProfile、Context 和确定性生成器。Primary/Attribute 公共池支持等级档、三品质权重、分类/槽位/品质/Tags 过滤、语义去重、互斥组、候选值和失败原子性；编辑器模板校验已接入。详见 [配置与实施契约](RandomEquipmentMVP.md)。
- M3：接入敌人/测试生成器；Tooltip、世界展示、背包/装备与音频上下文读取实例品质。UE 5.8.2 创建并保存 `/Game/Items/Tests/RandomMVP` 下11个独立资产，复用剑/胸甲模型，不改原模板、地图或正式掉落表。测试资产使用 LFS 规则；未提交或推送，用户原有音频/拖拽等改动保留。
- **编译通过**：UmbraEditor Win64 Development，`Saved/Logs/RandomM123Build.log`。仍有既有引擎弃用/编译器非首选警告。
- **自动化34/35通过**：29无警告通过、5带警告通过、1失败。报告 `Saved/Automation/RandomM123Verified/index.json`，日志 `Saved/Logs/RandomM123Verified.log`。范围与M0相同，新增 `Umbra.Items.Generation.Rules`、`Umbra.Items.Generation.Lifecycle` 均通过，覆盖固定seed/排序不变、权重/过滤/互斥错误、DTO往返、真实TryPickup、GAS应用/撤回、完整metadata转移及展示。不将退出码0当作全绿。
- **唯一保留失败**：`Umbra.Loot.Armor1730Definitions`，仍为M0已有的5条资产固定值断言差异；未通过覆盖用户资产或放宽断言消除它。临时World无Context与现有UI警告有记录，未成为新增测试失败。
- **单机 headless PIE 通过**：`Saved/RandomMVPPIESmoke.json`、`Saved/Logs/RandomMVPPIE.log`。真实 L_Prototype 临时生成12件（6 Common、5 Magic、1 Rare；剑/胸甲各6件），逐件 TryPickup→穿戴→卸装，逐字段保持 ID/版本/等级/品质/seed/档位/候选/掷值，GUID唯一，正常 EndPIE，未保存地图。脚本 [smoke_random_mvp_pie.py](../Scripts/smoke_random_mvp_pie.py)。
- **原生资产校验通过**：DataValidation 对8个注册 ItemDefinition 执行校验，包含两个新模板及其池/Profile；命令结果0，日志 `Saved/Logs/RandomMVPValidation.log`。资产创建日志 `Saved/Logs/RandomMVPAssets.log`。
- 首轮验证修复了旧固定 Equip 版本0与背包版本1冲突，以及测试代码数组自引用、Python GUID比较问题；以上最终报告已重跑，不采用失败轮次充当通过证据。构建/运行日志时间为执行主机2026-10-29；本条按客户端2026-10-30收尾。
- **尚未验证**：真实渲染中的品质框/Tooltip视觉、实际听感、人工鼠标导航拾取/拖拽/菜单重开、双端网络、打包。当前自动化/PIE使用 `-nullrhi -nosound`；M3人工验收不标通过。M4公共Damage池与多人装备生命周期未开始。

## 随机装备 M0：源码基线已建立，资产基线与人工验收待确认（2026-10-29）

- 新增 [UmbraRandomEquipmentBaselineTests.cpp](../Source/Umbra/Tests/UmbraRandomEquipmentBaselineTests.cpp)：`Umbra.Items.RandomBaseline.Creation`、`Umbra.Items.RandomBaseline.TransferAndEffects`。覆盖5/6档/显式候选、整数重复与非法范围、权限/GUID/重复词缀拒绝、完整payload比较、世界实例接收、Tooltip实际值、同GUID篡改拒绝、移动/穿脱/重注册不重掷、低等级/错槽/满包/GE拒绝、双向中途失败回滚、随机Primary/Attribute/A/X真实生效及卸下恢复。
- 兼容约束见 [ItemInstanceAffixes 的 M0 节](ItemInstanceAffixes.md#m0-基线契约2026-10-29)：未来版本适配保留既有掷值；不改变SelectedTier语义。本轮未新增实例字段、词缀池、生成规则、存档或平衡数值；M1未开始。
- 修正测试与现实现的差异：Tooltip普通词缀改用AffixEntry，X单独展示；Hover测试改读菜单持有的Tooltip，并提供无界面视口容器；非法武器范围日志列为精确预期错误；DropPhysics复制夹具显式DispatchBeginPlay，使音频生命周期断言实际运行。未修改这些模块的生产玩法逻辑。
- 构建前发现已有拖拽修改使两个槽位cpp不再首先include自身头文件；本轮仅调整 `UmbraInventorySlot.cpp` / `UmbraEquipmentSlotWidget.cpp` 的前两行顺序，保留用户其他修改。
- **编译通过**：Launcher安装记录确认UE 5.8.2，UmbraEditor Win64 Development；日志 `Saved/Logs/RandomM0Build.log`。保留编译器版本非首选、引擎弃用API警告。初次沙箱构建/DDC访问失败，获准系统环境后执行成功；中途自动审批服务用量限制曾阻止一次构建，用户要求继续后重试成功。
- **最终自动化32/33通过**（29项无警告通过、3项带警告通过，1项失败、0未运行）：报告 `Saved/Automation/RandomM0Verified/index.json`，日志 `Saved/Logs/RandomM0Verified.log`。覆盖 `Umbra.Items`、`Umbra.Equipment`、`Umbra.Inventory`、`Umbra.Loot`、`Umbra.Damage`、`Umbra.UI.Items`、`Umbra.UI.Equipment`、`Umbra.Attributes.WeaponDerivedPower`。不能按进程退出码0误称全绿；以JSON测试状态为准。新随机生命周期测试有一次临时World无Context的DestroyActor警告，未发生测试错误；另外两项带警告为HoverAndLabelLayout和PageVisibility。
- **保留失败：`Umbra.Loot.Armor1730Definitions`**。UE实际只读加载了现有四件资产；其中两件不满足“No affixes”，三件某主属性需求实际为10而测试预期0，共5条失败断言。旧测试将2026-10-20的初始测试数值当固定契约，不能据此认定当前资产错误；本轮不改资产、不删除断言来掩盖差异。下一步在编辑器逐件核对Head/Chest/Hands/Legs与Hand/Hands引用，确认哪些为正式调参、哪些仍是固定测试夹具；随后另立变更将固定数值测试迁到专用夹具或更新经确认的资产契约。
- 新测试初版曾因数组自引用追加触发断言，已修正；首轮相关回归也暴露旧Tooltip强制转换崩溃，已改为真实AffixEntry并通过最终运行。此前失败日志不作为最终验证结果。
- **未验证**：人工PIE鼠标/导航拾取、真实WBP视觉/音效、双端网络、角色外观、打包和存档。此次用 `-nullrhi -nosound` 跑原生自动化；随机世界转移测试调用PlayerState接收边界，不代替完整TryPickup RPC。未创建测试地图、未执行资产保存/重导入脚本、未修改Content、未提交或推送。M0源码基线与兼容文档已交付，资产基线和路线图中的人工验收仍待完成。

## 敌人攻击 Swing（2026-10-27，配置已保存）

- UE 5.8.2 保存 `AM_Enemy_BasicAttack`：新增 Audio 轨唯一 AttackSwing Notify（0.33909455秒），使用默认库 swordswing_fast_01；原命中窗口及底层动画保持不变。备份及配置方法见 [音频指南](Audio/AudioSetupGuide.md)。
- 独立进程资产重载检查与最小 PIE 通过：真实敌人音频组件、1秒攻击蒙太奇启动、5秒 PIE 正常结束。报告 `Saved/EnemySwingPIE.json`，日志 `Saved/Logs/EnemySwingPIE.log`。目标资产 LFS 属性已确认。此次仅资产配置和脚本/文档，无新增 C++ 改动，未重新编译。
- 未验证：实际听感、视觉同步、自然 AI 攻击全过程、多人和打包。使用 -nullrhi -nosound；Output Log 存在既有输入轴、动画除零、导航等警告。前述 Hurt/CriticalVoice 工作仍保持其单独待完成状态。
## 玩家 Hurt 匹配与暴击语音（2026-10-27，待关闭编辑器完成）

- 已用 UE 5.8.2 Python commandlet 只读核实：默认库 Hurt 行要求 Player.Greystone 且已引用 Greystone_Effort_Pain，但玩家 BP AudioEvents.CharacterType=None；现有 Critical 行引用 critical_hit。日志 `Saved/Logs/InspectCharacterAudio.log`。
- C++ 已追加 CriticalVoice，基于同次 GAS 暴击结果从攻击者位置播放。准备 `Scripts/configure_character_audio.py` 修正玩家类型并配置 Greystone_Ability_ScoredCrit（每角色2秒冷却），脚本尚未执行、Content 尚未保存。配置与 PIE 验证见 [音频指南](Audio/AudioSetupGuide.md)。
- 编译未通过：初次沙箱 UBA 系统缓存写入被拒，获准系统环境重试后被活动 Live Coding 锁阻止（`Saved/Logs/HurtCriticalBuild.log`）。已请求用户保存并关闭编辑器；本轮自动化、PIE、声音听感、网络均未验证。两项目标资产的 LFS 属性已确认；未提交或推送，保留已有工作区修改。

## 掉落稀有度环境音（2026-10-26）

- LootSpawn 继续使用真实物品稀有度匹配，为六品质生成提示补充独立配置步骤；LootRarity 改为落稳后跟随物品生命周期的3D循环环境音，支持旧掉落/晚到复制，拾取及销毁清理。独立并发默认4声，配置有效音源后低频恢复被抢占的播放；不改变掉落物理或拾取权威流程。
- 素材需在编辑器设置循环并配置 DataAsset；未改用户 Content 或配置。详细步骤及 PIE 清单见 [音频指南](Audio/AudioSetupGuide.md)。新增映射和生命周期断言，但编译被 Live Coding 阻止，自动化及 PIE 尚未验证；日志 `Saved/Logs/AudioLootLoopBuild.log`。此前音频测试通过记录不代表本轮验证。

## 槽位 Hover 静音（2026-10-26）

- InventorySlot 与 EquipmentSlotWidget 均移除 Hover 音效调用，空槽及有物品槽位都静音；原有高亮、选择、Tooltip 交互和普通按钮 Hover 保留。配置说明见 [音频指南](Audio/AudioSetupGuide.md)。
- UE 5.8.2 UmbraEditor Win64 Development 编译成功，日志 `Saved/Logs/AudioSlotHoverBuild.log`；有引擎 GetMovementBase 弃用警告。未进行本次 PIE 鼠标操作或听感验证，需检查两类槽位静音及普通按钮 Hover 正常。未修改用户音频资产或配置。

## 音频框架第一阶段（2026-10-24）

2026-10-25 交付复核：音频概率/变体/Pitch 改用独立 FRandomStream，避免影响玩法全局随机序列；UmbraEditor 再次构建成功，Umbra.Audio 两项重跑通过。日志 AudioBuildReview.log / AudioAutomationReview.log；本次未重复 PIE，听感与多人验证边界保持不变。

- [实际项目审计](Audio/AudioAudit.md)、[486项音频资产清单](Audio/AudioAssetInventory.md)、[32项素材需求与来源](Audio/AudioAssetRequirements.md)、[配置/手动Notify/PIE指南](Audio/AudioSetupGuide.md)。未新增或修改 Content；素材映射默认空。
- 新增事件/上下文、DataAsset、项目设置、无 Tick 本地播放策略、复制表现组件、蓝图 UI 入口与纯表现 AnimNotify。接入现有 UI、装备最终结果、拾取结果回传、掉落新鲜实例/真实接地、GAS 正数伤害/暴击/受伤/击杀/死亡。挥动/脚步待手动配置动画；格挡/闪避/环境及完整技能只预留，不重构业务。
- UE 5.8.2 UmbraEditor Win64 Development 与 Rider 文件刷新成功；首轮7项回归通过，最终修改后音频2项和真实掉落物理1项重跑通过。精确名称/日志及警告见配置指南验证节。
- 无资源原型 PIE 五秒启停通过，调用音频接口安全静默；使用 -nullrhi -nosound，未验证实际声音、鼠标操作、多客户端音频、动画接触帧与打包。Output Log 有既有动画除零/输入/导航等诊断，不能视为全项目无错误验收。

## 世界标签稳定布局（2026-10-21，本次修复）

- 修复无历史的逐帧最近点布局导致的位置竞争：保留目标/显示位置、预留历史位置、修复候选滞回、稳定距离分桶、DeltaTime指数平滑。悬停标签优先保持实际显示位置；扫掠路径可能交叉时整批安全瞬移，命中矩形始终取显示位置。Destroy即时清理缓存和Hover。
- 本次只修改 Controller 标签布局、现有布局助手、相关测试与文档；未修改物理、资产、碰撞、拾取RPC、背包或GAS。详细根因、参数来源及PIE步骤见 [WorldItemLabels](WorldItemLabels.md)。
- UE 5.8.2 UmbraEditor Win64 Development 构建成功：`Saved/Logs/StableLabelsBuild.log`。`Umbra.Loot.HoverAndLabelLayout`、`Umbra.UI.Items.TooltipTitleColor`、`Umbra.Loot.DropPhysics`、`Umbra.Inventory.Transfer` 全部通过（4项，0失败；标签测试有既有测试控制器输入配置警告）。报告 `Saved/Automation/StableLabels/index.json`，日志 `Saved/Logs/StableLabels.log`。
- 标签测试扩展到300帧密集静态、轻微相机扰动、双标签接近、悬停保持、DPI/视口坐标变化、销毁缓存清理、平滑无重叠及帧率独立性。真实鼠标、WidgetComponent显示时序、真实DPI切换、PIE画面与网络未验证；无界面测试不能替代这些验收。

## Tooltip 白色标题、防具表面悬停与标签避让（2026-10-21）

- Tooltip ItemName 固定白色，稀有度文字及其他字段不变。WorldItem 骨骼模型启用三角形 Visibility 查询；补充明确的查询体变换同步，防止引用姿势模型的查询体在无渲染/延迟创建渲染状态时停留在旧位置。物理仍由独立盒体负责。
- 本地 Controller 按实例ID稳定顺序排列标签，使用实际 DesiredSize、DPI单位和默认4单位间距，上下/左右避让并限制视口边缘；空间不足暂时隐藏，不强行叠字。可见标签矩形优先选择对应 WorldItem，模型/标签共用高亮和原拾取逻辑，不会点击标签却攻击背后的敌人。
- 已通过 UE 5.8.2 为 `Content/Asset/Equipments/{Head/head_01,Body/body,Arm/arm,Legs/legs}.uasset` 保存 Enable Per Poly Collision 数据；修改前备份在 `Saved/ArmorCursorCollision/`，脚本 `Scripts/enable_armor_cursor_collision.py`。本轮未保存物品定义、WBP或地图，保留前序与用户工作区改动；未提交/推送。配置/手工步骤见 [WorldItemLabels](WorldItemLabels.md)。
- **最终构建已验证**：UmbraEditor Win64 Development 成功，日志 `Saved/Logs/LootLabelBuild.log`。未改变模块/Target，无需重新生成项目文件；既有 MSVC/引擎弃用警告不变。
- **最终4项针对性自动化通过、0失败**：`Umbra.Loot.HoverAndLabelLayout`、`Umbra.UI.Items.TooltipTitleColor`、`Umbra.Loot.DropPhysics`、`Umbra.Inventory.Transfer`。3项无警告，HoverAndLabelLayout 带测试控制器未配置 PrimaryAction/PrimaryAttackAction/ToggleCharacterMenuAction 的3条警告，不是实际蓝图输入验收。报告 `Saved/Automation/LootLabelsVerified/index.json`，日志 `Saved/Logs/LootLabelsVerified.log`。覆盖20名称不相交、视口边界/空间不足、标签矩形到目标/销毁清理、四件真实防具Visibility表面及拾取球外命中/描边开关、标题白色/稀有度色/复用清空、物理和库存回归。
- **初轮问题与限制**：测试最初没有执行已加载资源的延迟完成回调；测试调整回调延迟并推进物理帧。源码追查到组件开关还依赖源模型三角形数据，且引擎 per-poly 更新依赖 MeshObject，已配置资产并补显式同步。原有 `TooltipHover` 综合测试未建立有效菜单 tooltip，`TooltipLifecycle` 存在网格/行元素的旧类型强转并中止测试（`LootLabelTests.log`、`LootLabelFinalTests.log`）；只修正了行容器应使用通用 Panel 的断言，不宣称这些综合测试通过。本轮新增独立颜色测试覆盖请求行为。
- **未验证**：真实 PIE 画面/鼠标输入、相机移动中标签观感、多种DPI、极端掉落量性能、真实多人和分屏。无界面射线、布局与目标解析测试不等同于这些验收。分屏的独立标签视图未实现。

## 掉落自然收敛与逐物品有向盒（2026-10-21 修订）

- 修复3秒硬超时突然放置/复位：旧 MaximumSimulationTime 序列化名保留，编辑器显示 Settling Start Time；现在仅对有静态支撑的物品在0.8秒内渐增阻尼，离地恢复基础阻尼。自然固定保留当时位置/旋转。异常回收仅用于低于安全地面2000cm或连续30秒无静态支撑，并重新确认安全地面。
- ItemDefinition 新增 WorldDropPhysicsRotation 和编辑器 Fit World Drop Physics 按钮；按模型本地轴拟合有向盒，避免斜放武器的轴对齐盒过大，根/模型逆变换保持初始外观。单盒不能完全表达锤柄、成对手甲的空隙，仍须视觉确认。
- 已通过匹配 UE 5.8.2 Python API 保存6件定义的 Extent/Center/Rotation：TestSword、TestMace、1730 Head/Chest/Hand/Legs。保留用户已有 Chest/Legs 修改，不更改外观变换、装备数值、需求或词缀。脚本 `Scripts/fit_drop_physics.py`；初始备份 `Saved/DropPhysicsFit/20261021_123055/`，最终报告 `Saved/DropPhysicsFit/20261021_123337/report.json`。所有6件资产仍由 Git LFS 管理。未修改地图；工作期间出现的 L_Prototype.umap 工作区改动保留，未回退。
- **本轮验证**：UE 5.8.2 UmbraEditor / Win64 / Development 构建成功（`Saved/Logs/DropSettlingBuild.log`）。最终 `Umbra.Loot.DropPhysics`、`Umbra.Loot.VisualMeshCompatibility`、`Umbra.Inventory.Transfer`、`Umbra.Equipment.RequirementsAndLifecycle` 全通过，0失败。报告 `Saved/Automation/DropSettlingFinal/index.json`，日志 `Saved/Logs/DropSettlingFinalTests.log`。新增断言验证软截止不移动/冻结物品、接地渐变与离地复原、异常掉出回收、斜放薄模型的紧凑盒尺寸和外观变换保持。
- **未验证**：实际 PIE 画面、各资源接触姿态、用户鼠标拾取、真实多人/专服延迟。沿用上一轮旧防具数据契约测试的已知差异，本轮未重新运行该项。配置与用户操作见 [DropPhysics](DropPhysics.md)。未提交或推送。

## 掉落物短时物理与固定（2026-10-21）

- 已实现服务器 Chaos 盒体代理、随机弹出/翻转、静态场景/PhysicsBody 碰撞、连续静态支撑与速度检测、超时地面回收、关闭模拟后保持最终姿态。拾取球随根运动，标签保持在世界包围盒上方；复用静态/骨骼模型、描边和原拾取库存链。客户端只接收运动快照并插值，固定状态可供迟加入接收。参数/覆盖顺序/资源配置见 [DropPhysics](DropPhysics.md)。
- **编译已验证**：LauncherInstalled.dat 和 Build.version 确认 UE 5.8.2，UmbraEditor / Win64 / Development 最终构建成功；新增 PhysicsCore 私有依赖，Rider 项目文件已刷新。日志 `Saved/Logs/DropPhysicsBuild.log`、`DropPhysicsProjectFiles.log`。首次构建受沙箱 UBA 缓存权限限制；后续补齐 PhysicsCore 链接依赖，并在编辑器 DLL 占用解除后成功构建。仍有非首选 MSVC 与引擎 Character.h 弃用警告。
- **最终自动化4项通过、0失败**：`Umbra.Loot.DropPhysics`、`Umbra.Loot.VisualMeshCompatibility`、`Umbra.Inventory.Transfer`、`Umbra.Equipment.RequirementsAndLifecycle`。使用匹配版本 UnrealEditor-Cmd / NullRHI，报告 `Saved/Automation/DropPhysicsFinal/index.json`，日志 `Saved/Logs/DropPhysicsFinalTests.log`。
- 新测试在实际物理 World 中验证向上运动、拾取球跟随、自然落稳早于超时、固定后不再运动/无 Tick/无 Timer、空中低速不误判、悬崖超时返回安全姿态；直接调用客户端接收路径验证迟到最终姿态、插值结束，无地面保留拾取、禁用兼容、旧 BP 根组件/启动/销毁清理。客户端接收路径测试不等于真实网络测试。
- **另有已有资产契约差异**：初轮 `Umbra.Loot.Armor1730Definitions` 失败，当前部分真实资产有词缀或10点主属性需求，与旧测试“全部无词缀、零需求”断言不符。未修改这些资产或放宽断言。详见 `Saved/Automation/DropPhysics/index.json` 与 `Saved/Logs/DropPhysicsTests.log`；不能将该轮写成全绿。
- **未验证**：实际 PIE 渲染、每个模型盒体贴合、鼠标 Hover/标签视觉、真实 Listen Server/专服/网络延迟与迟加入。用户通过 Escape 停止了电脑界面操作，此后未再进行 UI 控制；本轮无 PIE 通过结论。未编辑/保存 Content、未提交/推送。蓝图 Graph 与真实视觉配置仍待编辑器确认。人工步骤见 DropPhysics 文档。

## 1730 四件防具世界掉落（2026-10-20）

- 已由匹配项目的 UE 5.8.2 编辑器创建 `/Game/Items/Armor/DA_Armor_1730_{Head,Chest,Hands,Legs}`，数值/槽位/零需求/无词缀按任务配置；四个真实 SkeletalMesh 及原材质引用加载确认。已创建 `/Game/Items/Loot/BP_LootTest_Armor1730`，预填四件定义和既有 BP_WorldItem；后者继承 UmbraWorldItem、Label 引用 WBP_WorldItemLabel 已确认。创建脚本和手工验收见 [Armor1730](Armor1730.md)。
- 最小 C++ 扩展：ItemDefinition 可选骨骼模型软引用；WorldItem 保留静态模型兼容，增加参考姿势组件和包围盒底部补偿；VisualComponent 共用动画/描边。测试生成器只在非 Shipping/Test 权威 BeginPlay 生成一次。不改变装备/GAS、正式敌人概率、角色默认 Mesh 或原有 Content。
- **编译已验证**：UmbraEditor Win64 Development，UHT、编译、链接全部成功；保留非首选 MSVC 14.51 和引擎 Character.h 弃用警告。首次被 Live Coding 拦截，编辑器退出后完整构建通过。未改变模块/Target，无需重新生成项目文件。
- **自动化已验证**：`Umbra.Loot.Armor1730Definitions`、`Umbra.Loot.VisualMeshCompatibility`、`Umbra.Inventory.Transfer`、`Umbra.Equipment.RequirementsAndLifecycle` 全部通过，失败0（3项无警告、1项带临时测试 World 无 context 的销毁警告）。覆盖真实定义与模型、唯一GUID、二次初始化拒绝、实际 TryPickup→PlayerState→Inventory、成功销毁、重复拾取拒绝、静态/骨骼描边切换。报告 `Saved/Automation/Armor1730/index.json`，日志 `Saved/Logs/Armor1730Tests.log`。中间测试夹具误实例化抽象 Controller 的失败已通过具体测试子类修正并复测。
- **无渲染 PIE 已验证**：L_Prototype 内临时添加测试地面和测试 Blueprint，未保存地图。PIE 检查恰好四件防具 Actor，各自正确骨骼模型已加载、组件 Visible=true；结果 `Saved/Automation/Armor1730PIE.json` passed=true，日志 `Saved/Logs/Armor1730PIE.log`。启动/结束日志还有已有 Greystone 输入映射、动画除零、GameplayCue 路径及 RecastNavMesh 提示，未在本任务修改。
- **未验证**：实际屏幕渲染、材质和描边视觉、模型比例/朝向/斜坡/动画地面穿插、真实鼠标点击/远距离导航、背包UI显示及多人竞争/复制。无渲染 PIE 不替代这些人工步骤。骨骼模型无表面碰撞，依赖原根球命中；静态武器表面查询保留。
- Git 差异空白检查通过；四件 DA 和测试 BP 均匹配 LFS。保留用户原有模型目录迁移、WBP_WorldItemLabel 和 M_PP_EnemyOutline 未提交修改。未提交、未推送；生成日志/报告仅在 Saved。


## 地面掉落动画与模型 Hover（2026-10-17）

- 新增 UmbraWorldItemVisualComponent.h/.cpp，WorldItem 持有并复用原 Mesh；仅动画 Relative Transform，三段默认 0.8 秒，结束恢复定义姿态并关闭 Tick。服务器生成时间和窗口关闭状态复制，客户端本地按已过时间插值，实例 ID 防重复；旧物品迟加入静止。
- Hover 同步原标签与 Mesh CustomDepth（默认 Stencil 2），清理/拾取/销毁关闭；敌人 1 不变。RarityColor 仅预留数据接口，实际统一物品颜色需要手工在 M_PP_EnemyOutline 增加 ==2 分支。完整契约和待 PIE 步骤见 [LootAndPickup](LootAndPickup.md)。
- 当前验证：Launcher 确认 UE 5.8.2；UmbraEditor Win64 DebugGame C++ 和 DLL/lib 链接成功（退出码 0），新增反射代码已生成；日志 Saved/Logs/WorldItemVisualDebugBuild.log。保留非首选 MSVC 和引擎 Character.h 弃用警告。Development 构建被当前编辑器 Live Coding 拦截，尚未完成，需要关闭编辑器后重编。
- 源码/文档差异空白检查通过；未新增或运行自动化测试，未执行 PIE、未修改或保存 Content。未改模块/Target。已有用户修改保留；真实 Blueprint/Material 配置及动画、Hover、无 Mesh、网络迟加入/重进相关范围和拾取回归均待编辑器确认。

## 地面模型与纯文字标签（2026-10-16）

- ItemDefinition 新增 WorldDropMesh/Scale/Rotation/Offset；WorldItem 复用 Mesh，异步加载、取消请求与弱回调/版本校验，复用 Label 相对位置为包围盒顶部偏移。Mesh 强制无碰撞/物理/导航影响，拾取球与转移逻辑不变。
- 标签移除背景绑定及背景高亮，品质色用于文字，失效颜色回退 Designer 默认；Hover 按基础色乘亮度并恢复，默认 1.25，无 Tick。NameWrapWidth 默认 240。详见 [Designer 契约](LootAndPickup.md#地面标签原生刷新与-designer-高亮)。
- 本轮验证：关联 Launcher UE 5.8.2，UmbraEditor Win64 Development 的 UHT、C++ 编译及 DLL/lib 链接成功，退出码 0。日志 Saved/Logs/WorldItemPresentationBuild.log。保留非首选 MSVC 与引擎 Character.h 弃用警告。源码/文档核对及 git diff 检查；未修改模块/Target。
- 未新增或运行自动化测试，未启动编辑器/执行 PIE，未编辑或保存 Content。模型真实引用、WBP 布局/Graph 均待编辑器确认。待 PIE 验证姿态/长名称/反复悬停/空模型及失败/加载中销毁/客户端复制/近远拾取/GUID 与词缀保持。
- 以下条目为历史记录，旧 ItemBackground/HoverBackgroundColor 契约已由本节及配置文档替代。

## 地面物品标签原生化

- 本轮仅修改 `UmbraWorldItemLabel.h/.cpp` 与相关文档。ItemName 为必需 BindWidget，ItemIcon/ItemBackground 为可选；C++ 读取实例 Definition 的名称、品质色和图标，空定义清旧内容，无图标折叠 Image；不改实例、不重新随机。
- 原生缓存首次构造的 Designer 背景 Brush/BrushColor，刷新从缓存恢复后应用可配置 Hover，离开/无效数据/析构恢复；重复 Construct 不重采高亮色。构造前 SetItem 暂存，构造后刷新；无 Tick、无新增委托。BP_RefreshItem 仅在原生刷新后作可选视觉扩展。
- 审查确认 WorldItem 原有初始化、BeginPlay、OnRep、Hover → InitWidget/SetItem 路径可复用，未修改组件、碰撞或拾取代码。WBP 只需 Designer 命名控件、Is Variable、鼠标穿透与 Widget Class 配置，不需要 Graph。详见 [Designer 契约](LootAndPickup.md#地面标签原生刷新与-designer-高亮)。
- **编译通过**：LauncherInstalled.dat 确认关联 UE 5.8.2，原项目 UmbraEditor / Win64 / Development UHT、C++、DLL/lib 链接成功，退出码 0；日志 `Saved/Logs/WorldItemLabelNativeBuild.log`。保留非首选 MSVC 和引擎 Character.h 弃用警告。未修改模块/Target。
- **验证边界**：未新增或运行自动化测试，未运行 PIE，未打开/修改/保存 Content；真实 WBP、重复 Construct、客户端复制及视觉效果仍待编辑器确认。保留已有源码、Tests、资产和文档修改，未提交/推送。

## 2026-10-10 Tooltip 抖动与剑/锤比例修复

- 原因：C++ 每件物品按自己的自然高度计算整体缩放，内容长短直接改变字体/图标比例；外层 `SScaleBox(ScaleToFit)` 又让上一帧分配区域和缩放参与文字测量，存在多帧布局反馈。
- 修复：`SUmbraTooltipViewport` 将自然布局与视口 RenderTransform 分开；`ViewportFitReferenceSize` 默认 `(400, 1440)` Slate 单位，共用预算内物品使用相同比例，超出预算仍应急缩小保留全部内容。参数来源与维护步骤见 [ItemTooltipUI](ItemTooltipUI.md)。不改玩法或数据构建器。
- 资产说明：诊断过程中曾通过 UE 5.8.2 调整 `WBP_ItemTooltip.ScaleBox_0` 的 Stretch/UserSpecifiedScale；收到用户要求后已通过同版本编辑器恢复为 `ScaleToFit / 1.0` 并重新编译保存。保留用户原有外层宽 400、内层宽 500、ScaleBox Both 和其他布局，最终修复不依赖资产属性调整。恢复记录 `Saved/Logs/TooltipAssetRestore.log`；资产经历了编辑器重存，不能宣称二进制从未变更。
- 编译：UE 5.8.2 `UmbraEditor Win64 Development` 构建成功，日志 `Saved/Logs/TooltipStabilityBuild.log`。无模块/Target 修改，无需刷新 Rider 工程。
- 定向验证：`TooltipViewportFit`、`TooltipLayoutStability`、`TooltipDesignerPreview`、`TooltipReadOnly`、`Classification`、`IdentityAndRequirements` 全部通过（5 Success + 1 SuccessWithWarnings，唯一警告为引擎 HTTP 连通性请求超时；退出码 0）。真实 WBP 的剑/锤/剑切换覆盖 5 组视口、4 档 DPI、每组 60 次 prepass/paint，检查稳定后的边界、位置尺寸和实际绘制图标大小；共 3600 次布局/绘制。报告 `Saved/Automation/TooltipLayoutVerified/index.json`，日志 `Saved/Logs/TooltipLayoutVerified.log`。
- 扩展数据回归未全通过：`DefinitionAndScaling` 因现有非法伤害范围诊断未被测试预期捕获而失败；`Formatting` 的旧统计断言期望 24 行，当前为 23 行。这两项不涉及本轮布局路径，未改动以掩盖失败。初轮报告 `Saved/Automation/TooltipStabilityFinal/index.json`（其中布局失败已在最终版本修复）。
- 未验证：已尝试打开编辑器检查，窗口随后关闭，未完成真实 PIE 悬停/鼠标、窗口拖动和网络验证。NullRHI 布局/paint 回归不能代替 GPU 视觉检查。未提交/推送，保留工作区已有修改。

## 2026-10-10 物品掉落与拾取第一阶段

- 新增 LootTable、持有完整实例的复制 WorldItem、WorldItemLabel 原生基类；敌人权威 Die 一次触发，加权选择/概率/数量上限 16，可达地面散布，无美术路径和 Content 修改。
- 点击物品复用现有导航与攻击取消/单条指令队列，有限接近计时器；Controller 最小 Server RPC 只传目标引用。WorldItem 校验状态/距离，PlayerState 事务入口复用 Inventory.AddInstance，保留 GUID/RolledAffixes，成功后才销毁。Inventory OwnerOnly/UI 事件链不变；DefaultEngine 开启客户端导航查询。
- 配置规则、失败边界、蓝图手工接线和待执行 PIE 步骤见 [LootAndPickup](LootAndPickup.md)。所有原有未提交修改保留，未提交/推送；未修改模块/Target，无需刷新 Rider 工程。
- **编译验证**：LauncherInstalled.dat 与 Build.version 确认 UE 5.8.2；原项目 UmbraEditor / Win64 / Development 完成 UHT、C++、DLL/lib 链接，Result: Succeeded。日志 `Saved/Logs/LootAndPickupBuild.log`。新增局部命名遮蔽及 GetPawn TObjectPtr 推导错误已修复；仍有非首选 MSVC 14.51 和引擎 Character.h 的既有弃用警告。
- **未验证**：按要求未新增或运行自动化测试；未运行 PIE、未打开/保存 Content、未验证真实标签/鼠标/地图导航/多人竞争与远程客户端。用户按指南配置蓝图后验收，不能把编译成功视作玩法或网络通过。

## 2026-10-09 武器伤害区间、实例离散词缀与 Tooltip AffixEntry

- 完成 WeaponProfile 兼容区间、DerivedStats 均值参考与服务端 WeaponChannels 单次采样；旧 BaseDamage、Legacy/ExplicitChannels、A/X 和单次扣血链保留。
- 新增 FUmbraItemInstance 与离散候选/实际档位，接入背包创建、完整实例转移/回滚、装备 GE 和注销恢复；Inventory/Equipment 实例快照 OwnerOnly。新增 UmbraTooltipAffixEntry，普通属性/A 增伤同区同样式，X 投影独立 SpecialEffects。配置、单位、准确绑定与待 PIE 步骤见 [ItemInstanceAffixes](ItemInstanceAffixes.md)。
- 验证：使用 LauncherInstalled.dat 确认的 UE 5.8.2，原项目 UmbraEditor / Win64 / Development 最终编译、UHT、DLL/lib 链接成功（Result: Succeeded，退出码0）；日志 Saved/Logs/ItemInstanceAffixesBuild.log。首次沙箱 UBA 缓存写入权限失败，获授权后重跑；新控件 Visibility 参数遮蔽错误已修复。仍有既有 MSVC 非首选版本和引擎 Character.h 弃用警告。
- 源码/文档 git diff --check 及受影响 Markdown 文件链接目标检查通过；Content 与 Tests 无本轮修改，原有四个文件未提交修改保留。未修改模块/Target，无需重新生成 Rider 工程。
- 按要求未新增、未运行自动化测试；未打开编辑器、未执行 PIE、未确认 WBP 资产绑定或多人网络。真实伤害范围、同 GUID 词缀稳定、装卸与失败回滚、GE 移除、OwnerOnly 网络、Tooltip 外观仍待人工验收。没有提交/推送。

## 2026-10-08 Unity 合并编译名称冲突修复

- 修复物理/类型伤害执行器的匿名命名空间 `Captures` 重名，以及 Tooltip 与 EquipmentComponent 的 `Nonnegative` / `ValidSlot` 重名。将伤害捕获函数分别命名为 `PhysicalDamageCaptures` / `TypedDamageCaptures`，Tooltip 校验函数增加 `Tooltip` 前缀，并更新调用；规则与数值计算不变。匿名命名空间不能隔离同一个 Unity 翻译单元内的同名函数。
- **构建验证**：UE 5.8.2 UmbraEditor Win64 Development 增量构建成功；随后使用 `-ForceUnity -DisableAdaptiveUnity` 构建成功，并检查生成的 Module.Umbra.1.cpp / Module.Umbra.2.cpp，确认原冲突文件确实被分别合并编译。日志为 Saved/Logs/UnityCollisionBuild.log 与 Saved/Logs/UnityCollisionBuildFullUnity.log。最初沙箱构建因 UBA 缓存目录权限失败，授权后重跑成功；仍有既有 MSVC 非首选版本和引擎 Character.h 的 GetMovementBase 弃用警告。
- **自动化验证**：NullRHI 编辑器运行 `Umbra.Damage.` 与 `Umbra.Items.Tooltip.`，8/8 Success、0 测试警告、0 失败，退出码 0。报告 Saved/Automation/UnityCollision/index.json，日志 Saved/Logs/UnityCollisionTests.log。源码/文档 `git diff --check` 通过。
- **未验证**：真实 PIE、UI 视觉/鼠标输入及多人网络；本次仅修复编译符号冲突，未修改 Content 资产或构建配置，未提交/推送。

## 2026-10-06 Tooltip 视口适配修复

- 修复仅钳制位置却未处理 tooltip 自身超高/超宽，以及桌面绝对坐标与视口局部坐标混用的问题。运行时整体等比缩小到视口内，使用缩放后尺寸定位；显示期间仅跟踪布局、槽位与视口变化，保留所有数据行和鼠标穿透。
- 修改 UmbraItemTooltip、背包/装备 Tooltip 接入及 UI 测试，新增 `Umbra.UI.Items.TooltipViewportFit`。当前契约、参数来源和 PIE 验收见 [ItemTooltipUI](ItemTooltipUI.md)。未修改 Content，未提交/推送，保留已有工作区修改。
- 验证：UE 5.8.2 UmbraEditor Win64 Development 构建成功。首次编译的 FVector2f/FVector2D 显式转换问题已修正。最终定向回归 7/7 Success、0 警告、0 失败，包含新增 TooltipViewportFit、DesignerPreview、ReadOnly 和四项数据测试；报告 Saved/Automation/TooltipViewportVerified/index.json，日志 Saved/Logs/TooltipViewportVerified.log。源码/文档 diff 空白检查通过。
- 完整 UI 回归未通过：原有 TooltipHover 仍通过 Slot.GetToolTip 读取实例，与已经使用 AddToViewport 的接入不一致；原有 TooltipLifecycle 把 ScalingRows（UniformGridPanel）强转 VerticalBox 导致中止，记录于 Saved/Logs/TooltipViewportFit.log。本轮保留这些旧测试，未宣称全套通过。未执行实际 WBP 视觉、真实 PIE 鼠标/窗口缩放或网络验证；需重启加载新 DLL，并 Compile WBP_ItemTooltip 后检查 NativeTick 和四边显示。

## 2026-10-05 Tooltip 第三阶段：品质背景与正式 Hover（验证中）

- ItemDefinition → 三个 Builder → TooltipData 新增独立 TooltipQualityBackgroundColor（默认 White）。quality_bg / SlotBackground 仅 Tint；Brush 保留，Icon 不继承背景色；名称/品质文字用 RarityColor。Designer Preview 契约保持。
- InventoryMenu / EquipmentMenu 新增 ItemTooltipClass，原生 Slot Hover → 菜单重取最新快照 → Builder → 缓存一个 Tooltip → SetToolTip。校验真实来源、所属 PS、索引/槽、GUID、Definition；不自动选择背包装备目标槽。快照、组件与页面失效立即清空；四主属性/装备事件合并到一次 GameThread 任务刷新需求，无 Tick/网格重建/游戏状态修改。
- 本轮修改文件：Items/UmbraItemDefinition.h、UmbraItemTooltipData.h/.cpp；UI/Items/UmbraItemTooltip.h/.cpp；InventoryMenu.h/.cpp、InventorySlot.h/.cpp、新增 UmbraInventoryTooltip.cpp；EquipmentMenu.h/.cpp、EquipmentSlotWidget.h/.cpp、新增 UmbraEquipmentTooltip.cpp；UI/UmbraCharacterMenu.cpp；Tests/UmbraItemTooltipUITestTypes.h、新增 UmbraItemTooltipHoverTests.cpp；Architecture、ItemTooltipData、ItemTooltipUI、InventoryFoundation、EquipmentUIBinding 与本记录。
- 当前验证状态：首轮编译发现 UWidget.Slot 遮蔽与 UObject→ItemDefinition 参数类型问题，已修复并通过相关 C++ 编译；随后原项目 DLL 链接被正在运行的 UnrealEditor 占用（Saved/Logs/TooltipHoverBuildFixed.log）。已请求用户保存关闭。后续生命周期/测试补充尚待最终构建和自动化，不能视为验证通过。
- 未修改/保存 Content，未提交/推送；真实 WBP Designer/PIE 鼠标路由、滚轮、视觉和网络仍待人工验收。配置及详细四组 PIE 清单见 [ItemTooltipUI](ItemTooltipUI.md)。

## 2026-10-05 Tooltip 最小 Designer Preview 修复

- UUmbraItemTooltip.RefreshDisplay在IsDesignTime()下仅保持自身HitTestInvisible并关闭焦点，提前返回，保留已有Designer文字/图标/静态行及区域设计显隐。不生成ItemDefinition、GUID、属性或需求，不把预览标为有效数据，不发送数据变化事件；运行时Set/Clear与无效数据Collapsed契约不变。未修改Content（包括用户新建的Content/UI/Tooltip）、未新增输入/拖动/Tick。
- 新增Umbra.UI.Items.TooltipDesignerPreview，验证Title/Legendary/285及静态行在重复PreConstruct后保留，预览数据仍无效；运行时清除占位、真实数据覆盖及Clear后折叠。首轮仅测试错误假定VerticalBox默认Visibility为Visible而失败，已改为验证其原始设计显隐值保持不变。
- UE5.8.2 UmbraEditor Win64 Development构建成功，原项目DLL已更新，日志Saved/Logs/TooltipDesignerBuildFinal.log。最终Tooltip专项及数据/生命周期回归7/7 Success、0警告/0失败，报告Saved/Automation/TooltipDesignerFinal/index.json；源码空白和文档diff检查通过。未进行实际WBP Designer视觉、真实PIE或网络验证；此前静态占位若已被旧预览实例清空，重新打开Designer检查。使用说明见[ItemTooltipUI](ItemTooltipUI.md)。

## 2026-10-04 统一物品 Tooltip 第二阶段：分类与 UI 基础

- ItemDefinition新增显示专用ItemCategory/WeaponType，默认Unknown，枚举显式稳定数值；旧资产按有效WeaponProfile/AllowedSlots/普通物品后备。类型和六级品质均本地化；分类冲突输出带资产路径的警告及ClassificationWarnings，不改资产、不改变槽位/动作/伤害规则。三个Builder入口统一携带分类和已格式化的标题/伤害/评级/需求/重量文本，原GUID、原始StatLine、失败与要求契约保留。
- 新增UUmbraItemTooltip（SetTooltipData/ClearTooltipData/GetTooltipData/BP_TooltipDataChanged）和UUmbraTooltipStatEntry（SetEntryText/Text+Style）。前者只写绑定控件、重建动态行和显隐区域，后者只显示已格式化文本及可配置状态颜色。无效数据、切换、重复Construct、Destruct清理不保留旧条目；整树HitTestInvisible、不可聚焦，无Tick/轮询/拖动/父窗口操作。默认StatEntryClass为空时使用原生TextBlock降级；所有有效物品显示零或实际重量。
- **构建成功**：实查项目关联UE5.8.2，原项目UmbraEditor / Win64 / Development；最终日志`Saved/Logs/ItemTooltipUIBuildVerified.log`，DLL已更新。首次完整构建与测试加入后的构建均通过；保留已有MSVC14.51非首选版本和引擎GetMovementBase弃用提示。
- **实际测试过程**：第一次新增UI测试未保存TakeWidget返回的Slate引用，立即触发Destruct清空后CastChecked空行导致进程中止（`ItemTooltipUITests.log`）；改为持有Slate引用后TooltipLifecycle通过。第二次TooltipReadOnly测试在已初始化的测试World中重复InitializeComponent触发引擎断言（`ItemTooltipUITestsFinal.log`）；改为HasBeenInitialized检查。两处均为测试夹具修正，没有修改生产装备/ASC规则。
- **最终自动化**：`Saved/Automation/ItemTooltipUIVerified/index.json`，日志`Saved/Logs/ItemTooltipUITestsVerified.log`；33/33 Success，32项无警告，1项既有警告，0失败/0未执行。新增`Umbra.Items.Tooltip.Classification`、`Umbra.UI.Items.TooltipLifecycle`、`Umbra.UI.Items.TooltipReadOnly`均无警告；第一阶段3项Tooltip及Inventory/Equipment/Attributes/Damage、相关UI/CombatInfo回归全部通过。唯一警告仍是`Umbra.UI.Equipment.PageVisibility`测试空菜单0/10槽位配置提示。
- **新增覆盖**：全部分类与14种具体武器类型本地化、六级品质/Epic、真实旧DA_Item_TestSword默认兼容、火焰伤害与单手剑分类独立、三个入口分类传递；有效标题/颜色/区域、None评级过滤、曲线参考说明、同一Stats列表、Unknown需求、空故事/效果折叠、零重量、无效数据清空、切换/重复刷新/构造析构、可选绑定缺失/原生行降级、行颜色复位、文本不被UI重算、命中测试不可见状态和Inventory/Equipment/GAS无副作用。
- **未验证**：实际WBP_ItemTooltip/WBP_TooltipStatEntry尚未创建，因此未执行它们的蓝图编译、素材图表审查、渲染/DPI/字体/动画、真实PIE鼠标和滚轮、正式悬停以及网络验证。原生测试使用临时WidgetTree和NullRHI，不替代完整UI验收；素材残留拖动/隐藏其他窗口逻辑需用户手动排除。
- 本轮未修改Content、Config、InventoryComponent、EquipmentComponent、PlayerState、DerivedStats或伤害规则，未提交/推送。全部文件清单、准确BindWidget名称/类型、推荐层级、Class Defaults、编辑器步骤及下一阶段Tool Tip Widget接口见[ItemTooltipUI](ItemTooltipUI.md)。下文第一阶段“不创建Widget”为历史范围。
- **静态检查**：13个本轮源码/专题文件行尾空白检查通过；入口文档git diff --check通过，五份受影响文档148个相对链接存在性检查通过（未验证锚点渲染）。已检查前后Git状态，保留既有未提交内容，生成日志/二进制仍在忽略目录。

## 2026-10-04 统一物品 Tooltip 第一阶段：数据与格式化

- 新增 FUmbraItemTooltipData 与三个 BlueprintPure 构建入口（定义、背包实例、已装备实例）；保留原GUID、完整来源/属性/单位/伤害条件，失败返回全新空数据。复用库存快照校验与槽位标题后备，不创建 Widget、不接悬停或对比、不修改Content。
- ItemDefinition 新增独立 ItemLevel=1、六级 Rarity=Common、可选 FlavorText；品质明确数值0..5，Epic=3，保留既有颜色/背景/框。WeaponProfile 四维可手动覆盖评级（可显式None）；默认按基础伤害加权系数自动S/A/B/C/D，集中Game配置阈值，曲线只标记参考强度。原伤害、GAS与DerivedStats算法不变。
- Equipment.QueryRequirements与正式Refresh共享排除自身/目标槽GE的过滤规则，区分等级禁止、主属性惩罚、满足和上下文未知；倍率读取组件配置。所有属性在统一列表保留Intrinsic/FixedAffix来源；攻速/暴击百分比、移速cm/s、类型抗性评分、A比例/X因子和双方标签/攻击来源/暴击/易伤条件统一格式化。CombatInfo沿用原渲染参数并复用提取的数字函数。
- **构建**：已实查Launcher安装记录的UE5.8.2；UmbraEditor / Win64 / Development原项目构建成功，DLL已更新，日志 `Saved/Logs/ItemTooltipBuild.log`。最初沙箱构建因ProgramData缓存权限中止；首次沙箱外链接因用户编辑器占用DLL失败，用户保存关闭后重新构建成功。保留MSVC14.51非首选版本提示，初次全量编译也有既有引擎GetMovementBase弃用警告，无本轮编译错误。
- **自动化**：`Saved/Automation/ItemTooltip/index.json`，日志 `Saved/Logs/ItemTooltipTests.log`；30/30 Success（29项无警告、1项带既有警告），0失败、0未执行。新增 `Umbra.Items.Tooltip.DefinitionAndScaling`、`Formatting`、`IdentityAndRequirements` 全部无警告，覆盖真实旧DA_Item_TestSword读取默认字段、品质序号、等级独立、九通道/总基础、加权/阈值/零值/曲线/手动覆盖、全部词缀单位与A/X条件、过滤自身GE（含倍率情形）、同定义不同GUID/非法数据/过期装备快照、构建前后Inventory/Equipment/GAS不变。
- **回归范围**：Umbra.Attributes（4）、Damage（4）、Equipment（2）、Inventory（2）、UI.Inventory（4）、UI.Equipment（6）、UI.CombatInfo（3）、UI.Items.Presentation（1）、UI.CharacterStats.PrimaryRows（1），加新增Tooltip（3），合计30。唯一警告为既有 `Umbra.UI.Equipment.PageVisibility` 的空测试菜单0/10槽配置提示；没有把它列为新增Tooltip警告。
- **未验证**：真实地图PIE、鼠标输入/渲染、网络/远程客户端；本次为NullRHI编辑器自动化，不能替代视觉验收。完整客户端穿戴前逐项需求预览未实现（现有Equipment仅权威绑定ASC），复制快照可提供聚合主属性状态。真实资产除测试读取旧默认字段外的蓝图内容及视觉配置均待编辑器确认。本轮不创建或修改Content资产，不提交/推送，保留用户原有工作区改动。
- 字段/API、完整格式表、文件清单、配置来源与覆盖顺序，以及第二阶段UUmbraItemTooltip/WBP_ItemTooltip接入见[ItemTooltipData](ItemTooltipData.md)。下文“不含Tooltip”为历史阶段记录。
- **静态检查**：本轮新增/修改源码与专题文档无行尾空白；受影响入口文档的git diff --check通过，四份文档132个相对链接存在性检查通过（未验证锚点渲染）；已复查前后Git状态，生成的构建/测试输出仍在忽略的Binaries/Intermediate/Saved目录。

## 2026-10-04 背包与装备 UI 交互闭环、初始物品

- 复用既有Inventory快照、容量、网格列数和SetItemDefinition/ClearItem；新增NotReady/Ready/InvalidSnapshot区分，背包与装备按GUID保留同实例选择，移除/换人/无效数据清除，Destruct清显示但保留可重验的选择身份。PlayerController.OnRep_PlayerState补发背包上下文通知。没有Tick、轮询、Text Binding或布局重建。
- 背包左键选择，原生双击一次提交到PlayerState.EquipFromInventory；空格不提交。单合法槽直接使用，多合法槽仅唯一空槽自动选择；多个空槽返回SlotSelectionRequired并提供RequestEquipInSlot显式接口；全部占用不替换。LastEquipResult/Message与BP_EquipFinished提供可本地化反馈。
- 装备右键经PlayerState.UnequipToInventory检查容量和快照GUID，成功返还同一实例，失败不清格子。BP_UnequipFinished保留原签名，但成功实例已在背包，禁止再次AddItem。准确转移结果在LastUnequipTransferResult，旧枚举将InventoryFull等映射为Failed。转移入口增加重入/库存广播保护；修复旧OutReturnedItem读取临时快照悬空指针。
- 按追加要求，DefaultGame.ini配置DA_Item_TestSword/DA_Item_TestMace为InitialInventoryItems。PlayerState.BeginPlay在权威端只发放一次到背包，不自动装备；重开菜单、重复初始化和组件重注册不补发。可由PlayerState BP显式覆盖清单。加载失败/容量不足记录警告并跳过，不轮询补发。
- **分步验证**：背包绑定构建通过，Umbra.UI.Inventory 3/3 Success（Saved/Automation/InventoryUIBinding）；双击穿戴构建通过，背包及Transfer 5/5 Success（Saved/Automation/InventoryEquipUI）。初次新增快照用例错误地向数组追加自身引用触发容器断言，已改为复制后追加；随后通过，不隐藏失败记录。
- **返还与初始物品首轮**：UE5.8.2 UmbraEditor Win64 Development构建通过；27/27 Success，0失败（含2项既有警告，Saved/Automation/InventoryEquipmentUI）。实际加载BP_UmbraPlayerState及两个ItemDefinition，验证配置继承、两件入包、独立GUID、初始化不复制/不补回、无自动穿戴。最后新增的重开选择用例发现Construct中绑定前空快照清除选择，已调整绑定顺序并回归通过。
- **最终验证**：UE5.8.2 UmbraEditor Win64 Development构建通过，原项目DLL已更新，日志Saved/Logs/InventoryEquipmentUIBuildFinal.log。31/31 Success，0测试错误，报告Saved/Automation/InventoryEquipmentUIFinal/index.json，日志Saved/Logs/InventoryEquipmentUITestsFinal.log。覆盖Inventory/Equipment/Attributes/Damage全部相关用例及CombatInfo、选择、表现、预览生命周期等回归；新用例无警告，Maintenance保留6条既有动画警告、PageVisibility保留1条空测试菜单警告。构建保留既有MSVC非首选版本/引擎弃用提示。git diff --check与文档相对链接检查通过。
- **未验证**：实际WBP鼠标路由/渲染、真实PIE、Listen Server运行及远程客户端网络。原生测试调用真实鼠标处理函数，不等于真实窗口输入通过；滚轮与人物预览视觉需人工确认。远程请求RPC与选槽弹窗未实现；不扩展拖放、Tooltip、掉落、存档、排序或伤害规则。
- 未修改Content资产，保留原有未提交代码/资产；未提交或推送。配置、API审查、完整文件清单与编辑器/单人PIE操作见[InventoryEquipmentInteraction](InventoryEquipmentInteraction.md)。下文同日早期“UI未接转移”等描述为历史阶段状态。

## 2026-10-04 背包↔装备权威转移

- PlayerState新增EquipFromInventory(Slot, InstanceId)与UnequipToInventory(Slot, ExpectedInstanceId, OutReturnedItem)，以及GetInventoryComponent/GetEquipmentComponent只读访问。转移统一协调两个组件：装备成功后才消费背包，卸装成功后才放回背包；槽位占用、背包满、重复GUID、未知/过期身份在修改前拒绝，意外失败走回滚并返回TransferFailed。GUID全程不变，失败不丢物品。EUmbraTransferResult覆盖全部分支。
- 本轮直接构建主项目并更新DLL；编辑器已关闭，无需再提示“关闭编辑器重编译”。未新增UI入口，装备页右键和背包点击仍沿用旧原型，尚未接转移接口。详见[InventoryTransfer](InventoryTransfer.md)。
- **构建通过**：UE5.8.2 UmbraEditor Win64 Development，主项目日志Saved/Logs/InventoryTransferBuild.log。仅保留既有非首选MSVC与引擎GetMovementBase弃用提示，无新错误。
- **自动化**：新增Umbra.Inventory.Transfer；结果见Saved/Automation/InventoryTransfer/index.json。覆盖未知GUID、非法身份、成功装备并消费背包、槽位占用、错误槽位、成功卸装返还并保留GUID、过期GUID、重复实例拦截、背包满拦截。既有装备/词缀/属性/伤害/UI回归见该报告。
- **未验证**：真实WBP、PIE与多人网络复制；由用户后续编辑器验收。未修改Content资产；未提交/推送。

## 2026-10-04 InventoryComponent与背包实时数据

- 新增PlayerState原生InventoryComponent，最小非堆叠存储包含物品定义、稳定GUID、固定槽位索引和容量。默认InitialCapacity=96，首次注册限制0..512；AddItem/RemoveItem仅允许权威端，拒绝非法/重复身份、无效定义、满容量和广播重入，移除不移动其他槽位。快照OwnerOnly复制，无客户端请求RPC、存档或装备转移。
- InventoryMenu默认绑定当前PlayerState，事件驱动物品图标、品质背景/框和真实占用容量；未就绪显示“—/—”。菜单/Pawn/组件生命周期重绑，无Tick；同实例保留选择，移除清除选择。原InventoryCapacity仅用于Designer/关闭绑定的展示原型，运行时由组件决定。接入说明见[InventoryFoundation](InventoryFoundation.md)。
- **构建通过**：UE5.8.2 UmbraEditor Win64 Development，Saved/DamageBucketsValidation独立副本，日志Saved/Logs/InventoryFoundationBuild.log。首轮重复成员声明已修正后构建成功；保留既有MSVC非首选与引擎弃用提示。原编辑器运行中，原项目DLL未替换；用户保存关闭后需重编译原项目。原Source文件与验证副本哈希一致，副本保留此前额外诊断测试源，本轮未运行该诊断。
- **28/28 Success，0测试错误**：Saved/Automation/InventoryFoundation/index.json，日志Saved/Logs/InventoryFoundationAutomation.log。新增Umbra.UI.Inventory.LiveStorage覆盖满容量/重复GUID/非法输入/未注册拒绝、固定槽位和空格复用、同定义多实例、注销重注册保留、UI延迟上下文/计数/实例/选择、重复构造、关闭重开、换PlayerState解绑。新测试无警告；Maintenance保留6条、PageVisibility保留1条既有警告，其他26项无警告。已有装备卸装、词缀、属性、伤害与UI回归通过，源码/文档空白检查通过。
- **未验证**：真实WBP接线/外观/输入、PIE与多人网络复制。未修改Content资产或布局，未提交/推送。当前卸装仍不自动返还背包；下一阶段需接权威背包↔装备转移，统一验证身份、槽位与返还空间，不能用两个独立蓝图调用模拟原子交易。

## 2026-10-04 装备页右键卸装与结果反馈

- 用户结束UI拖拽问题排查，继续下一阶段。本轮未修复拖拽资产，新增EquipmentSlot原生右键请求、EquipmentMenu活动页/归属/锁定/数据来源检查、EquipmentComponent.TryUnequipInstance槽位与GUID校验。成功复用原卸装GE清理及派生/快照广播，拒绝不提前清空UI；保留左键选择与hover，无Tick。BP_UnequipFinished返回结果、原物品定义/GUID与Message，LastUnequipMessage可读。接线和验收见[EquipmentUIBinding](EquipmentUIBinding.md)。
- 边界：只有权威端修改，未新增客户端RPC；没有InventoryComponent，不自动转移到背包或持久化卸下物品。返回的实例信息供后续权威物品转移接口接入，不能宣称已入背包。AppliedInvalid代表卸下已执行但后续快照无效，其他失败返回空物品。
- **构建通过**：UE5.8.2 UmbraEditor Win64 Development，Saved/DamageBucketsValidation独立副本，日志Saved/Logs/UnequipInteractionBuild.log。原编辑器运行中，未替换原项目DLL；用户需保存并关闭编辑器后构建原项目。所有原项目Source文件与验证副本逐文件哈希一致；副本保留此前仅用于诊断的额外测试文件，本次未运行其诊断测试。编译保留既有非首选MSVC及引擎GetMovementBase弃用提示。
- **27/27 Success，0测试错误**：报告Saved/Automation/UnequipInteraction/index.json；日志Saved/Logs/UnequipInteractionAutomation.log。扩展Umbra.UI.Equipment.LiveSnapshot覆盖原生右键到组件、空槽重复操作、锁定/外来槽位、旧GUID及手工视图拒绝、无效GUID、原实例返回、页面未激活、未通知的PlayerState切换，测试无警告。属性、伤害、固定词缀、UI与调试GE相关回归通过；Maintenance保留6条既有警告，PageVisibility保留1条既有警告。
- **未验证**：真实WBP鼠标路由、Tooltip/视觉、PIE及多人网络；由用户后续进行编辑器验收。源码/文档空白检查通过。未保存或修改Content，保留已有资产及其他工作；未提交/推送。

## 2026-10-04 槽位图标刷新与物品品质贴图

- 用户反馈主手图标不显示，并要求装备/背包槽背景和品质框由物品信息配置。ItemDefinition.Presentation新增SlotBackgroundTexture、RarityFrameTexture；共享FromDefinition投影及ItemSlotVisual负责图标/背景/品质框。贴图按白色Tint显示，背景缺失恢复Designer默认，品质框缺失兼容原默认Brush+RarityColor；替换和清空不残留上一件物品图。未引入随机品质或背包所有权逻辑。
- 原EquipmentSlot在写入Icon之后执行BP_RefreshVisual，允许旧蓝图再隐藏/覆盖图标；改为BP交互样式先执行，C++最后落实物品层。InventorySlot原先无条件隐藏物品层，现提供SetItemDefinition/ClearItem/HasItem/GetItemDisplay，同样从物品定义取图；数量、已装备标记和InventoryMenu容量计数仍未接真实背包。没有Tick，未修改Content。
- **构建通过**：UE5.8.2 UmbraEditor Win64 Development，独立副本Saved/DamageBucketsValidation，日志Saved/Logs/ItemPresentationBuild.log。原编辑器运行中，因此原项目DLL未替换；需用户保存并关闭编辑器后在Rider重编译原项目，再使用新增反射字段。保留引擎弃用和非首选MSVC提示。
- **27/27 Success，0测试错误**：前轮24项+Umbra.UI.Inventory.EmptyGridLifecycle、CharacterMenuComposition、Umbra.UI.Items.Presentation。报告Saved/Automation/ItemPresentation/index.json，日志Saved/Logs/ItemPresentationAutomation.log。Maintenance原有6条警告、PageVisibility原有1条警告，其余25项无警告。新测试验证两个槽位图标/品质资产、贴图不叠乘颜色、替换缺失贴图回退、清空及交互状态，并只读加载已保存WBP_EquipmentSlot，确认其MainHand实例ItemIcon资源及可见性正确。
- **诊断边界**：现有保存的WBP包含可用ItemIcon绑定，修复后槽位级真实蓝图测试通过；未复现当前编辑器PIE中原始完整主手接线状态，不能确认唯一原因就是BP刷新覆盖。未验证未保存的蓝图、实际主菜单到主手的PIE状态、贴图视觉/遮挡、多人网络。检查MainHand枚举、已穿戴ItemDefinition、EquipmentDataReady、父容器可见性及Brush/Visibility绑定的步骤见[EquipmentUIBinding](EquipmentUIBinding.md)。
- 保留现有用户资产改动（含WBP_EquipmentSlot及Equipment_Icon目录），无资产保存、提交或推送。后续需重编译后配置物品Presentation，并在两个槽位确认背景→物品图→透明中心品质框的层次。

## 2026-10-04 固定词缀与装备效果

- 用户暂不能进行编辑器测试，明确选择继续固定词缀与装备效果。ItemDefinition新增16种既有属性的AttributeBonuses白名单和复用FUmbraDamageBonus的DamageBonuses；四维沿用PrimaryBonuses，AD/AP仍派生，未新增GAS属性、随机生成或背包系统。配置来源、单位和验收见[EquipmentAffixes](EquipmentAffixes.md)。
- 每实例仍一个Infinite原生EquipmentEffect句柄，二十个SetByCaller Modifier承载四维、固有防御及固定属性；装备专用GE组件从Spec.Context.SourceObject读取只读ItemDefinition的A/X，统一结算和面板摘要通过GetBonuses复用数据。需求惩罚只影响固有防御，固定防御词缀完整生效；非法重复属性/数值/增伤配置在替换前拒绝。卸下、替换、注销清理同一句柄，无Tick。
- **原项目构建通过**：UE5.8.2 UmbraEditor Win64 Development，DLL已更新。最终日志Saved/Logs/EquipmentAffixesBuildFinal.log。修正了测试误调用私有Shutdown（改为销毁组件验证清理），并在无界面启动中发现且修复构造GE时AddComponent内部NewObject导致的启动断言，改用命名CreateDefaultSubobject。最终启动及测试进程退出码0；保留既有MSVC非首选工具链提示。
- **24/24 Success，0测试错误**：上一阶段23项加Umbra.Equipment.FixedAffixesAndDamage。报告Saved/Automation/EquipmentAffixesFinal/index.json，日志Saved/Logs/EquipmentAffixesAutomationFinal.log。新测试无警告；Maintenance保留6条既有动画警告，PageVisibility保留1条空测试菜单提示，其余22项无测试警告。
- 新测试验证MaxHealth增加不回血、攻速增量、固有防御惩罚与词缀隔离、真实100→132→156扣血、A摘要及X标志、同GE类不同装备资产来源、重复替换只有两个句柄、非法配置不影响旧装备、卸下回到120及组件销毁后效果/面板清理。原有四维派生、装备需求、伤害兼容、属性初始化、CombatInfo、StatsPanel及装备槽位回归均通过。源码/文档git diff空白检查通过。
- **未验证**：实际DataAsset配置、真实WBP与PIE按键/视觉、多人网络复制；仍由用户稍后验收，未将前阶段UI待测项视为已通过。未修改或保存Content资产，保留既有用户修改；未提交/推送。下一阶段可接装备页卸装交互及结果反馈。

## 2026-10-04 StatsPanel一致性修复与装备槽位实时绑定

- 先修复StatsPanel旧AD/AP占位：八个重叠属性共用UmbraCombatStats::Read，统一来源/精度/单位/“仅存储”语义；AD/AP额外监听DerivedStats快照，四主属性保留局部通知。独立修复构建通过，StatsParity自动化4/4 Success、0错误/警告，覆盖两个页面共享显示与原四主属性回归。日志Saved/Logs/StatsParityBuild.log、StatsParityAutomation.log，报告Saved/Automation/StatsParity/index.json。
- 随后按用户明确选择推进装备槽位UI对接。EquipmentMenu默认订阅所属PlayerState的Equipment快照，按Slot及InstanceId投影到现有槽位，更新名称/图标/颜色/实例GUID/需求状态；ItemDefinition新增Presentation字段，不改变属性。相同实例保留选择，替换或清空移除旧选择；重复槽位不投影。未就绪、无效引用/快照时清空数据且EquipmentDataReady=false；Construct重绑、Destruct解绑、PS/Pawn/ASC变化重绑。组件注销新增无效快照广播，避免陈旧装备显示，无Tick。
- **原项目最终构建通过**：UE5.8.2 UmbraEditor Win64 Development。发现编辑器已关闭后直接构建原项目，DLL已更新，包含本轮StatsPanel修复、装备槽位绑定及上一阶段CombatInfo代码。日志Saved/Logs/EquipmentUIBindingBuild.log、EquipmentUIBindingBuildFinal.log。首轮局部Slot遮蔽UWidget成员且auto指针无法推导TObjectPtr，已改为显式类型EquipmentSlot并重建通过；保留引擎弃用/MSVC非首选版本提示。
- **最终23/23 Success，0测试错误**：上阶段22项加Umbra.UI.Equipment.LiveSnapshot。报告Saved/Automation/EquipmentUIBinding/index.json，日志Saved/Logs/EquipmentUIBindingAutomation.log，退出码0。Maintenance保留6条既有动画警告、PageVisibility保留1条空测试菜单提示，其余21项无测试警告。新测试覆盖已有槽位填充、名字/图标/颜色、GUID、同定义双戒指、需求变化、同实例选择保持/新实例重置、卸下隔离、阻止手工假数据、重复Construct、关闭解绑/重开、ASC失效恢复、PS更换、组件注销清空。
- **未验证**：真实WBP图标/文本/布局、PIE视觉、多人网络。未实现背包拖拽、点击卸装RPC、完整物品Tooltip、模型换装或装备随机词缀。穿戴/卸下仍使用现有组件接口及测试事件；本阶段完成真实数据展示与已有选择行为对接。
- 编辑器只需给ItemDefinition配置Presentation，确认Menu.BindEquipmentData开启，移除旧手填装备数据；保留现有十槽位和预览布局。详细步骤见[EquipmentUIBinding](EquipmentUIBinding.md)，StatsPanel契约见[CharacterStatsPanel](CharacterStatsPanel.md)。本轮未修改Content，保留既有用户/前阶段修改；未提交/推送。

## 2026-10-04 CombatInfo真实数据绑定：第六阶段代码完成

- 用户确认敌人易伤测试通过，继续第六阶段。现有UmbraCombatInfo/CombatStatEntry接入GAS、DerivedStats和Equipment事件，保持原WBP布局和行实例；新增CombatStatData的43个独立行标识及Live/StoredOnly/Placeholder/Unavailable状态。TestValue仅供Designer预览，运行时不伪装真实数据。Utility三绑定可选，三分类折叠独立，关闭页面解绑、重开刷新；Controller通知PlayerState变更，ASC生命周期和Pawn变更重绑。
- AD/AP及有效基础武器伤害读取派生快照（旧模式AD/AP读GAS），负重读取装备快照；类型抗性显示rating，攻速为现有普攻周期下的理论次/秒。伤害模块新增只读A分类摘要，按有效GE等级/层数/抑制状态汇总，全伤/类型/暴击/易伤分别展示；额外条件和X不混入标量，并以*及状态字段提示。旧CriticalDamageMultiplier不进入新暴击加成。无新增GAS属性、UI伤害计算、Tick或Content修改。
- **构建通过**：UE5.8.2 UmbraEditor Win64 Development，因原编辑器仍运行而使用独立验证副本Saved/DamageBucketsValidation。日志Saved/Logs/CombatBindingBuild.log、最终Saved/Logs/CombatBindingBuildFinal.log。原项目DLL未更新，需关闭编辑器并在Rider重建原项目后使用新增反射字段。首次测试代码调用Inhibit接口与UE5.8签名不符，已改用返回句柄及三参数版本，最终编译链接成功；存在既有引擎弃用/MSVC非首选提示。
- **最终22/22 Success，0测试错误**：上一阶段19项加Umbra.UI.CombatInfo.LiveBinding、SectionLifecycle、TestTextWithoutGameplay。报告Saved/Automation/CombatBindingFinal/index.json，日志Saved/Logs/CombatBindingAutomationFinal.log，退出码0。Maintenance既有6条动画警告、PageVisibility既有1条空菜单槽位提示，其余20项无测试警告。
- 新绑定测试验证GAS变化、A分类隔离、旧暴击倍率排除、GE添加/两层叠加/单层及全部撤销/抑制恢复、条件与X提示、四维驱动AD、基础值不含补正、容量事件、PS重绑、ASC失效/恢复、关闭解绑/重开、精确实例名及显式标识优先、类型抗性单位。原分类测试扩展第三组；预览测试首轮因SetDesignerFlags只追加标记而复用Designer实例失败，改用独立运行时实例后通过，未放宽测试文本隔离要求。
- **未验证**：真实WBP逐行身份配置与布局、PIE视觉、多人网络、自然到期专项。无Modifier的A/X GE若运行中直接SetActiveGameplayEffectLevel，引擎不发通用值变化事件；本阶段按移除重施或明确调用NotifyPlayerContextChanged处理，未增加通用等级变更通知框架。跨装备/派生/GAS复制不承诺原子UI更新。
- 数据分类、43行来源、蓝图手动步骤、范围和验收见[CombatInfoBinding](CombatInfoBinding.md)。用户继续负责编辑器验收；本轮未保存Content，保留既有修改，未提交/推送。

## 2026-10-03 敌人易伤GE快捷入口

- 同一Controller开发开关新增7应用/6撤销，默认引用已有GE_TestVulnerable。7即时光标选取未被遮挡、可攻击的UmbraEnemyCharacter，从玩家PlayerState ASC创建Level1 Spec应用到敌人ASC；同目标重复不叠加，切目标撤销上一目标测试效果。保存独立敌人ASC弱引用/句柄，6不影响玩家8/9 Buff；外部同类来源保护、外部移除后可重加、EndPlay清理。无新增Tick/RPC，蓝图可显式传Target调用。配置见[DamageBuckets](DamageBuckets.md#敌人易伤快捷键)。
- **原项目构建成功**：检查时编辑器已关闭，UE5.8.2 UmbraEditor Win64 Development直接更新原项目DLL。日志`Saved/Logs/QuickVulnerableBuild.log`、最终增量`Saved/Logs/QuickVulnerableBuildFinal.log`；保留引擎弃用和MSVC非首选版本提示。
- **最终9/9 Success，0测试错误/警告**：Umbra.Debug.QuickGameplayEffect，Umbra.Attributes下4项，Umbra.Damage下4项。报告`Saved/Automation/QuickVulnerableFinal/index.json`、日志`Saved/Logs/QuickVulnerableAutomationFinal.log`，退出码0。新增断言覆盖四键绑定幂等、易伤资产类解析、敌人Level1/玩家来源、10次重复仅一份加成、非敌人拒绝保留原效果、切敌清理、撤销与玩家Buff隔离、外部来源保护和外部移除后重加。
- 首轮测试世界未InitializeActorsForPlay，导致BlueprintNativeEvent可攻击判断被跳过；补齐世界上下文/初始化后又发现手动InitializeComponent与自动初始化重复，已加HasBeenInitialized判断，最终重建重跑全部9项成功。仅修正测试场景，没有绕过运行时目标检查。
- **未验证**：PIE光标选择/遮挡/实体按键、GE_TestVulnerable资产内部标签配置与实际视觉、多人网络、自然到期/EndPlay专项。自动化用已知原生GE验证应用与句柄，实际易伤资产只确认类可加载。仍由用户编辑器验收；本轮没有编辑或保存Content，保留既有修改，源码空白检查通过；未提交/推送。

## 2026-10-03 测试GE快捷应用与撤销

- 现有Controller新增开发快捷键8/9及BlueprintCallable应用/撤销接口，默认软引用用户已有GE_TestDamageBonuses。权威端从PlayerState获取ASC，以Level1应用并保存句柄；重复按键不叠加、不刷新；按句柄撤销，不移除其它来源。同类效果已由外部应用则拒绝重复；外部移除后允许重新应用；切换PlayerState后下一次应用清理旧ASC，EndPlay清理。无Tick、无远端客户端RPC。配置、蓝图替代接线和日志见[DamageBuckets](DamageBuckets.md#测试ge快捷入口)。没有修改Content资产。
- **构建通过**：UE5.8.2 UmbraEditor Win64 Development，独立验证副本`Saved/DamageBucketsValidation`，日志`Saved/Logs/QuickGEBuild.log`。存在引擎Character.h既有弃用警告；原项目DLL未替换，用户需保存/关闭编辑器并在Rider重建原项目。验证副本全部Source与工作区逐文件哈希一致。
- **19/19 Success，0测试错误**：上一节第五阶段18项加新增`Umbra.Debug.QuickGameplayEffect`。报告`Saved/Automation/QuickGE/index.json`、日志`Saved/Logs/QuickGEAutomation.log`，进程退出码0。Maintenance保留6条动画警告、PageVisibility保留1条空菜单提示，其余17项无测试警告。新增测试覆盖输入绑定幂等、真实测试资产类可解析、Level1、连续10次应用同句柄且仅一份加成、撤销恢复、外部移除后重加、外部同类保护和PlayerState切换清理。
- **未验证**：真实PIE按键分发、GE_TestDamageBonuses内部配置与实际增伤效果、多人网络、自然到期和EndPlay清理专项测试。自动化使用原生已知GE验证应用/撤销行为；真实资产仅验证类可加载。用户负责编辑器验收；未提交或推送，保留已有代码和资产修改。

## 2026-10-03 A/X与暴击易伤：第五阶段代码完成，显式开启

- 用户确认第四阶段测试完成后，本轮接入第五阶段。规则与编辑器步骤见[DamageBuckets](DamageBuckets.md)。新增GameplayEffect内部`UUmbraDamageBonusComponent`与条件化条目，按类型、BasicAttack/Skill、统一暴击、目标易伤及双方Tag Requirements筛选。A按分数加总，X按独立倍率连乘；GAS句柄、等级、层数、移除与Inhibition负责生命周期，无额外Tick或AD/AP写回。
- Typed.UseDamageBuckets默认false，保留第四阶段总暴击倍率。显式开启后使用DamageRules的BaseCriticalMultiplier=1.5、BaseVulnerableMultiplier=1.2，CriticalDamageMultiplier不再参与新规则；额外暴击/易伤增伤仅作为满足条件的A项。新增State.Vulnerable标签，可由目标GE授予。Legacy始终保留旧公式。A/X不会自动接入现有装备生成或CombatInfo。
- 完整伤害仍逐类型计算两层防御、一次IncomingDamage和统一暴击；日志新增A/X/C/V及Buckets/Vulnerable，仍一次总飘字。新GE数据在应用和命中时校验：拒绝Instant/周期GE、负值/非有限值、无效筛选/倍率溢出。普通GE叠层A=N×数值，X=数值^N，移除与禁用后下次命中不再贡献。
- **构建成功**：UE5.8.2，UmbraEditor Win64 Development。因原编辑器仍运行，使用`Saved/DamageBucketsValidation`独立Source/Config/Intermediate/Binaries及Content目录联接，NoHotReloadFromIDE；没有替换原项目已加载DLL。完整日志`Saved/Logs/DamageBucketsBuild.log`，最终测试增量编译/链接`Saved/Logs/DamageBucketsBuildFinal.log`。最终验证副本与工作区全部Source逐文件哈希一致。用户需保存/关闭编辑器并在Rider重建原项目后使用新增反射类。
- **最终18/18 Success，全部0测试错误**：`Umbra.Attributes.DebugInputAndWidget`、`DebugOperations`、`Lifecycle`、`WeaponDerivedPower`；`Umbra.Combat.Maintenance`；`Umbra.Damage.EntryCompatibility`、`Types`、`TypedChannels`、新增`BucketsAndMigration`；`Umbra.Equipment.RequirementsAndLifecycle`；`Umbra.UI.CharacterStats.PrimaryRows`、`DamageNumberLogic`、`PlayerAttributeBarState`；`Umbra.UI.Equipment.EmptySlotIcons`、`PageVisibility`、`PreviewLifecycle`、`SlotBindings`、`SlotContract`。报告`Saved/Automation/DamageBucketsFinal/index.json`，日志`Saved/Logs/DamageBucketsAutomationFinal.log`，退出码0。Maintenance既有6条动画警告、PageVisibility空测试菜单1条槽位提示；其余16项无测试警告，包括新测试。
- 新测试覆盖四种暴击/易伤组合（185/345/258/468）、混合类型X得到603.9、来源隔离、双方标签条件、Buff撤销、两层叠加/移除一层、Inhibit/恢复、可配置基础C/V、CanCritical关闭、旧总倍率9与新基础1.5互不重复、非法GE拒绝、单次扣血及AD不变。
- 首轮旧Maintenance因原生测试PlayerState没有武器派生数据、实际GA_BasicAttack已经由用户切到WeaponChannels而失败；已仅在临时测试角色上按能力模式初始化徒手20派生数据，保留原伤害/命中去重断言，未修改能力资产。测试叠层配置曾遇UE5.8 SetStackingType未导出导致链接失败，改用带说明的兼容字段写入后最终构建通过；无游戏代码绕过检查。
- **未验证**：原编辑器加载本阶段类、增伤/易伤GE资产手动配置、真实PIE、持续时间到期专项测试、多人网络与UI显示。本阶段没有批量新增UI占位属性、完整威能/词缀、特殊AD/AP百分比或CombatInfo绑定。旧面板的CriticalDamageMultiplier仍是旧总倍率，不能当新A区暴击加成显示。
- 本轮未操作编辑器或保存Content，保留用户已有GA_BasicAttack、BP_UmbraPlayerController、BP_UmbraPlayerState、WBP_CombatInfo和Content/Items修改；源码空白/文档链接/验证副本源文件一致性检查通过。未提交/推送；原项目DLL尚未更新。下一步可接CombatInfo真实数据来源与事件订阅。

## 2026-10-03 九类型伤害：第四阶段代码完成，按能力选择模式

- 用户已确认上一阶段装备测试成功；此确认不等于多人复制或全部UI验收。本轮继续实现九类型伤害，迁移步骤、参数来源及公式见[TypedDamage](TypedDamage.md)。未代改用户的能力/装备/Controller蓝图。
- DamageConfig.Typed支持Legacy（默认）、WeaponChannels和ExplicitChannels。武器继承直接使用已补正/惩罚后的各类型明细乘WeaponMultiplier，不再叠加AD/AP；显式类型攻击使用各自Base+AD/AP系数，不隐式加入武器。统一入口选择原生Instant Typed GE，旧GE/旧公式默认保留，来源/测量标记继续独立。
- AttributeSet新增九个实际参与结算的类型抗性rating，默认0、非负、GAS复制/通知完整。新Execution按Armor或MagicResistance及对应类型抗性逐项减伤，共用一次暴击判定，汇总一次IncomingDamage。可选DamageRules资产配置一般防御K、目标等级曲线、类型转换K和默认30%减伤上限。临时等级来源是目标EquipmentComponent.CharacterLevel，无组件时1；不使用技能等级代替目标等级。
- 新模式仍用现有CriticalDamageMultiplier总倍率，未实现A/X或易伤。单个总伤害飘字用最终物理/魔法占比更大侧的现有颜色（平局物理），不扩展九类型颜色协议。伤害日志增加DamageChannel/ DamageTyped，原Health结算链不变。
- **原项目构建成功**：UE5.8.2，UmbraEditor Win64 Development；新增UHT、C++和最终链接通过，日志`Saved/Logs/TypedDamageBuild.log`。首次新增测试类名与旧测试冲突导致链接失败，已改为独立类名；首轮自动化的重复类型输入触发TArray自引用断言，已改为先复制再添加，并重新构建、重新运行全组。既有MSVC非首选版本和引擎弃用提示未扩展处理。
- **最终17/17 Success，全部0测试错误**：`Umbra.Attributes.DebugInputAndWidget`、`DebugOperations`、`Lifecycle`、`WeaponDerivedPower`；`Umbra.Combat.Maintenance`；`Umbra.Damage.EntryCompatibility`、`Types`、新增`TypedChannels`；`Umbra.Equipment.RequirementsAndLifecycle`；`Umbra.UI.CharacterStats.PrimaryRows`、`DamageNumberLogic`、`PlayerAttributeBarState`；`Umbra.UI.Equipment.EmptySlotIcons`、`PageVisibility`、`PreviewLifecycle`、`SlotBindings`、`SlotContract`。报告`Saved/Automation/TypedDamageFinal/index.json`、日志`Saved/Logs/TypedDamageAutomationFinal.log`，退出码0。Maintenance既有6条动画警告、PageVisibility空测试菜单1条槽位提示，其余15项无测试警告；启动自动化注册日志不等于用例事件。
- 新测试验证：AD160/AP70武器完整继承230；Slashing160/Fire70、Armor100/MR300、对应抗性100/25结算70；统一必暴140/禁止暴击70；武器倍率；显式Fire技能46；九属性逐个映射与其它类型抗性隔离；30%上限/负数钳制；目标等级曲线与技能等级无关；无效K/重复类型/负伤害整体拒绝；零伤害；单次Spec、Health变化、元属性清零、来源与测量/飘字标记；Legacy仍174。
- **未验证**：用户实际能力BP切换新模式、真实地图普攻/敌人攻击与受击死亡、多人网络和飘字视觉。用户继续负责编辑器验收。没有修改Content；保留用户已有BP_UmbraPlayerController、BP_UmbraPlayerState、WBP_CombatInfo与Content/Items修改。文档链接和源码空白检查通过；未提交/推送，模块/Target未修改。
- 下一阶段：A区条件筛选、X区独立倍率、新暴击/易伤与旧CriticalDamageMultiplier兼容迁移；CombatInfo真实绑定后续接入。当前不应把类型抗性rating当百分比，或把暴击总倍率当A区加成。

## 2026-10-03 最小装备组件：第三阶段代码完成，默认关闭

- 新增ItemDefinition、EquipmentComponent及原生Infinite EquipmentEffect；玩家PlayerState/敌人Character持有默认关闭组件。复用现有槽位枚举，抽到Gameplay共享头并由旧UI头转引，枚举身份和顺序不变。规则、配置来源、接口语义及人工步骤见[EquipmentFoundation](EquipmentFoundation.md)。
- 支持槽位/等级拒绝、实例GUID去重、同槽替换/卸下、无条件四维词缀、排除自身GE句柄的四维需求、武器基础/补正惩罚、自带Armor/MagicResistance惩罚、已穿戴负重/Strength容量/四档负重。普通词缀不提供直接AD/AP；未增加GAS负重属性或移动惩罚。
- 装备接管DerivedStats武器输入，主属性变化先重算需求再发布AD/AP；GE添加/移除期间暂停派生发布，伤害入口对来源和目标的装备中间态均拒绝。外部误移除装备GE时快照失效，卸下可恢复；相同ASC重绑保留装备且不回血。UI通过复制快照/事件读取，当前WBP尚未接入。
- **原项目构建通过**：UE 5.8.2，UmbraEditor / Win64 / Development，新增反射类UHT、C++和链接成功；最终日志`Saved/Logs/EquipmentBuild.log`。本轮编辑器未运行，直接更新原项目DLL，无独立验证副本。存在非首选MSVC及引擎Character.h既有弃用警告。模块/Target未修改。
- **最终自动化16/16 Success，全部0测试错误**：`Umbra.Attributes.DebugInputAndWidget`、`DebugOperations`、`Lifecycle`、`WeaponDerivedPower`；`Umbra.Damage.EntryCompatibility`、`Types`；`Umbra.Combat.Maintenance`；新增`Umbra.Equipment.RequirementsAndLifecycle`；`Umbra.UI.CharacterStats.PrimaryRows`、`DamageNumberLogic`、`PlayerAttributeBarState`；`Umbra.UI.Equipment.EmptySlotIcons`、`PageVisibility`、`PreviewLifecycle`、`SlotBindings`、`SlotContract`。报告`Saved/Automation/EquipmentFoundationFinal/index.json`，日志`Saved/Logs/EquipmentAutomationFinal.log`，命令退出码0。
- Maintenance的6条既有动画除零/播放率警告，以及PageVisibility纯C++空菜单测试的1条0/10槽位配置提示仍在；其余14项无测试警告。故障注入故意移除装备GE，捕获5次预期失效日志并断言伤害阻止及恢复。引擎启动自动化注册Condition failed不是测试用例失败，不称整个启动日志零错误。
- 新增测试覆盖自身词缀不能满足自身需求（含外部乘法Buff的反例）、其它装备支持、武器/防御惩罚及恢复、负重不影响移速、GE拒绝保留旧装备、反复穿戴/初始化不叠加、双方伤害中间态保护、重绑不回血、销毁精确清理。新增测试单独放在`UmbraEquipmentGameplayTests.cpp`，旧`UmbraEquipmentTests.cpp`原样保留。
- **未验证**：实际ItemDefinition/BP接线、真实输入/PIE、多人网络复制顺序、UMG显示。未做完整Inventory/拥有权校验、客户端换装RPC、随机词缀/威能、负重动作惩罚、九类型伤害结算或CombatInfo真实绑定。现有普攻AD/AP系数、暴击/护甲算法及Health/Resource/MoveSpeed规则不变；此前160+70×0.2=174仍为当前配置的正确结果。
- 本轮未操作编辑器或保存Content资产，保留用户已有BP_UmbraPlayerState/WBP_CombatInfo及Content/Items修改。源码空白/文档相对链接检查通过；未提交或推送。后续顺序为九类型伤害结算与混合普攻继承，再推进A/X、新暴击与UI真实绑定。

## 2026-10-02 武器与AD/AP派生：第二阶段代码完成，默认保持旧模式

- 新增 `UUmbraWeaponProfile`：九类型基础伤害及逐类型四主属性补正，支持可选FloatCurve；新增 `UUmbraDerivedStatsComponent`，玩家PlayerState与敌人Character各持有一个，默认关闭。配置/公式/覆盖顺序及人工步骤见 [WeaponDerivedPower](WeaponDerivedPower.md)。
- 服务器监听四主属性并从完整输入重算类型明细，用Instant Override GE发布AD/AP；不读取旧AD/AP累计。徒手后备Blunt10，可配置；SetWeaponProfile支持测试武器切换与回到徒手，尚不是正式装备接口。来源明确的普通AD/AP Modifier在新模式拒绝，派生调试GE仅去掉直接AD/AP加成，其余调试功能保留。
- 支持复制的有效性/版本/徒手标识/类型明细/AD/AP快照及变化事件；重入主属性更新有界排空，发布期间统一伤害入口拒绝读取半更新结果。注销/销毁移除监听与应用查询。现有DamageExecution及AttackSpeed/Health/Resource/MoveSpeed算法未修改。
- **构建通过**：关联UE 5.8.2，UmbraEditor Win64 Development，日志 `Saved/Logs/DerivedStatsBuild.log`。首次编译发现复制宏参数名错误，修正后最终完整构建成功。因用户编辑器仍在运行，构建使用 `Saved/DerivedStatsValidation` 独立Source/Config/Intermediate/Binaries，Content为只读测试使用的目录联接；使用NoHotReloadFromIDE，不触碰原项目正在加载的DLL。Source逐文件哈希与工作区一致。存在非首选MSVC/引擎弃用警告；模块/Target未改。
- **自动化10/10 Success，全部0测试错误**：`Umbra.Attributes.DebugInputAndWidget`、`DebugOperations`、`Lifecycle`、新增`WeaponDerivedPower`；`Umbra.Damage.EntryCompatibility`、`Types`；`Umbra.Combat.Maintenance`；`Umbra.UI.CharacterStats.PrimaryRows`、`DamageNumberLogic`、`PlayerAttributeBarState`。报告 `Saved/Automation/WeaponDerivedPower/index.json`，日志 `Saved/Logs/WeaponDerivedPowerAutomation.log`，退出码0。Maintenance有6条既有动画/播放率警告，其余9项0警告。引擎启动自动化注册日志不等于测试用例事件。
- 新测试覆盖：默认旧模式、徒手/混合武器/纯魔法与曲线算例、20次重算无累积、主属性Buff添加/移除、拒绝旧直接AD/AP GE、无效配置保持原选择、卸下/重选、同步回调改主属性、发布期间拒绝伤害、重绑不回血、销毁解绑；另验证派生AD180经旧Execution与Armor100结算90伤害。
- **尚未实现**：装备要求/负重/背包、特殊AD/AP倍率、A/X区、新暴击、九类型伤害结算与混合普攻继承、CombatInfo派生快照接线。不要以九类型配置或AP汇总推断默认AP系数0的普攻已经继承魔法伤害。
- **未验证**：用户原编辑器加载新类、实际DataAsset/BP配置、地图与多人PIE、快照网络时序及UI视觉。用户自行执行编辑器验收。需保存并关闭编辑器后完整构建原项目再加载新增反射类，不能把独立副本构建称为原DLL已更新。
- 本轮未操作编辑器、未保存Content资产；原有WBP_CombatInfo资产哈希保持不变。源码差异空白、文档链接及验证副本源文件一致性检查通过；未提交或推送。

## 2026-10-02 统一伤害入口：第一步代码完成，编辑器验收由用户执行

- 新增 `FUmbraDamageRequest` / `UmbraDamage::Apply`；玩家、敌人普攻显式使用 `Damage.Source.BasicAttack`，主动技能调用方可选择 `Damage.Source.Skill`。旧 `UmbraPhysicalDamage::Apply` 保留为兼容适配；旧 false 参数不推断为 Skill。玩家伤害测量标记单独保留，敌人普攻不新增该标记。详见 [统一伤害入口](UnifiedDamageEntry.md)。
- 只迁移提交入口：旧 Execution、AD/AP来源、暴击总倍率、初始化/调试 GE、生命/资源/移动、普攻前摇/周期/同击去重、受击死亡及飘字结算链未修改。尚未实现装备派生、九类型结算、A/X区或新暴击。
- **修改前基线**：关联 UE 5.8.2，UmbraEditor / Win64 / Development 构建成功（目标已是最新）；日志 `Saved/Logs/DamageEntryBaselineBuild.log`。6项自动化全部 Success，报告 `Saved/Automation/DamageEntryBaseline/index.json`；Maintenance 有6条既有警告，其余5项无警告/错误。
- **修改后构建**：原项目完整 UHT/C++/链接成功；日志 `Saved/Logs/DamageEntryBuild.log`。非首选MSVC版本及引擎 Character.h 弃用警告仍存在。模块/Target未改，无需重新生成工程。
- **修改后自动化7/7通过，全部0测试错误**：`Umbra.Attributes.Lifecycle`、`Umbra.Damage.Types`、新增 `Umbra.Damage.EntryCompatibility`、`Umbra.Combat.Maintenance`、`Umbra.UI.CharacterStats.PrimaryRows`、`Umbra.UI.DamageNumberLogic`、`Umbra.UI.PlayerAttributeBarState`。报告 `Saved/Automation/DamageEntry/index.json`，日志 `Saved/Logs/DamageEntryAutomation.log`，退出码0。Maintenance仍有6条既有动画蓝图除零/高速动画播放率警告，其他6项0警告。引擎启动另有自动化注册 Condition failed 日志，不能把整个启动日志称为零错误。
- 新增测试验证现有玩家伤害GE加载、物理/魔法及非暴击/必暴固定算例、新旧入口等价、单次提交与Health变化、IncomingDamage归零、来源互斥、玩家测量标记、Level传递、旧false语义、零伤害与非法请求拒绝。旧入口与新入口共用实现，固定预期数值断言用于防止仅比较两条相同错误路径。
- **代码复核**：双方能力仅替换伤害提交调用，既有权威检查、命中去重、前摇和清理逻辑保留；执行器和AttributeSet无差异。此后仅补文档，未再次改动已编译的源码。
- **未验证**：实际地图普攻/敌人攻击、受击死亡和飘字观感、真实输入、多人PIE。编辑器曾打开L_Prototype，但验收被用户停止，不能计为PIE通过。用户明确后续编辑器端验收自行完成；不再由代理操作编辑器，人工步骤见上述指南。
- 保留工作区原有 `WBP_CombatInfo.uasset` 修改，本轮不保存任何Content资产；未提交或推送。生成日志与报告在Saved下，不提交。

## 2026-10-01 第二页战斗属性：C++ 支持完成，蓝图由用户手动接线

- 新增 `UUmbraCombatInfo` 与 `UUmbraCombatStatEntry`，只实现分类折叠/展开和固定测试文本显示。后者复用原 StatEntry 的纯 View，不扩展 Stat 枚举；没有 GAS、AttributeSet、GameplayEffect、装备或伤害计算，没有 Tick。原菜单切页、第一页、HeroInfo、TalentInfo及原StatEntry代码不变。
- UE 5.8.2 只读确认：实际 AttributeMenu 的 WidgetSwitcher_0 为 HeroInfo滚动容器（含HeroInfo+PrimaryAttribute）、CombatInfo、TalentInfo，CombatInfo仍为索引1。其内部 ScrollBox_1 → Overlay_151 → 原纸张Image_188 + VerticalBox_1，PrimaryAttribute仅为占位实例。检查报告 `Saved/CombatInfoInspection.json`、`Saved/CombatInfoProbe.json`；最终只读检查均0 error/0 warning。未保存资产，GUI未保存状态不在报告范围。
- 用户明确选择手动编辑蓝图。完整[CombatInfoUI接线说明](CombatInfoUI.md)包含行副本/父类、六个BindWidget、16项攻击与10项防御测试值、原Overlay Slot Left→Fill、滚动、分类交互及三页PIE验收。**当前蓝图仍是占位状态，不能称UI或三页集成已完成。** Content工作区无改动，新行资产尚未创建；uasset的Git LFS规则已核对。
- **完整构建通过**：关联UE 5.8.2，原项目 UmbraEditor / Win64 / Development，`Saved/Logs/CombatInfoBuild.log`。含最终测试代码的UHT/C++/链接成功；存在非首选MSVC版本提示和引擎Character.h既有弃用警告。未改变模块或Target，无需重新生成工程。
- **自动化3/3通过，每项0 warning/0 error**：`Umbra.UI.CombatInfo.SectionLifecycle`验证初始展开、独立折叠、箭头、重复Construct不重复绑定、Destruct解绑、重开保留状态且不追加行；`Umbra.UI.CombatInfo.TestTextWithoutGameplay`验证没有World/Player/ASC时原样显示整数/百分号/小数及空值清除；既有`Umbra.UI.CharacterStats.PrimaryRows`回归通过。报告`Saved/Automation/CombatInfoUI/index.json`，日志`Saved/Logs/CombatInfoAutomation.log`，退出码0。
- 文档本地文件链接、差异空白和改动范围检查通过。**未验证**：手动接线后的WBP编译、26行实际渲染、中文长名称、鼠标折叠/滚动、三页按钮集成及真实PIE。NullRHI原生测试不代表这些已验收。未提交或推送。

## 2026-09-30 当前文字按钮基础交互

- 用户选择现成W_ButtonBrownSquare_1作为顶部五个过滤器与底部整理按钮。UE 5.8.2只读核对六个实例、模板父类UserWidget、内部Button_0/TextBlock_0、默认Text参数，以及Up/Over/Down/Disabled四种Brush与悬停/按下音效。报告 `Saved/InventoryButtonInspection.json`，命令行加载0 error/0 warning；实例变量的Instance Editable标记及完整Graph未通过此次反射读取确认，仍待Editor核对。
- 更新[Inventory按钮步骤](InventoryPhase1.md#52-当前文字按钮w_buttonbrownsquare_1后续选择以本节为准)：优先修改各实例Text；保留UMG原生Hover/Pressed反馈。无需物品、标签、父类迁移或新增C++。文字未驱动时才补已有Text到TextBlock_0的PreConstruct接线；改模板时使用项目副本，避免影响其它UI。过滤/整理暂不改变内容或保持Selected。
- 本轮未修改C++/二进制资产，未执行新构建或真实PIE。已核对资产配置、文档文件链接和差异；不能宣称实际鼠标命中、中文字体和显示已验收。

## 2026-09-30 Inventory格子压窄与行距诊断

- 已只读加载当前保存的Inventory/InventorySlot/CharacterMenu，报告 `Saved/InventoryLayoutInspection.json`，命令行检查0 error/0 warning。Slot根200×200；Inventory根1000×1500；Grid的ScrollBox Slot为Size Fill 1与双向Fill，Grid Slot Padding为0；右栏ScaleBox_2为Scale To Fit。
- 结合截图及UE 5.8 SUniformGridPanel源码：8列200格需至少1600宽，父级仅1000导致每列约125宽，格子横向压窄；Grid纵向Fill分摊多余行高，造成不是Padding定义的行距。右栏ScaleBox等比缩放不直接改变宽高比。
- [完整指南第8节](InventoryPhase1.md#8-2026-09-30-实际槽位压窄与行距诊断)给出准确层级：Grid的ScrollBox Slot改Auto/Left或Center/Top；ScrollBox本身仍Fill；通过Grid Slot Padding分别控制水平/垂直间距；保留200格/8列时增加根设计宽度，考虑整页缩放与DPI。修正了指南中遗漏ScrollBox Slot Size=Auto的步骤。
- 本次没有修改C++或二进制资产，不需新构建；用户未保存Graph与修正后的PIE画面尚未验证。已做文档链接/差异检查，保留用户全部资产改动。

## 2026-09-30 布局澄清：三栏并排与文字分类按钮

- 用户确认Attribute、Equipment、Inventory在CharacterMenu内同时显示；未来SkillTreeMenu与整个CharacterMenu在外层并列。已撤回首轮误加的CharacterPageSwitcher、Tab_Character/Equipment/Inventory和SetActiveTab；CharacterMenu的h/cpp与本次Inventory开发前版本无差异。原预览监听/启停和属性页内部Tab不改。
- 将误设的 `Umbra.UI.Inventory.CharacterMenuTabs` 测试替换为 `Umbra.UI.Inventory.CharacterMenuComposition`，检查三栏同时显示、Inventory可见性不关闭Equipment预览、整菜单关闭/重开与三栏保留。空Grid生命周期与Rarity修复继续保留。
- 更新[完整指南](InventoryPhase1.md)：右侧加入Inventory容器；从AttributeMenu实际按钮复制WBP_InventoryFilterButton文字变体，保留原Style，隐藏icon_object，Label驱动LabelText。当前只使用Hover/Pressed视觉，无过滤或切页订阅，不新增按钮C++类。同步纠正旧Equipment接入指南。
- **编译通过**：UE 5.8.2，UmbraEditor / Win64 / Development，日志 `Saved/Logs/InventoryCompositionBuild.log`。当前用户Editor保持打开，构建使用 `Saved/InventoryCompositionValidation` 独立源码副本，Source逐文件哈希与工作区一致；原项目DLL未替换。存在引擎弃用/非首选MSVC警告；加载修正需保存并关闭Editor后完整构建原项目，不使用Live Coding移除反射字段。
- **自动化最终结果7项通过**：首批 `Saved/Automation/InventoryComposition` 中EmptyGridLifecycle及五项Equipment测试成功，PageVisibility仍有空夹具0/10槽的既有警告。新增CharacterMenuComposition最初因未构造Slate而使用IsVisible查询产生3个断言失败；修正为显式UMG可见性状态断言后，重新编译并单独重跑，在 `Saved/Automation/InventoryCompositionRetest` 为Success（0 warning/0 error）。其余预览启停与三栏保留断言首轮即通过。最终Source哈希复核一致；该测试只验证原生组合契约，不渲染真实WBP。
- **资产与未验证边界**：保留用户已修改的WBP_InventorySlot、已新增的WBP_Inventory和MI_UI_InteractionHighlight_Inventory，未编辑或保存任何二进制资产。按钮实际Graph、三栏右侧布局、真实鼠标和PIE画面由用户按指南验证，不能由原生测试推断通过。文档本地文件链接和Source/Docs差异空白检查通过；未提交或推送。

## 2026-09-30 第一阶段空背包（首轮记录；布局以随后的修正为准）

- 新增 `UUmbraInventoryMenu / UUmbraInventorySlot`：40容量、8列、可配置SlotClass；C++动态UniformGrid与唯一Selected；同实例重构/重开复用格子，委托成对解绑/唯一绑定，无Tick、无物品系统或测试物品资产。容量显示0/40；所有物品内容层Collapsed，Hover/Selected只控制高亮。
- CharacterMenu增加可选的顶层Switcher/三Tab绑定，复用UmbraMenuTabButton和既有SetActiveWidgetIndex流程。预览观察/启停实现、FullBody Preview资产、GAS属性和装备功能未改。EquipmentSlot在BP视觉刷新之后强制按HasItem显示RarityFrame，空槽始终隐藏。
- 本轮只读加载已保存资产：CharacterMenu父类正确，但树仍为属性/装备HorizontalBox并排，没有顶层Switcher；InventorySlot为UserWidget父类且缺新绑定；EquipmentSlot的RarityFrame默认Visible。完整Graph、GUI未保存改动仍待编辑器确认。报告 `Saved/InventoryPhase1Inspection.json`；命令行只读检查成功，0 error/0 warning。没有改动或保存任何Content二进制资产。
- **构建通过**：本机已核对UE 5.8.2路径，原项目 `UmbraEditor / Win64 / Development` 完整UHT/C++/链接及补充Tab后的最终构建成功，日志 `Saved/Logs/InventoryBuild.log`。工具链有非首选MSVC提示及引擎Character.h的既有弃用警告。不是Live Coding。
- **自动化通过：7/7**，报告 `Saved/Automation/InventoryPhase1/index.json`，日志 `Saved/Logs/InventoryAutomation.log`。`Umbra.UI.Inventory.EmptyGridLifecycle` 验证40格/坐标、Hover与Selected、空内容层、重复Construct/Destruct及关闭/打开不追加、重绑、配置重建、非法容量/列数与缺类；`Umbra.UI.Inventory.CharacterMenuTabs` 验证三页选择、非法Index、重复打开/销毁重绑及装备预览激活通知；`Umbra.UI.Equipment.EmptySlotIcons` 增加所有空槽交互状态下RarityFrame隐藏及既有快照清空后的回归。另有Equipment的SlotContract、SlotBindings、PageVisibility、PreviewLifecycle通过。PageVisibility测试有原生空夹具0/10 unique slots的一条警告，其余六项0 warning/0 error；没有把该警告当成实际WBP缺槽。
- **交付/未验证边界**：C++已可构建且原生测试通过；WBP_Inventory、Slot迁移、Inventory MI和顶层Tab的Designer/Graph操作尚由用户按[完整Blueprint指南](InventoryPhase1.md)执行。没有实际创建/保存这些WBP或运行最终地图PIE，不声称40格画面、真实鼠标命中/滚动、材质、FullBody颜色、输入模式或多人已验收。测试用NullRHI，不能验证渲染。本轮没有提交或推送。

## 2026-09-29 Equipment Preview 回归调查更新

- 已实际完成原流程及 A/B 真实 RHI 离屏游戏验证，三次均蓝灰；取消材质复制和 C++ Capture 覆盖均未恢复。17个材质槽逐一一致，灯光与 Materials/Lighting 最终开启。蓝灰具体根因、责任行与最小修复尚未确认，正式源码/资产未改。
- Preview 核心源码与重构前保存副本哈希一致；相关文件未提交，无最后正常 Git 版本可指认。历史日志确认13:57删除关卡全身 Preview，17:37根菜单 Reparent；历史放置实例与当前自动 Spawn 实例状态不同，不能将其直接认定为颜色根因。用户确认最后正常画面来自真实 PIE。
- 完整证据、结果、验证限制与复现命令见 [Preview 回归报告](PreviewRegression.md)。下节早先优先关闭雾的建议已被本轮证据流程取代，不再作为当前修复指导。

## 2026-09-29 PIE 装备预览静止排查

- 17:41 根据用户“RT 缩略图正常、UI 材质缩略图纯色”的截图追加检查：已保存 M_UI_CharacterFullBody 的纹理 RGB → Multiply、A → OneMinus 端口正确，不能归因为 Alpha 误接颜色。缩略图可能不同步，仍需 Capture 雾效开关及 PIE 实时 RT 对照；诊断脚本成功，未修改源码或资产。

- 后续用户确认 Reparent 后人物会动，但出现蓝灰色剪影。17:39 只读复查确认根菜单现已继承 UmbraCharacterMenu，Capture 的 ShowFlagSettings 无覆盖、展示位置 Z=-100000cm，Image 白色 tint、灯光开启、材质节点来源符合预期。高度雾覆盖是优先排查项，建议仅关闭 PortraitCapture 的 Fog/Atmosphere/Volumetric Fog 后重新 PIE；未做实际渲染对照，不能宣称根因或修复已确认。证据与下一步见 [会动但纯色](BlueprintCapturePreview.md#人物会动但呈蓝灰色剪影)。本轮只读脚本0 error/0 warning，仅更新文档，无源码/资产修改。

- 用户反馈 PIE 打开装备页后人物一直不动。17:32 用关联 UE 5.8.2 命令行编辑器只读加载当前保存资产：WBP_CharacterMenu 的实际 Parent Class 是 UserWidget，WBP_Equipment 是 UmbraEquipmentMenu；Controller 指向该 WBP_CharacterMenu。按当前源码，根类不匹配导致 Controller 跳过 SetMenuOpen，已有自动预览激活链路不执行。
- BP_CharacterFullBodyPreview 的 PortraitMesh 已配置 Idle、循环/播放开启、速率1、PauseAnims/NoSkeletonUpdate关闭；Equipment 的 PreviewActorClass 指向该 BP，UseBlueprintConfiguration=true、CaptureRate=30。未发现日志中有缺 Idle 或 RT 冲突诊断。
- 修正操作指南：WBP_CharacterMenu 需 Reparent 为已有 UmbraCharacterMenu，再编译/保存并重启 PIE；不要把根菜单误改为 UmbraCharacterStatsPanel。保持原布局和切页 Graph。详见 [预览排查](BlueprintCapturePreview.md)。上轮指南遗漏了这个既有父类前置条件，本次已补正。
- 已验证：只读脚本成功（0 error/0 warning）、源码启动调用链与当前日志核对、文档差异检查。仅修改文档及 Saved 内诊断脚本/报告；没有修改源码或资产，无需新构建。GUI 未保存状态、Blueprint 完整 Graph 与实际 PIE 恢复仍待编辑器确认，不能宣称画面已恢复。

## 2026-09-29 CharacterMenu 四维通用行与槽位空图标

- 扩展现有 UmbraEquipmentSlotWidget：WBP Class Defaults 的 `EmptySlotIcons` 按原 `EUmbraEquipmentSlot` 十类型选择 `EmptyIcon`，无装备时显示，有装备时隐藏；缺配置清除旧 Brush。现有 ItemIcon、Hover/Selected/Locked/Rarity/BP_RefreshVisual 顺序保持。
- 复用 UmbraStatEntry / UmbraCharacterStatsPanel：原 Stat 枚举末尾追加四维；父容器仅读取 AttributeSet 已有 Strength/Dexterity/Intelligence/Faith，按注册行订阅 GAS，单项变化只刷新对应行。StatDisplayData 配置本地化名称与 Icon；SetStatDisplay 是纯显示接口。保留旧八项 HUD 的图标/数值事件路径。Controller 既有 PlayerState 通知覆盖嵌套 CharacterMenu 面板。
- 已用 UE 5.8.2 只读核对保存的槽位、菜单与四维资产：十槽身份已正确配置；Slot 缺 EmptyIcon；四维所属 WBP_PrimaryAttribute 及四个独立条目的原生父类均为 UserWidget，没有通用 WBP_StatEntry 资产。GUI 未保存状态、Graph 完整接线和新布局仍待编辑器确认。操作、配置覆盖顺序和完整修改清单见 [四维与空槽完整指南](CharacterMenuStatsAndIcons.md)。没有修改二进制资产、Preview 或战斗源码。
- **构建通过**：关联 UE 5.8.2，UmbraEditor / Win64 / Development；完整 UHT、C++、链接，以及最终测试修正后的增量构建均成功。验证副本 `Saved/CharacterMenuStatsValidation-20260929` 的 Source 哈希与工作区一致；日志 `Saved/Logs/CharacterMenuStatsBuild.log`。原 Editor 保持运行，原项目 DLL 未替换，需要用户保存、关闭 Editor、构建原项目并重开。工具链有非首选 MSVC 提示，完整构建有引擎 Character.h 既有弃用警告。
- **自动化通过（最终各项结果）**：`Umbra.UI.Equipment.EmptySlotIcons`、`SlotBindings`、`SlotContract` 在 `Saved/Automation/CharacterMenuStats-20260929` 为 Success，三项均0 warning/0 error。`Umbra.UI.CharacterStats.PrimaryRows` 修正临时 World 的控制器注册/重复组件初始化后，在 `Saved/Automation/CharacterMenuPrimaryRows-20260929` 单独重跑为 Success（0 error，1条 GameplayCueNotifyPaths 未配置警告）。首轮合并报告内 PrimaryRows 的失败不是最终结果。覆盖十种空图标、装备/清除/锁定/缺配置，以及四维当前值与表现数据、各项更新、单行更新隔离、GE 添加移除、ASC clear/ready、更换 ASC、旧回调隔离和销毁/重构。
- **静态检查通过**：本次代码/文档差异空白、新增文件行尾、文档本地文件链接和验证副本 Source 一致性检查。保留此前用户的未提交修改，未提交或推送。
- **未验证**：原项目加载本轮 DLL、WBP_StatEntry 创建、WBP_PrimaryAttribute Reparent/四实例替换、EmptyIcon 与纹理映射的 Editor 编译/保存、真实地图 PIE/图标字体与交互/实际 Pawn 切换、多客户端复制。NullRHI 自动化不证明实际 UI 画面；按完整指南执行最小 PIE。

## 2026-09-29 全身预览改为直接读取 Capture 蓝图配置

- 默认 `Use Blueprint Configuration=true`：复用现有头像子 BP 的 Mesh/Capture/灯光，读取组件的局部变换、FOV、Idle/AnimClass、CaptureSource/ShowFlags 和 TextureTarget。用户新建的全身 RT 是实际输出，不再默认复制；旧 WBP 覆盖/隔离 RT 模式保留为显式选项。检测其它已注册游戏 Capture 共用 RT 时拒绝开启并记录诊断。
- Equipment 的 PreviewMaterial 变为可选覆盖，未指定时读取 CharacterPreview 的 Designer Brush 材质；运行时创建 MID，释放时恢复源材质。按菜单可见性启停、玩家主体外观同步和原 HUD 独立实例保持原职责，灯光恢复遵循子 BP 原可见性。
- 新增 [Capture 蓝图编辑流程](BlueprintCapturePreview.md)，详细列出由用户新建 RT / UI 材质、在子 BP 调构图/Idle、Construction Script ShowOnly、编辑器观察 RT 和 Designer 的操作；同步替换旧指南中的相反配置步骤。本次未创建或保存任何 `.uasset/.umap`，最终视觉由用户编辑。
- **验证通过**：UE 5.8.2 的隔离副本 `Saved/EquipmentBuildValidation-20260928` 完成 UmbraEditor / Win64 / Development 构建，包含 UHT、C++ 和 DLL 链接；最终增量日志为 `Saved/Logs/EquipmentBlueprintCaptureBuild.log`。源码与验证副本哈希一致。保留编译器非首选版本/引擎既有弃用警告。
- **自动化四项通过**：`Umbra.UI.Equipment.PreviewLifecycle`、`PageVisibility`、`SlotBindings`、`SlotContract`；报告 `Saved/Automation/BlueprintCapture-20260929/index.json` 为4项Success、0失败，其中PageVisibility空测试树带一条0/10槽位诊断。新增断言验证子 BP 镜头/人物变换/FOV保留、专用 RT 直接使用、缺失/冲突拒绝和关闭停止更新。引擎启动阶段日志另有测试框架Condition failed信息，发生在本次四项执行之前；未将整份引擎启动日志标成零错误。
- **未验证**：当前 GUI Editor 未重载新 DLL；新 RT / 材质编译、用户子 BP/Widget 实际接线、编辑器实时捕获、真实地图 PIE、透明度/Idle/构图与 HUD 同屏画面仍待用户配置后验收。NullRHI 自动化不验证渲染。需保存并关闭 Editor，在 Rider 构建原项目后重开。

## 2026-09-28 EquipmentSlot 单层 UI 高亮方案更新

- 通过UE 5.8.2只读检查 `M_PP_EnemyOutline` 的Post Process Domain、Before Bloom、SceneDepth邻域函数/CustomStencil掩码/Lerp输入；默认Color为线性(1,0.054443,0,1)，作为独立UMG材质的橙红色参考。未修改或复用该Post Process资产。
- 将Blueprint指南的HoverFrame/SelectedFrame方案替换为单个HighlightFrame，BP_RefreshVisual先关、Hovered/Selected共用视觉开启、其它状态关闭；C++状态仍分开，没有源码变更。新增 [UIInteractionHighlight](UIInteractionHighlight.md)，说明透明中心/细边/柔和Glow的UI材质参数和节点、Hit Test设置、可选0.12秒淡入以及验收。
- 本轮只读材质检查成功（0错误/0警告），核对源码契约与文档链接/差异。新Material和WBP由用户亲自创建/编辑；没有生成或修改二进制资产，未执行新材质编译/视觉PIE，也未为文档修改重跑C++构建。

## 2026-09-28 装备页面 C++ 基础与全身预览

- 用户确认分工：Blueprint/Designer、材质、RT、灯光、镜头和动画资产由用户亲自编辑，Codex只负责逻辑及完整操作说明。新增 [Blueprint逐步指南](EquipmentBlueprintGuide.md)，明确现有C++对Icon/稀有度等数据驱动字段的写入、BP状态视觉事件接线、参数覆盖位置、Switcher层级、临时测试与PIE步骤。本次跟进仅修改文档，未改源码/资产；仅做文档与源码契约、相对链接和差异检查，不重跑构建或宣称新的PIE结果。

- 新增 `EUmbraEquipmentSlot` 十种槽位、显示快照、通用 `UUmbraEquipmentSlotWidget`，支持 Empty/Equipped/Hovered/Selected/Locked 和事件驱动更新；`UUmbraEquipmentMenu` 按 Designer 实例的枚举建表，重复类型不静默覆盖。未引入 Inventory、装备计算或 GAS 效果。
- 用 UE 5.8.2 只读检查原头像 BP、组件模板、RT、材质和相关 WBP。全身页复用 `BP_HerorPortraitCapture` 的独立实例及原 Mesh/Idle/Capture/两盏灯、`M_UI_HeroPortrait.PortraitTexture` 参数；新组件只扩展运行时 RT/MID 隔离、来源 Mesh/Materials 同步、独立镜头和30 Hz按需捕获。HUD 原实例/输出不变。外观刷新接口已预留。
- `UUmbraCharacterMenu` 递归监听 WidgetSwitcher/Visibility；原 Controller 打开/关闭菜单时通知它。切离装备页、关闭或隐藏时停捕获、Mesh Tick 和灯，销毁/换 Pawn 时清理。处理 UE 5.8 FieldNotify 早于 Slate active-index 更新的顺序，避免切页读到旧索引。
- **本轮构建通过**：项目关联的 UE 5.8.2，`UmbraEditor / Win64 / Development`，UHT、C++ 与 DLL 链接均成功，验证副本在 `Saved/EquipmentBuildValidation-20260928`，日志 `Saved/Logs/EquipmentBuild.log`。当前 GUI Editor 保持打开，原项目 DLL 未替换、未加载本轮新类。模块/Target 未修改。
- **本轮自动化通过**：`Umbra.UI.Equipment.PageVisibility`（包含真实缓存 Slate 的 Switcher）、`PreviewLifecycle`、`SlotBindings` 在 `Saved/Automation/Equipment-20260928` 报告为 Success；最后修正测试占位对象后，`SlotContract` 在 `Saved/Automation/EquipmentSlot-20260928` 单独重跑为 Success。PageVisibility 的空装备测试树有一条0/10槽位诊断警告；这不是已配置 WBP 的验收。NullRHI 下验证逻辑/生命周期，不代表渲染通过。源码与验证副本核对一致，Git 差异空白检查通过。
- **尚未验证/接入**：三个 WBP 的 Reparent、十槽 Designer 配置、CharacterPreview Image、装备页加入现有 Switcher、真实材质透明度/Idle/全身构图、地图 PIE、同时显示 HUD 头像、多本地玩家。没有修改任何 `.uasset/.umap`；已保存的 Equipment 只有一个槽位、CharacterMenu 尚未引用它，GUI 未保存内容未读取。完整资产证据、文件清单、参数覆盖顺序和接线/PIE步骤见 [EquipmentMenu](EquipmentMenu.md)。

## 2026-09-27 角色菜单运行时开关

- `AUmbraPlayerController` 新增可配置的 `ToggleCharacterMenuAction` 和 `CharacterMenuClass`，首次按键创建 `WBP_CharacterMenu` 实例并加入视口，后续使用 Visible/Collapsed 复用；打开与关闭态均使用 Game and UI/显示鼠标。点地移动要求可用的鼠标坐标；先前关闭态 Game Only 的永久鼠标捕获导致关闭面板后点地移动失效，已恢复项目原有 Game and UI 基线，菜单开启期间仍由 C++ 阻断 gameplay 输入。菜单宽高/布局由现有 WBP Designer 控制，C++ 不设置。不暂停、不移除默认 IMC，也不创建新 Tick。菜单开启时挡住既有点击移动/普攻、手动移动及 Character 的技能按下入口，并清掉待执行命令与技能输入缓冲；不取消已经激活的技能或改属性。
- 实际 IA/IMC 按键映射、Controller BP 的 Action/Widget 类赋值、WBP 可点击性和 PIE 多次开关均需编辑器配置/验证；步骤见 [EditorSetup](EditorSetup.md#角色菜单按键开关)。本条不把源码实现等同于蓝图资产已配置。
- 本次用本机关联 UE 5.8 构建 `UmbraEditor Win64 Development`：UHT、相关 C++ 编译与 DLL 链接均成功；有引擎 `Character.h` 的既有弃用警告。尚未在编辑器内配置新 IA/IMC/BP，也未运行真实 PIE 或菜单交互测试。
- 后续按用户反馈把初始与关闭菜单时的 `bShowMouseCursor` 改回 `true`；此前成功构建发生在这次光标修正之前。当前 Unreal Editor 正在运行，本轮仅做源码与 diff 检查，尚未对光标修正重新编译或 PIE 验证；请保存资产、关闭编辑器后构建/重启再验收。
- 随后根据 PIE 反馈恢复初始化与关闭菜单时的 Game and UI；UE 5.8 `PlayerController.cpp` 显示 Game Only 默认永久捕获鼠标且消耗首次捕获点击，Game and UI 使用按下时捕获。截图中的 Designer 与 PIE 菜单大小比较还需核对预览 Screen Size、画布缩放、运行时 DPI Scale 及 `SizeBox_Main` 的布局；未直接修改 WBP 资产。此修正仍待保存资产、关闭运行中的 Editor 后重建与 PIE 验收。
- 针对菜单可见但嵌套 WBP 按钮无法点击，Controller 以 ZOrder 100 把菜单加入视口，避免现有 HUD/调试层覆盖；具体 WBP 内部命中是否被全屏 `border`、`background`、`Image_162` 或祖先 Visibility 阻断，仍须按 [EditorSetup](EditorSetup.md#角色菜单按键开关) 在 Editor 用 Widget Reflector 检查。未直接修改 `.uasset`，不声称按钮交互已在 PIE 通过。

## 2026-09-26 属性菜单 C++ Tab 切换

- 新增 `UUmbraMenuTabButton` 和 `UUmbraAttributeMenu`：内部 UButton 点击广播实例索引，菜单验证索引后驱动三页 Switcher 并同步三个按钮的选中状态；按钮视觉由 Blueprint 事件实现，默认页为 0。委托在 `NativeConstruct` 唯一绑定、`NativeDestruct` 解绑，不使用 Tick。
- 已用项目关联的 UE 5.8 构建 `UmbraEditor / Win64 / Development`：UHT、两个新增 `.cpp` 的编译与 DLL 链接成功（引擎 `Character.h` 有既有弃用警告）。两个既有 WBP 的 Reparent、内部 UButton/子控件类型与 Is Variable、三实例 `TabIndex`、按钮选中视觉及真实 PIE 切换仍待编辑器确认和保存。操作与最小验收见 [EditorSetup](EditorSetup.md#属性菜单-tab-接线)。本条记录不代表资产已接好。
- 2026-09-26 编辑器日志显示：菜单最初 Reparent 到正确的 `UUmbraAttributeMenu` 时，三个按钮实例尚未满足 `UUmbraMenuTabButton` 类型，产生同名属性/必需 BindWidget 错误；随后菜单误 Reparent 到 `UUmbraMenuTabButton`，直接报缺少内部 `Button_0`，旧可见性事件亦失效。已将菜单四个 BindWidget 属性标为 `BlueprintReadOnly`，修复旧 Graph 读取 Switcher 的 C++ 暴露错误。修正后 UHT 与 C++ 编译成功，但当前 Editor 占用 DLL，原目录链接报 LNK1104；需保存编辑工作、关闭 Editor 后重建并按正确顺序重新编译两个 WBP。未宣称本轮 DLL 链接或 WBP 编译已通过。
- 按实际按钮 WBP 的截图，`Button_0` 已有 Normal/Hovered/Pressed/Disabled Brush，`icon_object` 由 PreConstruct 的动态材质设置图标与 `IconColor`。最终蓝图接线建议缓存原 `FButtonStyle`，复制后用现有 Pressed Brush 作选中样式的 Normal/Hovered，不新增图像、不覆盖图标材质。已将 `Button_0` C++ BindWidget 标为 `BlueprintReadOnly` 供该 WBP Graph 引用；该反射标记变更仍需关闭 Editor 后完成构建与蓝图验证。
- 当前 C++ Controller 只创建 CombatHUD，没有创建属性菜单；最近的 PIE 日志记录了 CombatHUD 创建而未记录菜单创建。WBP Designer 内点击并不是该菜单的运行时交互验收；临时 Level Blueprint 创建菜单并添加到视口的最小 PIE 步骤见 [EditorSetup](EditorSetup.md#属性菜单-tab-接线)。蓝图内部是否另有正式菜单入口尚待编辑器确认。

维护日期：2026-09-20。入口：[架构与问题证据](Architecture.md)、[编辑器配置](EditorSetup.md)、[开发规则](../AGENTS.md)。以仓库实现为准，不以文件名或规划推断已完成功能。

## 2026-09-21 四主属性基础与调试接入

- `UUmbraAttributeSet` 新增 Strength、Dexterity、Intelligence、Faith 四个非负点数属性，后备值0、无硬上限；包含 GAS 访问器、复制和 RepNotify。玩家/敌人既有一次性初始化顺序不变，DebugInitialAttributes 可整组覆盖四项。
- 属性调试状态和属性变化委托扩展为19项；原生 Add Effect 每层给四主属性各+20，Remove Effect 仍只清理当前控制器记录的句柄。正式八格 HUD及既有伤害执行未接入四主属性。
- 因新字段与历史 `Strength → AttackPower`、`Intelligence → AbilityPower` 同名，移除对应 AttributeSet、DebugInitialAttributes、AttributeDebugViewState 六条 PropertyRedirect；保留 AttackSpeedBonus 重定向。已知玩家/敌人资产未检出旧名，调试 WBP 包仍残留旧名，需在 UE 5.8 刷新节点、明确重接攻击力/法强与四主属性后 Compile/Save。
- 新增/扩展自动化断言覆盖后备值、调试初始化、非负边界、复制声明、调试 GE 叠加/移除、ViewState 与委托更新，并在伤害测试中以高主属性值确认现有伤害结果不变。`Saved/PrimaryAttributesBuildValidation-20260921` 隔离副本已通过 UE 5.8 `UmbraEditor / Win64 / Development` 构建；`Umbra.Attributes.Lifecycle` 与 `Umbra.Damage.Types` 均为 Success。原项目源码也已编译到链接阶段，但运行中的 Editor 占用 DLL，未完成原目录链接。依赖实际 Content 的 DebugOperations/DebugInputAndWidget、WBP 重接、PIE 和多人复制仍待编辑器重启后验证。

## 2026-09-20 正式角色属性面板 C++ 基础

- 新增 `UmbraStatEntry`、属性专用 `UmbraStatTooltip`、`UmbraCharacterStatsPanel`；条目正文只显示图标与数值，名称和说明交给独立 Tooltip WBP。图标固定由各条目 WBP 的 Designer Brush 配置，C++ 仅把格式化 FText 交给蓝图事件，避免编译预览时用空图标覆盖 Brush。八项槽位、初始化刷新、五项 GAS 变化委托、解绑／重复初始化／角色切换处理已实现。攻速按普通攻击配置周期与当前直接倍率计算次/秒。技能和物品 Tooltip 属后续各自的数据契约，不在本次范围。
- 攻击力与法强所要求的物理／魔法侧最终武器伤害当前没有战斗层数据源；技能急速目前没有冷却规则。这三项明确显示“—”，接入点位于 `TryReadStat`，没有借用原始 AttackPower/AbilityPower 或冷却缩减值。
- 移除 C++ 图标覆盖后的源码在 `Saved/StatEntryBuildValidation-20260920` 隔离副本通过 UE 5.8 `UmbraEditor / Win64 / Development` 构建；原项目 Editor 占用 `UnrealEditor-Umbra.dll`，直接构建在链接时被文件锁阻止，运行中的 Editor 尚未重载新模块。`WBP_StatTooltip`、各条目 WBP、`WBP_CharacterStatsPanel` 及现有 `WBP_CombatHUD` 的 Editor 接线、悬停交互、PIE 和联机验证待完成。操作清单见 [CharacterStatsPanel](CharacterStatsPanel.md)。
- 用户当前 PIE 日志在 `WBP_StatsPanel` 创建时连续七次报告 `duplicate stat 0`，且 `WBP_CombatHUD` 仅创建一次；这证实八个条目都仍使用默认 `AttackPower`，只登记最后一项。已将重复值日志改成包含两个条目名和枚举名，并提示在每个条目 WBP 的 Class Defaults 设唯一 `Stat`；该诊断源码在上述隔离副本编译通过。资产内部 TextBlock 事件接线及修改后的实际 PIE 显示仍待 Editor 确认。
- 应用户显示偏好，正式面板攻速仍计算逻辑普攻次数／秒，显示文本改为两位小数、不附加 `/s`；`Saved/StatEntryBuildValidation-20260920` 中的 UE 5.8 `UmbraEditor / Win64 / Development` 增量构建通过。运行中原项目 Editor 尚未加载这次格式改动，PIE 待确认。

## 2026-09-20 属性命名与攻速

- GAS 常驻属性恢复为 `AttackPower`（攻击力）/ `AbilityPower`（法术强度），默认值仍为 10 / 0；伤害执行、调试初值、调试增益及面板快照统一使用这两个名称。AD/AP 系数配置和 SetByCaller Tag 保持原名，数值规则不变。
- `AttackSpeedBonus` 更名为直接倍率 `AttackSpeed`：默认1.0，范围0.2～10.0，普通攻击周期直接除以该值。调试初值、增益、复制和调试面板状态使用新属性；面板按两位小数显示，1.00 为基础攻速。旧攻速加成0对应新值1.0。
- `Config/DefaultEngine.ini` 将上一版本的 Strength/Intelligence 属性引用重定向至恢复的名称，并保留攻速重定向。调试 WBP 显示“攻击力”“法术强度”“攻速”，攻速连接两位小数 `AttackSpeedDisplay`。两份角色蓝图的调试初值保持 `AttackSpeed=1.0`。
- 恢复攻击力/法术强度名称后，UE 5.8.2 `UmbraEditor / Win64 / Development` 构建成功；本次重跑 `Umbra.Attributes` 3 项及 `Umbra.Damage.Types` 1 项，全部通过。玩家、敌人与调试 WBP 三项蓝图重新加载编译，0 错误、0 警告；保存后重新读取面板文本、连线和两份初值均正确。未运行真实地图 PIE 或多人验证；`Umbra.Combat.Maintenance` 为上次修改阶段的通过记录。

## 2026-09-19 玩家普通攻击逻辑命中

- 增加一次性服务端命令 `umbra.Attack.MeasureSeconds n`：下一击起手开启 n 秒窗口，在 `IncomingDamage → Health` 结算点按普通攻击来源记录 GE 结算伤害（按结算前剩余 Health 封顶），输出起手数、结算命中数、总伤害和 DPS。其他技能、客户端预测与致死溢出伤害不计；真实 PIE 数值仍待测。
- 计时结束后，服务端向攻击者 PlayerController 发送可靠客户端消息，在其视口显示统计 10 秒；无有效 Controller 时保留日志。中断窗口也显示黄色提示。该视口路径尚未做 PIE 验证。
- 自动攻击目标高亮现由本地 Controller 持有，和鼠标悬停共同决定既有 `SetAttackHighlighted` 状态；取消、换目标、移动、失效和 Controller 清理时更新。本次源码已在 `Saved/AttackMeasureBuildValidation` 隔离副本通过 UE 5.8 `UmbraEditor / Win64 / Development` 编译，原项目运行中的编辑器未加载新模块；按用户要求未运行 PIE 或自动化测试。
- 用户现场日志先后记录 5 秒窗口 `starts=3/5`、`damagingHits=0`、`healthDamage=0`；敌人显示飘字。即时 GE 调用返回点及目标结算回调均读到 `healthLost=0`，因此此前以 Health 差值统计的版本仍输出 0。普通攻击 Spec 的来源标记已在回调中识别；当前改由同一服务端回调记录 GE 结算伤害。此前版本已通过原项目 UE 5.8 `UmbraEditor / Win64 / Development` 编译，当前修改的编译状态见下文。初始节奏偏慢与 `BaseAttackInterval=0` 使用普通 A 完整时长的配置一致，资产实际时长与 1x 周期待编辑器核对。
- 后续用户服务端日志证实每击物理 GE 的 `Incoming=14`，目标 Health 为 `2,100,000,000`，同一结算回调的 `HealthBefore/After` 相同；此量级的 float 不能表示 14 点差异。因此统计改为直接记录本次 GE 在服务端结算的正伤害，按结算前剩余 Health 封顶，并明确将日志字段改为 `settledDamage`。这使统计口径与浮点 Health 差值分开；高 Health 目标的血量本身仍需降低到合理范围，才能逐击观察 14 点扣血。本次修改在同步全部当前源码后的 `Saved/AttackMeasureBuildValidation` 隔离副本通过 UE 5.8 `UmbraEditor / Win64 / Development` 编译；运行中的原项目编辑器未加载新模块。用户要求不再运行测试，因此没有新 PIE 或自动化验证。
- 当前攻速倍率上限为 10.0（直接属性 `AttackSpeed`）；Montage 播放率上限仍独立控制视觉表现。10 倍档的实际频率、DPS 和动画对齐尚待 PIE 测量。下文 Bonus 数值属于旧阶段记录。
- 本次最新源码已在 `Saved/AttackMeasureBuildValidation` 隔离副本通过 UE 5.8 `Umbra` 与 `UmbraEditor / Win64 / Development` 编译；新增视口提示的 `UmbraEditor` 增量编译也通过；后者使用 `-NoHotReloadFromIDE`，未替换当前运行编辑器的模块。原项目编辑器处于 Live Coding 状态，常规 `UmbraEditor` 构建被 UBT 拒绝。隔离副本的未烘焙 Game 启动在加载资源时触发 `BufferReader` 断言，未进入自动化测试；用户随后要求不再测试，因此未运行 PIE 或其他测试。

- 当前代码以本击开始时间快照周期与前摇，服务端前摇 Timer 对原目标做存活、可攻击、距离、Visibility 遮挡检查，再复用现有物理伤害 GE 与受击事件。普通攻击不再订阅 Hit Window，其他能力的扫掠 Notify 类保留。跨 Ability 间隔由 ASC 保留，前摇移动取消不新增间隔，出手后取消保留已提交间隔。
- Montage/Chain Point 不门控下一击；视觉出手时间优先读取 GA 覆盖值，否则读取首个旧 Hit Window Begin。动画请求率考虑资产 Rate Scale，触及 MaxAttackMontagePlayRate 时输出姿势赶不上逻辑出手的警告。`umbra.Attack.Log 1` 可记录服务端实例、时间、倍率、结果和动画速率。
- 此节为当前实现；下方关于武器扫掠、Hit Window 决定玩家伤害和 Montage 限制玩家攻速的记录是历史验证，不代表当前行为。真实 Montage 标记、蓝图默认值、PIE 频率/DPS/双人网络与动画观感仍待编辑器确认。详细操作见 EditorSetup。
- 前一版 UE 5.8 `UmbraEditor / Win64 / Development` 编译成功；NullRHI 命令行运行 `Umbra.Combat.Maintenance` 为 Success，覆盖理论周期快照、旧 Hit Window 不扣血、服务端单击一次结算、重复/旧回调无效、前摇移动取消。本次伤害统计与 10 倍上限修改后的原项目编辑器目标和自动化测试仍待验证。该测试未推进真实攻击周期的逐帧计时，也未做双人 PIE；1.0、2.99、3.0、4.0、5.0、10.0 的频率与 DPS 目前仅有公式预测，没有实测值。运行中仍出现既有 Greystone_AnimBlueprint 的 Divide by zero 警告。

## 2026-09-18 移速驱动起步/急停表现

- `AUmbraPlayerCharacter.GetLocomotionAnimationPlayRate` 已提供由 GAS 同步后的 `MaxWalkSpeed / LocomotionAnimationReferenceSpeed` 推导的安全倍率，默认参考速度500cm/s、范围0.25～3.0；未新增属性，也不在角色 Tick 轮询 GAS。
- 已确认实际 `/Game/Blueprints/Player/Greystone_AnimBlueprint` 使用 `Locomotion / JogStart / JogStop`，对应 `Jog_Fwd_Start`、`Jog_Fwd_Stop`。C++ 接口与参数已经就绪，二进制 AnimBP 的 Event Graph 缓存、两个 Sequence Player Play Rate 及转场规则仍需按 EditorSetup 手工接线并保存。
- UE 5.8 `UmbraEditor / Win64 / DebugGame` 增量构建成功；`Umbra.Attributes.Lifecycle` 与 `Umbra.Combat.Maintenance` 为 Success，覆盖默认MoveSpeed 500、250/500/750cm/s对应0.5/1.0/1.5倍，以及0.25～3.0安全边界。自动化不渲染状态机，不能替代起步/急停观感、脚步滑动、Distance Matching 或多人 PIE 验收。

## 2026-09-19 移速驱动玩家转向速度

- ASC 的既有 MoveSpeed 委托在同步玩家 MaxWalkSpeed 时同时调用角色辅助函数更新 CharacterMovement.RotationRate.Yaw，无 Tick 轮询；动画与Yaw共享参考点，默认500cm/s→动画1.0x及Yaw 600°/s，随MoveSpeed线性增加并将Yaw限制到默认1800°/s。AttributeSet和调试后备MoveSpeed也统一为500；敌人仍由自己的默认300播种。
- 攻击朝向所有权规则未改变：攻击期间只更新数值、不重新打开 `bOrientRotationToMovement`；攻击结束后移动旋转使用最新Yaw。
- `Umbra.Combat.Maintenance` 为 Success，覆盖初始Yaw 600°/s、MoveSpeed GameplayEffect实时更新Yaw、250/500/750cm/s对应300/600/900°/s，以及1800°/s上限。完整 `Umbra` NullRHI批次共8项，其中7项成功；`Umbra.UI.WorldPresentation` 因命令行环境没有Viewport而失败，与本次移动逻辑无关，仍需在PIE单独运行。自动化不替代不同帧率、网络延迟下的实际转身观感验收。

## 2026-09-17 持续攻击、高攻速动画与伤害数字

- 一次攻击目标指令会持续攻击：Controller 负责保存目标、复用 `PrimaryAttackRange` 追近、只缓存最新移动/换目标指令；普通指令在当前击的安全衔接点执行，不会额外等待手动连击宽限。目标失效会停止；`State.Dead`、新增的 `State.Stunned`、外部取消和 Avatar 更换立即清理。
- 新增原生 `Umbra Attack Chain Point` AnimNotify。代码只接受位于最后一个 `Umbra Attack Hit Window` 之后的衔接点；未配置或配置过早时回退 Montage 正常结束。每击开始重置命中集合，同击仍只伤害一次。
- 高攻速模式默认阈值3.0最终倍率（`AttackSpeedBonus=2.0`），每击独立决定；达到阈值按 `HighSpeedAttackMontages` 循环，配置A、B即A-B-A-B，空项跳过、全空回退普通第一段，降回阈值以下从普通第一段开始并重置高速索引。`BaseAttackInterval=0` 时由普通第一段有效时长自动校准，修复基础攻速被硬编码1秒意外加速；实际 Montage PlayRate 默认最多3.0，防止更高倍率把混合、抬手和命中窗压没。要在安全上限内保持4～5倍理论周期，A、B都应配置更短的专用高攻速 Montage。
- 飘字新增蓝图可读写字号档、暴击字体倍率1.15、最终字号上限28，以及可编辑缩写单位。默认 k/M/B/T、1位小数；`999960 → 1.0M`。选档使用缩写前实际伤害，每个 Widget 只随机一次字号，既有扇形移动/停留/淡出不变。
- 玩家角色新增蓝图纯函数 `GetLocomotionAnimationPlayRate` 和可编辑参考速度/倍率上下限，供 AnimBP 的起步与急停 Sequence Player 使用；C++ 只提供由 GAS 驱动 MaxWalkSpeed 推导的表现倍率，不直接修改二进制动画资产。
- 最新调整已完成 UE 5.8 `UmbraEditor / Win64 / DebugGame` 构建，`Umbra.Combat.Maintenance` 为 Success；新增覆盖300%阈值后的A-B-A高速循环、降速恢复普通第一段并重置高速索引，同时保留自动基础周期、Montage播放率上限和每击攻速快照验证。Development目标未在本轮重新构建；真实A/B资产的通知帧、混合观感和多人预测仍需PIE验收。战斗测试仍有现有Greystone AnimBlueprint的Divide by zero警告，以及无NavMesh临时World中预期的寻路警告。
- 尚未验证实际动画衔接观感、真实 NavMesh 上移动打断/追击、不同 Montage 的混合效果、Listen Server/双客户端/专服预测一致性，以及 WBP 最终字体视觉；构建和 NullRHI 自动化成功不等同于这些 PIE 验收通过。

## 2026-09-17 属性驱动角色行为

- MoveSpeed 继续由 ASC 属性委托同步至当前 Avatar 的 MaxWalkSpeed：ActorInfo 首次绑定立即同步，GE 聚合变化实时同步，清除/更换 Avatar 时成对解绑；AttributeSet 保证不小于0，全程没有 Tick 轮询。
- 复用现有 AttackSpeedBonus，不新增属性：0为基础速度，最终倍率为 `1 + Bonus`；Bonus限制-0.8～4.0，对应最终倍率0.2～5.0。玩家普通攻击每击开始快照；实际 Montage Rate 由动画有效时长和目标攻击周期推导，Notify 命中窗口随实际 Rate 缩放。攻击中变化只影响下一击。
- 现有调试初值、Gameplay Effect、属性面板和二进制资产继续使用 AttackSpeedBonus，无迁移步骤。
- 服务端仍是伤害判定和 GameplayEffect 的唯一有效端；LocalPredicted 客户端与服务端均从复制属性读取同一倍率播放 Montage。
- 已验证 UE 5.8 `UmbraEditor / Win64 / Development` 构建成功；`Umbra.Attributes.Lifecycle`、`Umbra.Attributes.DebugOperations`、`Umbra.Attributes.DebugInputAndWidget` 与 `Umbra.Combat.Maintenance` 均 Success。战斗测试覆盖 Bonus=1 时实际 Montage PlayRate=2、0.35秒宽限缩放为0.175秒，以及攻击中把 Bonus 改为-0.5仍保留当前快照。未执行真实 PIE 动画观感、通知帧逐项检查或多人网络验收；战斗测试仍报告现有 Greystone AnimBlueprint 的 Divide by zero 警告。

## 2026-09-17 属性调试 Add Effect 叠加

- Add Effect 改为覆盖面板展示的15项属性：普通数值每层+20；AttackSpeedBonus、CriticalChance、CriticalDamageMultiplier 每层+0.2（20个百分点）。AttackSpeedBonus/CriticalChance 分别保持4.0/1.0封顶，IncomingDamage 不属于常驻展示属性，不加入增益。
- 每次点击都会新增一层，不设人为层数上限；Remove Effect 一次移除本控制器在当前目标上的全部层，并继续保留其他控制器/来源的同类效果。
- 蓝图按钮契约未改变，仍调用 `Request Operation` 的 Add Effect / Remove Effect；本轮不修改 WBP 资产。
- 已验证 UE 5.8.2 `UmbraEditor / Win64 / Development` 构建成功；`Umbra.Attributes.DebugInputAndWidget` 与 `Umbra.Attributes.DebugOperations` 均 Success（2/2、0 warning、0 error）。未执行真实 PIE 按钮、视觉与多人网络验收。

## 2026-09-17 属性调试百分比显示单位

- `FUmbraAttributeDebugViewState` 的 AttackSpeedBonus、CriticalChance、CriticalDamageMultiplier 为百分比显示值：分别把 GAS 的 `0.2/1/2` 传为 `20/100/200`。WBP 只需格式化数字并追加 `%`，不再乘100。
- GAS 内部数值与战斗计算不变；CriticalChance 仍在底层限制为0..1，Add Effect 的比例增量仍为0.2。
- 已验证 UE 5.8.2 `UmbraEditor / Win64 / DebugGame` 构建成功；DebugGame 下 `Umbra.Attributes.DebugInputAndWidget` 与 `Umbra.Attributes.DebugOperations` 均 Success（2/2、0 warning、0 error），包含 `0.25→25`、`0.4→40`、`1.75→175` 的状态断言。Development 重编因用户当前编辑器开启 Live Coding 而被 UBT 安全阻止；需在编辑器按 Ctrl+Alt+F11 或保存后关闭编辑器再编译。未执行真实 PIE 视觉与多人网络验收。

## 2026-09-17 属性调试面板 C++/蓝图边界

- 移除属性调试 Widget 的七个 `BindWidget`、C++ 文本格式化、按钮绑定和 Controller 中硬编码的锚点/位置/360×640尺寸。
- C++ 观察 GAS 并把15项属性及目标/就绪状态放入 `FUmbraAttributeDebugViewState`，通过 `Apply Attribute Debug State` 交给 WBP；三个比例/倍率字段由 C++ 转成百分比显示单位，其余单位、精度、等待/反馈文字、按钮状态、窗口尺寸和样式归蓝图。
- WBP 按钮通过唯一的 `Request Operation` 蓝图入口请求固定调试操作，服务器验证与 GE 所有权规则未改变。
- 已验证 UE 5.8.2 UmbraEditor / Win64 / Development 编译成功；`Umbra.Attributes.DebugInputAndWidget` 与 `Umbra.Attributes.DebugOperations` 均 Success（2/2、0 warning、0 error）。蓝图资产按用户分工未修改，事件实现、按钮连线和实际 PIE 视觉/输入验收待蓝图侧完成。

## 2026-09-16 血条尺寸与场景飘字修复

- 用户已确认血条只有外框的原因：旧组件120×12固定尺寸与控件上下各12 Padding冲突，Retainer Box运行高度为0。证据、原因和回归步骤已记录在 [EnemyHealthBar](EnemyHealthBar.md#2026-09-16-已确认-bug有外框但没有红色填充)。
- 血条：移除C++数值宽高，构造/注册时启用Draw at Desired Size，注册时覆盖旧资产固定尺寸模式。宽高唯一配置入口为实际Widget Class对应WBP的根SizeBox；Designer用Desired预览，运行遵循同一布局及视口DPI。
- 飘字：保存命中时世界起点，把生成时扇形位移转换为固定世界终点；逐帧用当前相机/DPI投影。角色、敌人和相机移动不再带走终点；离屏/镜头后透明但继续计时清理。实现与验收见 [DamageNumbers](DamageNumbers.md)。
- 已验证：关联UE 5.8.2的UmbraEditor / Win64 / Development最终构建成功，包含新增 `Umbra.UI.WorldPresentation` 测试；本次修改的源码/文档差异空白检查通过。未更改二进制资产，保留原工作区其他修改。
- 自动化尝试：NullRHI没有有效投影视口；默认D3D12离屏运行在测试开始前发生Renderer后台线程崩溃。DX11离屏测试执行后，除分屏位移误差断言外，其余断言通过（相机移动/旋转/距离、世界位置、离屏恢复/超时、旧尺寸模式和两组WBP根尺寸）。该误差断言后依据UE反投影整像素截断规则调整为一个像素的容差并重新编译，但最终测试尚未重跑，不能标为整项通过。日志位于 `Saved/Logs/WorldPresentation*Tests.log`。
- 用户选择自行进行现场验证；本次未完成PIE视觉、实际普攻漂字跟随镜头、帧率/DPI矩阵及多人网络验收。测试可在PIE中从Session Frontend运行，或用带实际视口的 `-game` 启动后运行；不使用NullRHI。测试只修改临时实例，结束后恢复视角。

## 已实现（静态代码确认）

- top-down 玩家移动/朝向、指针寻路与追击、可攻击目标高亮、Enhanced Input 与 GAS 标签输入。
- 玩家 PlayerState / 敌人 Character 各自持有 ASC 和属性；19 个常驻属性、一次性初始化、初始调试覆盖、边界裁剪与复制声明。
- 玩家普攻连招、socket 球扫掠；敌人简单 Tick AI 与近战距离命中；敌人受击、死亡状态和尸体处理。
- 服务器物理/魔法结算、AD/AP 混合系数、暴击、双抗、IncomingDamage 最终扣血及可开关日志。
- 敌人血条、攻击者飘字、F1/F2 属性调试面板与固定调试 GE；主要 UI 监听清理。
- 维护修复：伤害表现路由已提取为 `FUmbraDamageNotification`；MoveSpeed 已由 GAS 监听并同步到当前 Avatar 的 `MaxWalkSpeed`；玩家/敌人能力清理统一进入幂等 `EndAbility`；普通攻击 Pawn 射线忽略自身 Pawn；普攻命中检测补充剑根到剑尖的球扫掠。
- 当前玩家攻击配置实际读取到 `FX_Sword_Top`、45cm 半径、三段 Montage；玩家骨骼存在 `FX_Sword_Bottom`，已设为剑身扫掠默认根 socket。
- 不等同于当前蓝图资产已正确配置或当前地图已经跑通。

## 已验证：本次整理

- 读取现有 AGENTS.md、相关 C++、Config、已有 Docs 与目标资产文件列表，核对主要调用链及配置契约。
- 整理前工作区已有 `Content/UI/Combat/WBP_DamageNumber.uasset`、`Content/UI/Enemy/WBP_EnemyHealthBar.uasset` 修改，以及未跟踪 `Content/fantasy_gui_4/`；本次仅编辑 Markdown，保留上述内容。
- 69 处本地文件链接存在性检查通过（不包含标题锚点渲染验证）；已核对表中代码入口。`git diff --check -- AGENTS.md Docs` 通过；三份新增文档另查无行尾空白，Source/Config 无差异。
- 全仓库 diff 尝试因用户已改二进制触发 Git LFS clean filter，无法写入只读 `.git/lfs/tmp` 而失败；随后限定本次 Markdown 范围完成检查。未变更 LFS 配置或资产内容，不能把这次文档检查称为全仓库检查通过。
- 本次已运行 UE 5.8.2 `UmbraEditor / Win64 / Development` 构建；维护代码与 `UmbraCombatMaintenanceTests.cpp` 编译成功。`Umbra.Combat.Maintenance` 专项自动化成功，复现并确认了自身 Pawn 遮挡修复、实际蓝图读取、GAS 移速、攻击取消/连招清理及动画命中窗口配置。完整 `Umbra.` 测试运行中的 Lifecycle、Damage.Types、DebugInputAndWidget、DebugOperations、Maintenance 均成功；日志另有 Greystone 动画蓝图 Divide by zero 警告。
- 剑根默认值 `FX_Sword_Bottom` 及本轮持续攻击/飘字源码均已进入成功的 Development 构建；地图 PIE、网络测试和视觉验收仍未运行。

## 历史验证记录（不是本次重跑）

| 证据文档 | 文档记载结果 | 不能推断的范围 |
| --- | --- | --- |
| [AttributeSetPhase1](AttributeSetPhase1.md) 的2026-09-14记录 | UE5.8.2 UmbraEditor Win64 Development 构建成功；Umbra.Attributes.Lifecycle Success | 当前源码重跑、地图普攻、蓝图旧引用、多客户端、持续效果自然到期 |
| [AttributeDebugF1F2](AttributeDebugF1F2.md) | 构建及 DebugInputAndWidget、DebugOperations、Lifecycle Success；历史编辑器只读核对 | 当前 WBP 改动、真实鼠标射线/硬件按键、网络交互 |
| [DamageNumbers](DamageNumbers.md)、[EnemyHealthBar](EnemyHealthBar.md) | 对应阶段记录完整编译成功 | 当前 UI 视觉、实际引用、DPI/帧率、多人表现 |

这些结果是保留的历史文档记录，本次没有重新核验当时日志。MagicalDamage.md 的算例是验收步骤，不是已通过结果。

## 待验证与执行方法

先保存用户资产；若修改反射类型/模块，关闭编辑器并刷新 Rider 工程，再用关联引擎构建 **UmbraEditor / Win64 / Development**。本机引擎目录需实查；命令模板在 AGENTS.md。

Session Frontend → Automation 可运行下列现有测试：

| 准确测试名 | 源文件 | 覆盖 / 限制 |
| --- | --- | --- |
| `Umbra.Attributes.Lifecycle` | `Source/Umbra/Tests/UmbraAttributeSetTests.cpp` | ASC/GE 生命周期、初始化与属性边界；独立 World，不替代地图与网络 |
| `Umbra.Damage.Types` | `Source/Umbra/Tests/UmbraDamageTests.cpp` | 物理/魔法、混合系数、必暴、类型拒绝、IncomingDamage；直接构造 Spec，不覆盖真实普攻 GE 配置、命中和飘字 |
| `Umbra.Attributes.DebugOperations` | `Source/Umbra/Tests/UmbraAttributeDebugTests.cpp` | 权威端调试修改；依赖实际 BP_UmbraPlayerController 资产 |
| `Umbra.Attributes.DebugInputAndWidget` | `Source/Umbra/Tests/UmbraAttributeDebugInputTests.cpp` | 生效的 F1/F2 配置、实际 IMC/WBP 加载、原始属性状态刷新与部分监听清理；不验证待实现的蓝图格式/布局，也不模拟真实鼠标/按键或渲染 |
| `Umbra.Combat.Maintenance` | `Source/Umbra/Tests/UmbraCombatMaintenanceTests.cpp` | 实际玩家/敌人/GA 资产、MoveSpeed、连续攻击、同击去重、攻速阈值与快照、最新指令、目标越界/死亡、强制中断；临时 World 不含真实 NavMesh，不替代动画观感和网络 PIE |
| `Umbra.UI.DamageNumberLogic` | `Source/Umbra/Tests/UmbraDamageNumberLogicTests.cpp` | 字号档边界/非法配置、暴击倍率/上限、k/M/B/T 与舍入进位；纯逻辑，不渲染 WBP |
| `Umbra.UI.WorldPresentation` | `Source/Umbra/Tests/UmbraWorldPresentationTests.cpp` | 需已运行PIE/有渲染视口的独立游戏；验证飘字世界定位、相机移动/旋转/距离、分屏、离屏计时和血条WBP期望尺寸；不替代普攻视觉与真实多人 |

最小人工验收按修改领域选择：

1. **编辑器配置**：打开 `GA_BasicAttack` Class Defaults，核对普通Montage、命中sockets/radius、高攻速开关/阈值3.0/`HighSpeedAttackMontages`的A与B、BaseAttackInterval。逐Montage在最后一个命中窗之后添加 `Umbra Attack Chain Point`；留空时另测正常结束回退。Compile/Save后再PIE。
2. **属性**：出生满池；同 ASC 重新绑定不回血；上限增益不补血、移除裁剪；临时效果不残留。具体值见 AttributeSetPhase1。
3. **持续攻击/指令**：单击敌人观察至少三击且每击一次伤害；第二击中点击两个不同地面点，安全点后只去最后一点且不多打一击；换目标同理。把目标移出/移入范围验证追近和恢复，杀死目标验证立即停止；施加 `State.Stunned` 验证立即中断并清指令。
4. **攻速节奏**：在一击中把 AttackSpeed 从2.99改为3.0，当前击 Montage/速率不变，下一击切高速 Montage；再降回2.99，下一击从普通第一段恢复。记录相邻起手间隔，核对 `BaseAttackInterval / AttackSpeed`，并检查命中窗不漏伤害。
5. **伤害/UI**：按 MagicalDamage 设置 AD20/AP40、系数2/0.5、护甲100/魔抗300、暴击0，预期物理30/魔法15；开 `umbra.Damage.Log 1`。按 [DamageNumbers](DamageNumbers.md) 验证字号四档、暴击倍率/上限、999960进位，以及既有扇形/停留/淡出、血条与调试 UI。
6. **生命周期与网络**：Montage 中、手动宽限期、衔接点前后分别取消；Pawn/Controller 切换、目标销毁、反复进出 PIE。另跑 Listen Server、两个客户端和条件允许时专服，确认客户端 Montage 一致且每击只有服务端 GE/伤害。

记录结果时写日期、引擎版本、目标/测试名、地图与模式、结果和未测边界；生成日志放 Saved，不提交。

## 已知维护问题

按优先级：属性结算直接依赖飘字路由；GAS MoveSpeed 与实际速度双来源；能力自身清理依赖特定 Montage/Finish 回调。次要项为普通 IMC 添加/释放不对称与少量无名战斗常量。文件行号、影响和最小建议集中在 [Architecture 的维护问题表](Architecture.md#有依据的维护问题)，避免维护两套清单。

以上包含静态可见的设计负担与尚待复现的生命周期风险，不能全部称为已复现 Bug。主要 UI 订阅已有配对清理，未发现 UI 重算伤害公式。

## 下一步（尚未实施）

1. 先执行编辑器引用核对与最小战斗/UI 基线验收，将实际结果补回本文件。
2. 把前三项维护问题各自做成独立小修改；保留行为、补针对性验证，和新功能分开审查。
3. 原型功能候选仍是玩家死亡/重新挑战与近战可读性；当前 C++ 未实现玩家死亡/重生闭环。闪避、完整技能/装备/掉落/存档不属于本次交付。

## PIE 渲染默认配置（2026-10-18）

- 仅改 DefaultEngine.ini 的 RendererSettings 段：r.AntiAliasingMethod=4、r.SecondaryScreenPercentage.GameViewport=100；配置契约和优先级见 [EditorSetup](EditorSetup.md)。保留主屏幕比例、画质档位、动态分辨率、窗口/桌面设置与所有描边逻辑。
- 已核对本机 UE 5.8.2 CVar 注册、百分比使用、项目INI加载与优先级；未发现相关项目配置冲突。INI段落/唯一键及差异检查通过。未运行PIE、构建或自动化测试，未改Content；重启后的实际值、角色清晰度、描边稳定性及GPU开销待用户手动确认。

## mace 鼠标命中修复与渲染核验（2026-10-20）

- WorldItem.Mesh 允许仅 Visibility 射线查询；Controller 物品选择优先复杂查询，覆盖根球外模型部位，保留简单查询兜底。未改变拾取距离/RPC/Inventory、VisualComponent 或材质资产。详见 [LootAndPickup](LootAndPickup.md)。
- UE 5.8.2 UmbraEditor Win64 DebugGame 编译、DLL/lib 链接成功，日志 Saved/Logs/WorldItemCursorDebugBuild.log；保留非首选MSVC与引擎弃用警告。Development 因当前编辑器 Live Coding 被阻止，日志 WorldItemCursorBuild.log；当前打开的 Development 编辑器尚未加载本次修复，需要关闭后完整构建。差异空白检查通过，未运行自动化或PIE；mace实际复杂碰撞、锤头/柄与遮挡/点击一致性待手工验收。
- 现有运行日志确认 AA=4、SecondaryScreenPercentage.GameViewport=100，LastSetBy=ProjectSetting；两项已生效。主渲染比例、PIE编辑器覆盖及当前画质问题尚未定位，不盲目增加配置覆盖。用户停止了此前电脑操作，本轮未继续操作编辑器或保存Content。

## 2026-10-27 玩家生命归零死亡

- 已实现玩家 GAS Health 归零死亡状态、能力和移动取消、复制表现、动画配置入口、死亡音去重、AI 放弃尸体与攻击窗口保护；见 [PlayerDeath](PlayerDeath.md)。
- 已添加 `Umbra.Combat.PlayerDeath` 回归测试和 `Scripts/configure_player_death.py` 资产配置脚本。
- 本轮编译首次发现局部变量遮蔽错误，已修正；再次完整构建被正在运行的编辑器 Live Coding 阻止（`Saved/Logs/DeathBuild.log`）。尚无本轮成功构建、自动化或 PIE 结果。配置脚本尚未执行，动画/音效资产引用待编辑器确认；未完成有声试听和多人验证。

- 静态验证：`git diff --check -- Source Docs Scripts` 通过（仅换行提示），配置脚本 Python AST 语法通过，新增文档入口链接检查通过。全仓 diff 检查遇到沙箱 Git LFS 进程权限错误，因此不声称二进制资产检查通过。

## 2026-11-04 六档掉落 Niagara 接入

- 已将用户导入的 `/Game/LootDropVFX/Systems/Rarity` 六档预设通过 UE 5.8 编辑器保存到 `/Game/Items/Loot/BP_WorldItem` 的 LootVFXStyles。普通/魔法/稀有/史诗使用实例品质色；传说覆盖原 Mythic 红色、独特覆盖原 Legendary 金色。保持系统原顺序和形态，保留每层 HDR 亮度、Alpha、尺寸及速度，未修改供应商特效资产。
- 新增原生 LootVFX 组件及实例刷新接入；绝对旋转/缩放保持竖直，拾取、无效实例和 EndPlay 清理，专用服务器不激活。配置与来源详见 [LootVFX](LootVFX.md)。
- **本轮已验证**：UmbraEditor Win64 Development 构建成功（含最终分层亮度逻辑）；Rider 工程文件刷新成功；`Umbra.Loot.VFXAssetAudit`、`Umbra.Loot.VFXLifecycle`、`Umbra.Loot.DropPhysics` 三项通过。生命周期/物理报告为 `Saved/Automation/LootVFX/index.json`（2 成功、0 失败），原包参数见 `Saved/LootVFX/parameters.txt`。
- **真实渲染 PIE 已通过**：`Scripts/smoke_loot_vfx_pie.py` 使用六次敌人死亡走正式掉落路径，逐档核对 Niagara 系统、持续激活、世界旋转竖直、拾取成功且立即停用。报告 `Saved/LootVFX/pie.json`；人工查看 `Saved/Screenshots/WindowsEditor/HighresScreenshot00000.png`，确认白/绿/蓝/紫/红/金六种效果。测试临时排列掉落用于截图，没有保存关卡。
- 已查看 Output Log：新增逻辑没有测试失败或 Niagara/Python 执行错误；启动阶段仍有引擎 UnifiedError 自检输出、既有第三方蓝图输入轴警告及既有 Python 字段重名警告，不能将整个日志称为零警告。
- **未验证**：多人 Listen Server/客户端迟加入、打包、批量掉落 GPU 性能、专用服务器实机。单机 PIE 和自动化通过不代表这些场景已通过。
- Git LFS 属性确认 `.uasset` 使用 lfs，并执行 LFS 状态检查。没有提交、推送或改动现有无关资产。

## 2026-11-04 开局六品质随机测试器

- 已扩展 AUmbraLootTestSpawner，并通过 UE 5.8 编辑器创建 `/Game/Items/Tests/BP_SixRarityStartup`，保存到 `L_Prototype` 出生点附近（250,-375,92），标签 `Six Rarity Startup - Random Test Loot`。模板来自正式 V2 掉落表，共580个；SourceLevel=10、间距150cm，沿局部右方向排列。
- 每次关卡 BeginPlay 使用新随机种子，只在权威且非客户端执行一次；通过正式 Generate 抽样，集齐普通/魔法/稀有/史诗/传说/独特各一件。最多4096次，失败不输出部分批次；合法性、源稀有度及词条规则不变。已有固定 Items 测试模式保持默认行为。Shipping/Test 构建禁用。
- 关闭入口：地图 Actor 的 Loot Test → Enabled。等级、位置和间距均可配置；完整来源/覆盖顺序见 [SixRarityStartup](SixRarityStartup.md)。
- **已验证**：UmbraEditor Win64 Development 构建；`Umbra.Loot.SixRarityStartup` 通过（24个种子及重复种子、空池拒绝，报告 `Saved/Automation/StartupLoot/index.json`）。实际连续两次渲染 PIE 均自动生成六档各一件，模板和种子不同，12件均有激活光效且可成功拾取，报告 `Saved/SixRarityStartup/pie.json`。查看 Output Log，无本功能运行错误；引擎启动自检和既有警告不作为零警告承诺。
- **未验证**：多人客户端/迟加入实机、Shipping/Test 打包、修改模板池后的全品质可达性。生成点无地面时按既有逻辑跳过，需要移动 Actor 至有效静态地面。
- 新蓝图和地图的 Git LFS 属性已确认。未提交或推送；没有修改正式掉落概率、物品定义或 Profile。
# 2026-11-06：物品错误名称与失色石光效核查

- 已经匹配 UE 5.8.2 编辑器保存13份名称修正；独立进程检查1835份 ItemDefinition，无含 error 的显示名称，来源记录保留。导入入口增加显示名清理；catalog测试6项、清理检查5项通过。
- 失色石白光报告正在核查：六档系统与运行时颜色参数检查符合现有品质映射，未修改品质概率或 VFX规则，不能宣称现场问题已修复。回归入口、证据和边界见 [专项记录](ItemNameAndSomberVFX.md)。

## 2026-11-06：石头按等级固定品质，开局展示19种

- 用户随后明确材料品质应随石头等级固定，并确认1–2普通、3–4魔法、5–6稀有、7–8史诗、9传奇、古龙岩独特。此前随机品质诊断已被这项规则替代。生成器的材料分支读取Definition.Rarity；19份定义与Material Profile版本8已由UE保存，配方同步且保留原始来源。装备/护符随机生成不变。详见 [配置、覆盖顺序与恢复入口](StoneGradesAndStartup.md)。
- L_Prototype原六件装备及单件随机石生成器关闭，两排新生成器每次生成普通9种、失色10种各一件；原护符生成器保留。没有新增强化/消耗系统。
- **已验证**：UE 5.8.2 UmbraEditor Win64 Development构建成功；Generation自动化9/9、SmithingStacks 1/1通过。Generation有两条警告（测试World销毁缺少context、外网连通性探测超时），0失败；堆叠测试0警告。报告为 `Saved/Automation/StoneGrades`、`Saved/Automation/StoneGradesStacks`。
- 独立UE进程回读19份定义/配方通过（`Saved/StoneGrades/readback.json`）；等级映射与脚本语法检查通过。最终连续两次渲染PIE各生成准确19种，固定品质、Niagara系统/六个颜色参数、拾取后品质保留/特效清理、旧生成器停用均通过（`Saved/StoneRarityStartup/pie.json`）。已查看 `Saved/Screenshots/WindowsEditor/StoneStartup.png` 的两排等级光效。首轮PIE脚本在播放中加载Blueprint导致类查询失败，改为开始前预加载后完整重跑通过。
- 新BP/地图LFS属性已确认，diff空白检查通过。未验证多人、Cook/打包、声音或用户旧运行实例；未提交/推送。无模块/Target改动，本轮未重新生成Rider工程文件。
## 2026-11-06：移动时掉落标签抖动修正

- 标签排布移至UpdateCameraManager的Super调用之后，使用当帧相机视图；显示历史随锚点同步平移，只对避让偏移做缓动，扫掠检查也使用平移后的历史。悬停保留相对避让位置，随相机移动，不再锁住旧屏幕坐标。规则/配置边界见 [标签移动修正](WorldItemLabels.md)。没有改动Content资产或拾取/物理规则。
- **已验证**：UE 5.8.2 UmbraEditor Win64 Development构建成功；`Umbra.Loot.HoverAndLabelLayout`通过，0错误、3条测试控制器未配置输入Action的警告（报告`Saved/Automation/LootLabelMotion`）。覆盖密集静止/移动、悬停跟随、视口边缘与尺寸变化、避让插值、命中和销毁清理。
- 实际渲染PIE通过：临时六石密集组，玩家带动相机往返360帧；所有标签可见，相机最大移动83.484cm，标签避让偏移最大逐帧变化0 Slate单位。报告`Saved/LootLabelMotion/pie.json`，日志`Saved/Logs/LootLabelMotionPIE.log`；测试不保存地图。
- 未做人工连续动画观感验收、真实DPI切换、多人/分屏、Cook打包；没有将数值采样当成人工视觉验收。未提交或推送。
## 2026-11-06：Loot标签初始锚点与归位

- 标签先预留每件物品正上方的自然位置，再处理真正重叠的标签，避免前面的避让候选抢占后面物品的锚点。非悬停标签在自身位置有足够净空后收回临时偏移，解决初始聚集/落地散开后的旧偏移残留。
- NativeConstruct清除旧平移并隐藏，控制器完成测量与排布后显示；Slate视口Host几何未就绪时不显示、不缓存角落锚点。世界锚点仍为模型包围盒顶部中心加LabelOffset，没有改物品位置、资产或拾取规则。参数边界见 [标签初始锚点](WorldItemLabels.md)。
- **已验证**：UE 5.8.2 UmbraEditor Win64 Development最终构建成功；`Umbra.Loot.HoverAndLabelLayout`通过（0错误，3条测试控制器缺输入Action警告，报告`Saved/Automation/LootLabelSpawn`），含初始锚点预留、邻居不可抢占、空间释放后归位与既有移动/命中回归。
- 首轮首次可见帧检查捕获约99.79 Slate单位偏移；补充视口Host就绪检查，并排除未构建、尺寸为0的控件统计后，最终两次渲染PIE各观察180个有效可见帧至落稳，最大额外平移0，锚点距石头Actor最低41cm（`Saved/LootLabelSpawn/pie.json`）。测试只修改临时关卡实例，不保存地图。
- 最终构建下另行重跑密集移动PIE：6个标签360帧全部可见，避让偏移最大逐帧变化0，相机移动82.265cm（`Saved/LootLabelMotion/pie.json`）；上一轮移动稳定性未回退。
- 未进行人工连续视觉验收、多人/分屏、真实DPI切换或Cook打包。未提交或推送。

## 2026-11-06：Greystone 四种主动技能

- 新增 1 剑刃风暴、2 跃击震地、3 坚盾防御、4 石化复苏，保留 Q/E。四个 DA、四个 AM、四个输入 Action 和四个法环本地图标通过 UE 保存并接入原技能栏第3–6格；未重建 HUD 布局或改动 Paragon 原包资产。配置、时点、调参入口、来源与机制边界见 [Greystone 技能](GreystoneSkills.md)。
- C++ 执行器扩展风暴多脉冲、CharacterMovement 根运动跃击和真实落地伤害、临时护甲/抗性 GE、按最大生命回血 GE。所有伤害仍走 UmbraDamage/GAS；结束或中断清理定时器、根运动任务、防御增益与技能附着粒子。复苏是主动蓄力回血，不包含死亡复活或无敌。
- 视觉检查发现并修正两项素材适配问题：新建 AM 的 DefaultSlot 改为当前角色使用的 UpperBody；源 Ultimate 中段约4099.7cm的根位移用独立 `A_StoneRecovery_InPlace` 副本 Force Root Lock 消除，原动画保留。补上骨骼粒子声明的 Actor 参数，并让跃击保留动画收招。
- **已验证**：UE 5.8.2 的 UmbraEditor Win64 Development 最终构建成功，Rider 工程元数据刷新成功。`Umbra.Skills` 3/3 通过：SweepSector、CooldownView、GreystoneExpansion；包含四个定义校验、非法参数拒绝、环形/高度范围、独立冷却、正确 Slot/锁根、防御实际减伤及移除恢复、治疗上限。证据 `Saved/SkillPrototype/expansion-build-final.log`、`expansion-rider-project.log`、`expansion-automation-final.log`。
- 最终渲染 PIE **11/11 场景通过**，通过真实 Enhanced Input Action 绑定触发（不是 OS 实键）：Q/E完整释放、新四技完整释放、新四技起手/跃击中移动打断、跃击撞墙。Fixture武器通道10：横扫15、广扫10、风暴6×4.5=27、跃击20、复苏12.5；防御无伤害且属性恢复；复苏生命60→90。未受墙阻挡的跃击因目标胶囊在末端相撞实际前进约354.85cm、腾空约160cm；墙体测试前进约175.42cm，未穿墙，墙后目标伤害0。四项打断均无后续伤害/回血，费用只扣一次，六槽图标材质、键位、冷却数字/进度与四个空槽显示正确。复苏模型根骨相对角色保持在画面内，最终样本高度-90cm。报告 `Saved/SkillPrototype/expansion-pie.json`，日志 `expansion-pie-final.log`，最终截图 `Saved/Screenshots/WindowsEditor/ScreenShot00036–00042.png`。
- 已检查日志与截图；保留现有 Greystone AnimBP 初始 Divide by zero、样板旧输入、GameplayCue搜索路径、NavMesh 等警告，不承诺零警告。原包资产 Git 状态未变，新增 uasset 匹配 Git LFS。未提交/推送。
- **未验证/未覆盖**：OS 实键、联机/迟加入、死亡/眩晕逐项 PIE、切图压力、Cook/Shipping、真实DPI切换、音效试听。新四技尚未专项配置独立技能声音；本轮重点为动画/VFX、玩法与 UI。连续动作手感、粒子大小/偏移和数值平衡仍可在新 DA/AM 上人工微调。

## 2026-11-06：技能免冷却、时钟遮罩与风暴/下砸动作修正

- `DefaultEngine.ini` 设置 `umbra.Skills.IgnoreCooldowns=1`，能力跳过冷却检查和施加，技能栏同步不显示CD；保留DA原冷却、资源费用与动作锁。控制台设为0即可临时恢复，永久恢复需修改该配置。规则/配置见 [Greystone技能](GreystoneSkills.md)。
- 技能格新增 `Img_Cooldown` 与 `M_UI_SkillCooldownClock`：12点起始顺时针消退扇形遮罩，金色指针边缘；读取原GAS剩余比例，保留倒计时数字。旧进度条保留为兼容后备。未改变用户HUD框架、尺寸、间距和图标。
- 剑刃风暴使用Greystone Ability_E三段连续循环，3.8秒蒙太奇以1.2速播放约3.17秒，末段保持动作到收招。修正嵌套AnimSegments修改后缓存蒙太奇长度未刷新的问题。
- 4石化复苏改用独立 `A_StoneRecovery_Slam`，仅将源Ultimate根骨骼竖直位移等比限高到220cm，保留腾空/翻转/下降；约3.33秒触地才回血和伤害。胶囊不升空、不新增无敌。原包、旧锁根副本保留。
- **本轮已验证**：UE5.8.2 UmbraEditor Win64 Development构建成功（`Saved/SkillPrototype/refinement-build.log`）；`Umbra.Skills` 三项SweepSector/CooldownView/GreystoneExpansion全部Success，进程退出0（`refinement-automation.log`）。编辑器资产保存/回读通过（`refinement-assets.json`），新动画及材质LFS属性确认。
- **渲染PIE通过**：`Scripts/smoke_skill_refinement.py` 经Enhanced Input连续两次风暴，费用和六次伤害正确、全程CD为0、2.5秒后蒙太奇和手部姿势仍运动；复苏根骨骼先升后降、提前不结算、落地回血30与伤害12.5；临时恢复CD后检查6秒CD的三个指针进度、材质参数跟随GAS、最终隐藏，再恢复免CD。最终报告 `Saved/SkillPrototype/refinement-pie.json` 为passed，日志 `refinement-pie-final.log`，进程退出0。已人工查看渲染截图的风暴末段、复苏下降/落地和半圈遮罩。
- 首轮PIE在全部行为检查后，报告清理访问已销毁World失败；修复测试清理后完整重跑通过。Output Log启动阶段仍有既有引擎UnifiedError自检Condition failed及已有资产警告，不将整份日志描述为零错误。
- **本轮未验证**：实体键盘、多人网络、音频试听、Cook/打包；此前11场景全量PIE为历史验证。本轮将该旧回归脚本改为显式启用并恢复CD，做语法检查，未重新执行11场景。没有下载、购买或导入新声音；补库来源、许可入口与逐技能声音层见 [音效采购与分层](Audio/AudioAssetRequirements.md)。无模块/Target变更，未重新生成Rider文件；未提交或推送。
## 2026-11-06：品质环境音渐入与连续播放

- 三段现用品质环境音 `Magic_env_epic / legendary / unique` 经 UE 保存为 SeekRestart，离开范围时继续推进循环时间轴，再靠近恢复对应进度；没有替换音频内容。首次/中断重试默认渐入 0.5 秒，显式重试按固定 Pitch 与 Wave 时长计算循环偏移。
- 虚拟化切换延后一帧处理声音映射，再在音频线程设置低增益及渐入；解决编辑器单线程音频回调提前触发、指令落到旧声音实例的问题。拾取/销毁同时清理延后处理与重试定时器。配置覆盖顺序、引擎实验特性和非 SoundWave 边界见 [音频配置](Audio/AudioSetupGuide.md)。
- **已验证**：UE 5.8.2 UmbraEditor Win64 Development 构建成功，Rider 项目刷新成功；三个资产独立进程重新加载均为 SeekRestart，仍使用 Git LFS。
- 最终构建下 `Umbra.Audio` 4 项及 `Umbra.Loot.DropPhysics` 1 项共 5/5 通过，0 错误、0 测试警告，报告 `Saved/LootAmbienceContinuity/FinalAutomation/index.json`；覆盖上下文选择、循环偏移/绕回/Pitch、生成音生命周期、静音限流、落稳及拾取清理。
- 启用真实音频的 L_Prototype PIE 通过：一颗固定史诗石，靠近→远离虚拟化→靠近恢复→显式 Stop 后重试→拾取→退出。实际播放位置误差均小于 0.04 秒。音频线程实际增益的独立断言通过：首次 48 个样本、返回 32 个样本、重试 33 个样本均出现中间增益并到达 1；返回增益依次约 0.12、0.24、0.36、0.50、0.63、0.74、0.89、1。证据 `Saved/LootAmbienceContinuity/{pie,fader,readback}.json`、`Saved/LootAmbienceContinuityPassed.log`，脚本不保存关卡。
- **未验证**：人工听感、多人/分屏、Cook/Shipping、多物品并发压力、动态 Pitch/时间膨胀。当前真实音频用史诗音源验证共用路径，传奇与独特本轮做资产回查；不将数值采样当作人工试听。未提交或推送。
## 2026-11-06：暂时关闭开局锻造石

- 按用户要求关闭 `BP_StartupAllSmithingStones`、`BP_StartupAllSomberStones` 和旧 `BP_StartupSmithingStone` 的 Enabled（Blueprint 默认及 L_Prototype 实例）；通过 UE 5.8.2 保存，保留物品列表、位置和品质规则。恢复方式见 [石头开局配置](StoneGradesAndStartup.md)。
- 已验证：独立编辑器重载默认值及地图，最小 PIE 运行5秒，三个生成器均停用且没有生成掉落物；其他生成器保留1件掉落。报告 `Saved/StartupStonesDisabled/pie.json`，日志 `Saved/StartupStonesDisabledPIE.log`。
- 本轮仅改资产开关和文档，未改 C++、未重新编译或运行完整自动化；未验证联机或打包。首次保存受已打开编辑器的文件锁阻止，编辑器关闭后重试保存成功。未提交/推送。

## 2026-11-12：Greystone 六技能图标与原生动画盘点

- 通过 UE 5.8.2 保存六项战士图标（12/48/11/08/13/26），移除辉石魔砾的技能授予、输入绑定和 IMC 映射，清空非现役槽位预览。保留十格布局及辉石素材，未改技能机制、数值、地图或属性图标。当前映射、历史脚本覆盖边界及配置入口见 [Greystone 方向与素材](GreystoneDirection.md)。
- 匹配编辑器回读170个原生动画目录资产：154条序列、6个蒙太奇、10个混合/瞄准资产。查看26条关键序列共78个采样姿态，整理普攻、重斩、旋转、跃击、格挡、复苏、施法、挑衅等候选；估计合理目标为一套3–4段普攻加6–8个主动技能。属于后续设计建议，不表示本轮实现新技能。
- **本轮已验证**：现有六技能渲染PIE回归11/11通过；独立新进程验证图标材质、六项授予、后四格为空、辉石绑定和映射清除、第七槽不能触发，并查看HUD截图。证据 `Saved/GreystoneDirection/{smoke,preview,audit}.json` 及对应日志、`hud.png`、`Poses/`。图标资产来源/属性图标外部推荐见专项文档，推荐尚未导入。
- **未验证**：没有C++/模块改动，未重新构建、刷新工程或执行Session Frontend自动化；未做实体键盘、联机、音频试听、打包或全部154序列连续手感验收。日志有既有引擎启动自检、动画除零和资产警告，不称零错误。未提交或推送，保留已有无关修改。
## 2026-11-12：暂时关闭全部开局物品

- L_Prototype 全部5个 `UmbraLootTestSpawner` 地图实例的 Enabled 设为 false；本轮实际新增关闭的是 `BP_StartupAmulet_C_0`。保留生成器、物品列表、位置及 Blueprint 默认配置，恢复时在地图对应实例开启 Enabled。执行 `Scripts/disable_startup_loot.py` 可重新应用关闭配置；不影响击杀掉落。
- 已通过 UE 5.8.2 保存地图，独立进程重新加载并运行最小 PIE：游戏时间5秒后5个生成器均停用、WorldItem 数量为0。报告 `Saved/StartupLootDisabled/pie.json`，日志 `Saved/StartupLootDisabledPIE.log`，未发现 Python 错误或 Fatal error。
- 本轮仅修改地图开关及辅助脚本/文档，未改 C++、未重新编译、未运行完整自动化或打包验证。未提交或推送。

## 2026-11-12：原生六技能与数字键

- 按已确认方案改为1破阵斩、2剑刃风暴、3跃击震地、4坚盾防御、5石化复苏、6战意。新破阵斩使用Ability_Q，战意使用Cast；现役六技能均不再引用Attack_*普攻序列。旧横扫、广域横扫和辉石保留资产但不授予；数字键与输入标签、Designer预览同步，六张图标来自现有warrior无色目录。完整素材归属/备用登记、调参来源、覆盖规则见 [原生六技能](GreystoneNativeKit.md)。
- 防御改成正常速度举盾/收盾和中间延长姿态，总长2.5秒，未改供应商序列。战意0.55秒成功后通过GAS增加20个百分点暴击率6秒，受100%上限约束，重复施放刷新不叠加；成功前打断无增益，成功后移动保留，到期/死亡清理。没有实现元素附魔或修改已有战斗公式。
- **本轮已验证**：UE5.8.2 UmbraEditor Win64 Development最终构建成功（native-build-final.log）；Umbra.Skills六项自动化成功（CooldownView、GreystoneExpansion、NativePresentation、PebbleDefinition、PebbleOriginalAudio、SweepSector；Saved/GreystoneDirection/Automation）。保留旧资产的自动化并不代表它们仍在技能栏。
- 新渲染PIE **15/15通过**：六技完整释放、六技起手打断、跃击撞墙、战意重复刷新和死亡清理；核对One–Six映射、现役定义顺序、不含Attack_*动画、无色图标实际材质、后四格为空、扣费、六脉冲、护甲还原、复苏治疗以及战意增益与到期。证据Saved/GreystoneDirection/native-pie.json、native-pie.log、native-hud.png与native-skill-1至6截图；已查看HUD、防御和战意截图。测试不保存地图。
- 测试迭代：首轮启动观察窗口过窄且旧测试接口没有暴击率，补充接口/断言并重新构建；第二轮跃击测试靶沿用180cm近战位置，按既有跃击回归改到450cm落地区域后完整重跑通过。没有将失败轮次计为通过。
- **未验证**：实体键盘、联机/迟加入、Cook/打包、有声试听、所有备用动画连续手感；没有完成独立战意音效/VFX或持续增益图标。现有特效/声音配置沿用，当前免CD调试开关保留。日志有既有启动自检、AnimBP及资产警告，不称零警告。未改模块/Target、未刷新Rider工程；Git LFS状态/属性、diff空白与文档链接检查完成；未提交或推送，保留已有无关改动。

## 2026-11-12：暂不接入技能资源消耗

- 通过UE5.8.2将现役六个技能Definition.ResourceCost与Designer预览设为0，主配置脚本同步覆盖为0；不改角色资源属性、动画、伤害或冷却开关。UI费用显示0。定向脚本Scripts/disable_greystone_resource_costs.py，配置与原版视频对照见[原生六技能](GreystoneNativeKit.md)。
- 已验证：独立渲染PIE零资源施放检查6/6通过，六技均可激活、UI affordable为真、资源始终0；Saved/GreystoneDirection/no-cost-pie.json。测试每技激活后主动取消，不宣称本轮重验完整技能生命周期。未改C++，未重新编译或跑自动化；实体按键、音频、多人、打包未验证。
- 首轮复用完整流程受风暴时序检查失败影响，且空AssertionError被旧报告函数错误记录为passed；已修正异常报告为repr(error)，最终报告要求六项均明确passed。最终采用本次变更所需的零资源激活专项检查，前轮完整15场景结果为历史验证。
- 官方Greystone Overview和Epic创意总监发布页已核对来源，未声明逐帧观看/试听。未提交或推送。
## 2026-11-12：目标信息卡与整窗技能页

- 新增左上角敌人目标信息卡：名称、展示等级、头像、当前/最大生命；观察现有GAS血量，优先鼠标高亮敌人，其次自动攻击目标。当前近战敌人配置为“近战守卫”、展示等级1，头像暂用现有Fantasy通用人物图标；展示等级不参与战斗计算。
- 角色窗口顶部新增头盔/技能图标切页，沿用Fantasy按钮样式。按用户选择切换整个三栏窗口；技能页为空，共享原深蓝透明底板。进入技能页暂停装备预览，返回恢复，关闭清理。资产通过UE5.8.2编辑器保存。
- 已验证：UmbraEditor Win64 Development构建成功（Saved/UIExpansion/build-final.log）；UI自动化Equipment.EmptySlotIcons、CharacterStats.PrimaryRows、Equipment.LiveSnapshot共3/3通过（Saved/UIExpansion/Automation）。渲染PIE验证鼠标目标、生命10000→5000及数值/比例更新、无目标隐藏、整窗切页和预览启停；报告Saved/UIExpansion/pie.json。已查看enemy-target.png、character-page.png、skills-page.png最终截图。
- 验证边界：切页测试调用按钮对应函数，未做实体鼠标按钮点击；未验证多人、打包、不同分辨率/DPI矩阵，以及独立的死亡/目标替换/自动攻击回退场景。早期测试脚本的镜头跟随、Python属性访问和截图时序问题修正后重跑通过。未提交或推送，保留原有改动。
- 八项属性图标仅推荐下载，未替换；素材出处、配置入口、复验脚本及后续UI规划见[UI扩展](UIExpansion.md)。

## 2026-11-12 Greystone 音频素材接入

- 完成实际编辑器音频审计（525个声音资产，Greystone 140 Cue/337 Wave），六技能起手/生效语音、短剑风及默认库实际 SkillHit 声音配置；仍为数字1–6、资源消耗0。
- ASC 添加受技能管理的附着循环音和语音清理，取消/死亡/角色切换/注销停止；未找到合适循环、盾金属、落地重击、岩石碎裂等资源，正式配置留空并列于 [GreystoneAudio](GreystoneAudio.md)。
- 本轮编译通过；Umbra.Skills 6/6；带音频 PIE 15/15（六完整、六取消、循环正常/取消/死亡）；新进程读回确认正式配置无测试循环音。素材仅引用，未修改供应商音频。
- 人工试听、多人/打包未验证；语音适配为初选。验证脚本 `Scripts/smoke_greystone_audio.py`，完整证据与失败后重测说明见上文档。
- 独立战意语音死亡用例1/1通过（`voice-death-pie.json`），本轮音频 PIE 合计16/16。

## 2026-11-12：Nameplate 2与外置分页按钮

- 敌人卡改为复用Fantasy GUI 4的W_Nameplate_2控件树及头像/血条边框，800单位原始布局通过ScaleBox等比缩放到HUD卡片区域；名称采用支持中文的默认字体，隐藏示例Buff和重复等级。保留GAS生命监听，供应商模板未修改。
- 角色/技能按钮紧贴现有画框上方，取消页面内顶部56单位占位，不改变三栏画框。八项图标未下载/替换；已核对Game-icons官方Studio透明导出设置并记录到UIExpansion.md。
- 本轮已验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/UIExpansion/nameplate-build-layout.log）；通过引擎保存后在全新编辑器会话运行渲染PIE，目标卡、生命更新、无目标隐藏、整窗切页、预览暂停/恢复及关闭清理通过（nameplate-pie-clean.log、pie.json阶段end/result passed）。已查看三张最终截图；最终目标截图为技能额外造成4点伤害后的4996/10000，专项断言验证过5000时的比例。
- 迭代记录：修正Border API；DLL/资产临时占用解除后重试；首轮截图暴露模板被挤压和按钮悬空，改为等比缩放及随框定位。同会话重编译后切页测试失败，原测试把空AssertionError误记passed，已改repr及明确断言信息；该轮不计通过，最终全新会话重跑成功。
- 本轮未重跑上一轮3项UI自动化，未验证实体点击、多分辨率/DPI、多人或打包；未提交/推送。复验入口Scripts/refine_ui_nameplate.py及Scripts/smoke_ui_expansion.py。

## 2026-11-12：八项透明属性图标接入

- 使用用户已导入的/Game/Asset/Icons/8statsicons，将StatsPanel八个WBP的staticon分别映射到broadsword、magic-swirl、breastplate、magic-shield、quick-slash、stopwatch、target-arrows、wingfoot。只改Brush.ResourceObject，保留所有其他笔刷字段和Image ColorAndOpacity，不改纹理、属性数值或布局；素材来源/署名沿用UIExpansion.md。
- 已验证：通过UE5.8.2编译并保存八个WBP；对比前后8/8完整笔刷仅资源引用不同；重新加载资产检查笔刷一致，渲染PIE验证8/8实际图标引用、Brush Tint和控件颜色保持，已查看stats-icons.png透明背景实机效果。报告Saved/UIExpansion/stats-configured.json、stats-pie.json（end/passed），日志stats-configure.log、stats-pie.log；Git LFS属性已检查。
- 未改C++，未重新构建UmbraEditor或重跑其他自动化；未验证多人、打包和多分辨率。未提交或推送。配置/复验脚本为Scripts/configure_eight_stat_icons.py、Scripts/smoke_eight_stat_icons.py。

## 2026-11-12：直接引用原版W_Nameplate_2

- 按用户指定路径，将WBP_EnemyTargetPanel中的复制布局替换为NameplateTemplate子控件，其实际生成类为/Game/Asset/fantasy_gui_4/widgets/templates/nameplates/W_Nameplate_2.W_Nameplate_2_C。原供应商资产未改动；原血条材质、头像材质和装饰保留，GAS比例通过原SetProgressValue(Value)事件驱动。仅适配中文名字字体、真实生命数值叠字，并隐藏演示Buff。
- 已验证：UmbraEditor Win64 Development构建成功（Saved/UIExpansion/nameplate-direct-build-final.log），UE保存迁移成功（nameplate-direct-configure.log）；全新渲染PIE断言实际模板类、原Retainer材质Value从1变为0.5、生命文字5000/10000、无目标隐藏、两页切换及预览恢复/关闭清理通过（nameplate-direct-pie-final.log、pie.json阶段end/result passed）。已查看最终enemy-target.png原模板血条画面。供应商模板无Git改动，目标卡LFS属性正确。
- 首轮鼠标移离后重新进入目标导致无目标断言失败，改为保持光标移离并确认控制器无目标后验证隐藏，最终重跑通过。本轮未重跑其他自动化，未验证实体点击、多分辨率、多人或打包；未提交或推送。八项图标配置未改。
## 2026-11-12：关闭左侧属性调试面板

- 通过 UE 5.8.2 将 `BP_UmbraPlayerController.Enable Attribute Debug Panel` 从 true 改为 false 并保存。保留面板类和输入配置；现有 C++ 开关同时跳过面板创建与专用 F1/F2 输入绑定。恢复入口见 [属性调试面板](AttributeDebugPanel.md)。
- 已验证独立进程重载、最小 PIE 游戏时间5秒后实际控制器开关为 false，属性调试面板 Widget 数量为0。报告 `Saved/AttributeDebugDisabled/pie.json`，日志 `Saved/AttributeDebugDisabledFinalPIE.log`。首次验证脚本接口名称错误已修正后重跑通过。
- 本轮仅改 Blueprint 默认开关及脚本/文档；未改 C++、未重新编译、未执行人工视觉验收、联机或打包验证。未提交/推送。

## 2026-11-12：敌人卡思源字体与红色血条

- WBP_EnemyTargetPanel新增样式配置：名称汉字使用SourceHanSerifSC-Regular_Font（思源宋体），等级/生命数字使用SourceHanSansSC-Regular_Font（思源黑体），血条指定原供应商Mat_GUI_ProgressBar_Red。保留模板字号、布局和血条事件；原Retainer与SetProgressValue共用更新后的红色MID，继续支持生命比例及边缘发光。配置脚本Scripts/configure_nameplate_style.py，未修改供应商模板、字体或材质原资产。
- 已验证：UmbraEditor Win64 Development构建成功（Saved/UIExpansion/nameplate-style-build.log）；UE保存配置成功；渲染PIE明确断言名称、等级和生命字体路径、红色材质父资源、100%→50%血量、5000/10000文本、无目标隐藏与切页预览生命周期通过（nameplate-style-pie-final.log、pie.json阶段end/passed）。已查看最终enemy-target.png红色血条截图。
- 首轮验证脚本使用不存在的Python get_font接口，改为读取font属性后完整重跑通过。未重跑其他自动化，未验证多分辨率、多人或打包；本轮范围为当前敌人信息卡，未批量覆盖其他现有WBP字体。未提交/推送。

## 2026-11-12：复制原姓名板结构与Designer血量文本

- 按用户要求，WBP_EnemyTargetPanel改为复制W_Nameplate_2原WidgetTree，保留MainSizeBox、原布局及W_EnemyIcon_2/W_ProgressBar_Parent嵌套实例。SizeBox_2中增加HealthValueOverlay，原血条为下层，保存的HealthText为上层。外层NameplateViewport只负责等比缩放，供应商原资产未修改。
- 名称TextBlock_0、等级TextBlock_5、HealthText字体/字号/颜色/布局由Designer控制；当前配置思源宋体/思源黑体和红色血条。移除运行时创建文本、覆盖字体和替换材质逻辑；原生仅更新内容/头像参数及血量比例。旧ChineseFont/NumericFont/HealthBarMaterial默认项已移除，直接编辑控件及原血条实例ProgressBarMaterial。迁移检测HealthValueOverlay后不再重建，保留后续手改。
- 已验证：UmbraEditor Win64 Development构建成功（Saved/UIExpansion/nameplate-editable-build.log）；匹配UE保存迁移成功（nameplate-editable-configure.log）；全新渲染PIE确认HealthText存在于保存的Designer控件树、复制布局存在、字体/红材质正确，血量100%→50%与5000/10000文本、无目标隐藏、切页预览生命周期通过（nameplate-editable-pie.log、pie.json end/passed）。已查看最终enemy-target.png。
- 未重跑其他自动化，未验证实体Designer拖动操作、多分辨率、多人或打包。未提交/推送。最新手动入口见UIExpansion.md，样式重置脚本同步为修改Designer属性。

## 2026-11-13 1技能斩切波

- 按用户指定替换1技能：Attack_C_Slow（慢速第三段攻击）+新AM_SlashWave，0.38秒释放前向弧形波，0消耗；2–6技能未修改。DA路径/SkillId为兼容保留BreachSlash，显示名已改。
- 在UE中创建并保存弧形材质、蒙太奇、技能引用；第三方资产未修改。资产备份在Saved/SlashWave/Backup；调整入口见[SlashWave](SlashWave.md)。
- `Saved/SlashWaveBuild.log`：UmbraEditor Win64 Development成功；`SlashWaveAutomation.log`：Umbra.Skills 6/6成功。
- `Saved/SlashWave/pie.json`：带渲染PIE六例全部通过，正面/侧缘/偏移目标各只受15伤害，范围外/墙后/出手前取消无伤害；方向保持直线、Resource=0、投射物到期清理。独立进程加载保存配置后测试。
- 已查看`Saved/SlashWave/wave.png`确认弧形朝前可见。新动画源编辑器检查0.8秒且Notify为空；出手时间为当前初调值，未完成逐帧手感验收。启动日志仍有引擎Condition failed等既有输出；未声称零错误。
- 未验证多人客户端、打包和人工听感。现为命中第一个目标即消散，不是穿透多目标波。碰撞为弧形的宽盒近似。

## 2026-11-13 技能2：长按引导旋风

已实现按住2无限引导、松开停止，可同时WASD/地面移动；伤害围绕当前位置结算，眩晕/死亡/清空输入结束，无资源消耗。复用Ability_E持剑与Jog_Fwd腿部素材制作循环旋转，玩家动画类使用项目副本的最终DefaultSlot。当前资产与手工打磨入口见 [SwordStormChannel](SwordStormChannel.md)，该记录覆盖旧的固定时长/6脉冲说明。

本轮：UE5.8.2 UmbraEditor Development构建成功，Umbra.Skills 6项通过，带渲染PIE 9场景通过（长按8秒原地/移动各15脉冲、停走转向、短按、释放移动、眩晕、取消、其他技能取消、死亡）。查看移动截图。未验证多人网络、打包及人工混音；PIE有音频缓冲欠载日志。数据见Saved/SwordStorm/channel-pie.json，自动化日志Saved/SwordStormAutomation.log。

补充：点地移动引导PIE通过，位移636cm，停止后无持续伤害/特效；Saved/SwordStorm/channel-click-pie.json。本轮合计10场景通过。

## 2026-11-13 第8空槽：跃击选点原型

已完成8键进入、鼠标选落点、左键确认、右键/Esc取消；参数化贴花显示600cm可达圈和220cm落地判定圈，无效落点红色标识。真实落地经GAS结算，零资源消耗，现有六技能未接入。配置与人工调整见[技能目标选择](SkillTargeting.md)。

本轮验证：UE5.8.2 UmbraEditor Development构建及Rider项目刷新成功；Umbra.Skills 6/6通过；最终带渲染PIE 33项断言通过（输入消费、鼠标投影、取消无移动、距离夹紧、实际跳跃/落地、范围内外伤害、路径阻挡、死亡清理、零消耗）。新进程资产回读通过，已查看最终指示器截图。证据：Saved/TargetingBuild.log、TargetingAutomation.log、TargetingReadback.log、SkillTargeting/pie.json、SkillTargeting/targeting-preview.png。启动日志仍有Condition failed；未验证物理键鼠手感、多人、打包、复杂地形与移动平台。扇形/条形及已有技能接入不在本轮实现。

## 2026-11-13 技能2动画纠正

按用户要求恢复原Ability_E、UpperBody槽、Greystone_AnimBlueprint，不再使用合成全身旋转/迈步。保留长按引导与移动施法，人物朝向继续由原CharacterMovement随移动方向决定。详见 [SwordStormChannel](SwordStormChannel.md)。本记录替代之前全身旋转版本描述。

本轮构建成功，Umbra.Skills 6项通过，9个PIE场景通过，包含移动朝向偏差<15度断言。未重跑点地、多人与打包；历史点地验证不作为此版新结果。

## 2026-11-13 斩切波前摇打磨

- 新增投射物分段前摇接口WindupEndTime/WindupDuration与Blueprint GetReleaseDelay；原动画前0.25秒用0.65秒播放，后续PlayRate=0.65，源发射帧StrikeTime=0.38，计算实际发波0.85秒、动作约1.50秒。DA时序字段覆盖源码默认0前摇；其余技能保持默认。操作说明见[SlashWave](SlashWave.md)最后一节。
- 仅保存1技能时序，原DA备份在Saved/SlashWave/DA_BreachSlash-before-windup-*.uasset。前摇取消会清理变速与发射定时器。
- 本轮UmbraEditor Win64 Development成功（SlashWaveWindupBuild.log）；Umbra.Skills回归成功（SlashWaveWindupAutomation.log）。
- 渲染PIE 7/7成功：正面/侧缘/范围外/墙体/早取消/0.55秒前摇取消/直线。实测首次投射物出现0.86～0.87秒；约0.3秒时源动画仅播放到0.11秒，确认准备动作确实减速；零消耗与碰撞行为通过。报告Saved/SlashWave/pie.json，日志SlashWaveWindupPIE.log；已查看windup.png。
- 未验证多人预测与复制、打包、人工最终手感及音频混音。启动时仍有既有引擎测试诊断，不能声称日志零错误。

## 2026-11-13 技能文字 Tooltip

- 新增`/Game/UI/Skills/WBP_SkillTooltip`，复用物品Tooltip边框与文字样式，仅保留技能名称和机制描述，使用思源宋体。Designer可编辑SkillName/DescriptionText及布局，原物品资产未修改。
- 技能Definition增加Description（多行FText），从PlayerState当前技能槽读取；已填充配置时的六个Greystone技能和一个跃击瞄准测试技能。文本仅描述机制，不在UI复制伤害计算。配置脚本只填写空描述。
- 技能槽通过原生悬停事件展示；优先置于技能框上方居中、间距8，上方不足改在下方，按视口边距8夹紧；空/未授予槽不挂说明，换槽清理旧说明，销毁解除引用。调整技能条命中链以允许子槽悬停，不更改布局或属性图标颜色。修改入口与复验脚本见[UIExpansion](UIExpansion.md)。
- 本轮验证：UmbraEditor Win64 Development构建成功（Saved/UIExpansion/skill-tooltip-build.log）；匹配UE5.8.2编辑器编译并保存WBP及数据资产成功（skill-tooltip-configure-linked.log）。渲染PIE的数据断言已通过：10槽、7个有效技能的名称/描述与绑定TextBlock一致、空槽无Tooltip、临时换成无效槽后清理并可恢复。
- 未完成验证：实际鼠标悬停显示、移出关闭及屏幕边缘视觉检查。后台测试会话中控件绘制几何为0，鼠标命中断言失败；修正后台节流测试设置后的最后一次编辑器启动提前退出，未产生新报告。因此不能将skill-tooltip-pie.json标为整体通过。需在前台PIE运行Scripts/smoke_skill_tooltip.py或手动逐槽悬停复验。未做打包、多人及多DPI测试。
- 源码/文档范围git diff --check通过；新WBP的LFS filter已确认。全仓检查受现有LFS filter进程启动失败影响，未宣称全仓通过；保留全部既有未提交修改。

### 技能Tooltip上方定位补充

- 按用户要求改用技能框锚点：上方居中，间距8；上方不足回退下方，按视口边距8夹紧。使用视口Slate坐标且不二次除DPI；原生MouseEnter/Leave控制显示，已有刷新更新位置，销毁移除视口实例。
- 新版UmbraEditor Win64 Development编译通过：Saved/UIExpansion/skill-tooltip-above-build.log。编译中一并修复编辑器粒子检查工具的TObjectPtr取指针（RequiredModule.Get()），不改粒子行为。
- 新版PIE数据检查通过：10个槽、当前9个有效技能的描述及TextBlock一致，空槽和槽复用清理检查通过。配置变化来自同期新增瞄准测试技能，未覆盖其数据。
- 实际悬停及上方布局仍未通过自动验证：skill-tooltip-above-pie3.log / skill-tooltip-pie.json显示，临时关闭后台节流后仍得到全部槽绘制几何为0，测试在进入鼠标定位前失败。设置已恢复。不得将本次结果记为视觉/悬停通过；需要前台PIE验收。尚未验证超长描述、小分辨率、多DPI、多人和打包。

## 2026-11-13 技能2持续粒子、节拍和敌人命中火星

修复原Cascade发射器Loops=1造成约4～5.8秒后停止；项目持续副本改循环并关闭Sparks层，新增只含火星的短发射副本，GAS结算实际掉血后在各受击者位置播放。空转不播放命中火星。SyncStormToAnimation使周期/PlayRate控制伤害频率，持续粒子速度跟随PlayRate，重复Timer避免帧误差累积。原动画及朝移动方向规则不变。当前每轮一次约1.05556秒，单次伤害不变，DPS随频率降低。

最终构建通过、6项Umbra.Skills通过、10项PIE通过（原地/移动各30秒，存活粒子与命中火星位置/空转验证、伤害节拍、松键/控制/死亡清理）。多人网络/打包/群怪压力未验证。人工编辑步骤和证据见 [SwordStormChannel](SwordStormChannel.md)。

## 2026-11-13 第9/10空槽：方向型扇形与条形原型

9键进入3米/120°扇形，0键进入8米长/2米宽条形；鼠标选方向，左键确认，右键/Esc取消。确认锁定方向；斩击一次结算，波以10米/秒推进并对每目标去重。两者共用DA形状参数驱动材质和中心判定，资源消耗为0，未接入现有技能，保留第8槽跃击。具体参数与边界约定见[技能目标选择](SkillTargeting.md)。

本轮验证：UE5.8.2 UmbraEditor Development构建成功；Umbra.Skills自动化6/6通过；最终离屏渲染PIE17场景、263项断言通过，覆盖鼠标/左右键、确认方向锁定、取消、各形状边界、任意旋转远端角落、墙后遮挡、多目标穿透、推进时序、零消耗、生命周期清理。已查看扇形/条形与波推进截图。证据：Saved/DirectionalBuild.log、DirectionalAutomation.log、DirectionalTargeting/pie.json及同目录PNG。未验证多人、打包、复杂地形、大规模性能或人工物理键鼠手感；本轮未重跑跃击全套。启动阶段仍有既有Condition failed等日志，详见技能目标选择文档。

## 2026-11-13 斩切波发射对齐挥剑中段

- 在编辑器逐帧检查Attack_C_Slow：0.38秒接近收招，选取剑向前挥过的0.175秒作为发射帧。DA_BreachSlash的StrikeTime改为0.175、WindupEndTime改为0.10；WindupDuration=0.65与PlayRate=0.65保持不变。只保存1技能DA，供应商动画和其余技能未修改。
- 调整入口仍为DA中的Strike Time（源动画秒），当前实际发射延迟约0.765秒。脚本及配置源见[SlashWave](SlashWave.md)末节；默认配置脚本已同步，避免恢复旧时刻。
- 新进程渲染PIE 7/7通过（SlashWaveMidSwingPIE.log、Saved/SlashWave/pie.json），首次观察到投射物约0.775～0.783秒，碰撞/取消/零消耗正常；已查看源动画姿势和发波截图。本轮没有修改C++，未重新编译；多人、打包、人工最终手感未验证。
- 独立发射姿势检查1/1通过（Saved/SlashWave/release-pose-pie.json）：在首次看到投射物时读取蒙太奇位置，与0.175秒目标帧误差小于0.04秒。合计7个行为用例与1个姿势同步用例通过。

## 2026-11-13 工作区与版本控制整理

- `.gitignore` 补充根目录临时文件清单 `files.txt`、个人 Unreal 工作区 `Content/Developers` / `Content/Collections`、本地打包输出 `LocalBuilds` / `PackagedBuilds`，以及 Python 虚拟环境、测试和类型检查缓存。
- `files.txt` 与已被忽略但仍受跟踪的 `UpgradeLog.htm` 仅从 Git 索引移除，本地文件保留。已有 Binaries、Intermediate、Saved、DerivedDataCache、IDE 缓存和导入 Staging 规则继续生效。
- Git 仓库保存开发所需源材料，不等于最终发布包。Docs、Scripts、测试源码、UmbraEditorTools、SkillLab 和正式 EquipmentImport/Library 保留版本控制，以支持复现、回归和引用追踪。最终资源裁剪需匹配编辑器中的引用审计与打包验证；本次未认定未读取的二进制资产无用，资产内容与引用待编辑器确认。
- 本次只整理版本控制并提交现有工作区进展，不修改玩法或二进制资产。验证范围为忽略规则、暂存差异和 Git LFS；未重新构建、运行自动化、PIE 或正式打包，前文历史验证不代表本次验证。
- 依据 [辉石魔砾导入记录](GlintstonePebbleImport.md) 对失败候选的明确记录，额外忽略 Staging/GlintstonePebble 下 Source、SourceV2/V3、Retarget、RetargetV2/V3 六个目录，仅保留本地诊断文件；V4 与正式目录继续跟踪。补充 Scripts 下 .NET bin/obj 生成物规则；清理本次提交文本末尾多余空行。

## 2026-11-15 实际技能目标选择与跃击调整

实际1技能斩切波接入方向确认，实际3技能跃击震地接入落点确认，左键释放/右键或Esc取消，消耗保持0；保留原动画音效和特效。自身旋风/格挡/恢复/增益保留原操作。斩切波900cm×270cm的预览与目标中心判定共享数据，保持第一目标命中即消散。跃击保留450cm范围/300cm震地半径，距离决定240..480cm弧顶，飞行1秒；空中忽略Pawn与现有敌人模型，墙体地形仍阻挡，落地/中断恢复碰撞。真实地面Hit.ImpactPoint驱动震地表现，移除旧-90cm特效补偿。详细入口和覆盖顺序见[技能目标选择](SkillTargeting.md)。

本轮验证：UE5.8.2 UmbraEditor Development构建成功；Umbra.Skills 6/6通过；离屏渲染PIE11场景、993项采样/断言通过。1米/4米选点实测弧顶293.51/453.51cm，放大敌人碰撞体不挡空中移动，墙体预览拒绝，中断无伤害/震地，Pawn响应恢复，原震地粒子在落点地面位置生成。已查看高点及落地截图。证据见Saved/ActualTargeting/pie.json、同目录PNG以及ActualTargetingBuild.log/ActualTargetingAutomation.log。未验证多人、打包、复杂地形/移动平台、动态特殊碰撞敌人、人工音画手感；保留既有启动日志问题记录。

## 2026-11-15 外部特效素材导入

导入1981个资源包，包含64个NiagaraSystem、27张地图；跳过1个不兼容的旧Rig。UmbraEditor Win64 Development构建通过；目标工程逐包加载通过，0加载失败/0缺失硬依赖，日志0错误/30警告。保留8条源包失效软引用，演示输入映射未迁入。646个既有图标未覆盖。未运行PIE、视觉/GPU性能或Cook验证，未接入正式技能。来源、路径、迁移器兼容处理与复验脚本见[外部特效导入](ExternalVFXImport.md)。

## 2026-11-15 技能2开关式环绕剑

按2一次挥剑召唤当前Greystone模型提取的剑，松键继续存在，再按2收回。起手结束恢复原正常动画，角色可自由移动；独立AUmbraOrbitSword跟随角色公转并按接触扫掠造成GAS伤害，命中火星仍在敌人位置。移除旧角色中心旋风和全圆脉冲，沿用零消耗、冷却、受击与死亡清理。参数和边界见 [SwordStormChannel](SwordStormChannel.md) 文末。

最终构建通过、Umbra.Skills 6项通过、5项PIE场景通过（原地、移动、范围外、起手取消、死亡）；查看模型截图，验证松键持续、第二次按键收回、起手后动画恢复及真实接触伤害。未验证多人网络/打包/群怪压力，武器外观目前为当前Greystone提取快照。证据Saved/OrbitBuild.log、OrbitAutomation.log、OrbitPIE.log与Saved/SwordStorm/orbit-pie.json。

## 2026-11-15 环绕剑剑柄朝内

按模型参考姿势sword_bottom→sword_top的实际有向轴重算DA_SwordStorm.OrbitSwordRotation，确保剑柄指向角色、剑尖径向朝外，生成脚本同步修正。5项PIE通过，包含原地/移动完整公转方向点积>0.999检查；已查看截图。仅资产和脚本调整，无C++改动，不需要重编译；多人/打包未验证。详见 [SwordStormChannel](SwordStormChannel.md) 文末。

## 2026-11-15 斩切波替换为已导入投射物特效

- 通过UE 5.8.2将DA_BreachSlash的飞行表现替换为`/Game/Asset/ProjectileHitVFX/NS/NS_SonicBlade`，清空旧Plane/Material/Cascade引用。只保存该DA，供应商资源未保存或修改。原材质保留备查。
- 声刃候选与SonicMoonPray均经渲染预览；最终使用SonicBlade，原素材有蓝白能量光，不宣称已去色。原伤害、前摇、释放帧、方向瞄准、宽度/距离、音效和命中特效逐项断言未变；资源消耗仍0。详见[SlashWave](SlashWave.md)当前特效章节。
- `Saved/SlashWaveVFX/configuration.json`记录字段保留与备份；`SlashWaveVFXConfigure.log`保存成功。正式配置在新编辑器进程读回，`Saved/SlashWaveVFX/pie.json`的6例全部通过：中心命中、宽度边界内/外、距离边界内/外、取消；确认目标Niagara组件实际激活、投射物到期销毁与零消耗。
- 已查看`flight.png`与`flight-late.png`确认新特效可见并随飞行前进。未修改C++，未重复构建或运行无关自动化；多人/打包/最终主观混音未验证。日志仍存在既有启动测试诊断与导航警告。

## 2026-11-15 技能3防普攻打断

跃击从提交到收招结束屏蔽本地/服务器普攻意图，不积攒攻击点击；临时霸体屏蔽普通受击反应，普攻伤害不免疫，死亡/眩晕及原有主动移动中断保留。完整机制见[技能目标选择](SkillTargeting.md)。

验证：UmbraEditor Win64 Development构建及Rider项目文件刷新成功；最终离屏PIE 11场景通过，在近跳/远跳/敌人碰撞场景持续注入攻击点击和HitReceived事件，验证跃击/震地完成、霸体存在且结束后移除，主动中断场景仍能取消且移除霸体。证据Saved/LeapAttack/pie.json、LeapAttackBuild.log、LeapAttackProjectFiles.log。测试事件不模拟完整敌人伤害GE，未验证多人、打包、人工操作；既有启动日志警告仍存在。本轮同时为编辑器测试入口补齐GameplayTags依赖，并修正并行恢复技能代码的蒙太奇接口/Niagara依赖编译阻碍，未回退其功能。

## 2026-11-15 技能5上指消失与高空震地

- DA_StoneRecovery已接入专用原生动画副本及Point/Fall/Land三段：上指1.55动画秒后隐藏，已有Coloso ShockWave_01_Heal金白光束持续0.9游戏秒，从上方2500cm显形并在0.85秒内下落。镜头固定原地，空中忽略Pawn，保留场景阻挡。Landed事件统一驱动吼声、治疗、震地伤害及地面特效；资源消耗0。参数入口、单位、覆盖顺序和素材见[SkyRecovery](SkyRecovery.md)。
- 当前UE5.8.2 UmbraEditor Win64 Development构建通过，Rider工程文件刷新成功，Umbra.Skills六项Automation全部成功（Saved/SkyRecovery/Automation/index.json）。带渲染PIE通过真实Enhanced Input触发槽5：完整释放、上指中断、隐身中断、下落中断四条路径全部成功（Saved/SkyRecovery/pie.json）。实测最高增高2500cm且高于摄像机；镜头不跟随上移；正常落地才出现治疗/伤害/吼声音频组件，中断无落地收益并恢复角色/镜头/碰撞。
- 已查看上指、隐藏光束、下落阶段和落地截图。吼声验证为音频组件播放时机，未完成人工试听/完整动态美术验收；未验证多人、Cook、天花板阻挡、死亡路径或非默认摄像机。启动日志仍有既有Condition failed，不宣称零错误。
- 资产通过匹配编辑器保存，修改前备份在Saved/SkyRecovery/Backup；新增动画与Montage的LFS属性通过；Source/Docs/Scripts的git diff --check通过。保留其他会话及既有未提交修改，未提交/推送。

## 2026-11-15 演示地图自动播放

通过UE5.8.2保存20张演示地图的序列AutoPlay=true，23张演示地图扫描完成；重新加载检查通过，保留原循环次数。ProjectileShowCase的26个Niagara组件原已自动激活；MAP_ALL和交互测试图无直接演示序列。Projectile_01_Heal的NullRHI PIE确认序列自动运行。未逐图进行渲染/性能测试，本轮无C++变更、未重建。配置脚本及备份入口见[外部特效导入](ExternalVFXImport.md#2026-11-15-演示关卡自动播放)。

## 2026-11-15 按要求删除 Coloso / ParagonPhase

UE5.8.2删除Coloso 192包及用户追加确认的Phase 1247包，提前备份；清空石化复苏升空引用，配置/预览/自动播放/验证脚本同步。全项目资产硬软引用扫描残留0，保留542包加载通过。升空视觉改为可选，修正原配置校验导致技能被拒绝问题。UmbraEditor构建通过，Umbra.Skills 6/6通过；石化复苏完整释放PIE通过。起手中断PIE在damage before landing断言失败，另外两种中断未跑到；不标记整组PIE通过。未Cook或多人验证。见[移除记录](ExternalVFXImport.md#2026-11-15-移除-coloso-与-phase)。

## 2026-11-15 Fantasy / Teleportation 素材

两包通过UE5.8.2迁移493个资产，跳过1个空uasset和1个缺骨架且无引用的演示动画；Fantasy采用内部原路径FANVFXCollection2并重保存预览地图清理源包缺失引用。四个现存外部特效包1035/1035加载成功，0缺失硬依赖；29条缺失软引用已记录。未运行PIE/画面/性能/Cook验证，无C++变更未重建。见[导入说明](FantasyTeleportImport.md)。

## 2026-11-16 环绕剑宽面水平

按当前剑刃几何宽面法线+有向剑轴校准OrbitSwordRotation，保留剑柄朝内并保持宽面水平。5项PIE通过，原地/移动整圈方向与宽面点积检查通过，查看截图；无C++改动不重编译，未测多人/打包。另通过UE导出核查Greystone原生AnimTrail与Mesh Swipe候选，形成拖尾接入建议，本轮尚未添加拖尾组件。见 [SwordStormChannel](SwordStormChannel.md) 文末。

## 2026-11-16 技能5使用BP_Teleport_4素材，最高点怒吼

- 已通过UE5.8.2编辑器读取BP_Teleport_4图表与类默认配置，接入其实际Ability_Ultimate动画副本、NS_Teleport_Start/End、17槽M_Metal和三条原材质时间轴曲线。原蓝图不改，不生成循环演示角色；核对动画骨骼名称/父级后使用现有Greystone骨架，无重定向。保留25米实际下落、固定镜头及0资源消耗。配置及原蓝图与游戏事件差异见[SkyRecovery](SkyRecovery.md)。
- 按最新要求，角色在最高点显形时开始一次Rebirth吼声；落地不重播。真实Landed继续触发结束特效、伤害和治疗。下落前取消不播吼声，下落时取消淡出吼声；取消恢复原材质、可见性、镜头及碰撞。
- 本轮UmbraEditor Win64 Development构建成功（Saved/TeleportBuild.log），Umbra.Skills六项Automation成功（Saved/TeleportSkill/Automation/index.json）。带渲染PIE通过完整释放和上指/隐藏/下落三阶段中断四条路径（Saved/SkyRecovery/pie.json、Saved/TeleportPIE.log）。首次音频组件播放高度实测2500cm；检查无重复吼声、落地前无结束特效/治疗/伤害、结束后原材质与碰撞恢复。已查看四阶段截图，效果呈原默认黄绿色粒子/竖向传送束。
- 蓝图图表审计Saved/TeleportSkill/blueprint.txt，复制曲线及材质报告Saved/SkyRecovery/teleport-authoring.txt；新增动画/曲线的LFS属性通过，git diff --check通过。启动日志仍有既有Condition failed和供应商旧输入警告。未进行人工试听、多人、Cook、性能或所有演示地图实例覆盖检查；本次采用BP_Teleport_4类默认素材。保留已有工作区修改，未提交/推送。

## 2026-11-16 技能5纠正为Overview第五角色红焰，修复白模

- 回读Overview关卡确认标签BP_Teleport_4对应BP_Teleport_4_C_1，实例覆盖NS_Teleport_Start_10/End_10，Scale=(1,1,1)，Color Teleport=(155,0,0)。此前误用了类默认绿叶资源，现已改为直接读取该地图实例，供应商地图/蓝图不修改。证据Saved/TeleportSkill/overview-instances.json。
- 白模来自此前用演示M_Metal覆盖17个原材质槽。当前DA的RecoveryTeleportMaterials为空；ASC既不创建替代MID，也不写入原MID参数，保持角色皮肤和装备贴图，用红焰掩护隐藏。0.8秒起焰、1.55秒隐藏、25米显形怒吼、真实落地特效/伤害/治疗、0消耗保留，见[SkyRecovery](SkyRecovery.md)。
- 本轮UE5.8.2 UmbraEditor Win64 Development构建成功（TeleportFireBuild.log），Umbra.Skills六项成功（Saved/TeleportSkill/FireAutomation/index.json）。带渲染PIE完整释放及上指/隐身/下落中断四条路径均通过（Saved/SkyRecovery/pie.json、TeleportFirePIE.log），逐帧材质引用均未改变，最高点吼声首次高度2500cm，结束特效仅在落地后出现。已查看起手原皮肤与红焰、隐身火星及落地爆发截图。
- 本次修改文件范围diff --check通过；其他会话文件存在末尾空行提示，未改动其内容。日志仍有既有启动Condition failed、动画蓝图初始化除零及导航警告，不声明零警告。未进行人工试听、多人或Cook验证；未提交/推送。

## 2026-11-16 技能2环绕剑拖尾
- 已实现OnlyWind拖尾组件、两Socket采样，以及收回后隐藏剑/停止伤害、EndTrails自然消退、0.3秒延迟销毁。配置脚本设置项目副本Lifetime=0.15秒，保留原厂资源。
- UmbraEditor Win64 Development编译成功（Saved/OrbitTrailBuild.log）。解除文件占用后资产成功保存（Saved/OrbitTrailConfigure.log），Umbra.Skills六项成功（Saved/OrbitTrailAutomation.log），五项带渲染PIE通过（Saved/OrbitTrailPIE.log、Saved/SwordStorm/orbit-pie.json）。验证持续拖尾、松键保持、移动跟随、伤害、收回后粒子自然递减至0且停止伤害、起手取消和死亡清理；已查看截图。LFS属性正确，修改范围diff检查通过。日志仍有既有启动Condition failed/渲染警告；多人/打包/性能未测。详情见[SwordStormChannel](SwordStormChannel.md)。

### 2026-11-16 白色瞄准指示器完成

实际1/3技能与原型8/9/0共享白色边线、内侧深色描边和低透明填充；方向技能带箭头，跃击带落点标记，无效目标显示红叉。几何继续读取原DA参数，装饰裁剪在范围内部，资源消耗不变。配置、参数覆盖顺序与限制见[SkillTargeting](SkillTargeting.md#2026-11-16-白色瞄准预览)。

本轮验证：UE5.8.2 Development Editor构建成功；Umbra.Skills 6/6通过；最终离屏PIE五场景32项断言通过，已查看全部五张截图。证据：Saved/AimStyleBuild.log、AimStyleAutomation.log、AimStyleSmokeFinal.log、AimStyle/pie.json及同目录PNG。没有重跑实际命中全边界PIE、多人网络、打包、复杂地形或人工鼠标手感。生成脚本通过编辑器保存两个现有LFS材质，未购买或导入新资源。

## 2026-11-16 环绕剑独立持续10秒

- 按用户确认设置DA_SwordStorm.OrbitDuration=10秒（从剑生成开始）；召唤动画完成即结束召唤能力、释放攻击占用，剑独立运行，可继续使用其他技能。保留按2提前收回、释放时开始冷却、0资源消耗及自然拖尾。到期/死亡/眩晕/Avatar变更由剑自身处理。
- 代码与配置入口详见[SwordStormChannel](SwordStormChannel.md)。最终UmbraEditor Win64 Development构建成功（Saved/OrbitDurationBuild.log），UE保存10秒参数成功（Saved/OrbitDurationConfigure.log），Umbra.Skills六项通过（Saved/OrbitDurationAutomation.log）。七项带渲染PIE全部通过（Saved/OrbitDurationPIE.log、Saved/SwordStorm/orbit-pie.json），含原地/移动/范围外/起手取消/10秒到期/环绕期间施放Guard/死亡；实测持续10.006秒，Guard期间剑持续存在并扣血。首次测试因死亡排序导致后续角色仍死亡，已修正顺序并重跑通过。修改范围diff检查及DA的LFS属性通过；日志仍有既有启动Condition failed与渲染/音频缓冲警告。多人、Cook、所有技能组合未测。

### 2026-11-16：斩切波接入 BarBar 蓝图

- 原版 BP_BarBar_Projectile 的子蓝图 BP_SlashWave_BarBar 提供 PS_Projectile_Ground 表现；原生投射物控制运动/GAS/生命周期，禁用原包自主移动和碰撞。Roll=90 水平，参考全宽 500 cm，按指示器 270 cm 自动缩放为 0.54。时序/伤害/零消耗保留。
- 已验证：UE 5.8.2 Development Editor 构建；Umbra.Skills 6 项；渲染 PIE 6 个中心/边界/取消用例，包含 Niagara 激活、自主移动关闭、表现清理；查看水平和宽度对照截图。Saved/BarbarAutomation.log、Saved/BarbarPIE.log、Saved/SlashWaveVFX/pie.json 为本轮证据。
- 未验证：多人/打包/主观音频。原素材仍有火星与烟雾，外围粒子超出主体标定宽度。启动历史错误/警告仍存在。配置接口与精确边界见 [SlashWave](SlashWave.md)。

### 2026-11-16 技能3剑身地裂替换

实际DA_LeapSlam已通过UE5.8.2保存为BP_BarBar_Skill_GroundCrack，原震地粒子与黄色落地圈停用。落地回调将FX_Sword_Top投影到地面后生成无碰撞视觉Actor，8秒清理，保留零消耗和现有伤害规则。配置及维护入口见SkillTargeting.md与Scripts/configure_leap_groundcrack.py。

本轮验证：UmbraEditor Win64 Development构建成功（Saved/GroundCrackBuild.log）；Umbra.Skills自动化6/6通过（GroundCrackAutomation.log）；新进程离屏PIE正常落地/空中中断两种场景通过（GroundCrack/pie.json），验证已保存蓝图、旧特效为空、单个实例、地面Z、剑身XY、无碰撞、清理和零资源。实测特效(555.96,32.34,-0.5)，角色中心(350.04,0,89.65)，采样剑身XY(551.94,31.51)；落地点确实不是胶囊中心。已查看GroundCrack/impact.png，地裂按原素材向前展开。源码/文档git diff --check通过，DA确认LFS属性；全库diff因本机git-lfs子进程权限失败，未宣称全库检查通过。

未验证：多人/专用服务器、打包、复杂斜坡/台阶、人工音效与接触帧手感；未重新执行完整伤害边界测试。启动日志仍有既有Condition failed及RiderLink临时文件竞争错误；不声称全日志无错误。历史测试结果不计入本轮。

### 2026-11-16：纯弧形斩击波

BP_SlashWave_BarBar 改用项目副本 NS_SlashWave_ArcOnly，仅保留 Projectile 发射器；火星、熔岩飞溅、烟雾和拖尾发射器关闭。原包未修改。保留水平 Roll=90 与 270 cm 指示器宽度联动（参考全宽 500 cm，缩放 0.54），原弧形仍有橙色辉光。已验证 Development Editor 构建、编辑器保存/新进程读回、渲染 PIE 6/6 及飞行截图；未验证多人/打包/主观音效。证据与调整方法见 [SlashWave](SlashWave.md)。

本轮 Umbra.Skills 自动化 6/6 成功，日志 Saved/BarbarArcAutomation.log。


## 2026-11-16 技能4吸收护盾

- 已实现30%最大生命值容量、5秒持续、不叠加刷新、GAS减伤后优先消耗Shield，举盾收手约0.708秒并允许移动。收手后护盾继续存在。参见[护盾配置](GuardShield.md)。
- 本轮UmbraEditor Win64 Development构建成功，Umbra.Skills六项通过（Saved/GuardShield/Automation）；带渲染PIE验证移动、动作结束、护盾保留、刷新及到期清除通过。日志含既有引擎启动UnifiedErrorTest/Condition failed，未见本项测试失败。多人、Cook未验证。
- 全身尺寸后台预览通过：P_Shield_01_01缩放2.5，Z偏移−114cm，截图Saved/GuardShield/shield-standing.png；资产已解除占用并通过UE保存，独立UE进程重新加载验证尺寸和特效引用通过（Saved/GuardShield/size-verified.json）。本次未重复编译或PIE，沿用此前相同参数的带渲染预览验证。

## 2026-11-16 技能5准备起飞吼声与RockSmash

- 吼声从最高点提前到红焰启动的准备起飞阶段（RecoveryAscendStartTime=0.8动画秒/PlayRate），在地面播放一次；最高点与落地不重复。实际Landed在ImpactPoint生成BP_Barbar_Skill_RockSmash，替换旧Teleport_End_10，保留原皮肤、红焰上指、25米下落与0资源消耗。
- 编辑器审计确认该BP的BeginPlay启动熔岩冲击、动态裂纹材质及弱震屏，0.1秒后启动链状效果/时间轴，时间轴结束激活大碎岩；使用完整供应商蓝图，无新增伤害。视觉Actor禁用碰撞、生命周期8秒。审计Saved/RockSmash/blueprint.txt、components.json；调参见[SkyRecovery](SkyRecovery.md)。
- 本轮UE5.8.2 UmbraEditor Win64 Development构建成功（RockSmashBuild.log）；Umbra.Skills六项自动化成功（Saved/RockSmash/Automation/index.json）。首轮带渲染PIE完整释放、准备前/隐藏/下落中断四条路径通过，首次吼声0.827秒、高度0cm；RockSmash只在落地生成一个，位置为地面，无碰撞，后续大爆发激活且8秒清理，取消无落地收益。原皮肤引用始终保持，资源0。
- 日志有既有启动Condition failed、动画蓝图初始化除零、旧输入/导航及采样率警告；未人工试听、未验证多人/Cook/性能。首轮截图时仍有新材质编译，补跑热缓存渲染验收。当前PIE证据Saved/SkyRecovery/pie.json与RockSmashPIE.log。未提交/推送。

- 热缓存复验已完成：四条PIE流程再次全部通过，已查看大碎岩升起及熔岩爆发截图，材质编译提示消失；最终证据为上述最新pie.json、RockSmashPIE.log与skill5-rock-burst.png。

## 2026-11-16 环绕剑拖尾不可见修复

- 根因：原OnlyWind Initial Color/Alpha按EmitterTime在0.5秒归零，持续模拟粒子不能证明可见；1000cm远LOD禁用也会隐藏刀风。项目副本改为原厂起始颜色常量及Alpha=1、所有LOD开启，保留ColorScaleOverLife逐粒子淡出与0.15秒寿命，不修改原厂材质。详见[SwordStormChannel](SwordStormChannel.md)。
- UE5.8.2 UmbraEditor构建成功（Saved/OrbitVisibilityBuild.log），编辑器配置保存并回读确认（OrbitVisibilityConfigure.log、Saved/SwordStorm/VisibilityAudit）。Umbra.Skills六项通过（OrbitVisibilityAutomation.log）。默认900cm相机的七项带渲染PIE通过（OrbitVisibilityPIE.log、Saved/SwordStorm/orbit-pie.json）；1600cm镜头/关闭运动模糊/范围外目标专项通过（OrbitVisibilityFarPIE.log、orbit-visibility-pie.json）。已直接查看默认原地/移动5秒截图和远镜头5秒截图，确认浅白弧形刀风实际存在，非命中火星或武器运动模糊。
- 测试脚本已取消850cm相机强制覆盖，新增5秒截图及独立远镜头场景。修改范围diff检查、粒子LFS属性通过。日志仍有既有启动Condition failed及渲染警告；未测试多人、Cook或其他画质档位。之前的粒子数量结果不应被解读为视觉验收通过。

### 2026-11-16：斩切波恢复火星拖尾并校正歪斜

项目 Niagara 恢复 sparks_front、sparks_Back、Trail_Small_Ground，保留 Projectile；烟雾/熔岩继续关闭。Projectile 网格渲染器 Pitch=-11.5 度、PivotOffset.Z=-4.26 cm 补偿原网格倾斜与偏心，整体水平 Roll=90、指示器全宽 270 cm 联动不变。已查看实际画面，主体两端基本齐平。Development Editor 构建与渲染 PIE 6/6 通过；未测多人/打包/主观音频。配置和证据见 [SlashWave](SlashWave.md)。

本轮 Umbra.Skills 自动化 6/6 成功，证据 Saved/BarbarAlignedAutomation.log。

## 2026-11-16 技能5原素材散开与余烬适配

- 审计原M_Metal确认角色化粒来自噪声遮罩、WPO顶点散开及发光，并非角色转Niagara采样粒子。恢复原图/曲线到项目副本M_RecoveryFireDissolve；色彩读取Overview红焰实例(155,0,0)，起飞Niagara保留原Start_10。
- 0.9动画秒前保持正常皮肤，红焰覆盖后才切入材质；BaseColor改为0.015暗底防白模。首轮可见原参数造成实心长条，因此在原遮罩上减去1.8×原color Opacity曲线，使散开尾段渐进化为余烬。关闭散开几何体阴影，临时扩大BoundsScale以防WPO裁切，所有退出路径恢复原值。
- Vanish延后至2.05动画秒以覆盖原强度2秒峰值2171.5，Hidden缩为0.4游戏秒；默认倍率下仍于2.45秒高空显形，不延长总体起落时序。准备吼声、RockSmash、GAS和0资源保持。调参来源、覆盖顺序及相对原素材改动见[SkyRecovery](SkyRecovery.md)。
- 本轮UmbraEditor Win64 Development构建成功（RecoveryDissolveBuild.log）；Umbra.Skills七项自动化全部成功（Saved/RecoveryDissolve/Automation/index.json）。最终带渲染PIE五条完整/起手/散开/隐藏/下落中断路径全部通过（Saved/SkyRecovery/pie.json、RecoveryDissolvePIE.log）。采样验证正常起手不换皮、红色参数一致、原曲线峰值约2171.49、材质/BoundsScale/阴影恢复、落地碎岩与清理、准备吼声及0资源。已查看起手、红色变形与最终余烬截图。
- 新材质经匹配编辑器创建保存，LFS属性通过；本轮相关源文件/脚本/文档diff --check通过，保留供应商及其他会话修改。未做人工完整动画/混音验收、多人、Cook或性能测试；不宣称原演示场景光照/曝光下逐帧一致。日志仍有既有启动/动画初始化警告。未提交/推送。

### 2026-11-16 下砸熔岩坑＋裂痕指示器与伤害

已将技能3改为剑身接触处半径150cm圆形与向前900cm、宽256cm矩形的并集。预览材质、落地VFX中心和伤害共享DA参数、标定接触偏移与地面投影；查询覆盖裂痕最远角，重叠Actor只结算一次。右键取消、左键确认、零消耗沿用。具体配置与已知边界见SkillTargeting.md最新节。

本轮最终验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/GroundCrackShapeBuild.log）；Umbra.Skills自动化7/7通过，含新增LeapGroundCrack（GroundCrackShapeAutomation.log）；离屏渲染PIE 13场景、194项断言通过（GroundCrackShape/pie.json）。覆盖坑边缘内/外、裂痕侧边内/外、末端与远角、圆矩交集、90度转向、100/450/0cm跃击、右键取消；验证实际数字3/左键入口、预览MID尺寸/中心、实际蓝图生成位置、剑身附近接触、零资源。测试目标坑内与交集均受20点伤害，边缘外0点；用此验证没有重复结算。已检查preview.png与impact.png，圆形坑和向前条形与地面特效布局一致。

源码/文档diff --check通过；配置/PIE脚本语法检查通过；新材质LFS属性确认。最初构建遇到工作区并发修改的Recovery字段声明暂不同步，后续完整构建已通过；原地场景第一次失败来自测试夹具自动将角色转向90度，已修正夹具朝向设置顺序并重跑全部13场景通过。未验证多人/专用服务器、打包、复杂斜坡/多层地形、动态平台、人工手感；没有重跑全部普攻打断或其他技能的PIE。启动仍有既有Condition failed/动画除零等警告，不声明全日志无错误。历史验收不能替代本轮验证。

## 2026-11-16 技能2接入SlashTrailElemental红色附魔

- 复用导入包的NS_Sword_Fire、NS_SlashTrail_Fire、M_Weapon_Fire，创建/Game/Skills/Greystone/FX下NS_OrbitSword_RedAura、NS_OrbitSword_RedTrail、M_OrbitSword_Enchant、MI_OrbitSword_RedEnchant。红色Additive Overlay保留原金属材质槽，剑身仅Fire发射器，刀风仅Empty Ribbon，禁用烟雾/冗余层。原包未改。Niagara接口及DA调校见[SwordStormChannel](SwordStormChannel.md)。
- 完整UmbraEditor Win64 Development构建通过（Saved/OrbitElementalBuildFinal.log）。编辑器成功保存并回读（OrbitElementalConfigure.log、OrbitElementalVerify.log、Saved/OrbitElemental/configured.json）；Ribbon实际编译寿命0.15秒。首次DA保存因文件占用失败，解除占用后重试成功。
- Umbra.Skills七项全部成功（OrbitElementalAutomation.log）。无命中/关闭运动模糊/默认900cm镜头专项PIE通过（OrbitElementalPreview.log、Saved/SwordStorm/orbit-elemental-preview.json），已查看释放5秒后的红色剑身与红色火焰弧形刀光实际截图。
- 最终七项机制回归PIE全部通过（OrbitElementalPIE.log、Saved/SwordStorm/orbit-pie.json）：原地、移动、范围外、起手取消、10秒到期、同时施放Guard、死亡。验证原轨道/剑柄朝内/宽面水平/0资源/接触伤害不变，退场后剑隐藏、伤害停止，Niagara粒子数自然递减到0并清理。已查看移动和收回尾迹画面。
- 新增资产LFS属性与修改范围diff检查通过。未测试多人、Cook、性能压力及所有画质档位；日志存在既有启动Condition failed、动画初始化和渲染警告。未提交或推送。

### 2026-11-16：斩切波提速与同宽拖尾

速度1000→1264.8648 cm/s，900 cm飞行0.71154秒；在施放约1.47692秒进入动画收尾混出时抵达最远点，完整动画末尾还包含0.25秒混出。拖尾世界空间Ribbon Width 25→270 cm，与波/指示器全宽一致。动画/前摇/伤害/范围未改。已验证Development Editor构建与渲染PIE 6/6，实测最远点消失1.47638秒，查看宽拖尾截图。未测多人、打包、主观音频。配置源、重算脚本及证据见[SlashWave](SlashWave.md)。

本轮 Umbra.Skills 自动化 7/7 成功（含当前新增 LeapGroundCrack），证据 Saved/WaveSpeedTrailAutomation.log。

### 2026-11-16：斩切波颜色与拖尾衔接

审计确认原版和副本8项颜色/Alpha参数一致；当前拖尾仍有Screen facing、出生偏移(50,0,5)和Noise Strength=100，这些设置与水平加宽后的需求不匹配。项目副本改为Custom水平朝向（补偿Roll=90），清零偏移/噪声；局部材质MI_SlashWave_Arc减少Depthfade，MI_SlashWave_Trail提供色彩增益/透明度，未改原包或全局曝光。原色、火星、270 cm宽度、速度与伤害保持。

已验证Development Editor构建、技能自动化7/7、最终渲染PIE6/6和飞行截图，最终日志无新材质用途缺失/编译失败。未验证多人、打包、全部相机角度及原版关卡曝光逐项一致。证据与人工调整入口见[SlashWave](SlashWave.md)。

### 2026-11-16：环绕剑 DA 统一特效调校

DA_SwordStorm 的 Storm|Orbit|Tuning 暴露剑身发光颜色/强度、火焰大小倍率、独立拖尾颜色、宽度(cm)与粒子寿命(s)。宽度直接采用 DA，不再由剑长覆盖；Niagara InitializeParticle 绑定寿命与火焰尺寸用户参数。剑身和拖尾使用每把剑独立 MID，项目拖尾材质保留 SlashTrailElemental 纹理透明度并改用可控发光色。收回清理自动等待 max(原延迟, 寿命+0.1秒)。10秒持续、移动、再次按2收回、其他技能共存与伤害机制保持。调整入口与覆盖顺序见 [SwordStormChannel](SwordStormChannel.md)。

已验证 UE5.8 Development Editor 构建、Rider 项目文件生成、Umbra.Skills 自动化7/7；默认配置实际渲染 PIE 7/7（原地、移动、无敌人、前摇取消、到期、其他技能、死亡），并查看红色拖尾画面。非默认专项 PIE 通过：绿色剑身强度2、火焰倍率2、蓝色拖尾40cm/0.6秒；回读组件和 MID 并查看蓝色画面，确认收回后0.35秒仍有粒子、0.6秒后归零且未被旧延迟截断。测试值仅驻内存，保存的DA保持红色默认值。材质/粒子/DA均经编辑器保存，新材质受Git LFS管理；脚本语法与相关diff检查通过。

证据：Saved/OrbitTuningBuild.log、OrbitTuningConfigure.log、OrbitTuningAutomationFinal.log、OrbitTuningPIE.log、OrbitTuningDefaultPIE.log；Saved/SwordStorm/orbit-tuning-pie.json 与 orbit-pie.json。未验证多人、Cook/打包、全部画质和压力性能；未改资源消耗。保留项目既有启动告警，不将其视为本轮全项目无告警证明。


### 2026-11-16：环绕剑仅记录旋转的局部拖尾

ElementalTrail 改为只跟随角色圆心平移的绝对朝向坐标系，项目 Empty 发射器使用 Local Space，出生位置与径向来自剑两个Socket转换后的用户参数。移动/转向不再写入旧粒子轨迹；收回阶段仍跟随圆心直至尾迹自然消散。DA参数、剑身火焰、伤害/移动/其他技能规则不变，配置脚本仅保存项目拖尾系统，不保存DA或原厂资源。

已验证 Development Editor 构建、Umbra.Skills 7/7、连续移动转向/移动收回专项PIE与独立实际画面采集均通过。836次CPU粒子采样最大半径差0.625cm、圆心偏差0cm；0.6秒寿命下尾迹自然清空，测试值未保存。已查看转向后圆弧与收回截图。严重长帧仍可能因线性出生插值形成短暂弦线；没有验证多人、Cook/打包、全画质，也未重跑完整7场景机制PIE。具体配置、复现脚本与证据见 [SwordStormChannel](SwordStormChannel.md) 本轮条目。

### 2026-11-16：技能1更换 EzrealSlash02 剑气

DA_BreachSlash 通过 BP_SlashWave_Ezreal 使用项目副本 NS_EzrealSlash02_Projectile。副本关闭自带平移，采用局部空间，Yaw=90，保留原色与发射器；原资源未改。速度配置入口为 DA_BreachSlash → Projectile → Initial/Max Speed（均约1265 cm/s），未改变动画、伤害、范围、零消耗。详细配置与旧脚本边界见 [SlashWave](SlashWave.md)。

本轮 Development Editor 构建、Umbra.Skills 7/7、最终配置渲染PIE 6/6通过；已查看朝向及飞行截图。证据 Saved/EzrealAutomation.log、Saved/EzrealFinalPIE.log、Saved/SlashWaveVFX/pie.json。新资产LFS属性已检查。未验证多人、打包和所有相机角度。

## 2026-11-16 技能6持续战意表现

已接入开启爆发、肩背循环气焰、剑身独立红色发光层；表现跟随实际 GAS 增益句柄，成功前取消不产生表现，成功后动画结束不撤销，刷新不叠加，到期/死亡移除。使用已有 Barbar 与 SlashTrailElemental 素材的项目副本，保留供应商资产与角色原材质。调参和来源见 [BattleFocus](BattleFocus.md)。

本轮验证：UE 5.8.2 的 UmbraEditor Win64 Development 构建成功；编辑器配置脚本成功；渲染 PIE 的取消、成功、移动、刷新延长/不叠加、自然到期、死亡清理、17个角色材质引用保持不变均通过。已查看 active.png 与 moving-refreshed.png，肩背火焰和剑身红光可见。证据：Saved/BattleFocus/configuration.json、pie.json、PIE.log 及截图。新 .uasset 的 LFS filter=lfs 已确认。

日志检查：启动阶段存在 LogAutomationTest: Error: Condition failed（发生于 PIE 启动前，未附具体测试名），以及原 Paragon 输入绑定/引擎弃用警告；本轮 PIE 脚本结果 passed，不能把完整编辑器日志表述为零错误。尚未验证多人客户端/网络相关性重入、Cook、实体键盘输入、技能5与战意并发隐藏，以及不同画质/视角；当前为直接结束清理，无额外淡出阶段。

本轮 Umbra.Skills 自动化通过 7/7（命令行启动同一 Automation 框架，未操作 Session Frontend UI）：CooldownView、GreystoneExpansion、LeapGroundCrack、NativePresentation、PebbleDefinition、PebbleOriginalAudio、SweepSector。结果见 Saved/BattleFocus/Automation.log。

## 2026-11-16 技能6剑身刀光拖尾

已复用现有 SlashTrailElemental 项目拖尾，生成 NS_BattleFocus_SwordTrail 和 M_BattleFocus_SwordTrail。按实际提取剑网格确定刀刃端点（sword_bottom 局部约 Z=14.32至130.35厘米，刀刃跨度116.02厘米），短尾迹寿命0.14秒。仅在战意增益期间存在，刷新/到期/死亡与原表现一起清理。调参与增量脚本见 [BattleFocus](BattleFocus.md)。

本轮验证：UE5.8.2 UmbraEditor Win64 Development 编译通过；编辑器配置成功；渲染 PIE 通过取消、激活、移动、刷新不叠加/延长、刀光组件存在且激活、自然到期、死亡清理及原材质保留检查。直接播放现有技能1 Montage 并查看 swing-4.25.png，刀光覆盖刀刃并形成完整短弧；这不等同于本轮验证所有普攻连段或技能1玩法。证据为 Saved/BattleFocusTrail/configuration.json、pie.json、PIE.log 及截图。修正了烟测异常处理：空消息 AssertionError 也必须记为失败，不可误报通过。新增二进制资产已确认 filter=lfs。

未验证：多人网络、Cook、全部攻击动作、技能5并发隐藏/传送复现及不同画质；代码包含隐藏停发与跳变重新播种处理。日志启动期仍出现此前记录的 Condition failed 和原素材/引擎警告，PIE运行检查未见新的刀光相关错误。

本轮 Umbra.Skills 自动化7/7通过（命令行 Automation 框架）；详见 Saved/BattleFocusTrail/Automation.log。

## 2026-11-16 技能5砸地替换LavaImpactHeavy

- DA_StoneRecovery落地视觉改为/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy，替换RockSmash；增量配置脚本只改砸地表现及描述，完整初始化已同步。保留原余烬起飞、准备吼声、25米下落、GAS伤害/治疗与0资源。调参见[SkyRecovery](SkyRecovery.md)。
- 通过编辑器读取原蓝图，确认接地生成后先播放PS_Impact_Sword与弱震屏，1.5秒后播放PS_Impact_ExplosionHeavy_LavaPuddle及强震屏/RadialBlur。保留原两段时序；熔岩仅为表现，无额外持续伤害，视觉Actor无碰撞、8秒清理。审计Saved/LavaImpactHeavy/blueprint.txt与components.json，供应商资产不修改。
- 本轮UmbraEditor Win64 Development构建检查成功（LavaImpactBuild.log，目标已最新）；Umbra.Skills八项自动化成功（Saved/LavaImpactHeavy/Automation/index.json）。带渲染PIE五条完整/起手/散开/隐藏/下落中断路径全部通过（Saved/SkyRecovery/pie.json、LavaImpactPIE.log）：实际接地才生成单个LavaImpactHeavy、位于地面、观察到二段熔岩、清理与中断恢复正常、资源0。已查看skill5-lava-burst.png爆发画面。
- 本轮无C++修改、无新增二进制资产，仅通过UE编辑器保存既有DA；脚本/文档diff --check通过。未验证多人、Cook、性能或人工混音，既有启动/初始化警告不在此次修改范围；未提交/推送。

## 2026-11-16 技能3 RockSmash与圆形指示器

已将实际DA_LeapSlam改为BP_Barbar_Skill_RockSmash；关闭地裂复合模式，启用bLeapRockSmash，半径500cm圆形预览和伤害共用剑身接触偏移与地面投影。前方矩形不再显示，原899cm裂痕末端不再命中。保持零消耗、原跳跃动画/高度/操作/音效及8秒视觉生命周期。配置入口configure_leap_rock_smash.py；规则详见SkillTargeting.md最新节。

本轮验证：UmbraEditor Win64 Development构建成功（Saved/LeapRockSmashBuild.log）；Umbra.Skills自动化8/8通过（LeapRockSmashAutomation.log）；实际带渲染离屏PIE 13场景、180项断言通过（LeapRockSmash/pie.json、LeapRockSmashPIEFinal.log）。覆盖圆形前/后/侧边499cm命中与501cm排除、旧裂痕899cm排除、转向、100/450/0cm跃击、左键确认与右键取消、预览半径/中心和实际VFX中心一致、零资源。已查看preview.png与impact.png，确认只有圆形落点预览和环绕碎岩，没有前方矩形。素材参考既有Saved/RockSmash/components.json的约400–430cm外圈组件分布，以500cm作为地面主体的规则包络。

初次构建被另一编辑器进程的Live Coding锁阻挡，进程退出后构建成功。测试脚本前两次因UE碰撞响应枚举类型名错误而提前退出，查阅本机EngineTypes.h的ScriptName后改为CollisionResponseType，最终全场景通过。源码/文档diff --check、两个新脚本语法检查及DA的LFS属性检查通过。未验证多人、打包、复杂地形、人工音效手感；本轮未重复8秒清理/空中中断的专项测试。启动仍有既有Condition failed/动画初始化等警告，不声明全日志无错误。未提交或推送。

### 2026-11-16：斩切波按键直放及加长射程

技能1新增按键采样鼠标方向直接施放的可配置 Quick Cast；仅 DA_BreachSlash 启用，不创建指示器/确认提示。射程改为1500cm，保留用户当前1500cm/s速度与既有动画前摇、发波帧及Ezreal表现，飞行1秒。参数、所有权及旧配置说明见 [SlashWave](SlashWave.md) 最新条目。

已验证 Development Editor构建、Umbra.Skills 8/8、实际渲染PIE五个剑气场景（命中/宽度/新射程边界），按键锁定方向、无点击确认、零消耗与清理；技能3预览/右键取消回归通过，已查看截图。证据 Saved/WaveQuickCastPIE.log 和 Saved/SlashWaveVFX/quickcast-pie.json。未验证多人、Cook/打包、UI悬停及无地面输入的实际操作。

## 2026-11-16 技能6允许移动施放

战意起手与收招全程允许移动，不再起手停步/取消自动寻路，也不再由移动事件取消；施法临时标签 State.Skill.FocusCasting 随 EndAbility 清理。死亡/眩晕/显式取消规则保持。A_BattleFocus_Mobile 使用 Cast 项目副本（关闭根运动、锁根），AM_BattleFocus 使用 UpperBody 单段；0.55秒生效、6秒持续、+20个百分点暴击及已有气焰/刀光不变。见 [BattleFocus](BattleFocus.md)。

本轮验证：UE5.8.2 UmbraEditor Win64 Development 构建成功；匹配编辑器配置保存成功；渲染 PIE 的起手移动实测约142厘米（0.35–0.5秒采样，尚未提前获得增益），移动中增益与特效正常生效，显式取消、刷新延长不叠加、自然到期、死亡清理、角色材质保留均通过。已查看 moving-windup.png。证据：Saved/BattleFocusMobile/configuration.json、pie.json、PIE.log 及截图。新动画 LFS filter=lfs 已确认。

未验证：多人预测/网络、鼠标点击路径跟随、全部动作混合及Cook；本轮输入为Enhanced Input注入。日志启动期保留此前 Condition failed / 原素材警告，本次技能运行未见新的相关错误。旧战意取消烟测已改为显式取消；完整原生六技能脚本本轮未重跑。

本轮 Umbra.Skills 自动化8/8通过（命令行 Automation 框架），结果见 Saved/BattleFocusMobile/Automation.log。

### 2026-11-16：技能1提速与移动施放

DA_BreachSlash Play Rate=0.8、Windup Duration=0.5s，原挥剑中段发波姿态不变，按键后0.59375s发波。速度1800cm/s，1500cm射程约0.8333s。新增Cast While Moving默认false，仅技能1启用：输入/激活不停车，State.Skill.MobileCasting放行移动而保留攻击互斥，施放期间锁朝向、结束恢复，实际发波从角色当前坐标产生。

本轮Development Editor构建、Umbra.Skills 8/8及六场景渲染PIE通过，包含移动前摇/实际发波/方向/结束恢复和旧边界回归；已查看移动截图。记录见 [SlashWave](SlashWave.md) 最新条目与 Saved/SlashWaveVFX/mobile-pie.json。未验证多人、打包、移动中死亡眩晕及全方向腿部混合。

## 2026-11-16 六技能 BattleSoundLibrary 音效接入

完成16段项目专用SoundWave的裁剪/叠层/淡化与UE导入，保存六个DA及通用SkillHit库行。保留角色语音、当前玩法/动画调参；原BattleSoundLibrary不修改。新增环绕剑每圈掠过及收回音、护盾真实吸收/破裂/到期反馈、复苏消失/下落阶段声音、战意自然到期提示。实现、参数和逐层来源见 [BattleSkillAudio](BattleSkillAudio.md)。

本轮验证：UE5.8.2 UmbraEditor Win64 Development构建通过（Saved/BattleSkillAudioBuild5.log；早期构建遇到工作区同时新增的移动动画编辑器源码编译问题，待该源码修正后最终通过，不改动该功能）；新UE进程完成音频资产导入、DA保存与16段时长检查（BattleSkillAudioConfigure.log）；当前Umbra.Skills自动化8/8通过（BattleSkillAudioAutomation.log）。带WASAPI音频设备的渲染PIE15/15通过（BattleSkillAudioPIE2.log、Saved/BattleSkillAudio/pie.json），检查六技能完整声音、五种起手取消、复苏下落取消、护盾吸收/破裂、环绕剑10秒持续/其他技能共存/收回/死亡清理。通过真实AudioComponent.IsPlaying采样，不以引用或音量配置代替播放。首次脚本未适配技能1当前快捷施法而在瞄准处失败，保留pie-first-attempt.json；修正为先置鼠标地面位置再注入按键后全量重跑通过。

项目新声音资产匹配Git LFS规则；源码/脚本/文档diff空白检查通过。未完成逐条人工试听、密集战斗主观混音、多人/网络丢包、Cook/打包；日志仍有既有启动Condition failed、素材及设备告警，不宣称零警告。没有提交或推送。

### 2026-11-16：移动施放减速及四向腿部动画

技能1 Mobile Cast Move Speed Multiplier=0.7；UUmbraMobileCastEffect通过GAS修改MoveSpeed，随施放完成/取消移除，保留期间发生的基础移速变化。Greystone_AnimBlueprint原Run仅JogFwdSlopeLean；新增项目BS_Greystone_CastMovement和仅移动施放启用的LocoPose基础姿势分支，保留UpperBody/LegIK，四向Jog与实际速度匹配步频。角色输入在EventGraph缓存，AnimGraph只读变量；原Paragon资产不改。入口与覆盖关系见 [SlashWave](SlashWave.md) 最新条目。

构建及Umbra.Skills 8/8通过；渲染PIE六场景通过，含四向采样、500→350→500移速、中断恢复、施放期间基础移速改650后455→650恢复。已查看侧移/后退截图，新资产LFS属性通过。证据 Saved/MobileLocomotion/pie.json、MobileLocomotionPIE.log。未验证多人/打包、全部斜向坡面或逐帧脚底锁定。

## 2026-11-17 技能命中差异、普攻变体、脚步与愤怒语音

实现及配置见 [AudioRefinement](AudioRefinement.md)。技能1/2/3/5按真实伤害Spec中的技能身份分别选择气流剑气、剑刃切割、土系冲击和重钝击音色；4/6无直接伤害，不伪造受击音。玩家挥剑5变体、通用近战命中5变体；音频子系统避免连续相同素材。已查明脚步Notify只在Jog_Fwd存在，其他移动动画缺失；启用最终姿势的左右脚接地检测，旧Notify不再重复播放，现有5个脚步变体降低音量并收窄Pitch。按用户补充要求技能4使用Status_Buffed，技能6移除该组，改用Effort_Attack战斗发力语音。

本轮验证：匹配UE5.8.2的UmbraEditor Win64 Development构建通过（Saved/AudioRefinement/build-final.log，新增普攻测试入口后build-test.log再次通过）。Umbra.Audio 4项、Umbra.Damage.EntryCompatibility 1项、Umbra.Skills 8项，共13/13自动化通过（automation.log），新增检查技能身份传至结算Spec以及技能匹配优先/其他技能回退。配置由UE保存，有写入前备份；随后新编辑器PIE读回生效。

音频设备开启的渲染PIE：5个移动场景（250/500/750速度、侧移施法、后退施法）完成；日志后验确认左右脚接地、全部触发高度<=5cm、停止后静音、无连续重复变体（feet-validation.json）。500/750场景后半段遇墙实际速度归零，未把该段宣称为持续高速。单独战斗PIE7/7通过（combat-pie.json / combat-pie.log），覆盖真实普攻、四种真实技能扣血及4/6语音组件播放。verify_audio_refinement.py确认四技能实际分流、普攻挥剑/命中多变体且不连播，结果combat-validation.json。初轮脚本启动等待及移动Action误作普攻输入造成的测试失败留在pie-first-attempt.json、pie.json；修正测试后重跑受影响战斗场景，没有改游戏输入绑定。配置脚本最初直接赋值只读属性失败，改为set_editor_property后保存成功，未掩盖该日志。

未验证：人工逐条听感与密集战斗混音、多人网络延迟、复杂坡面/台阶、极低帧率、其他角色、Cook/打包。保留既有启动Condition failed及素材警告，不宣称零日志错误。未提交或推送。

## 2026-11-17 剑击音效触发范围修正

修正无条件剑击兜底：Hit 限定单手剑/双手剑/刺剑，未知 SkillHit 静音；现有四个伤害技能保留独立命中音色。伤害快照不继承受害者武器，仅明确 BasicAttack 继承攻击者武器；技能/未分类来源不猜测为剑。Greystone 默认自带剑配置在 BP AudioEvents，实际主手装备优先。

本轮 UE5.8.2 UmbraEditor Development 构建通过（build-hit-filter.log）；Umbra.Audio 5项（含新增 SwordImpactAssetFiltering 保存资源回归）、Umbra.Damage.EntryCompatibility 1项，6/6通过（automation-hit-filter.log）。开启音频的渲染战斗 PIE 7/7通过，日志确认普攻剑击仍播放及四个技能独立分流（pie-hit-filter-final.log / combat-pie.json）。初轮无声 PIE 中断，补齐自带剑默认分类后使用有声实例重新验证。配置由匹配版本编辑器保存，LFS属性检查通过。未做人工听感、多人及打包测试。未提交或推送。见 [AudioRefinement](AudioRefinement.md)。

## 2026-11-17 暴击提示替换与剑击延迟修正

从现有BattleSoundLibrary制作独立HolyLight暴击短提示和5个Sword Impact短音，UE导入到Skills/Greystone/Audio/Damage并保存配置；原包保留，来源见DamageAudioSources.json。旧组合音频起音34–91ms，新独立层起音约1ms；剑击音量0.6→1.1，配置适合俯视相机的近场衰减，移除Hit节流，SoundWave RetainOnLoad。AttributeSet在SetHealth后立即派发音效，先于统计/UI通知。

本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/DamageAudio/build.log）；Umbra.Audio 5项和Umbra.Damage.EntryCompatibility 1项，共6/6通过（automation.log）。开启音频的渲染PIE验证6次普通攻击和6次必暴击：12次真实扣血均同帧分发Hit；普通攻击0次Critical、暴击6次Critical，全部命中新资源（pie.json、pie.log、validation.json）。日志分发时间差0ms，指游戏线程日志精度，不代表扬声器端零延迟。新资源LFS属性及diff格式检查通过。

未验证：人工逐条听感、扬声器端延迟、多人网络时序、全技能混音与Cook/打包。本轮没有联网下载，没有提交/推送。原先6/7等历史场景不计为本轮重跑结果。参数与重建顺序见 [AudioRefinement](AudioRefinement.md)。

## 2026-11-18 全部音效整体提高

通过UE5.8.2创建SM_UmbraMaster基础混音，Config/DefaultEngine.ini自动加载；现有唯一根SoundClass Master及其子类增益2倍（+6.02dB），保留单音效/技能/分类相对音量及Pitch。覆盖子系统事件与独立技能AudioComponent，不修改系统设备音量。配置与后续调整入口见 [AudioRefinement](AudioRefinement.md)。

本轮验证：匹配版本UE保存资源；新编辑器开启音频的PIE自动加载基础混音，au.Debug.ListSoundClassVolumes明确输出 Cur (2.00, 1.00) for SoundClass Master（Saved/MasterAudio/pie-volume.log）。6次普通攻击和6次暴击真实扣血播放场景通过（pie.json）。LFS属性及diff格式检查通过。最初验证脚本遇到未暴露的Python设置类/属性、旧调试命令名，已按本地引擎源码改正并重跑；失败日志保留。

本轮仅配置、SoundMix资产和编辑器脚本调整，未改C++，未重新编译或重跑C++自动化。不将历史构建算作本轮验证。未人工逐条试听、未实测扬声器输出/密集混音削波，未验证多人或打包。未提交/推送。

## 2026-11-18 技能6刀光残留缩短

按本聊天技能6上下文，将 DA_BattleFocus.FocusTrailLifetime 从0.14秒改为0.08秒（缩短约43%）。通过UE5.8.2编辑器保存，仅更新该DA字段；完整拖尾配置脚本同步新值。专用入口 Scripts/configure_battle_focus_trail_lifetime.py，说明见 [BattleFocus](BattleFocus.md)。

本轮验证：重新加载DA断言0.08秒；复用刀光渲染PIE检查通过（取消、激活、移动、刷新、挥剑、到期、死亡及原材质保留），已查看 swing-4.25.png。证据 Saved/BattleFocusTrailShort/configuration.json、pie.json、PIE.log。启动日志保留既有 Condition failed，未见新增运行期相关错误。只改资产调参和脚本，未修改C++，未重编译或重复全套Automation；多人、Cook及全部动作未验证。

## 2026-11-18 Whoosh Deep Heavy 剑气飞行音效

下载 Qvantor 的 CC0 原始 WAV，UE5.8.2 导入原音及0.833333秒项目飞行版本，DA_BreachSlash.ProjectileSound 已保存。原音不改，项目版保持音高、单声道平均、首尾15 ms淡化；当前飞行参数1500 cm / 1800 cm/s，其他声音和玩法字段的保存前后检查通过。详情见 [DeepHeavyWhoosh](DeepHeavyWhoosh.md)。

验证：编辑器导入命令成功（Saved/DeepHeavyConfigure.log，0错误、2项既有Python命名警告）；新编辑器进程读取配置并运行带WASAPI音频的渲染PIE，施放播放/结束清理、真实命中停止、释放前取消三项通过（Saved/DeepHeavyWhoosh/pie.json、Saved/DeepHeavyPIE2.log）。首次测试脚本读取SoundWave.looping属性失败，改用get_editor_property后重跑通过，保留首次日志。该测试验证AudioComponent.IsPlaying，不宣称完整最大射程逐帧音频连续或主观听感通过。两个新增uasset匹配Git LFS，Python语法检查完成。

未验证：人工试听/密集战斗混音、多人、Cook/打包、最大射程全程连续采样。无C++或模块修改，未构建UmbraEditor或运行Session Frontend自动化。未提交、推送或丢弃已有修改。

### 2026-11-18：技能1快速施放弹道预测

DA_BreachSlash启用Show Projectile Prediction；控制器独立本地Decal显示与鼠标方向对应的实际宽度/射程，在当前墙体或首个敌人处截断。前摇锁方向、起点跟随移动，发波/冷却隐藏，不进入确认瞄准状态、不拦截输入。设置、预测范围及脚本见[SlashWave](SlashWave.md)最新条目。

本轮Development Editor构建及Umbra.Skills 8/8通过；渲染PIE验证完整范围、墙/敌截断、其他技能预览互斥、前摇锁向、移动起点、实际发射、冷却隐藏与直接施放，已查看截图。证据 Saved/ProjectilePrediction/pie.json、ProjectilePredictionPIE.log。未验证多人/打包、复杂高差、未来移动目标、菜单/死亡实际操作；相关隐藏路径仅代码检查。

## 2026-11-18 技能3指示器贴合RockSmash地面外沿

已按当前素材实测将DA_LeapSlam.Radius从500改为590cm，指示器与GAS伤害范围共用该值；接地点中心、单次伤害数值和0资源消耗不变。外圈贴花包络最大586.369cm，按10cm向上取整；原5米圆切进碎岩基部，修正后沿主体地面外沿包络。供应商素材不修改；calibrate_leap_rock_smash.py只保存Radius并备份DA，完整初始化脚本同步590，边界测试改为读取当前R。

本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/RockSmashFitBuild.log）；Umbra.Skills 8/8自动化通过（RockSmashFitAutomation.log）；带渲染离屏PIE 13场景、180项断言通过（RockSmashFit/pie.json、RockSmashFitVerified.log）。验证589cm内/591cm外的前后侧边、旧899cm裂痕排除、转向、近/远/原地跃击、左键确认/右键取消、预览半径和实际中心一致、资源0。测试目标范围内受20点单次伤害，外部0点。俯视调试使用同一预览MID叠在实际VFX上，保存0.35/1.2/2.5秒截图；已查看修正前before-overlay.png与修正后overlay_2.5.png，确认地面外沿贴合。临时青色圈和相机调试不保存至玩法。

源码/文档diff --check、三个相关脚本语法和DA的LFS属性检查通过。最初俯视脚本的Rotator位置参数导致相机横转，已改为显式pitch/yaw/roll；调试贴花清理API参数问题已修正，最终完整回归通过。未验证多人、打包、复杂台阶/斜坡以及人工操作手感；本轮不重跑其他技能PIE或8秒清理专项。启动仍有既有Condition failed/动画初始化等输出，不声称全日志无警告。未提交或推送。

## 2026-11-18 技能5飞升后不限距离选点

- 已实现：按5先上指/红焰化粒飞升，隐藏后等待鼠标落点；左键确认从选点上方25米下落，右键/Esc取消回起点。不检查水平施法距离或相对高差；地面须可站立、胶囊可容纳且垂直下落通道无阻挡。圆形预览半径与实际Radius共用350cm，移除起点范围圈。确认时镜头移到目标地面；Landed才治疗、伤害并生成一次LavaImpactHeavy，资源消耗0。
- 修改范围：SweepAbility阶段与恢复点/落地点分离，Targeting组件拥有者RPC和每次释放令牌，共用落点验证；ASC镜头落点平移；DA_StoneRecovery通过匹配的UE编辑器保存选点开关和现有M_TargetCircle引用。调参及配置来源见[SkyRecovery](SkyRecovery.md)。
- 本次验证：UE 5.8.2 UmbraEditor Win64 Development编译成功；Umbra.Skills 8/8成功。smoke_recovery_targeting.py在渲染PIE完成8个案例、157项检查：近处、水平10000cm且抬高1500cm的落点、右键/Esc、等待阶段中断、屋顶阻挡、无地面、下落中断；检查等待期间不提前结算，接地点/特效一致，取消恢复材质、可见性和Pawn碰撞，0消耗。报告Saved/RecoveryTargeting/pie.json、RecoveryTargetingPIE.log。
- 补充实时鼠标验证：preview_recovery_targeting.py保持组件Tick开启，鼠标射线选点、原始Controller.InputKey左键确认、真实落地6项检查通过；Saved/RecoveryTargeting/cursor.json、live-cursor-preview.png与RecoveryTargetingCursor.log。已人工查看截图确认白色圆形范围与中心标记显示正常，无起点施法半径圈。初次测试误用仅注入PrimaryAction的旧辅助函数，修正为真实InputKey路由后通过；未修改玩家输入以迁就测试。
- Source/Docs/Scripts的git diff --check通过；DA仍受Git LFS管理，无新二进制资产。原有工作区其他修改保留。未验证：多人延迟/客户端复制实际运行、Cook/打包、完整地图流送、移动地面及音效主观试听。本次未增加远程地图/自由镜头选点操作。

### 2026-11-18：移动发波持续面向初始理论终点

方向型移动投射物激活时记录Origin+Forward×Range世界点，角色施放期间随位置变化持续计算Yaw；前摇预测同步，实际发波时重新瞄准此点，发射后继续直线。结束清理锁点并恢复移动转向，不改射程/速度/移速。详细所有权及“锁点不等于移动后实际最远停点”边界见[SlashWave](SlashWave.md)最新条目。

构建、Umbra.Skills 8/8、渲染PIE通过；横移累计转向15度，固定点朝向误差断言<约2度，预测与实际方向一致，结束恢复及指示器回归通过，已查看截图。证据 Saved/WaveEndpointFacing/pie.json。未验证多人/打包、瞬移穿点或死亡眩晕回归。

## 2026-11-18 剑气 Sword Contact 命中音效

完成下载 ultraaxvii 的 CC0 Sword Contact (with swipe)，通过UE5.8.2导入原音与项目命中版本；仅替换默认音频库 SkillHit/BreachSlash 的 Sounds，保留原0.42音量与限流，飞行仍为Whoosh Deep Heavy。项目版本从约0.205秒开始，保留约2.366秒撞击及衰减尾音。详情见 [SwordContact](SwordContact.md)。

验证：首次因交互编辑器占用音频库文件保存失败；交互编辑器关闭后重跑成功（Saved/SwordContactConfigure2.log，0错误、2项既有Python命名警告）。独立带WASAPI音频的渲染PIE读回配置并通过真实命中/释放前取消2项；日志证明命中场景恰有一次新SW_SwordWave_Contact的SkillHit调度，取消场景零次，未调度旧Air_Hit。证据Saved/SwordContact/{configuration,pie,dispatch}.json及Saved/SwordContactPIE.log。飞行声音播放/碰撞停止仍通过。新增声音LFS属性、Python语法、文档链接检查通过。

未验证：人工听感/扬声器录音、密集战斗、多人、Cook/打包、墙面命中声音（本配置仅接真实伤害，不添加墙面反馈）。日志检查证明播放调用，不把它等同为声学验收。无C++或模块变更，未重新构建或运行Session Frontend自动化。未提交或推送。

## 2026-11-18 剑气命中改为 Epic Spell Impact

按用户选择用 DRAGON-STUDIO 的 Epic Spell Impact 替换 Sword Contact，许可为Pixabay Content License。UE5.8.2直接导入MP3，时长2.112秒，无裁剪/变调；仅替换SkillHit/BreachSlash声音引用，沿用0.42音量及原限流，飞行声音不变。详情见 [EpicSpellImpact](EpicSpellImpact.md)。

验证：UE导入保存成功（Saved/EpicSpellImpactConfigure.log，0错误；11项警告包含既有Python命名及保存文件短暂占用重试，最终恢复成功）。独立带WASAPI音频的渲染PIE磁盘读回、真实命中/释放前取消2项通过；日志核对命中恰一次SW_EpicSpellImpact调度，取消零次，无旧命中声重复。证据Saved/EpicSpellImpact/{configuration,pie,dispatch}.json、Saved/EpicSpellImpactPIE.log。Python语法、文档链接、新资产Git LFS属性通过。

未验证：人工听感/音频录制、密集战斗、多人、Cook/打包；未重新构建C++或执行Session Frontend自动化（本次无C++变更）。未提交或推送，旧素材保留。

## 2026-11-18 技能5吼声改为落点确认后

- 启用飞升后选点时，Rebirth ResolveVoice只在服务器接受落点并进入下落阶段（RecoveryPhase=2）播放一次；飞升特效启动和消失阶段不再触发，选点取消/无效确认不播放，下落中断仍淡出。未改声音资源、音量和飞升/落地视觉。旧版非选点兼容模式保持原触发时机。
- DA_StoneRecovery描述已通过UE编辑器更新；初始化脚本说明同步。音效调试入口及阶段见[SkyRecovery](SkyRecovery.md)。
- 本次验证：UmbraEditor Win64 Development构建成功；Scripts/smoke_recovery_targeting.py渲染PIE 8个案例、174项检查全部通过，新增起飞至确认前无吼声、确认后一个声音组件、取消后无残留声音检查；地面判定、远距离高台、右键/Esc、无效地面及下落中断回归通过。证据Saved/RecoveryTargeting/pie.json、Saved/RecoveryVoicePIE.log、Saved/RecoveryVoiceConfig.log。未进行人工混音试听、多人网络或打包验证；本次未重跑全技能自动化。此前Live Coding阻止的构建已由本次成功构建替代，未关闭用户编辑器。

## 2026-11-18 技能3中央坑、三道裂痕与岩石圈平面预览

已新增M_TargetRockSmash并绑定实际技能3。生成脚本读取素材蓝图3道裂痕与11处外圈地面贴花的布局，用中央坑沿/暗面、渐细折线裂痕、不规则有棱角岩块及内部淡色棱线还原平面关系；世界位置与施法方向每帧传入，图案随方向转动。保留590cm整圆伤害边界与原单次伤害/0消耗，内部图案不缩减伤害区域。来源与调参维护见SkillTargeting.md最新节。

本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/RockSmashPlanBuild.log）；Umbra.Skills 8/8自动化通过（RockSmashPlanAutomation.log）；材质可正常渲染后的完整PIE 14场景、221项断言通过（RockSmashPlan/pie.json、RockSmashPlanVerified.log），涵盖半径内外、转向、近/远/原地、取消、无效确认拒绝、0消耗、材质中心/方向参数。最后仅收紧岩石棱角、减细裂痕并优化截图取景后，补跑最终0度/90度/无效目标3场景、48项断言通过（RockSmashPlanFinal/pie.json、RockSmashPlanFramed.log）。已查看最终普通、旋转、红色叉号预览和与实际效果的青色叠图，最终新进程无M_TargetRockSmash编译失败。最终小范围模式由UMBRA_ROCK_PLAN_VISUAL_ONLY=1开启，默认仍跑14场景；调试相机/隐藏靶子/青色圈仅存在于PIE。

首次构建遇到编辑器DLL占用，进程自行退出后重建成功。首轮材质因HLSL保留字line导致默认材质替代，已重命名修复；重建图过程中出现的未连接节点临时编译错误不是最终状态，最终新进程画面已验证。diff --check、相关Python语法与新材质/DA的LFS属性确认通过。未验证多人、打包、复杂斜坡或人工操控手感；未做GPU性能基准；这是素材布局的清晰平面示意，不是随机立体石块/火星的逐像素复刻。启动仍有既有Condition failed与动画初始化警告，不声称全日志无错误。未提交/推送。

## 2026-11-18 技能1切换斩切波普攻

按1开关斩切波普攻模式；开启后点击敌人使用1500cm射程剑气，沿用原自动攻击设置，超射程沿用追击设置；再次按1恢复近战。Shift+左键向鼠标方向单次发波并清除连续攻击目标。指示器只在实际挥剑前摇出现。DA_BreachSlash的Toggle Primary Attack Mode为配置开关，技能栏1键金色表示开启，描述已同步。伤害、动画、70%移动倍率与4秒冷却保持，切换本身不施放、不启动或清除冷却。详情与参数入口见[SlashWave](SlashWave.md)。

本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功；Umbra.Skills自动化8/8通过；渲染PIE输入烟测17项通过，覆盖模式开关、900cm敌人左键原地远程命中、自动重复（两次发波约0.604/4.617秒）、恢复近战伤害、Shift+左键朝向与单次发波、不生成地面移动、待机/间隔/结束无指示器及前摇显示。已查看前摇截图，技能资产通过UE保存。证据Saved/WaveAttackMode/{config,pie}.json、Saved/WaveAttackModePIE.log、Saved/WaveAttackModeAutomation.log、Saved/WaveAttackModeConfig.log。输入工具改用完整初始化的模拟按键事件，避免未初始化压力值令Enhanced Input不触发；首次失败属于该测试输入问题。

未验证：多人复制与延迟、死亡重生、右Shift实际操作、关闭自动攻击、超射程追击、移动施法手感及Cook/打包。本轮保持已有移动施法路径但未重跑其专项烟测；启动存在既有Condition failed和Python命名警告，不声称全日志无错误。未提交/推送。

## 2026-11-18 Magical Hit 暴击提示与连续升调

已将暴击替换为用户选定的SailorErick Magical Hit，CC0，使用公开HQ MP3并记录哈希/来源。原始UE导入资源保留；项目播放版仅移除34.17ms前置低电平段，5%峰值起音约2ms，完整保留之后尾音，总长2.450秒。真实暴击结算同帧派发；攻击者权威记录1.5秒连续暴击窗口，每次+0.03、1.12封顶，普通有效伤害/超时复位，同批范围目标不叠加升调。原总混音2倍保留。

本轮UE5.8.2 UmbraEditor Win64 Development构建通过（Saved/MagicalCritical/build.log）；Umbra.Audio 6项含新增CriticalPitchChain、Umbra.Damage.EntryCompatibility 1项，共7/7通过（automation.log）。有声音频设备的渲染PIE实际6次普通攻击无Critical、6次暴击均选中新派生素材，且与结算日志同帧；音调为1.00/1.03/1.06/1.09/1.12/1.12（pie.log、pie.json、validation.json）。验证包含正常伤害打断/超时复位/不同攻击者独立/同时间AOE去重的自动化覆盖。最高音调下理论播放时长2.188秒。LFS及diff格式检查通过。

未验证：人工听感、扬声器端实际延迟、多人客户端实测、极密集AOE混音和Cook/打包。原始M4A需登录，未下载；没有把HQ预览标为原始文件。未提交或推送。详细配置及来源见 [AudioRefinement](AudioRefinement.md)、[MagicalCriticalSource](MagicalCriticalSource.json)。

## 2026-11-18 同时多目标暴击音去重

修正此前仅去重音调步数、仍逐目标播放暴击音的问题。同一攻击者10ms内仅派发一次Critical和CriticalVoice，普通/技能命中及所有目标伤害不变，后续独立暴击仍可触发。

本轮验证：匹配UE5.8.2 UmbraEditor Development构建通过（Saved/CriticalDedupe/build.log），Umbra.Audio 6项+Damage.EntryCompatibility 1项共7/7通过（automation.log）。有声音频设备的渲染PIE连续施放技能3两次，每次3个敌人均Health100→70，同帧只有1条Magical Hit暴击提示，第二次仍正常播放；验证报告validation.json、日志pie.log。CriticalVoice两次均0条，不能宣称已听到语音去重；代码同一门控已覆盖。自动化验证同批非暴击目标不重开门控、不同攻击者独立、后续事件可播放。未测试多人/打包/人工听感。未提交推送。

### 2026-11-18：RockSmash 三段伤害
- 已实现：技能 3 落地只打中心坑；三裂痕在 .1–1.1 秒逐渐生效；1.1 秒岩石环伤害 + 径向向上击飞。每段独立去重、共用现有 GAS 伤害配置，资源消耗仍为 0。指示器同步坑/裂痕带/环内边界；第三方 BP 未修改。
- 已验证（本次）：UE 5.8 UmbraEditor Win64 Development 编译成功；Umbra.Skills.RockSmashStages 自动化成功；实际释放 PIE 11 例全部成功（中心坑、空白区、裂痕、岩石环击飞、裂痕/环双命中、圈外、旋转、释放前取消、落地后取消后摇、结算前走出/走入环）。检查了新指示器俯视截图。每段 fixture 伤害 20，重叠处 40；环首次伤害约落地后 1.1 秒。输出 Saved/RockSmashStages/pie.json、RockSmashStagesAutomation.log、RockSmashStagesBuildFinal.log、RockSmashStagesPIEFinal.log。
- 未验证：多人网络延迟下的表现同步、复杂坡地/密集敌群以及完整 Umbra.* 回归。本次 PIE 使用测试敌人、标准平地；不将历史验证当作当前结果。启动日志有引擎 UnifiedErrorTest/Condition failed 自测输出，指定技能自动化结果为 Success；无本次脚本异常或最终材质编译失败。
- 调参和规则见 SkillTargeting.md / EditorSetup.md 的 RockSmash 分段说明。

### 技能2三层音效接入（2026-11-18）

已保存 Large sword swing 每圈破空、Fire Burning Loop 剑身持续燃烧、Fire Spell Impact 真实命中爆燃。新增飞剑独立 FlameAudio 生命周期，OrbitPeriod=1.05 s；不增加点燃伤害规则。素材来源与 CC BY 署名链、配置/派生脚本见 [OrbitSwordAudio](OrbitSwordAudio.md)。

验证：UE 5.8.2 UmbraEditor Win64 Development 构建成功；保存回读成功；有声渲染 PIE 的命中召回/空转/到期/死亡/前摇取消五组通过，破空间隔约 1.05 s，结束无音频残留，命中分发 5/0/10/3/0；相关三项自动化 ContextSelection、SilentAndRatePolicy、GreystoneExpansion 全部 Success。证据 Saved/OrbitAudio/{configuration,pie,dispatch}.json 和 Automation/index.json。引擎启动阶段存在 Condition failed 日志（在测试开始前）；未做主观试听、多人、眩晕专项、跨燃烧循环接缝或打包验证。首次保存占用失败在关闭编辑器后解决。
- 附加 UI 文案更新未保存：保存 DA_LeapSlam 的 Description 时连续返回 Windows 文件占用错误 32（记录于 Saved/RockSmashStagesDescriptionFinal.log）。现有已验证的技能配置与指示器保存成功；游戏内说明仍可能显示旧文案。新的说明已写入两个配置脚本，解除占用后可通过编辑器重新执行。没有替换或直接修改二进制资产来绕过锁。

## 2026-11-18 技能5按两段吼声调整下落

- 已将下落高度由2500cm调到4200cm，MoveTo时长由0.85秒调到1.43秒，另由CharacterMovement完成最后接地。下降速度约保持原值；Fall动画按现有段长/时长规则同步变慢。确认落点时开始下降和首段吼声，真实Landed才播放第二段大吼与LavaImpactHeavy。
- 原Paragon Rebirth Cue在5个版本中随机，第二段起点约1.63～1.93秒，不适合固定时序。使用010派生首段（原0.14～1.63秒，长1.49秒）和落地段，不变速不变调，原厂Cue/Wave不修改。新增两个项目SoundWave均由UE导入保存且受LFS管理；来源/导出/切分/导入说明见[RecoveryRoarSync](RecoveryRoarSync.md)。两段使用原Cue音量0.75和SoundClass；本地拥有者采用2D语音，避免42米高空超过原2450cm衰减范围导致起声不可闻，其他监听者保留空间衰减。
- 本次验证：最终UmbraEditor Win64 Development构建成功；Umbra.Skills 9/9通过；渲染PIE 8个案例、184项检查通过。实际开始下落到接地：近处1.520675秒，远处抬高1500cm的平台1.533389秒。首段确认时播放一次，接地前没有第二段、接地时恰有一个第二段声音组件；取消、无效地面、屋顶与下落中断不触发第二段，原0资源/伤害/特效回归通过。证据Saved/RecoveryTargeting/pie.json、Saved/RecoveryRoarSyncPIE.log、Saved/RecoveryRoarSync/Automation/index.json、Saved/RecoveryRoarSync/configuration.json。
- 首次DA保存受另一项OrbitAudio PIE读取占用失败，等待该实例自行结束后通过UE重新保存成功，未终止其他任务。git diff --check通过。未验证主观听感/设备音频输出延迟、多人网络延迟、Cook/打包或极低帧率；第二段采用接地事件触发，非依赖固定计时猜测。

技能2音量/叠层修正（2026-11-18）：盘旋和燃烧各提高2倍（DA倍率 .6/.3，最终 .39/.195）；恢复 SwordOnFlesh_6/37/68，分别与 FireImpact 在 Mixer SoundCue 同步播放，继续按既有随机/限频规则单次分发。编辑器工具构建、资产保存回读和五组有声 PIE 全通过；三个 Cue 变体均触发，命中召回/空转/到期/死亡/取消分发5/0/10/3/0。见 [OrbitSwordAudio](OrbitSwordAudio.md) 最新验证。未主观试听、独立录音确认、多人或打包；未重跑上轮自动化。

### 技能3分阶段音效（2026-11-18）

按用户 A1/B1/C2 接入 Hard Heavy Impact（砸地）、Earthquake Rumble & Cracking（裂缝）、Punch a Rock（岩石迸发）。DA_LeapSlam 引用三个派生 SoundWave；MulticastSkillPresentation 以实际本地 RockSmash Visual 生成时刻开始，在0/.1/1.1秒播放对应声音，保留敌人受击音和现有伤害逻辑。来源、授权、处理、参数与证据见 [RockSmashAudio](RockSmashAudio.md)。

本轮验证：UE5.8.2 UmbraEditor Win64 Development成功；配置保存回读成功；有声渲染 PIE 命中/空地/砸地后移动/取消四组通过，实际 Niagara 与音频首次激活差值最大约25.8ms；GreystoneExpansion、LeapRockSmash、RockSmashStages 三项自动化全Success，退出0。LFS与差异空白检查通过。未做主观试听/录音、多人延迟、砸地前强制眩晕死亡专项或打包；日志启动阶段有队列前Condition failed，具体见专题说明。

### 2026-11-18：简化 RockSmash 预览与扩大跃击
- 已完成并保存：中心坑规则高亮圆、外侧低透明度环、三条低透明度矩形裂痕；移除石块轮廓/刻面/锯齿。服务端裂痕同步直条。LeapDistance=900 cm，TargetLeapMinHeight=300 cm，LeapHeight=800 cm，原飞行时长和三段伤害时序保持。上节因占用未保存的技能 Description 本次已保存成功。
- 本次验证：UmbraEditor Win64 Development 编译成功（Saved/RockSimpleBuild.log）；Umbra.Skills.RockSmashStages 自动化 Success（RockSimpleAutomation.log）；Scripts/smoke_rock_smash_simple.py 的 13 项实际释放 PIE 全通过（Saved/RockSmashSimple/pie.json）。100 cm 近跳实测顶点约 355.73 cm，900 cm 远跳顶点约 800.17 cm、落点误差小于 5 cm。中心/裂痕/环、空白区、圈外、旋转、取消及移动出入环的三段伤害测试均通过。已查看新指示器截图 crater_center-preview.png。
- 未验证：多人同步、复杂高低差地形、完整 Umbra.* 回归。初次构建因用户编辑器 Live Coding 阻挡；用户保存关闭后编译与资产保存均成功。生成目录未纳入提交。

## 2026-11-18 暴击音量与尾音缩短

按用户要求Critical音量0.65→0.45（约-3.2dB），Magical Hit派生音频2.450→0.8秒，最后0.25秒淡出到零，起音约2ms保持。只调整素材/配置，未改C++及暴击同步、升调、去重规则。

本轮由UE5.8.2重新导入保存，配置前备份。新编辑器有声PIE读回音量0.45/时长0.8，6次普通攻击不播Critical，6次暴击同帧分发新音频，音调1/1.03/1.06/1.09/1.12/1.12；波形验证0.8秒及尾端归零通过（Saved/MagicalCritical/configure-short.log、pie.log、validation.json）。未重新构建或重跑C++自动化；未重跑技能3多目标场景、未人工试听/多人/打包验证。未提交推送。
## 2026-11-18 技能4护盾生成音效

已将用户选定 ryusa 魔法护盾开启音导入并保存到 DA_Guard.CastSound，保留2.74576秒原音、音量0.65和既有衰减。来源/CC BY 4.0署名见 [护盾音效](GuardAudio.md)。

本轮验证：UE5.8.2资产导入保存成功；独立有声PIE实际按键4触发音效与Shield值同帧，仅播放一次、护盾到期无音效残留；新资产LFS检查通过。首次测试脚本属性读取错误已修复重跑。未改C++、未重新编译或执行自动化套件，未验证主观听感、多人及打包。新消散声仅提供候选，尚未配置。


## 2026-11-18 技能4护盾消散声

已接入用户选定的 Curse Magic Debuff 02（SFXMint，CC0）：DA_Guard.EndSound与ShieldBreakSound共用原音，分别用于自然到期和吸收值耗尽。生成与普通受击配置保留。UE5.8.2导入保存、有声PIE到期/耗尽两例及LFS验证通过，各只播放一次且无残留。无C++修改；未验证主观听感、多人、打包，未重跑自动化套件。来源、音量与验证记录见 [护盾音效](GuardAudio.md)。

## 2026-11-18 技能5引力聚怪、击倒、岩浆燃烧与原地击飞

- 起手1秒引力场持续捕获7.5米内同层无遮挡敌人，牵引逐步加速、接近中心增强，保留碰撞；不把敌人传送到后选落点。落地击倒1.6秒，岩浆4.5秒、每0.5秒按GAS火伤结算，落地1.5秒随原LavaImpactHeavy第二段喷发原地垂直击飞。资源消耗0。
- BP_Enemy_Melee_01通过编辑器绑定Death_B作为独立击倒姿势，保持原死亡Montage和原厂资产不变。Death_A末尾半蹲，不再作为该敌人的击倒表现。引力/控制清理、死亡与AI攻击阻断由新EnemyControlComponent负责；详见 [RecoveryLava](RecoveryLava.md)。
- 本轮验证：UE 5.8.2 UmbraEditor Win64 Development编译成功；Umbra.Skills 9项、Umbra.Combat 2项、Umbra.Damage 4项全部成功（Saved/RecoveryLavaAutomation.log）。渲染PIE 7场景全部通过：完整流程、半径边界、离开/重入燃烧区、起手取消、墙体阻挡、中途进入引力场、倒地期间死亡（Saved/RecoveryLava/pie.json，2353次运行断言）。实际截图确认Death_B倒地；检查喷发与Niagara第二段同时出现，受击敌人XY偏移小于5cm且真实向上运动。范围外敌人不受伤，区域/VFX/控制按时清理。
- 日志已检查：启动期引擎UnifiedErrorTest输出Condition failed，不在上述自动化用例执行区间；死亡场景夹具附近掉落无可用位置，日志记录item skipped，不影响战斗验证。没有本次技能运行异常。
- 未验证：多人/专服复制、打包版本、大规模敌群性能、复杂坡地及所有敌人骨架。当前击倒恢复用现有序列逆播，尚非专用起身动画。


## 2026-11-18 技能5 Rock Cinematic 落地主震响

按用户指定接入LordSonny原音，2.34秒最终主震响能量峰拆为接地段，前1.43秒铺垫随确认后的下坠播放。实际Landed同帧创建特效Actor并播放主震响，保留两段角色吼声，不改落地时序。UE5.8.2保存、新资产LFS、近处/高台/选点取消/下坠取消四例有声PIE通过。首次取消返回起点位置断言失败另行记录，音频专项不覆盖该移动契约；未修复或宣称其通过。未录制硬件音画延迟、未人工听音/多人/打包验证，无C++修改或新编译。详情见 [Rock Cinematic](RockCinematicLanding.md)。

## 2026-11-18 技能5风场聚集音效

用户选择floraphonic的Cinematic Whoosh Reverse 2，裁取反向渐强段为1秒，接入DA_StoneRecovery.CastSound，与现有1秒拉拢同步开始；来源、配置与验证证据见[风场音效](RecoveryWindAudio.md)。腾空新素材仍待选择。

风场音效本次验证：UE5.8.2导入保存通过；近距、远高台、选点取消、下坠中断4项PIE通过，组件结束1.125–1.151秒。测试传送后等待监听器稳定，前三次测试采样/场景切换失败保留在Saved报告。未做人工试听、多客户端或Cook；无C++改动，未重新编译。

## 2026-11-18 技能5聚集结束后腾空音效

接入用户选定的GFX Sounds Superhero flying past，完整2.88秒，在RecoveryPullDuration结束（当前1秒）触发，旧VanishSound清空。编译、UE导入保存与LFS检查通过；按用户要求停止自动化PIE，不宣称测试通过。未做人工试听、多客户端及Cook。详见[腾空音效](RecoveryLaunchAudio.md)。

技能5飞掠提前量：新增RecoveryLaunchAudioLeadTime并编译成功，目标提前0.25秒（启动0.75秒）；DA因编辑器占用Error 32保存失败，尚未生效，待关闭编辑器后保存。本轮未运行自动化测试。

## 2026-11-18 技能5：击倒改为真实受击踉跄（覆盖上条倒地实现）

- BP_Enemy_Melee_01改用现有同骨架 /Game/ParagonMinions/Characters/Minions/Down_Minions/Animations/Melee/HitReact_Front，编辑器检查时长约0.667秒、骨架匹配；Death_B不再用于技能控制。技能说明同步踉跄。
- HitReact_Front是叠加动画，最终通过敌人ABP DefaultSlot动态Montage原速正播，淡入0.05秒/淡出0.1秒。移除SingleNode倒地姿势、死亡动画回退、倒放起身。动作自然结束后保留原1.6秒控制规则；燃烧、引力和原地喷发击飞参数不变。配置入口详见 [RecoveryLava](RecoveryLava.md)。
- 过程修正：首次普通全身播放触发引擎additive/cooked警告，已改为上述Montage路径；最终PIE日志无该警告。击飞检查改为喷发后0.18秒起采样真实位移，避免定时器与下一帧Movement之间的瞬时观察差。
- 最终验证：UE 5.8.2 UmbraEditor Win64 Development编译成功；11项Umbra.Skills/Umbra.Combat测试成功（Saved/RecoveryStaggerAutomation.log）；7场景渲染PIE全部成功、2400次运行断言（Saved/RecoveryLava/pie.json、Saved/RecoveryStaggerPIE.log）。验证真实HitReact_Front绑定、原速正播、自然淡出且不冻结姿势、后续垂直击飞，以及控制取消/死亡清理；截图Saved/RecoveryLava/stagger.png确认站立受击姿态。未验证多人、打包及其他敌人骨架。

## 2026-11-18 技能5独立下坠破空

D1已下载导入，频谱亮度锚点2.81秒；逼近层在下坠时独立播放，峰值续段由实际Landed后表现触发，与Rock Cinematic和吼声并存。编译、导入保存、LFS检查通过；按用户要求未运行PIE/自动化测试，听感、网络与Cook未验证。免费授权需ZapSplat署名，见[下坠音效](RecoveryDescentAudio.md)。同时完成先前受锁阻碍的起飞提前量保存：0.25秒提前，实际启动0.75秒。

## 2026-11-18 技能5岩浆音频（A8/B1）
已下载并通过UE导入保存A8 Mixkit持续声和B1 SFXMint喷发声。持续声跟随岩浆Niagara组件实际激活到完成/特效销毁，0.35秒淡出；喷发直接监听同一激活事件，不增加计时漂移。已验证UE5.8.2 Development编译、导入保存日志0错误2条既有Python警告、原蓝图时序和原音频引用保留、Git LFS覆盖。遵照用户要求未运行自动化测试；未做PIE试听、多人或打包验收。详情见[RecoveryLavaAudio](RecoveryLavaAudio.md)。


## 2026-11-18 技能5指示器改为下坠预告

- 岩浆存续期间不生成范围圈；确认落点进入Phase 2后在目标地面显示圆形指示器，半径沿用DA.Radius，真实接地或中断Phase 0清除。选点预览保留，伤害/治疗/燃烧/喷发参数不变，见[RecoveryLava](RecoveryLava.md)。
- 本轮验证：UE 5.8.2 UmbraEditor Win64 Development构建成功；基于现有岩浆烟测的单场景渲染PIE通过（Saved/smoke_recovery_indicator.py、Saved/RecoveryIndicator/pie.json、Saved/RecoveryIndicatorPIE.log），断言下坠时一个圈且固定在目标地面、接地后角色圈清除、岩浆无Decal，并通过燃烧/喷发/到期清理检查。源文件定向git diff --check通过。日志启动阶段有LogAutomationTest Condition failed记录，运行脚本无异常。未单独运行Umbra.*自动化套件，未实测中断路径、多人、打包或人工视觉验收。


## 2026-11-18 技能5飞升粒子与瞄准提前

- 通过UE 5.8.2编辑器保存DA_StoneRecovery：红焰RecoveryAscendStartTime由实际1.5改为1.0动画秒，原粒子整体提前0.5秒；RecoveryHiddenDuration由0.4改为允许的最短0.1游戏秒，保持2.05动画秒化粒结束，默认瞄准约2.15秒。配置入口与覆盖顺序见[SkyRecovery](SkyRecovery.md)。
- 本轮最终渲染PIE三场景通过：近处落地、右键取消、下坠中断；实际红焰启动1.008–1.017秒，瞄准2.158–2.165秒（Saved/RecoveryAscentTiming/pie.json、RecoveryAscentTimingPIE.log）。查看1.5秒飞升截图，红粒子已向上聚集。资产LFS属性确认；仅修改资产参数及Python/文档，未改C++，未重新编译或运行Umbra.*套件，未验多人/打包。早期0.05秒尝试被现有校验拒绝，最终已纠正；一次PIE提前关闭后完整重跑通过。用户接手自行体验，不再启动测试。


## 2026-11-18 技能5范围收紧与移除瞄准文字

- UE编辑器保存DA_StoneRecovery.Radius从350cm到300cm；落地伤害、踉跄、燃烧、喷发与选点/下坠圈共用该值。此为向岩浆坑主体靠拢的调参，视觉精确贴合留给用户自行体验；起手750cm聚怪不变。增量入口Scripts/configure_recovery_radius.py，完整岩浆配置同步，见[RecoveryLava](RecoveryLava.md)。
- 普通技能和飞升后选点均不再创建指示器提示文字Widget；输入与有效/无效颜色保留，冷却数字未改。见[SkillTargeting](SkillTargeting.md)。
- 本轮验证：UE 5.8.2资产保存成功，Saved/RecoveryRadius/configuration.json记录350→300；UmbraEditor Win64 Development编译成功，定向git diff --check通过。遵照用户自行测试要求，未运行PIE或Umbra.*自动化，未验多人/打包及坑边最终贴合。

## 2026-11-18 技能6叠加燃烧与点燃音效

- 复用技能2火焰素材，新增 DA_BattleFocus.FocusLoopSound / FocusHitSound 与独立音量；仅修改该DA新增字段，保留既有音效素材、库行和声音字段。燃烧随战意增益存续；剑类普攻有效命中追加火焰层。配置和边界见 [BattleFocus](BattleFocus.md)。
- 本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功；匹配编辑器保存配置成功，独立PIE进程读取资产；有声渲染PIE通过起手取消、激活、移动、刷新不叠加/延长、自然到期、死亡清理、角色材质保留及真实普攻命中。敌人生命10000→9985，检测到命中火焰AudioComponent播放；全程循环声数量与战意表现一致。证据 Saved/BattleFocusAudio/{configuration,pie}.json、Saved/BattleFocusAudioPIE.log。早期烟测在施法/移动期间发起普攻未产生伤害，调整为收招后攻击后通过。
- 定向 git diff --check 通过。日志启动阶段存在既有 LogAutomationTest Condition failed（脚本开始前）。未运行 Umbra.* 自动化套件，未做主观试听、多人、打包、非剑武器/其他技能的专项负例或跨16秒音频循环接缝验证。


## 2026-11-18 技能5飞升音效淡出

- 飞升音效新增自然尾音淡出，默认0.45秒；开始下坠/取消/重施放也由原0.08秒改为同一参数。调整入口DA_StoneRecovery → Recovery | Lava | Audio → Recovery Launch Fade Out Duration（游戏秒，C++默认、DA覆盖）。死亡/卸载仍立即清理，触发提前量及音频素材不改。详见[RecoveryLaunchAudio](RecoveryLaunchAudio.md)。
- 本轮验证：UE 5.8.2 UmbraEditor Win64 Development编译成功，定向git diff --check通过。依用户要求未启动PIE、自动化或试听；最终听感、多人及打包未验证。

## 2026-11-18 燃烧状态 UI 接入

技能2/5命中及技能6战意期间的剑类普攻通过实际GAS伤害结算授予State.Burning；无额外DOT。默认3秒、重复命中刷新，参数由各技能DA的BurningDuration覆盖。敌人左上角面板复用WBP已有Buffs/W_Buff区域，显示既有火焰素材及“燃烧”，状态到期隐藏。实现与参数见[燃烧状态UI](BurningStatusUI.md)。用户要求本轮不进行验证：未运行Automation、PIE、视觉及多人验证；构建与编辑器保存仅为完成资产接入。
- 本轮必要构建成功：UmbraEditor Win64 Development（UE5.8.2）；配置脚本在编辑器内执行并保存成功，Saved/BurningUIConfigure.log。未进行额外资产回读或运行时验证。


## 2026-11-18 飞升上升音效后半段淡出修正

- 自然播放淡出从仅最后0.45秒改为整个后半段：素材约2.8778秒，从播放1.4389秒起渐弱至末尾静音。提前下坠/取消仍使用DA的RecoveryLaunchFadeOutDuration默认0.45秒。见[RecoveryLaunchAudio](RecoveryLaunchAudio.md)。
- 本轮定向git diff --check通过；UmbraEditor Win64 Development构建被Live Coding占用阻止（Unable to build while Live Coding is active），未编译完成、未加载修正。未关闭用户编辑器，未运行PIE/自动化/试听。需用户在编辑器触发Live Coding或关闭后重新构建，再验听感。

## 2026-11-18 状态栏显示导致敌人面板缩小修正

原因是NameplateViewport的ScaleToFit将状态栏新增高度一起压入HUD固定360×100槽位。WBP改用ScaleToFitX、MainSizeBox左上对齐，状态向下展开；移除BurningLabel，只留图标。编辑器保存脚本Scripts/fix_burning_status_layout.py，完整配置脚本与原生作者函数同步。已读取实际资产参数定位并通过UE保存；按用户要求未运行构建、Automation、PIE或视觉验证。详见[燃烧状态UI](BurningStatusUI.md)。

## 2026-11-18 角色愤怒/战意状态提示

用户确认接入现有BattleFocus增益。新增WBP_PlayerStatusBar，读取实际UUmbraSkillFocusEffect，在底部头像右侧、技能栏上方显示Fantasy GUI 4同包狮首徽章状态框，40×40、两侧间距8布局单位；不加旁边文字。独立Canvas槽不参与原技能/血条堆栈尺寸计算。另清理前次BurningLabel移除遗留的Widget变量GUID。配置入口Scripts/configure_player_status_ui.py，详见[角色状态UI](PlayerStatusUI.md)。按用户要求未运行Automation、PIE或视觉验证。
- 必要构建成功（UE5.8.2 UmbraEditor Win64 Development），角色状态WBP与HUD经编辑器保存，Saved/PlayerStatusConfigure.log。该次加载旧敌人面板先出现BurningLabel GUID残留ensure，之后完成清理并保存，脚本成功但进程退出1；未追加回读或运行验证。新资产适用Git LFS。

## 2026-11-18 战士六技能红框与测试技能移除

六个正式技能的WBP实例FrameTexture统一配置为Fantasy GUI 4的fg4_slotRed；移除第七空槽和8/9/0三个测试槽及Widget变量GUID。PlayerState仅授予前六项，PlayerCharacter与IMC_Default移除IA_Skill8/9/10绑定/映射，测试资产保留。原六格位置尺寸与整体背景不变。配置入口Scripts/configure_warrior_skill_bar.py，来源/覆盖规则见[原生六技能](GreystoneNativeKit.md)。按用户要求未运行自动化、PIE或视觉验证。
- 执行结果：UE5.8.2 UmbraEditor Win64 Development必要编译成功；最终配置脚本保存成功（Saved/WarriorSkillsSaved.log，0错误、9条既有Python/供应商输入配置警告）。已修正删除控件时对象重命名造成的GUID清理问题，处理编辑器文件占用后完成保存。未运行Automation、PIE、视觉或多人验证。

## 2026-11-22 新伤害框架第一步（待编译验证）

- 新增可配置武器倍率规则与最弱属性门槛比例计算；确认六技能输入对应主手/副手/头/胸/手/腿。实现边界、用户决策和后续问题见[DamageDesignMigration](DamageDesignMigration.md)。
- 当前仅提供计算/映射接口，尚未接入现役伤害或更改资产，旧战斗行为不切换。新增Automation用例Umbra.Attributes.MultiplicativeWeaponRules尚未运行。
- 文本diff检查通过；匹配UE5.8.2完整构建被Live Coding锁拒绝。需保存并关闭编辑器后构建，再运行自动化；未验证PIE，不引用历史通过结果。

## 2026-11-22 新面板接入验证

- 用户确认全局副手贡献系数、保留可配置空手、仅无条件单元素A参与学派、同档标准归一化比较（正式参考值后定）。
- 已接入可选新武器倍率到装备/DerivedStats/GAS，副手新模式武器遵守AllowedSlots，盾牌无点伤不贡献AD/AP；保留双手类型明细。没有迁移现役资产。字段/边界见[DamageDesignMigration](DamageDesignMigration.md)。
- UE5.8.2 Win64 Development完整构建通过，保留MSVC非首选版本及既有引擎弃用警告。Panel回归12/12 Success、0测试警告、0失败：Attributes(5)、Equipment(3)、Damage(4)，报告Saved/DamageMigration/Panel/index.json。
- 尚未进行现役资产新模式PIE、人工HUD/Tooltip、多人或打包验证。新增扣血断言单独运行，结果另记。

- 后续学派实现完成只读SchoolRules/Equipment.ReadSchool接口；固定词条排除、无条件单元素A优先、抗性后备、归一化取最大与稳定平分均有测试。最终相关自动化13/13 Success、0测试警告、0失败，报告Saved/DamageMigration/School/index.json；最终完整构建通过。
- 新面板到显式技能真实扣血394/483的断言通过（Settlement报告，最终School回归也覆盖）。现役旧资产斩切波/近战切换PIE离屏渲染17项检查通过，Saved/DamageMigration/PIE/pie.json；初次NullRHI因无投影视口失败后改用渲染重跑。PIE只证明旧资产兼容，尚未接入学派伤害或验证其视觉。

## 2026-11-22 四技能新直伤框架

- 接入技能等级分量与施放学派快照：斩切波/剑刃风暴为挥砍、跃击/复苏落地为钝击；每目标每次命中独立采样，本体AD、附魔AP，共用一次暴击与扣血。多段按每段参数；护盾/战意和现有熔岩DOT保留。
- 增加按同一附魔快照选取的可选命中Niagara；飞行轨迹/环绕剑旧表现尚未迁移。现役资产没有保存启用，正式曲线/参考值未设计。详见[DamageDesignMigration](DamageDesignMigration.md)。
- 完整构建通过（保留既有MSVC非首选/弃用警告）；Skills/Attributes/Equipment/Damage自动化23/23 Success，0测试警告、0失败，Saved/DamageMigration/Skills/index.json。新增LevelDamageSnapshot覆盖实际扣血483/394、AP0保留基础、AD+100仅+80、换装不改旧施放、独立随机序列、暴击724.5且仅一次Health事件、2级曲线求值及辅助技能拒绝。
- 本轮PIE结果另记；不将自动化当作四技视觉、多人或打包验收。

- 本轮四个新模式最小PIE全部通过（离屏渲染、无声音）：斩切波17项输入检查、环绕剑stationary、跃击crater_center、复苏full。临时Base90/AD系数.8、实际玩家AD10/AP0下，前两者挥砍98、后两者钝击98；复苏独立熔岩每跳火焰6，清理/控制恢复检查通过。证据Saved/DamageMigration/SkillWavePIE、SkillOrbitPIE、SkillLeapPIE、SkillRecoveryPIE及同名log。未保存正式资产参数。
- 附魔/换装/等级曲线等通过新增C++集成测试，不冒充六元素资产和视觉PIE验收；完整多段几何、多人、听感与打包未验证。文本diff检查通过。

## 2026-11-22 合并防御评分
- 用户最新规则已替换分类型执行器：Q=max(0,护甲或魔抗+当前类型抗性)，R=KR/(KR+Q)，每分量一次防御，无旧30%上限。KR复用Rules.DefenseK/DefenseKByLevel（编辑器显示KR），基础抗性和正式数值未定；Legacy非分类型入口未迁移。详见[迁移记录](DamageDesignMigration.md)。
- UE5.8.2完整构建通过，Skills/Attributes/Equipment/Damage自动化24/24 Success、0测试警告、0失败：Saved/DamageMigration/CombinedDefense/index.json。Umbra.Damage.CombinedDefense无盾实际扣血40/50/100，混合190且一次生命事件；测试基础20+活动GE30的抗性合并、卸除GE、魔抗独立作用、高抗性无旧上限及非法KR拒绝。既有TypedChannels覆盖九类型映射、目标等级KR曲线与旧入口回归。
- 无整数化扣血，生命float精度与UI格式化分开；正式资产、多人、打包未验证。本轮最小PIE结果另记。

最小离屏渲染PIE通过17项斩切波/近战切换/自动连发/Shift定向检查，Saved/DamageMigration/CombinedDefensePIE/pie.json；日志确认临时新技能90+.8AD=98，Q0/R1，真实生命10000→9902；近战WeaponChannels钝击10也走新R。PIE使用Saved脚本副本，只改内存中的技能配置，未保存资产。40/50/100专用验收来自上述C++ GAS自动化，不冒充PIE三类型用例。完整四技能PIE、六元素视觉、多人和打包本轮未重跑。文本diff检查通过。

## 2026-11-22 持续附魔框架
- Delivery=Periodic配置整份DOT基础/系数、时长与间隔；同来源同技能同目标覆盖，附加固定AP与独立基础掷值；延迟首跳、按比例尾跳、无暴击。生命或护盾损失附加，零损失不附加；来源死亡可继续，目标死亡即时清理。辅助技能、旧Burning标签与复苏熔岩独立保留。
- 完整构建通过；相关Skills/Attributes/Equipment/Damage及Audio.DamageRouting自动化26/26 Success、0测试警告、0失败，Saved/DamageMigration/Periodic/index.json。新测试Umbra.Skills.PeriodicEnchantment覆盖40/40/20、覆盖/固定AP、护盾、死亡、迟帧等；LevelDamageSnapshot覆盖学校解析到Periodic配置。历史夹具修正及配置限制见[迁移记录](DamageDesignMigration.md)。
- Scripts/smoke_periodic_enchantment.py与PIE专用ConfigurePeriodicEnchantmentTest提供真实斩切波入口验证。正式曲线/数值/资源未保存，持续状态表现、多人和打包未验证，PIE结果另记。

持续附魔最小PIE最终通过：Scripts/smoke_periodic_enchantment.py从真实主手随机火抗词条→学派→斩切波施放快照→命中附加→Timer火焰跳伤→GAS生命结算，共19项检查。Saved/DamageMigration/PeriodicPIE/pie.json记录首组实际生命差值[1,40,40,20]，日志PeriodicPIE.log确认每跳AP系数为0、无暴击、Q0/R1；后续自动连发、近战切换、Shift定向也通过。整个测试不调用保存资产。覆盖与固定AP等边界由C++自动化验证，PIE仅覆盖斩切波一个元素实例，未冒充四技能/六元素/多人完整验收。Timer按游戏时间运行，受暂停、时间缩放及世界最大单帧时间限制；到期结算精度为游戏帧级，迟帧补跳只针对实际已推进的游戏时间。

## 2026-11-23 固定输入与六槽端到端验收
新增Umbra.Damage.DesignAcceptance，串联原始190/30武器→P2/P3→GAS380/90→随机学派词条→394挥砍/89火焰→火伤A30%→新防御→实际生命283.775024（预期283.775，float误差）。测试确认无原武器通道重复加入、学派词条仅增伤一次、每次混合命中一次Health变化，并验证AD+100/AP0/移除附魔及四技能×六槽24组Capture元素/命中特效选择。
UE5.8.2完整构建通过；Skills/Damage/Attributes/Equipment自动化26/26通过，0测试警告、0失败；Saved/DamageMigration/Acceptance/index.json。本轮仅增加测试与文档，未改变运行时规则或正式资产，未重跑PIE、人工HUD/元素视觉、网络、打包。正式数值和剩余机制见[当前迁移摘要](DamageDesignMigration.md)。

## 2026-11-23：基础经验、角色升级与金币

新增 PlayerState ProgressionComponent，GAS 实际伤害击杀来源结算经验；支持跨级余量与封顶，并同步装备等级。怪物独立生成带原创浮雕金币模型的货币 Actor，服务器检查存活、距离及遮挡后自动拾取。原经验条绑定实时等级/经验/金币。配置、数据流、来源与边界见 [ProgressionAndGold](ProgressionAndGold.md)。

- 已验证：UE 5.8.2 UmbraEditor Win64 Development 完整构建；`Umbra.Progression.RewardsAndCaps` 1/1 通过，0 警告/错误；匹配版本编辑器导入/保存成功（0 错误）；LFS 属性；渲染单人 PIE 真实普攻击杀 → 25 XP → 金币模型 → 自动入账7 → 地面 Actor 销毁 → 升级装备门槛同步 → HUD 45/150=30%。报告：`Saved/Progression/{configuration.json,pie.json,Automation/index.json}`。
- 未验证：多人复制/竞争、打包构建、重连和跨地图生命周期。当前为会话状态，没有存档与等级属性成长。

2026-11-23 本轮学派 UI 验证：UE5.8.2 UmbraEditor Win64 Development 完整构建通过（Saved/SchoolUIBuild.log）。带渲染 PIE 脚本 smoke_school_ui.py 通过：六种元素逐次装备、实际图标颜色=Tooltip 文字颜色、字体完全沿用 ItemTypeText、职业边框画刷不变、卸装恢复白色、清空后学派行折叠。结果 Saved/SchoolUI/pie.json；截图 ScreenShot00092–00097，人工查看火焰/暗影画面。测试使用临时规则与装备，不证明现有掉落已经可选出学派。用户最新要求武器改用基础伤害判定，相关未定比较规则尚待答复；原型表尚未落盘。未验证多人复制、六栏重排、实际技能 VFX 变异、打包版本。

2026-11-23 同轮最终更新（覆盖上一段“待答复/未落盘”状态）：武器最高元素平均点伤与纯物理无学派规则已实现；FireA 已改全来源 A；原型表6条已通过UE保存并绑定。重新启动UE后的渲染PIE再次通过，读取落盘的SchoolRules/FireA；六种临时武器逐次选出对应学派并染色，边框与字体断言通过，卸装复原通过，结果Saved/SchoolUI/pie.json，截图00098–00103，人工查看暗影。规则/技能伤害/固定验算/DOT自动化4/4通过、0警告0失败（RulesAutomation/index.json）。Tooltip/技能栏回归14项中11项通过、1项带警告通过、2项失败：Classification仍要求旧TestSword WeaponType=Unknown；TooltipTitleColor仍要求标题随稀有度染色，而现有代码明确保持白色。上述资产类型与标题样式未由本轮改动，不为满足旧断言更改现有UI；LayoutStability的警告详情保留在Automation/index.json。本轮不声称全套回归通过。未做多人、六栏重排、技能VFX变异或打包验证。新uasset已确认LFS filter，未提交或推送。

## 2026-11-23 次要属性与幸运一击验收

已接通原有10项：生命/资源恢复、技能急速、治疗加成、护盾生成加成、护盾强度、荆棘、闪避率、格挡率、格挡减伤；新增幸运一击几率及权威事件，通用栏保留既有字体布局。规则、配置、原型数值和最短检查步骤见 [SecondaryStats](SecondaryStats.md)。11项加入五个V2装备池和一个遗物池，原型数值1..6点/1%..6%；生成版本更新，旧实例不重掷。历史测试池/V1未改。

本轮UE5.8.2完整UmbraEditor Win64 Development构建通过，Saved/SecondaryStatsBuild.log（保留既有MSVC非首选版本/弃用警告）。最终自动化9/9通过、0测试警告0失败，Saved/SecondaryStats/FinalAutomation/index.json：SecondaryGameplay、SecondaryAffixes、CombatInfo三项、DesignAcceptance、CombinedDefense、PeriodicEnchantment、CooldownView。覆盖真实扣血/护盾、事件次数、死亡停止恢复、实际技能ApplyCooldown写入GAS、生成/装备/卸装、UI属性观察。与本任务无关的旧Tooltip分类/标题色失败未重新运行，也不声明全项目全部测试通过。

渲染PIE通过：Scripts/smoke_secondary_stats.py，Saved/SecondaryStats/pie.json；实际角色菜单UtilityRows幸运6%→12%即时刷新，恢复/急速/治疗/盾生成读取真实GAS；人工查看ScreenShot00104.png确认无文字裁切。恢复测试值仅内存，未保存到角色。资产通过匹配版本UE保存，新uasset确认LFS过滤；git状态已复核，无提交/推送。未验证多人网络、打包、长期概率统计，也未配置幸运奖励；本轮幸运事件不默认额外增伤。技能急速仍尊重现有IgnoreCooldowns调试开关。

## Gideon 商人与铁砧场景交互（2026-11-23）

- 完成 AUmbraServiceActor 与 Controller 本地服务入口；配置 BP_GideonMerchant / BP_InteractiveAnvil，保存到现有 L_Prototype 出生点附近。Gideon 使用原始 Idle_Relaxed 循环及 Hello / Thank you / Alright 语音；双方暖金边缘悬停、手形光标、左键走近后打开 UI。
- 已接现有商人对话及交易/消息/强化/告辞入口，铁砧直接打开武器强化页；不改 UI 资产布局，无购买、出售或强化扣费规则。配置/来源/参数覆盖顺序见 [ServiceInteraction](ServiceInteraction.md)。
- **本轮完整 Editor 构建成功、真实渲染 PIE 23/23 通过**，报告 Saved/GideonMerchant/pie.json，日志 Saved/GideonSmoke.log，截图同目录。验证待机、鼠标命中高亮、交互光标、点击导航、对话/商店/锻造打开、语音组件播放与重复拒绝、模拟 Escape、关闭恢复与离开距离清理；实际高亮/对话/锻造截图已查看。LFS 及 diff 格式检查通过。
- 未验证物理鼠标逐个点击全部对话按钮、人工语音听感、联机、打包或交易/强化结算。日志含 WBP_MerchantDialogue 的 DialogueFooter 遗留 GUID handled ensure、旧 Gideon_SkeletonRig 缺失及启动 AutomationTest 条件错误；没有宣称日志零错误，未覆盖另一进程的 UI 资产。

## 敌人红色叠加高亮（2026-11-23）

- 敌人 SetAttackHighlighted 改为 OverlayMaterial + 红色 Fresnel 边缘光，BP_Enemy_Melee_01 绑定 M_EnemyHover；正常路径关闭 CustomDepth，保留 Controller 悬停/自动攻击目标切换。出生和死亡清除，死亡后拒绝开启。商人与铁砧金色材质保持不变。参数来源见 EditorSetup 的“敌人红色边缘高亮”。
- **本轮完整 Win64 Development Editor 构建成功，渲染 PIE 15/15 检查通过**：真实悬停命中与攻击光标、红光材质开关、关闭旧描边、移开恢复、攻击接口开启/清除、金色服务材质引用不变、致死后清除及拒绝再开启。已查看 Saved/EnemyHighlight/red-hover.png。报告 Saved/EnemyHighlight/pie.json；配置/测试脚本 configure_enemy_highlight.py / smoke_enemy_highlight.py。
- diff 格式和新资产 LFS 规则通过。本轮未单独回归整段自动攻击连击、多人或打包；Controller 的选择逻辑未修改。日志仍包含之前已记录的商人对话 DialogueFooter 遗留 GUID handled ensure 和启动 AutomationTest 条件错误，不宣称零日志错误。

## 2026-11-23：金币改为背包实体、tevy金币堆与拾取音效

本节覆盖本日早先独立钱包/原创单枚金币的实现说明。金币改用Currency物品DA_Gold进入背包，支持自动合并并沿用事务/重复GUID门禁；Progression只保留等级/经验，经验条不再显示金币。用户选定tevy Gold Coin Pile（CC0）：原始文件及hash保留，LOD1地面宽14cm，LOD0渲染512px真透明图标。增加原创合成金属零钱拾取音效，中央音频库GoldPickup事件在成功入包后仅向拾取者派发。配置及出处见 [ProgressionAndGold](ProgressionAndGold.md)、[GoldCurrencySources](GoldCurrencySources.json)。

当前验证：
- UE5.8.2 UmbraEditor Win64 Development完整编译通过；模型/材质/音效/图标通过UE导入保存，未直接编辑uasset。
- Umbra.Progression.RewardsAndCaps、Umbra.Progression.GoldInventory共2/2通过，无测试警告/错误。覆盖跨级/封顶、金币满格合并、重复身份、零数量及溢出。
- 渲染单人PIE通过：实际普攻击杀25XP；金币LOD1掉落→靠近入包7→第二次掉落拾取8→背包一格15，实时角标15；等级同步，经验条显示Lv.2 XP45/150，未显示金币。日志含2次GoldPickup/SW_GoldPickup成功派发。检查了地面与背包截图及透明图标。报告Saved/GoldCurrency/pie.json，日志Saved/GoldCurrencyPIE.log，截图ScreenShot00105..00107。
- 额外Tooltip回归共8项：7通过、1失败。TooltipTitleColor期望红/绿标题，实际白色；本轮未修改标题配色逻辑，保留待单独排查。TooltipLayoutStability另有一次外部HTTP探测超时警告。报告Saved/GoldCurrency/TooltipAutomation/index.json。
- 已检查新增模型、PNG、WAV及uasset的LFS规则；差异空白检查通过。
- 未验证：多人竞争/复制、打包/烘焙、存档及重连。音效验证为资源配置和运行时派发，不包含人工听感验收。

## 2026-11-23 L1 升级音效
- 已导入 Bastianhallo 的 Level up 公开 HQ OGG（CC0），原件与哈希见 [来源](LevelUpAudioSource.json)。通过中央音频库 LevelUp 事件、权威升级后的可靠拥有者通知播放；单次跨多级只触发一次，不因普通 XP 或初始化播放。
- UE 5.8.2 UmbraEditor Win64 Development 全量构建成功；Umbra.Progression.* 2/2 通过；最小 PIE 通过，2 级和 4 级各一次反馈及音频派发。证据：Saved/LevelUpAudio/{import.json,pie.json,Automation/index.json}、Saved/LevelUpAudioPIE.log。
- PIE 启动日志含引擎 UnifiedErrorTest 相邻的 Condition failed 消息；本次奖励测试报告为 0 错误，未修改该引擎启动诊断。未验证多人、打包或主观混音。
- 后续用户提供本机 Vefects 资源包，现已接入金色 V1；详见下方视觉配置记录及 [升级反馈](LevelUpFeedback.md)。

## 金色升级 VFX（2026-11-23）

- 用户提供 Vefects.7z，已通过 UE 5.8.2 临时项目迁移并修复重定向，导入 `/Game/Asset/Vefects`。完整 Custom Niagara 系统在角色脚下播放，缩放 0.7；实际材质实例 Color 01/02 配置金色、保留原透明度；与 L1 同次触发。来源见 [VefectsLevelUpSource.json](VefectsLevelUpSource.json)。
- UmbraEditor Win64 Development 构建通过。渲染 PIE 通过：100 XP 升至 2 级产生一个实例，400 XP 跨至 4 级仍一个实例，普通 1 XP 不产生实例，两次特效均清理；日志恰好两次升级反馈、两次 L1 派发。截图确认金色光环、箭头和粒子，证据 `Saved/LevelUpVFX/pie.json`、`Saved/LevelUpVFXPIE.log`、`Saved/Screenshots/WindowsEditor/ScreenShot00110.png`。
- 检查了 LFS 规则与相关文本 diff whitespace。此次未重新运行进阶数值自动化测试（此前 L1 阶段 2/2 通过）；未验证多人、打包、移动中的视觉跟随和主观音量混音。没有新增角色骨骼升级动作。
- 原包 Demo 引用三张未附带的外部贴图；选用升级系统的递归依赖没有旧根路径。既有引擎启动 UnifiedErrorTest/Condition failed 噪声仍存在，不能将整份日志表述为无错误。

- 最终配置命令成功（0 错误、2 条已有 Python 属性重名警告），`Saved/LevelUpVFX/configuration.json` 记录材质列表与依赖检查；配置脚本复跑跳过已相同的控制器默认值，避免不必要的蓝图重写。

## 2026-11-23 六个现有技能的独立分支树

- 用户审查 Diablo IV 技能树参考后批准实施。WBP_SkillTree 改为原生 UmbraSkillTreeView 浏览类，保存36个树节点及6个快捷入口；六个现有技能各自独立产生强化/变体/扩展占位，详情读取原 Definition。采用项目 Classic RPG UI / Fantasy GUI 4，保留角色菜单入口；支持缩放、平移、节点选择和全览重置。布局仍由 WBP Designer 编辑，具体配置与操作见 [ServiceUI](ServiceUI.md#六技能树修订2026-11-23)。
- 验证：UE5.8.2 UmbraEditor Win64 Development 完整构建成功；编辑器保存、重载后的最终 PIE 五组检查通过（六快捷入口真实名称/说明、30占位选择、缩放/平移边界、禁用学习、全览与角色菜单生命周期）。1440×900/1280×720离屏渲染和实际PIE全览/聚焦截图已人工检查，图标填充校准后的保存值通过断言。报告/截图在 Saved/SixSkillTree，最终 pie.json 为 passed。迁移前后六个 Definition 的 SHA256 一致；技能树/角色菜单资产 LFS 属性通过，文本 diff 检查无空白错误。
- 并行编辑器验证曾占用 uasset，等待结束后重试保存成功。最终 Python 执行无错误；日志仍有既有引擎启动自检/编辑器服务器通信信息，不声明全日志零错误。
- 未验证真实硬件鼠标拖动/滚轮、手柄、联机或打包；浏览检查通过直接调用运行时方法。未实现技能学习、分支效果、点数或存档系统。未提交/推送 Git，保留工作区其他改动。

## 2026-11-24 羊皮纸六技能分页与升级区规划

- 原 WBP_SkillTree 改为六张独立技能 Canvas 页，下方技能按钮切页；取消六分支全览。纸面复用角色属性界面 Image_188 的 Classic RPG UI Paper_01，根 Canvas 铺满原菜单底板，内容在纸面内等比适配；修正内部 SizeBox 撑大背景与重置按钮遮挡分支标签的问题。布局和各页节点/连线可继续在 Designer 编辑。
- 规划并落地等级显示（底部 Lv.—，主节点/右侧当前等级与上限）、当前说明、下级效果/冷却/消耗预览、升级条件/技能点、升级/解锁按钮。实际技能名/图标/描述来自 Definition；等级、成长、消耗均明确占位，按钮禁用；未实现成长规则或升级事务。具体字段和后续数据真源见 [ServiceUI](ServiceUI.md#羊皮纸独立技能页2026-11-24)。
- 当前验证：UE5.8.2 UmbraEditor Win64 Development 完整构建成功；编辑器迁移/编译/保存并重新加载成功；六个技能 Definition 迁移前后 SHA256 不变。最终 smoke_skill_pages.py PIE 六组检查 passed，实际 OnClicked 委托验证六页互斥切换、30占位节点与升级/解锁文案，兼顾缩放边界、本页重置和角色页生命周期。1695×900、1280×720离屏图及真实 PIE 主技能/分支截图均检查。证据 Saved/SkillPages/assets.json、pie.json 与 PNG。
- 三项 Automation 通过：Umbra.UI.Equipment.PageVisibility、Umbra.UI.Equipment.PreviewLifecycle、Umbra.UI.Inventory.CharacterMenuComposition；报告 Saved/SkillPages/Automation。LFS 属性及文本 diff 空白检查通过。最初构建遇到并行角色背包测试新打开编辑器造成 DLL 占用；等待退出后重新构建成功，未终止其他任务。
- 验证边界：离屏环境的 Tick/Paint geometry 均为零，未取得纸面/底板像素边界相等的数值证据；采用全铺满锚点、零边距断言和最终 PIE 截图验证贴合。尚未验证真实鼠标命中/拖动手感、手柄、联机、打包或升级效果。日志包含既有引擎启动自检/编辑器服务器通信信息，不能视为全日志零错误。未提交或推送 Git。

## 2026-11-24 技能页分区背景、通用边框与数值框

- 羊皮纸仅保留于左侧技能分支区域；标题、六技能栏、右侧详情使用既有深色底板与 Fantasy GUI 4 通用框。主技能、菱形分支、底部技能图标和详情图标全部替换掉稀有度边框。Lv./等级上限、技能点、缩放百分比、效果/冷却/消耗的当前与下级值、升级条件和成本均置于独立小框，布局仍可在 WBP Designer 调整。
- 完整 UmbraEditor Win64 Development 构建成功；编辑器迁移/编译/保存成功，六技能 Definition 哈希保持不变。资产检查遍历 Image/Button Brush，无 /SpecialFrames/ 引用，指定数值字段均有独立 Frame。最终间距校准保存后重载，PIE 六组检查 passed，六页按钮点击、30占位节点、缩放边界与菜单生命周期正常；1695×900/1280×720离屏图和实际PIE截图已复核。报告 Saved/SkillPages/assets.json、pie.json；截图 pie-page-1.png。LFS属性与文本diff检查通过。
- 本轮只改展示布局，未改运行时技能规则。前一轮三项 Automation 未重复运行；真实鼠标硬件命中/拖动、联机、打包及真实升级仍未验证。离屏布局以 Canvas slot 与截图检查，无像素缓存几何断言；日志仍有既有引擎启动/服务器通信信息。未提交或推送 Git。配置与素材说明见 ServiceUI 最新“技能页分区背景与数值框”条目。

## 底部经验条与头像等级框（2026-11-24）

- 底部经验条恢复 800×14 设计尺寸，清空并隐藏全部摘要文字，只保留进度填充；头像下增加居中的 50×40 等级小框，复用技能按键 `fg4_slotTooltip1` Brush。等级观察 PlayerState，不复制升级计算。布局配置见 [ProgressionAndGold](ProgressionAndGold.md)。
- UE 5.8.2 UmbraEditor Win64 Development 构建成功；通过编辑器保存三项 HUD Blueprint 与新增等级框，配置命令 0 错误。LFS 规则确认新资产使用 lfs。
- 渲染 PIE 数值检查通过：初始等级 1/进度 0，授予 145 XP 后等级 2/进度 0.3，经验摘要为空且 Collapsed。截图确认等级框与细经验条完整可见，外层自动底部居中，避免新框出屏。证据 `Saved/ProgressionHUD/{configuration.json,pie.json}` 与 `Saved/ProgressionHUDPIE.log`。
- 前两次检查完成后，自动退出编辑器触发 PythonScriptPlugin/python311 访问违规；测试收尾改为先结束 PIE、保留编辑器打开。此项不代表退出崩溃根因已修复。多人、打包、各分辨率和最大等级排版未验证；本次没有重新运行金币全流程测试。

## 2026-11-24 锻造词缀前后对比、空槽与装备页贴合

- WBP_WeaponUpgrade 精铸/回火页新增 Classic RPG UI info_window_2 背景及独立滚动词缀列表；WBP_ForgeAffixRow 提供可编辑行布局和颜色。接入真实背包选中武器的现有 TooltipDataBuilder 词缀，复用 DisplayCategory 兼容旧原型武器。ShowAffixComparison 接受带物品 GUID 的预览/结果，支持提升、降低、不变、新增、移除、替换、待预览；清空/换物品清除旧结果。未实现加工事务或消费，操作按钮仍禁用。
- 物品未选择时背景保留、稀有度边框及图标隐藏；选中后使用真实物品素材。右侧仍是原 WBP_Equipment 类，仅锻造实例根布局高度适配578区域，宽度与426/1300缩放不变，人物预览保留原1500高度。原装备页、库存槽、商店来源资产 SHA256 核对不变。
- 本轮验证：UE5.8.2 UmbraEditor Win64 Development 完整构建成功；资产经编辑器编译/保存后重载；smoke_forge_affixes.py 最终28项PIE检查通过，包括4条真实词缀逐值匹配、无效/过期GUID拒绝、两页独立结果、空槽清理、属性抽屉及关闭释放预览。最终空槽、真实词缀、精铸预览、回火结果四张PIE截图已检查；后两张使用明确标记的显示测试数据，未写入物品。报告 Saved/ForgeAffixes/pie.json；迁移来源报告 migration.json。新资产 LFS 属性及文本 diff 检查通过。
- 验证限制：测试通过真实UI的选择/点击委托及显示接口执行，未测试硬件鼠标拖放、手柄、联机或打包；加工规则和事务不在本轮实现范围。贴合验证使用根SizeBox高度、外层比例、原人物高度断言及截图，未声称缓存Geometry提供像素边界证明。日志仍包含既有引擎启动自检及UMG变量映射Ensure；本轮最终保存与Python检查成功，不能视为全日志零错误。期间遇到其他编辑器占用DLL、并行新增HUD作者文件的链接时序问题和一次资产保存锁定，等待其他验证退出并采用FullyLoad/ResetLoaders后构建、保存、重载成功。未提交或推送。

### HUD 布局纠正（2026-11-24）

用户要求保留原比例/对齐，撤回上一轮为等级框增加的 296 高度与中间列 193.33 高度。根/头像列恢复 256，中间列恢复 201.33；等级框 50×32 放在头像 Canvas (103,228)，与下沿重叠，不参与布局尺寸。外层恢复原 1332×256 占位对应的底部中心锚点与 (-666,-260) 偏移。经验条仍为 14 高、无文字。

构建及编辑器保存成功，PIE 初始等级 1/进度 0、升级后等级 2/进度 0.3 通过。已目视检查 `Saved/Screenshots/WindowsEditor/ScreenShot00115.png`：中间与右侧属性栏上下对齐，头像底部对齐，等级框重叠下沿。编辑器保留打开。未验证多人、打包及其他分辨率。


## 2026-11-24 技能页紧凑功能布局与边界适配

- 外框铺满背景边界，取消左右空带。保留左分支羊皮纸；顶栏使用simple通用框，六技能栏使用leather/leather_bg，右侧使用商人对话头像框同款tooltip框。等级/技能点小框保留，无稀有度框。
- 删除导航提示、流程说明和待开放介绍段；右侧仅保留实际技能介绍（分支显示简短待配置状态）与升级/解锁按钮。移除右侧等级、图标、名称、效果预览及条件/消耗。对应原生详情绑定改为可选并空值保护；实际升级仍未实现。
- 为避免ScaleBox Fill保留设计尺寸导致裁切，改为根Canvas铺满锚点、ScreenCanvas由FitLayout按实际窗口尺寸/1695×900设计范围设置二维缩放；预览渲染使用同一路径。LayoutReferenceSize可在Class Defaults调整，控件位置仍保存在WBP Designer。旧缩放容器从WidgetTree移出，并清理变量GUID映射。
- 验证：完整UmbraEditor Win64 Development构建成功，编辑器保存并重载；六技能Definition哈希不变，无SpecialFrames引用；字段移除、多种边框、设计边界与根锚点断言通过。最终PIE六组检查passed，1695×900与1280×720离屏图及真实PIE截图检查通过，确认左右外框贴边与右侧完整显示。证据Saved/SkillPages/assets.json、pie.json及PNG。三项角色菜单Automation在本轮通过（PageVisibility、PreviewLifecycle、CharacterMenuComposition）；最终缩放修正后重点复测PIE与渲染，未重复这三项测试。
- 最初保存旧容器时出现变量GUID残留ensure，已增加迁移清理；并行编辑器任务曾造成DLL占用，等其退出后完成构建。未验证鼠标硬件拖动手感、打包或联机；布局数值基于Canvas槽位及截图，未将离屏零缓存几何用作证据。未提交或推送Git。

## 金币与普通物品拾取声音分离（2026-11-25）

- 金币 GoldPickup 改用 LeMudCrab / Money Pickup（CC0）公开 HQ OGG，0.2155 秒真实硬币碰撞录音；来源及原下载哈希见 [GoldPickupAudioSource](GoldPickupAudioSource.json)。仅该事件引用新声音。普通材料/装备 PickupSuccess 从 Loot/Pickup 改为既有 UI/put_item。旧合成金币文件保留，未覆盖或删除用户资产。
- 经 UE5.8.2 导入和保存；重新加载已保存音频库并断言金币录音未绑定其他事件。LFS 与相关文本 diff 检查通过。没有修改运行时代码，未重新编译 C++。
- 实际渲染单人 PIE 通过：材料 NativeV1.EquipParamGoods_10167 数量0→1，PickupSuccess 派发 put_item；怪物掉落金币7自动入包，GoldPickup 派发 SW_MoneyPickup。证据 `Saved/GoldAudio/pie.json`、`Saved/GoldAudio/pie.log`、`Saved/GoldAudio/configuration.json`。测试临时夹具不保存地图；编辑器保留打开。未验证多人、打包或主观混音。
- 金币重导脚本复用新配置，避免退回旧合成音效。

## 2026-11-25 锻造紧凑字体、角色身份与四行词缀

- 右侧人物展示使用锻造独立的 info_window_2 框，保留原装备类、人物比例及槽位功能。新增 WBP_ForgeHeroInfo，复用角色头像 Brush、UUmbraHeroInfo 真实姓名/职业/等级/经验绑定；长名称由 ScaleBox 只缩小适配。原 WBP_Equipment 和 WBP_HeroInfo 迁移前后 SHA256 一致。
- 左右文字及按钮缩小，背包分类按钮同步缩为96×32。词缀比较改为四列固定48高行，四行总高192，可用高度206，隐藏滚动条；材料消耗四槽隐藏稀有度框。库存底框改为 Fantasy GUI 4 fg4_borders_tooltip，金币、背包和容量文字留足边距并裁剪/省略。
- 验证：UE5.8.2 UmbraEditor Win64 Development 完整构建成功；最终通过 Python 编辑器 commandlet 保存，汇总0错误、2条既有Python字段同名警告。重新打开编辑器后 smoke_forge_compact.py 的46项PIE检查全部通过，包含真实姓名/职业/等级/经验、长名称容器、分类按钮尺寸、两页8个材料边框、4条真实词缀值、4行结果滚动距离为0、页面切换/属性抽屉及关闭释放。资产检查验证头像Brush一致、192≤206、底栏文字矩形全部在框内；最终截图已复核。证据 Saved/ForgeCompact/assets.json、pie.json、02-current-affixes.png、03-masterwork-preview.png。预览结果示例仍是显示测试数据，未写入装备。
- 保存期间另一个金币音效验证编辑器锁定资产，发生一次保存失败；其验证报告通过并结束PIE后，正常关闭遗留窗口释放锁，未强制结束进程，之后commandlet保存与重载成功。初次创建的依赖编译曾出现UMG GUID Ensure，最终保存入口已在依赖编译前登记新控件GUID；最终重载验证通过，仍不宣称整个工程启动日志零错误。
- 新资产LFS属性与文本diff检查通过。未验证手柄、硬件鼠标命中、联机或打包；未新增精铸/回火规则和扣料事务。可调布局、字号及入口说明见 ServiceUI“锻造紧凑布局与角色身份”。未提交或推送。

### 金币拾取选定 G2（2026-11-25）

用户选择 ralph.whitehead / Coin Bag Pickup Drop.wav，已导入 `/Game/Asset/DownloadedAudio/Freesound/RalphWhitehead/SW_CoinBagPickupDrop`，完整1.5357秒，GoldPickup音量0.7、pitch0.97..1.03。普通材料/装备PickupSuccess保留put_item。CC0公开HQ OGG、MP3试听及哈希已归档；旧LeMudCrab原件/资产与历史来源保留。

UE5.8.2导入保存成功，LFS及文本空白检查通过，无C++修改、不需重新编译。实际PIE日志确认材料PickupSuccess播放put_item、金币GoldPickup播放G2；测试脚本修正金币在靠近步骤前已自动收集的正常竞态，最终结果见Saved/GoldAudio/pie.json。未验证多人、打包与主观混音。

- G2最终渲染PIE通过：材料10165数量0→1，金币7自动入包，日志两种拾取事件分别使用put_item/G2；报告Saved/GoldAudio/pie.json result=passed。

### 技能页三栏与战斗栏边框（2026-11-25）

- M2 技能专精布局已落地：顶部技能名/等级占位/技能点，左侧真实学派与装备来源，视图工具移至羊皮纸右下，节点采用普通暗铜框及圆/菱/锁标层级，右侧恢复详情头部与消耗占位，底部仍无名称。六个 Definition SHA-256 未变；真实升级/伤害富文本未实施。UE5.8.2 完整构建及最终 `Saved/SkillSpecialization/assets.json`、`pie.json` 均通过；三分辨率等比缩放、六技能、30节点、装备来源/卸装回退、重置和菜单生命周期通过。最终日志无本脚本 Python 异常或 UMG Ensure，已检查实际 PIE 火焰页面。古籍符文阵未选定、六边形资源未引入；扩展节点用现有方框锁标占位。未验证打包、联机、硬件鼠标与实际升级。详见 [ServiceUI](ServiceUI.md) 的 M2 段落。

- 学派旗帜后续更新：现使用用户提供的单一透明母版、1024×1024布料遮罩和 UI 换色材质。`WBP_SchoolBanner` 叠加项目现有六种图标，`DA_SchoolBannerStyles` 集中配置配色、纹章和位置。技能选择/装备事件驱动，未附魔恢复原图，未修改战斗规则。UE5.8.2 完整构建、资源保存与真实 PIE 均通过；六学派同步刷新、六技能与已有 HUD 判定一致、卸装回退、MID复用和菜单生命周期已验证。遮罩 Alpha/遮罩外颜色不变检查通过；未验证打包、联机、硬件鼠标。资源、文件及配置详情见 [SchoolBanners](SchoolBanners.md)，证据 `Saved/SchoolBannerDynamic/assets.json`、`pie.json`、`mask_checks.json` 和 `pie_*.png`。

- 按用户草图将 WBP_SkillTree 改为左侧技能点/视图控制、中间独立分支页及六技能入口、右侧介绍/升级按钮。上下使用 info_window_2，左右复用原详情 tooltip 框；节点使用战斗栏金色 fg4_slotYellow，等级采用实际 WBP_SkillSlot 键位框 fg4_slotTooltip1。移除技能名称文字，正文采用角色面板同字体并换算为24号设计值，文字等比缩放。
- 当前验证：UE5.8.2 UmbraEditor Win64 Development 完整构建通过；WBP 编辑器编译、保存、重载通过，素材/控件分组/42节点断言通过，六个 Definition 哈希不变。最终 Saved/SkillColumns/assets.json、pie.json 均 passed。PIE 覆盖六技能切页与真实说明、30分支占位、缩放/平移边界、重置、禁用升级和角色菜单生命周期；1280×720、1920×1080、1000×1000 的 X/Y 缩放相等且三列铺满宽度断言通过。1695×900及1280×720离屏渲染生成，已查看1280截图及实际PIE截图。
- 初次保存受另一个金币音效测试编辑器占用而失败；用户授权关闭该实例后重新保存成功。最终PIE正常退出。资产LFS属性与相关文本diff检查通过。未重复运行既有三项Automation；未验证真实硬件鼠标命中/手柄、打包、联机或真实升级效果。具体分支和变体仍仅占位，未提交或推送。可编辑边界和入口见 ServiceUI“三栏技能布局”。
- 日志复核：启动阶段仍出现此前素材检查日志中同样存在的 UnifiedErrorTest / LogAutomationTest Condition failed 输出，以及旧 Paragon 输入轴警告；不将本次 PIE 通过解释为整个项目日志无错误。本次技能脚本无异常，最终报告 passed。

### 2026-11-25 锻造属性背景与 Idle 切换修复

- 已通过 UE Editor 保存 WBP_WeaponUpgrade：属性抽屉增加独立不透明背景，info_window_2 保留上层边框；Designer 可调颜色、边距。
- 已复现关闭角色菜单后锻造预览被共享 RT 占用检查拒绝；装备页关闭时改为释放预览 Actor，重新打开按原 BP/Idle 配置创建。
- 本轮验证：UE 5.8.2 UmbraEditor Win64 Development 构建成功；修复前 PIE 报告 forge_active=false、closed_character_retains_preview=true；修复后 PIE 往返角色菜单/锻造/角色菜单通过15项检查，动画播放时间与头骨骼姿态持续变化，关闭后预览释放；实心背景截图人工核对通过。证据 Saved/ForgeIdleFix/before.json、fixed.json、attributes-idle-fixed.png。
- 未验证：打包程序、多人/分屏；未运行完整 Automation 测试集。源码构建仍有现有引擎 API 弃用和工具链版本警告。

## 2026-11-25 六元素正常掉落与预算组试点

已通过现役 NativeAccessoriesV1/DA_Loot_Prototype 接入六元素火把/混合直剑及防具A/抗性候选，类别32/48/10/10、类型组权重和足额生成规则保留；副手六元素由可装备武器提供，既有不可装备盾牌未冒充完成。新实例持久化SchoolBudgetGroup，旧FireA使用显式身份映射；旧References保留供迁移双算。实际PIE发现并修复Tooltip仍拒绝新模式副手武器的旧校验。完整来源、六槽×六元素可达性、品质/等级分层与代码资产清单见[SchoolDropPilot](SchoolDropPilot.md)。

固定6000次正常表抽样，来源等级1/10各3000次；权重0.45初测过高，最终0.34得到手293/724=40.47%、胸284/719=39.50%、合计577/1443=39.99%，生成失败0。实际地图敌人等级1对应分层296/719=41.17%；10级为档位边界扩展验证。六槽均抽到六元素来源。保存的6000件旧实例逐件载荷不变、学派翻转/丢失均0；新批次同实例双算1158件旧表缺参考而新表可解析、1件两边可解析但翻转，不能将其误报为旧实例翻转。

验证：UE5.8.2 UmbraEditor Win64 Development完整构建成功，Rider项目刷新成功；最终运行时Automation 5/5 Success，0测试警告/错误（SchoolBudgets、SchoolSelection、SchoolDropAudit、DesignAcceptance、LevelDamageSnapshot）。之后只新增编辑器只读诊断接口并重新完整构建、运行PIE，未重复这5项运行时测试。Saved/SchoolDrops/AfterAutomation、Build.log为证据。

最终渲染PIE passed：128次真实敌人克隆死亡，使用正常表且无强制模板/词缀，取得无学派、抗性兜底、A防具及毒素武器；拾取/装备/卸装/重装载荷一致，真实Tooltip字体和元素色与技能栏匹配，职业边框保留，真实副手装备成功。现役斩切波生命差值36.555664；另以仅内存配置的90本体+35附魔验证实际投射物，在途卸装快照不变、下一次施放无附魔，第一发实际扣血125。证据Saved/SchoolDrops/pie.json与SchoolDropsPIE.log；已查看本轮渲染截图。测试用角色升级、散落半径400、停止目标AI，不冒充长期自然游玩统计。

UE回读六个现役技能均未开启UseLevelDamage且附魔公式表为空；四伤害技能的六元素专属机制/VFX仍为“装备可掉落、栏位可解析、技能变异待制作”，护盾/战意保留辅助定位。没有保存临时技能公式。未验证多人、打包、硬件交互、所有中间等级和长期平衡；未实现生产非武器盾牌。构建/启动仍有既有弃用、工具链及编辑器日志警告，不声称全日志无错误。所有新增uasset确认LFS；未提交或推送。

## 2026-11-25 正式初始数值 V1

已按附件和用户最终具名技能映射建立四张真实 CurveTable、34 项词缀定义、共享六档／稀有度／部位概率配置、432 个主副手模板、普通／精英／Boss 掉落入口及新防御规则。接入角色经验成长、主属性加点、技能点解锁／升级、最终 AD/AP 面板和技能整次总量分摊。此正式配置替代此前试点掉率、学派选择比较和 40% 目标调参，不复用旧统计作为当前结果。配置入口与补充值见 [BalanceV1](BalanceV1.md)。

最终 UE5.8.2 完整构建成功；Automation 3/3 Success（Balance.V1、SchoolBudgets、LevelDamageSnapshot），1000 次固定种子正常掉落表抽样得到 104 件装备、0 生成失败，实例序列化值不变；升级／加点及 30 级总奖励通过。渲染 PIE passed：正常敌人死亡 22 次获得一件带 T1 生命词缀的魔法防具，拾取穿戴成功；120 经验升级到 2，发点、技能解锁成功；斩切波 AD=10，实际生命差值 44（30+1.4×10）。报告位于 Saved/BalanceV1。

未验证联机、打包、完整技能等级矩阵、人工加点 UI 点击和跨会话存档；技能机制分支和压制触发条件未设计，保留待办。引擎／历史资源警告仍存在，不宣称全日志无警告。未提交或推送。

### 2026-11-25：背包分类、整理与商店图标按钮

- 已实现全容量分类网格、分类物品价值降序、金币优先的价值整理、金币优先的类型分组（装备→武器→饰品→材料→其他，同类价值降序）。排序保留服务器物品索引、GUID 和数量；各视图保留自身显示顺序，不写入存档。
- 角色/锻造接入整理与按类型文字按钮，商店两侧改为六分类 + 两排序图标按钮。隐藏占用格禁止拖放；分类刷新防止 UMG 同步回调重入和 tooltip 中途刷新。
- 已验证：UmbraEditor Win64 Development 全量目标构建通过；UE 资产保存 0 error、2 个既有 Python 命名 warning；真实 PIE 55 项检查通过，覆盖角色及商店玩家背包的按钮委托、六分类及刷新、完整容量/唯一格坐标、价值/类型排序、金币优先、隐藏占用格禁用、切换恢复、存储索引/GUID/数量不变，及商人预览独立筛选、恢复和排序。
- 证据：`Saved/CharacterInventory/sorting-build.log`、`sorting-save.log`、`sorting-pie.json`；复现脚本 `Scripts/refine_inventory_sorting.py`、`Scripts/smoke_inventory_sorting.py`。
- 未验证：多人客户端、打包版本、全分辨率矩阵、鼠标实际拖放回归、锻造页面本次 PIE；商人仍为既有预览数据，不代表完整交易/商人库存系统已完成。

### 2026-11-25：商店实际议价交易

- `UUmbraTradeMenu` + `UUmbraTradeDragOperation` 接入原商店：双方拖物品至各自议价区、拖回/双击撤回、天平补足差额金币、确认等价交换；沿用图标分类与排序按钮，新增交易状态说明及真实报价总额、库存金币。
- `UUmbraTradeRules` 负责服务器估值与双库存原子提交，PlayerController RPC 校验商人距离、玩家状态、GUID/数量/Revision。价格取现有物品价值，堆叠按数量计价；容量失败、过期及非法报价不扣款。生成物品不重掷。
- `BP_GideonMerchant.InitialStock` 已保存：5 把不同类型武器、5 件装备、5 个遗物、10,000 金币、19 种锻造石各 20。关卡内重开商店保留实际库存，重启关卡重新初始化；未新增存档或定时补货。
- 已验证：UE5.8 UmbraEditor Win64 Development 构建成功（`trade-build-final.log`）；UE 资产配置保存 0 errors、3 warnings（两个既有 Python 命名重复及 Gideon 源资源旧 Rig 类警告）；`Umbra.Trade.AtomicBarter` 自动化通过/0 errors，覆盖金币守恒、双向买卖、重复请求、背包满原子拒绝、少付/负数/重复行/金币不足。
- 真实 PIE 37 项检查通过（`Saved/CharacterInventory/trade-pie.json`）：初始各类数量、跨边拒绝、原生拖放操作添加/撤回、报价不扣库存、金币补差、确认买入/卖回、完整实例及 GUID 保留、部分石头堆叠结算、关闭取消、重开不补货不重掷、商人并发修改导致报价过期且玩家不扣款。截图 `16-trade-balanced-buy.png`、`17-merchant-stock.png` 已查看。
- 未验证：真实鼠标拖动手势（PIE 调用的是同一原生 DragDropOperation Begin/Drop 路径）、独立多人客户端/专用服务器、打包版本、全分辨率。部分堆叠结算接口已验证，UI 拖动默认整堆，未新增数量选择弹窗。
- 复现：`Scripts/configure_trade.py` 配置/保存；`Scripts/smoke_trade.py` PIE；库存清单 `Saved/CharacterInventory/trade-catalog.json`；自动化结果 `Saved/CharacterInventory/TradeAutomation/index.json`。行为及配置约定见 `Docs/CharacterInventoryRevision.md` 的议价交易章节。

### 2026-11-25：商店无中间提示文字与交易结果音效

- 中间 TradeStatus 在资产及运行时清空并隐藏。平衡成功复用 GoldPickup（SW_CoinBagPickupDrop），失败复用 OperationFailed（UIFailed）；确认交易成功复用 PickupSuccess（put_item），本地校验失败或服务器拒绝复用 OperationFailed。仅实际交易提交的回包播放结果音，打开商店/刷新库存保持静默。
- 已验证：UmbraEditor Win64 Development 构建通过；UE 资产保存 0 errors、2 个既有 Python 命名 warnings；带音频 PIE 13 项状态/隐藏检查通过，日志分段确认两次平衡成功各一次 GoldPickup、平衡失败和两种确认失败各一次 OperationFailed、确认成功一次 PickupSuccess，打开与结束阶段无误播。已查看无中间文字截图 `Saved/CharacterInventory/18-trade-no-message.png`。
- 证据：`trade-audio-build.log`、`trade-feedback-save.log`、`trade-feedback-pie.json`、`trade-feedback-audio.json`（均在 Saved/CharacterInventory）；复现脚本 `Scripts/refine_trade_feedback.py`、`Scripts/smoke_trade_feedback.py`。
- 未验证：人工听感、独立多人客户端和打包版本。本次核验实际音频分发事件与音源路径，不以日志代替人工试听。

### 2026-11-25 六技能开局可用与学派验证装备

按用户要求恢复六技能初始 1 级，初始技能点保留用于后续升级，正式解锁流程延后。开局保留原剑／锤，新增 22 件独立验证装备：六元素混合直剑、六元素 A 防具、六元素抗性胸甲、四槽无学派对照；所有验证件等级 1、无属性门槛，A／抗性使用正式 T3 区间。原正常掉落表未改动。生成模板在初始化背包时复用 Generate→AddInstance，只发放一次。

完整构建成功，Umbra.Inventory.InitialTestItems 1/1 Success、0 warnings/errors。实际 PIE 检查 22 件入包及 28 次穿脱、六元素解析与 Tooltip 一致、实例不重掷、六技能栏未锁定。无需学习的一级斩切波 AD=37.2，实际生命差值 82.080078，符合预期 82.08。证据 Saved/StarterPreview；未覆盖六技能逐个完整释放、联机、打包、人工鼠标操作。配置位置、再生成命令和验证范围见 [StarterPreview](StarterPreview.md)。

## 金币掉落动画与落地音（2026-11-26）

- GoldPickup Mesh新增90cm弹起、旋转归位和轻弹，0.55秒结束；独立GoldLand空间音在首次落地时播放已有CC0短金币提示声，G2继续仅用于入包。参数来源与音源见ProgressionAndGold.md，作者许可和原始哈希沿用LeMudCrabMoneyPickupSource.json。
- 完整UmbraEditor Win64 Development构建成功，UE保存中央音频库成功。首次PIE发现切换Tick间隔后的累计计时提前，已改用世界时间减出生时间并重新编译复测。最终单人PIE passed：空中底部高度74.12cm，2秒落地底部偏差0，4.50秒未到账，5.50秒背包+7且Actor消失。GoldLand与GoldPickup各一次，日志确认分别播放MoneyPickup与G2。报告Saved/GoldDrop/pie.json，日志Saved/GoldDropAnimationPIE.log，空中/落地截图00130/00131。
- 未验证多人迟加入、网络延迟、坡面、打包及混音主观试听；未重跑全部自动化。没有修改金币堆尺寸或HUD。

## 金币堆尺寸放大（2026-11-26）

- DA_Gold完整LOD0模型宽度从14cm增至50cm，等比放大约3.57倍；最低点偏移随尺寸调整。配置与重新导入脚本同步，保留5秒自动收取、G2金币专用音效及现有UI。
- UE5.8.2保存资产成功；单人PIE通过，无遮挡截图ScreenShot00127.png已检查，角色右侧可见完整金色堆叠轮廓。测试中临时将金币移离尸体以审查尺寸，不改变正式掉落位置规则。距离328.69cm，2.00秒存在，4.51秒未到账，5.50秒背包+7且Actor消失；包围盒底部偏差约0。报告Saved/GoldDrop/pie.json。
- 本次没有C++修改，未重新编译；未验证多人、打包及不同分辨率。仅调整地面模型尺寸，不更改背包图标。

## 完整金币堆与5秒自动收取（2026-11-25）

- 用户确认5秒：GoldPickup新增Config/Blueprint默认AutoCollectDelay=5，保留0.6秒出生保护与180cm近距离拾取。超过5秒对奖励接收者执行远程收取，不受距离/遮挡限制；无归属仅单人回退，存活校验与原入包事务保留，失败不销毁。敌人生成金币时传入奖励PlayerState。
- DA_Gold切换Tevy完整LOD0，保留14cm宽度，枢轴按包围盒居中/最低点补偿；落点按地面法线旋转，沿法线抬高0.5cm。原LOD1与图标保留，G2音效继续复用。配置与验证脚本configure_gold_drop.py / smoke_gold_drop.py。
- UE5.8.2 UmbraEditor Win64 Development完整构建成功；编辑器配置成功。渲染单人PIE通过：距离559.66cm，2.00秒金币存在且金额未到账，4.51秒仍未到账，5.52秒金额+7且地面Actor消失；加载的模型为LOD0，模型底部与Actor落点高度差约0（Actor另有0.5cm离地）。报告Saved/GoldDrop/pie.json，配置Saved/GoldDrop/configuration.json，日志Saved/GoldDropPIE.log，截图ScreenShot00122.png。
- 本次未验证多人归属、坡面实际渲染、满包延迟重试、死亡后恢复、打包；未重跑原全部金币/经验自动化测试。截图只能确认游戏距离的显示，未作模型细节近景审查。

### 2026-11-25 次要属性恢复正式池与开局样品

正式 V1 池恢复11项次要属性，总数45；点数1～6、百分比1%～6%，无等级放大，六档暂共用原型区间。归类、权重与生成入口见 [SecondaryStats](SecondaryStats.md#2026-11-25-正式池恢复)。完整再生成脚本同步引用共享作者函数，防止再次覆盖遗漏。开局新增11件对应单属性头部样品，验证包33件，含原剑锤共35件。词缀数值不再附加T1～T6，内部梯度和保存载荷不变。

本轮完整构建成功；自动化3/3通过（SecondaryGameplay、SecondaryAffixes、InitialTestItems），正式副本生成与GAS加算/卸装恢复通过。PIE验证33件、39次穿脱、11件新增样品无学派、词缀无梯度字样、六技能可用、实例不重掷，斩切波实际82.080078与预期82.08一致。报告Saved/SecondaryBalance及StarterPreview。未验证联机、打包、人工鼠标操作；幸运仍仅事件。未提交或推送。

### 2026-11-25 主属性退出随机词缀池

通过 UE 从正式 V1、GeneratedEquipment V1/V2 与遗物共9个池移除力量／敏捷／智力／信仰候选；正式池45→41项。关联生成Profile版本递增，保留旧定义和已保存实例载荷。同步完整V1生成、次要属性补齐和随机装备导入脚本，避免重建重新加入。角色属性点、补正曲线、固定属性不改；开局33件验证包不受影响。

验证：UE保存并逐池回读无Primary候选；Balance.V1及SecondaryAffixes均Success，1000次正常表抽样104件、0生成失败，11项次要属性仍可生成。实际PIE passed：33件样品、39次穿脱、六技能栏可用，斩切波82.080078。本轮仅配置／脚本更新，无C++修改，未重新编译；未验证联机或打包。证据Saved/RemovePrimaryAffixes、Saved/RemovePrimaryAffixesPIE.log与Saved/StarterPreview/pie.json。复现入口Scripts/remove_primary_affixes.py。
`n### 技能专精等级显示（2026-11-26）`n顶部显示技能名 · 当前学派，移除顶部等级占位；主技能和底部六技能小框读取 GAS Spec.Level，右侧显示 x / 5。切换技能、升级后由现有刷新逻辑同步。验证：已核对控件名与 GAS 来源；尚未完成编译及 PIE（构建入口等待已有构建）。待验证：切换六技能、升级、切换武器学派后检查标题和全部等级。

补充验证：UmbraEditor Win64 Development 编译成功；真实 PIE 火焰技能页截图 Saved/SkillSpecialization/actual_skill_levels.png，确认标题、主节点及六个小框等级 1、右侧 1 / 5。未验证升级后刷新及全部学派切换。

### 2026-11-26 分类型伤害漂字

已替换“混合伤害合成一个数字并取占优侧颜色”的显示路径：物理三类型汇总一条，六元素各自一条；TypedDamageExecution记录最终分量，仍只有一次IncomingDamage，Notification在护盾结算后按比分配显示额，一次批量RPC发送整组，共用暴击状态。元素色复用SchoolStyle；同组保持间距并共用平行轨迹，现役WBP_DamageNumber.ComponentSpacing=96。实际伤害、命中事件与音效不增加次数。

完整构建成功，自动化4/4 Success（TypedChannels、DamageNumberParts、DamageNumberLogic、SecondaryGameplay）。最终真实PIE七用例通过：六元素分别90物理+35元素、生命差125、两个真实WBP文本和颜色正确；纯物理只有90。截图00125已查看，间距清晰。试验数值仅内存生效，唯一保存的表现资产为WBP_DamageNumber。详见[DamageNumbers](DamageNumbers.md#2026-11-26-同次命中分类型显示)。未验证独立多人／服务器、打包、极高命中频率及全分辨率；未提交或推送。

### 六技能配置与统一来源（2026-11-26）

已通过匹配 UE 编辑器读取 PlayerState 六个实际技能定义，报告 [SkillAssetAudit.json](SkillAssetAudit.json)，人工入口见 [SkillConfiguration.md](SkillConfiguration.md)。保留现有技能/曲线资产及战斗参数；熔岩运行时与预览共用 ResolveLava，预览区分来源、保留同元素独立阶段并显示武器补正，等级变化刷新描述。雷电 UI 调色读取旗帜样式的 EmblemColor。

验证：UmbraEditor Win64 Development 构建成功；Umbra.UI.SkillDescription.SourceEndpoints、Umbra.Skills.LevelDamageSnapshot、Umbra.Skills.PeriodicEnchantment 共 3 项通过（Saved/SkillSourceTests）。PIE 核对结果另附。未进行完整六技能五等级全部学派的实际扣血回归；不声称新增学派防御机制。

PIE 补充：已逐项切换六技能并断言无预览不可用；雷电选中技能图标颜色与旗帜 EmblemColor 比较通过，截图 Saved/SkillSpecialization/lightning_skill_sources.png。技能及成长曲线验证前后哈希一致。未验证所有学派的实际战斗扣血。

### 2026-11-26 NPC 对话表现与铁砧阻挡

NPC 对话时面向玩家并显示无文字气泡；离开对话页恢复原朝向、清除标志。铁砧模型放大 1.5 倍、保持落地，并通过包围盒 Pawn 碰撞与禁止 StepUp 阻止行走穿越。配置和覆盖顺序见 [ServiceInteraction](ServiceInteraction.md#对话朝向与铁砧阻挡2026-11-26)。

本轮验证：UE 5.8.2 UmbraEditor Win64 Development 构建成功；蓝图/地图由匹配编辑器保存，配置报告 `Saved/ServicePresentation/configuration.json` passed；真实 L_Prototype PIE 41 项通过（`Saved/GideonMerchant/pie.json`），包含 Actor 朝向和实际动画脚骨朝向、图标打开/切页/关闭、服务入口回归、铁砧缩放、实际 Walking 输入不能穿过或踏上铁砧。已查看 `03-dialogue.png` 和 `07-anvil-blocking.png`；Git LFS 属性检查通过。未验证多人同步、打包、手柄和所有方向的导航绕行。运行期间另一个构建在非本次文件 UmbraAbilitySystemComponent.cpp 出现 D 未声明错误；本次验证使用此前成功生成的模块，不将其他并行改动计入本次构建结论。

### 2026-11-26 NPC 自然转身

对话进入/退出改为最短路径平滑转身，复用Gideon左右90/180度脚步动作并与放松待机混合。商人默认90度/秒，转身中关闭或重开会完成当前脚步后转向最新目标；结束停用Actor Tick。配置/边界见 [ServiceInteraction](ServiceInteraction.md) 的“NPC 自然转身”节（原包动作不改）。

本轮验证：UE5.8.2 UmbraEditor Win64 Development 完整构建成功；编辑器保存商人BP成功，四个动作同骨骼/非叠加/无通知检查通过；`Saved/ServicePresentation/turn-pie.json` 35项真实PIE检查通过，覆盖左右、大角度、±180边界、无瞬移、回转及关闭重开；`Saved/GideonMerchant/pie.json` 41项服务回归通过，包含最终骨骼朝向、标志生命周期、交易入口及铁砧行走阻挡。已查看转身中间截图 `Saved/ServicePresentation/turn-mid.png`。Git LFS属性检查通过。未验证联机、打包、手柄或各种帧率下的连续视频观感；启动日志仍有项目既有 AutomationTest Condition failed，未宣称日志零错误。


## 2026-11-26 敌人物理韧性与魔法耐受（第一阶段）

已增加按有效直接命中次数扣除的两条、独立破条保持及恢复、死亡停止与返回出生点重置，以及头顶/顶部面板UI接入。控制和异常门控留到第二阶段。UE5.8.2 Win64 Development构建通过，Umbra.Combat.EnemyDefenses自动化通过，真实PIE24项数值/UI检查通过，实际游戏窗口视觉检查通过。多人、打包、全技能及脱战实战未验证；证据和边界见[EnemyDefenses](EnemyDefenses.md#验证)。


## 2026-11-26 双防线并排材质及元素附伤修复

物理本体携带元素附伤现在依据实际正分量分别扣物理韧性/魔法耐受，不再被技能Physical标签漏掉。两条并排紧贴血条，换成Fantasy GUI 4同包材质并移除计数文字。当前验证进行中，结果见[EnemyDefenses](EnemyDefenses.md#并排材质与元素附伤修订验证)。

## 2026-11-26 防线条最终比例修正
将模板运行时 ProgressBar_Padding 四边4清零，修复缩半后只剩细线的问题；头顶每条59×6、顶部每条310×32.5，左右并排紧贴血条，无新增边框与背景。UE构建通过，PIE 62 项通过、无PIE/Python错误；截图与范围见[敌人双防线](EnemyDefenses.md)。
## 2026-11-27 Undead Knight 与 Ultimate Hit Reaction System 导入

- 两包共631个资产导入 `Content/Asset/Undead_Knight`（128）与 `Content/Asset/UltimateHitReactionSystem`（503）；启用 Chooser、MotionWarping，保留包内层级。来源、SHA-256、迁移过程及原包预览软引用修复见 [导入记录](UndeadKnightHitReactionImport.md)。没有接入现有角色或战斗。
- UE5.8.2命令行编辑器重新启动后全部资产加载通过，缺失项目依赖/旧路径/重定向器均0；证据 `Saved/ImportUndeadHit/verification.json`、`verify-final.log`。LFS属性已核对。Manny的14个PoseAsset仍有源动画过期警告。未验证PIE、视觉、布料、动画重定向、Cook/打包，未运行C++构建或完整自动化套件；已有编辑器需保存并重启以加载插件。

## 2026-11-27 Dark Knight - Male and Female 导入

- 使用用户指定 Dark_Knight.rar，经UE5.8.2临时项目迁移至 Content/Asset/DarkKnightMaleFemale/Dark_Knight；男女各52动画，共232资产，保留内部层级。来源哈希、脚本、骨架信息见 [导入记录](DarkKnightMaleFemaleImport.md)。
- 正式项目重新读盘全部加载通过，缺失依赖/旧路径/重定向器均0，232文件LFS核对通过。修复原包男款3个材质实例的16处旧纹理软路径。证据 Saved/ImportDarkKnightMF/verification.json、verify-final.log；仅项目既有Python同名暴露警告。
- 未配置敌人或受击系统，未验证PIE、视觉、布料、重定向、Cook/打包；未运行C++构建或完整自动化测试。

## 2026-11-27 装备负重核验与负重条布局

- 明确仅统计已穿戴十槽（主副手、四防具、四遗物），保留已有权威重量求和与装备事件驱动UI；修复旧起始剑 DA_Item_TestSword 的 Weight=0，按现有单手剑配置补为4。真实生成装备/遗物继续使用各自Definition重量，背包装备不计入。
- WBP_Equipment 已通过UE保存为左右200/中间500设计单位，进度条本身居中；图标右对齐、数字左对齐，距条两端各16，保留圆角与底部留白。来源、覆盖顺序和脚本见 [CharacterInventoryRevision](CharacterInventoryRevision.md#2026-11-27-已穿戴负重与进度条中心对齐)。
- 已验证：匹配UE5.8.2的UmbraEditor Win64 Development构建成功（本任务调用时目标已最新）；最终真实PIE脚本164项检查通过，十槽总重20.2/45，四个同定义遗物分别贡献0.3，逐件穿脱均同步到数字/条，背包保留装备而卸下后0/45，重开保持正确。已人工查看最终截图，检查进度条中心和两侧间距；LFS属性及定向diff空白检查通过。
- 证据：Saved/EquipmentLoad/build.log、final-pie.log、pie.json、equipped.png；资产审计audit.json。初次脚本误用不支持生成模板的AddItem给予遗物，改用真实掉落拾取后通过；Python缓存几何返回零，最终改为明确布局属性检查并配合实际截图，不把零几何当作居中证据。启动日志仍有既有Condition failed及第三方/引擎警告。
- 未验证：多人复制、多分辨率、Cook/打包、全套Umbra自动化，本轮未单独复测超重上限和力量变化。未提交或推送；保留其他任务的既有修改。

## 2026-11-27 ParagonMinions 清理

- 按用户批准清单备份并删除 2,054 项（4,811,131,366 字节），保留现有敌人及 52 项依赖，路径不变。2,054 份备份均完成 SHA-256 校验，保留于 Saved/ParagonMinionsCleanup/Backup。范围与恢复证据见 [ParagonMinionsCleanup](ParagonMinionsCleanup.md)。
- 已验证：UmbraEditor Win64 Development 构建成功；新 UE5.8.2 进程引用扫描无缺失 ParagonMinions 引用、保留资产全部加载；L_Prototype 渲染 PIE 检测到 7 个敌人，攻击/受击/死亡蒙太奇启动成功并正常 EndPIE。最终证据 Saved/ParagonMinionsCleanup/verification.json、final-summary.json。
- 早期强制删除发生崩溃，最终通过具有外部引用检查的 UE 普通删除流程完成。为构建辅助工具修复一处现有编辑器循环变量类型推导问题。保留备份，不提交/推送；未验证声音输出、人工逐帧外观、完整自动化、多人和 Cook。验证日志含既有启动、输入轴、导航及 Gideon 旧 Rig 警告，不能称日志无错误。

## 2026-11-27 — Dark Knight 男角色恢复原型

- 新增 `BP_Enemy_DarkKnight`、Recovery Profile、ABP、六段派生控制动画、攻击/受伤/死亡 Montage 和独立 `L_DarkKnightRecovery` 测试地图。
- C++ 控制阶段支持击退、倒地、实际着地后恢复、冰冻暂停、终止死亡；熔岩及落岩击飞接入 opt-in 流程，旧敌人不配置 Profile 时保留原响应。
- 本次完整 UmbraEditor Development 构建通过；渲染 PIE 恢复回归 21 项断言通过；现有 EnemyDefenses / ElementalStatuses 自动化 2/2 通过。21 个资源无缺失引用/redirector，LFS 已检查。
- 未验证多人延迟/重连、女角色、复杂斜坡/台阶、全部装备/布料组合；当前是单方向恢复动作。尚未替换原关卡敌人。
- 参数、资源来源、脚本与详细证据见 [DarkKnightEnemyRecovery](DarkKnightEnemyRecovery.md)。

## 2026-11-27 RPG 主属性加点与99点初始预算

- 角色菜单主属性区域已保存 PrimaryPointsRow / PrimaryPointsText；四项独立 AllocateButton，每次点击消费1点。余额与所有按钮监听 Progression 更新，余额为0禁用，升级奖励恢复。初始四项 GAS 属性实测10/10/10/10，主属性点99、技能点99。参数源与覆盖顺序见 BalanceV1.md 的同日记录。
- 已验证：UE5.8.2 UmbraEditor Win64 Development 完整构建及最终增量构建通过；编辑器编译保存 WBP_PrimaryAttribute / WBP_StatEntry，LFS规则确认；渲染 PIE 脚本16项检查全部通过，覆盖初值、四按钮 OnClicked 绑定、扣点/显示、超额拒绝、耗尽禁用、升级恢复、技能页余额和学习消费。截图已检查，无文字重叠或截断。证据 Saved/PrimaryAllocation/pie.json、initial.png、Saved/Logs/PrimaryPIE.log。
- Output Log 已检查：启动阶段存在无上下文的 LogAutomationTest Condition failed、第三方 Greystone 旧输入轴警告与动画除零警告等；不将此次日志描述为零警告/零错误，这些未在本次加点任务中修复。
- 未验证：真实鼠标坐标点击、多人复制、打包和跨会话保存；未运行全部 Umbra.*。PIE按钮验证通过广播实际按钮 OnClicked，非物理鼠标操作。未提交或推送，保留工作区原有修改。
- 成长回归 Umbra.Balance.V1：1/1 Success、0失败、0测试警告（Saved/Automation/PrimaryAllocation/index.json）；已验证初始99技能点、升级奖励、主属性消费与满级累计预算。
- 补充最终战斗验收：7 项 PIE 断言通过，覆盖 GAS 普攻伤害、控制打断、起身后恢复攻击及空中死亡落地；本功能合计 28 项 PIE 断言通过。最终 Montage 唯一槽位及默认分段已修复，最终完整构建通过。


## 2026-11-27 现有武器接通主属性补正

- 完成42份缺失配置：V1十份、V2二十份、学派十二份，集中读取 DA_WeaponScaling 的等级系数和现有 CT_AttributeScaling 四行线性收益；Tooltip评级与战斗评级同步。旧测试剑/锤完整补正保留，徒手不变。评级、公式、生成脚本和参数覆盖顺序见 [WeaponAttributeScaling](WeaponAttributeScaling.md)。
- 匹配UE5.8.2编辑器创建/保存全部资产，新DataAsset及修改武器均确认LFS属性。改动仅配置、Python作者源与文档，无C++修改，本轮未进行新的C++构建。
- 渲染PIE全量验证通过：真实保存的42个WeaponProfile分别挂到无额外需求/词缀的临时物品，经真实装备组件处理；Progression依次消耗80点，四属性从10分别升至30。五组属性状态共210组AD/AP与独立公式一致；共426项检查，含副手贡献只应用一次、卸下回到徒手。报告 Saved/WeaponScaling/pie.json；日志 Saved/Logs/WeaponScalingPIE.log。
- 示例（模板基础区间，无物品等级/词缀覆盖）：单手剑AD27.5→32.5；光耀武器AP16.5→19.5；火焰混合剑AD16.5→19.5、AP11→13。分别加四种属性的中间结果亦已记录。
- 未验证多人复制、打包、真实鼠标坐标输入、完整技能伤害/敌人战斗平衡及所有生成物品的词缀组合；本轮没有运行完整Umbra.*。脚本语法检查通过，未提交或推送，保留原有工作区修改。
- 真实背包/菜单PIE亦通过：初始火焰混合剑通过EquipFromInventory装备，四项主属性分别通过WBP实际按钮OnClicked各加20点，余额99→19，装备GUID保持一致；AD40.92→48.36、AP27.28→32.24，与倍率预测一致。面板整数显示48/32已读取核对，截图已检查。报告Saved/WeaponScaling/inventory_pie.json、inventory_after.png。启动日志仍有既有无上下文Condition failed及第三方警告，不宣称全日志零错误。

## 2026-11-27：法环参考的武器补正、软上限与强化收益

已完成：42份乘法补正武器使用 D/C/B/A/S=0.40/0.75/1.10/1.50/1.85；新 CT_WeaponAttributeBenefit 分离物理18/60/80转折与魔法20/50/80转折，99之后收益不再增加。+N使属性增量乘(1+0.04×Min(N,25))，主副手分别读取实例UpgradeLevel。旧加法武器、基础伤害区间和既有物品等级计算保留。配置来源、参考链接与公式见 [WeaponAttributeScaling](WeaponAttributeScaling.md)。

本次验证：
- UE 5.8.2，UmbraEditor Win64 Development完整编译成功（仍有既有弃用/编译器版本警告）。
- 匹配编辑器执行configure_weapon_scaling.py保存42份配置及共享规则/曲线；新uasset已确认Git LFS属性。
- Automation：Umbra.Attributes.MultiplicativeWeaponRules、Umbra.Attributes.WeaponSoftCaps、Umbra.Balance.V1，3/3 Success；Saved/Logs/WeaponSoftCapsTests.log与Saved/WeaponScaling/Automation。
- 渲染PIE：42份生产WeaponProfile，5组实际加点状态，每组+0/+10/+25/+99，共840组AD/AP对照；加上真实升级获得点数后的60/80/99/109检查、主+0副+25、卸装还原，总1703项检查通过。Saved/WeaponScaling/pie.json及Saved/Logs/WeaponSoftCapsPIE.log。
- 无词缀/需求的火焰混合剑测试实例：四属性10、+0，AD17.6223/AP12.8421；四属性30、+0，AD24.3623/AP18；四属性30、+25，AD33.7245/AP26。力量99与109（其余30）在+0均AD30.4168，+25均AD45.8337，证实99后封顶。测试实例使用真实装备/GAS链，不保存到库存资产。
- 真实初始背包火焰剑通过角色菜单四属性各点击20次：AD43.7032→60.4184、AP31.8484→44.6400，主属性10→30，剩余19点，实例GUID未变；WBP数值断言与截图核对通过。Saved/WeaponScaling/inventory_pie.json、inventory_after.png及Saved/Logs/WeaponSoftCapsInventoryPIE.log。

验证边界：强化通过仅编辑器可用的测试入口创建不同UpgradeLevel的真实装备实例；未实现、未验证铁砧按钮/材料扣除/交易流程，未测试多人网络强化或完整存档往返。Tooltip字母仍为基础评级。第二轮PIE脚本结果passed，进程退出码为1，日志仍有启动阶段既有LogAutomationTest Condition failed及第三方编辑器服务消息；未声称编辑器全日志零错误。没有提交、推送，也未改动其他正在进行的音效任务。

## 2026-11-27 初始36件学派验证装备与拖放交换

- 初始物品完整替换为技能1~6对应主手/副手/头/胸/手/腿各六学派，共36件；旧赠品不再发放。配置脚本与来源见 [EditorSetup](EditorSetup.md#2026-11-27-初始36件学派验证物品与拖放替换)。首次测试发现胸甲不接受增伤词条，已改用合法的同元素抗性词条；最终36件生成及36种组合全部通过。
- 背包拖到合法已占用装备槽直接替换，旧物回原格，满背包可用；四个遗物装备槽可直接互换或移入空槽，保留GUID、完整属性与GAS句柄。请求继续由服务端校验所有权及修订号。
- 本次 UE5.8 UmbraEditor Win64 Development 完整构建通过；四项 Automation 全通过：Umbra.Inventory.Transfer、Umbra.Inventory.InitialTestItems、Umbra.UI.Inventory.EquipInteraction、Umbra.Equipment.FourRelicSlots。报告：Saved/StarterPreview/Automation/index.json；资产保存：Saved/StarterPreview/assets.json；修改范围 diff --check 和新增 .uasset 的 Git LFS 属性已检查。
- 未验证：多人客户端往返、打包版、六技能各学派完整战斗/VFX表现；不将本次装备/学派解析检查视为全部技能表现验收。日志含既有引擎启动Condition failed、Python命名及Niagara资源警告，非零警告验收。
- 本次带渲染 L_Prototype PIE 通过：初始36件、逐件装备成功、36个部位/学派组合全部解析，最终背包30件+装备6件守恒。证据 Saved/StarterPreview/school_kit_pie.json 与 Saved/StarterPreviewPIE.log；脚本 Scripts/smoke_starter_school_kit.py。

## 2026-11-27 装备等级、模板与武器攻速 V1

实现与配置见 [EquipmentProgression](EquipmentProgression.md)。本轮在既有未提交修改之上完成：武器等级预算转为同等级基础输出预算，模板基础攻速决定单击点伤；基础魔抗与护甲共同成长；来源重量写入SourceWeight/Weight，防具按部位重量分轻/中/重甲；已开放近战武器同件可放主副手，正式掉落合并手版本，旧定义ID保留。双手点伤先归一再汇总GAS，固定冷却技能不重复吃慢武器高单击；普攻按主手速率调整周期、单击伤害和固定回资源。Tooltip展示基础攻速和甲类，角色面板展示实际理论频率。

本次实际验证：

- UE 5.8 `UmbraEditor Win64 Development` 完整构建成功，包括最终无效攻速拒绝测试；仍有既有引擎弃用和非首选MSVC警告。初期沙箱进程检查未显示用户编辑器；保存失败后系统级检查发现文件锁，用户随后关闭编辑器，已在关闭状态完成后续构建及资产保存。没有绕过Live Coding锁或强杀用户编辑器。
- 编辑器保存1047个资产：1012个装备定义、32个共享武器配置、3个正式掉落表。来源防具284件：轻63、中143、重78；92个未开放盾/远程/法器定义只更新来源重量，不开放装备。没有直接修改二进制文件。
- `Scripts/test_equipment_progression.py` 4/4通过（部位阈值、无效源重量、显式覆盖、模板预算）；8份相关Python作者/测试脚本语法解析通过。
- `Umbra.Attributes.MultiplicativeWeaponRules`、`Umbra.Attributes.WeaponSoftCaps`、`Umbra.Balance.V1`成功。V1固定种子1000次抽表得到104件装备、0生成失败，不冒充1000次PIE击杀。
- `Umbra.Equipment.LevelTemplates` 最终成功，覆盖1/10/20/30级、三种攻速基础输出相等、护甲/MR成长、重量不随等级增长、真实保存武器源重量、同件主副手、GAS标准化、副手贡献、实例Capture/Restore及无效直接武器配置拒绝。首次测试引用了来源目录存在但未入选的长剑资产，修正为已保存的2010000武器；首次失败保留在原Automation报告，最终TemplateAutomation报告1/1成功。
- 渲染PIE `smoke_equipment_progression.py` passed：重新加载并核对1012个装备定义的来源重量、游戏重量、双槽、攻速、基础护甲/MR；实际普攻标准AD=100时，基础速率.75/1/1.6分别命中133.3330/100/62.5，回资源10.6667/8/5；Output Log实际周期1.3333/1/.625秒，三种动作均capped=0，无本次动画速率上限触发。最终仅追加了非法直接武器配置的拒绝校验并通过对应Automation，没有改变该PIE已验证的合法装备路径。
- 已检查Git状态与本轮相关diff空白；现有及更新uasset遵循LFS规则。未提交或推送，保留原有工作区改动。

证据：`Saved/EquipmentProgression/assets.json`、`Automation/index.json`、`TemplateAutomation/index.json`、`pie.json`、`Saved/EquipmentProgressionConfigure.log`、`Saved/EquipmentProgressionAutomation.log`、`Saved/EquipmentProgressionTemplates.log`、`Saved/EquipmentProgressionPIE.log`。编辑器启动仍有引擎初始化测试Condition failed及插件/资源警告，不宣称整个Output Log零警告零错误；本功能结论以对应测试事件及报告为准。

未验证/未实施：联机和打包、全Umbra.*回归、全套人工Tooltip布局和武器动画体验、所有攻速增益组合、完整数值平衡、法环源版本核对、左右手交替攻击、所有命中触发词缀按时间归一。主手驱动+标准化副手贡献是本阶段明确边界；旧实例基础数值会随模板迁移更新，既有词缀掷值不重写。

## 2026-11-27 战意共享起手人声与特效声恢复

- 根因与修复：DA_BattleFocus已有SW_FocusStart、Greystone_Effort_Attack引用有效；两个ASC表现入口将共享声音错误纳入bSchoolGatedFire的提前返回。现有播放点保留，仅分开共享音频与旧火焰视觉/持续声门控；Strike()额外确认Focus GE确实生效。原.55秒生效点、成功刷新重播一次、持续声生命周期及伤害/增益数值不变。没有新增播放入口、修改二进制资产或替换人声。完整配置审计及边界见 [EnchantmentAudio](EnchantmentAudio.md)。
- 本轮验证：UE5.8.2 UmbraEditor Win64 Development完整构建成功；修复前真实混音器PIE复现无学派成功施放但两种起手声计数为0。修复后七案例（无学派、火焰、闪电、寒冰、光耀、毒素、暗影）全部通过：首次成功及成功刷新的人声/特效声各一条播放上升沿、同时各不超过1；生效前中断和打开实际冷却后的失败施放不播。21条Start日志对应7次中断施放＋14次有效施放，无冷却失败Start。首次声音观测在.560–.592游戏秒，与原.55秒生效点一致。
- 寒冰ColdWind＋Sparkly各1层、毒素Underwater底声＋Sizzle14/12随机短音、火焰原循环保持；刷新无重复层、到期声音与Focus Actor清理。毒素短音不重叠，测得完成后等待.210–.451秒；DA读回仍为.15–.5秒。未改持续音频组件或其清理逻辑。
- Umbra.Audio＋Umbra.Skills.SchoolBuffGrowth 自动化9/9成功。证据：Saved/FocusStartAudio/{audit.json,BeforePIE.json,BeforePIE.log,PIE.json,AfterPIE.log,Build.log,Automation/index.json,Automation.log}。Scripts/audit_focus_start_audio.py与Scripts/smoke_focus_start_audio.py可复现审计/PIE，不保存资产。文本差异检查通过；前后git状态留存在同目录，其他任务修改保留，没有提交或推送。
- 边界：PIE使用实际WASAPI混音器硬件设备，检查AudioComponent.IsPlaying与生命周期，不是人工听感验收。未验证多人/复制丢包/中途加入、主动反复调用CreateVisuals、GE应用被外部拒绝的注入案例、死亡、Cook/打包或完整Umbra.*。复制/重试创建安全性由现有bStruck、权威派发与FocusVisual/EnchantmentAudio幂等路径源码核对支持。日志含既有引擎启动Condition failed及第三方/弃用警告，不宣称零警告。

## 2026-11-27 中毒毒雾持续累积修复

- 原体积毒雾持续高倍率注入并带上浮力，长期状态形成烟柱。已在 Unreal 中降低注入、取消浮力，并显式配置实际求解器的密度/温度/速度消散入口，保持角色周围稳定烟团。配置、覆盖顺序与证据见 [ElementalStatuses](ElementalStatuses.md#2026-11-27-毒雾持续累积修复)。
- 本轮完整构建成功，Niagara 编译及 UE 保存成功，40 秒带渲染 PIE 的 11 项检查通过；已查看 20/40 秒稳定形态与清理截图。未验证移动跟随、真实伤害刷新回归、多人、打包及多敌人性能。

## 2026-11-28 防具主属性符号

- 共用 Tooltip 在固有护甲/魔抗数值前显示角色面板既有胸甲/魔法盾图标；稳定 AttributeId 驱动可见性，Blueprint 保存图片和排版。覆盖所有使用该共用行的防具，攻速/伤害不显示防御图标。
- 验证：UmbraEditor Win64 Development 构建 Succeeded（等待已有构建完成后确认 Target up to date）；UE 5.8 配置并保存 `WBP_TooltipKeyValueEntry` 成功，纹理引用与 LFS 属性检查通过。首次保存因另一个后台 PIE 持有资源锁失败，待其正常退出后重试成功。
- 独立进程重新加载资源，10级普通品质轻/中/重甲及匕首/阔剑/重锤六件实际 Tooltip PIE 检查通过：每行图标可见性与 AttributeId 对应，ValueText 与数据一致；人工检查两张截图无重叠/截断。证据：`Saved/ArmorTooltipIcons/report.json`、`armor.png`、`weapons.png`、`capture.log`、`configure-retry.log`。
- 未验证：逐件全部防具、所有部位/等级/分辨率、商店/锻造的真实鼠标交互；本次没有运行完整 Umbra 自动化套件。日志包含引擎启动阶段 UnifiedErrorTest / Condition failed 自测输出及已有第三方素材警告；本次 Python/Tooltip 蓝图无错误，验证脚本结果 passed。

### 防具符号颜色同步（2026-11-28）

已将共用 Tooltip 两个图标的 Brush Tint、ColorAndOpacity 和 RenderOpacity 同步为用户当前属性面板设置：护甲金黄（Linear RGB 1, 0.576118, 0.052167），魔抗蓝（0, 0.586976, 1）。配置脚本读取源控件，不硬编码这些色值。

验证：UE 5.8 保存成功；六件装备 PIE 图标与属性面板的三项颜色/透明度配置逐项相等，图标可见性及数值检查通过；轻/中/重甲截图已更新并目视检查。证据 `Saved/ArmorTooltipIcons/colors.json`、`report.json`、`capture-colors-retry.log`、`armor.png`。首次验证修正了 Python Struct 包装对象比较方式；随后一次保存遭其他后台 PIE 文件锁阻止，等待退出后重试成功。本次仅修改 Python 配置与 UI 资产，未改 C++、未重新编译，未运行完整自动化套件或逐件检验所有装备。

## Rogue 角色展示第一批修复（2026-11-30）

沿用 Greystone 捕获蓝图结构建立独立 Rogue 头像与全身展示；使用用户指定兜帽皮肤，展示候选为原包放低弓待机，游戏内动画图与技能时序不变。全身 RT 比例对齐 Greystone，移除 Rogue 地图残留旧头像捕获器，静态头像改为真实模型捕获。制作参数与手调保护见 [RoguePreviewRepair](RoguePreviewRepair.md)。

验证：真实 RHI PIE 50 项检查、20 次菜单往返通过；新进程 Rogue/Greystone HUD 与装备页对照通过并目视检查；静态头像独立导入成功；脚本语法/文档检查与新增资产 LFS 属性通过。未完成用户视觉验收；未验证锻造页、多人、打包及完整战斗/装备回归。本批未新增 C++ 修改或构建，历史验证不代替当前检查。

2026-11-30 用户指定静态头像使用 Fab 官方图片：已恢复 `T_SparrowFabPortrait`，动态头像与全身预览配置不变。重建入口同步，模型捕获导入工具不再覆盖正式静态引用。UE 保存后引用/动态配置保持检查通过，详见 [RoguePreviewRepair](RoguePreviewRepair.md)；此次窄范围切换未重跑 PIE 或构建。

2026-11-30 手调展示同步后，修复 L_Prototype 切换 Rogue 时动态头像回退到 Fab 静态图：场景已有 Rogue 捕获占用正式 RT，原共享 RT 防冲突逻辑拒绝新 HUD 初始化。预览组件现在复制蓝图 RT 设置为每实例临时输出，保留作者灯光/角度与原地图对象。完整 UmbraEditor Win64 Development 构建及真实 PIE 的 Greystone→Rogue→装备→Greystone→Rogue 专项检查通过，实际 HUD 使用 MID、RT 独立、待机骨骼变化，冲突告警为 0；已查看截图。未验多人、打包、锻造及长时内存压力。详见 [实时调灯与同步记录](RogueStudioWorkbench.md)。

## 2026-11-30 装备负重空槽横条恢复

- 根因：编辑器读取并在渲染 PIE 确认，`WBP_Equipment.EquipLoadBar.WidgetStyle.BackgroundImage.DrawAs` 保存为 `NoDrawType`；图标、数字、控件树和数据绑定均正常，但 0/45 时填充宽度为零且底槽不绘制，所以横条完全消失。尚未追溯是哪次资产编辑改写了样式。
- 修复：通过 UE 5.8.2 编译保存 `Content/UI/CharacterMenu/EquipmentMenu/WBP_Equipment.uasset`，仅将背景恢复为原作者工具的灰色圆角底槽（RGBA .12/.12/.12/.85）；保留现有填充贴图、尺寸、位置和计算链。可重复修复入口为 [repair_equipment_load_track.py](../Scripts/repair_equipment_load_track.py)。
- 回归：[smoke_equipment_load.py](../Scripts/smoke_equipment_load.py) 新增底槽非 NoDrawType、非透明断言，避免仅检查数值而漏掉不可见轨道。
- 本轮验证：独立编辑器重新加载修复资产；L_Prototype 渲染 PIE 的 0/45、22.5/45（50%）、90/45（钳制100%）、卸装归零、关闭重开全部通过，零负重截图确认底槽清晰可见。报告 `Saved/EquipmentLoadRepair/load-pie.json`，截图 `empty-after.png` 和 `06-equipment-load.png`，日志 `after-pie.log`；已检查日志，本轮没有该 Widget 的编译或 Python 错误，启动仍有既存 Niagara/第三方蓝图告警和 Condition failed 日志，不将整个项目声明为无错误。
- 未验证：全分辨率、所有职业和打包版本；未运行全量 Automation 或 C++ 构建（本次无 C++ 修改）。资产仍使用现有 Git LFS 规则，未提交或推送；保留其他进行中的改动。

## Rogue 收弓基础动作与绿色投影修复（2026-11-30）

BP_Sparrow 已接 ABP_RogueBowDown：放低弓待机/移动，停步举弓释放，放下弓恢复移动；新增项目派生序列及表现阶段，沿用既有 GAS 普攻和物理箭。中央发射表现排除弓技能误入方向范围效果，修复角色/场景绿色贴花及额外范围伤害路径。真实 UE 5.8.2 完整构建、资源保存、PIE 179帧约8.9秒复录通过：移动、真实箭、释放前取消、释放后移动；每帧无错误范围 actor，多帧目视绿色消失。证据 Saved/RogueBowDown/RogueBowDown.gif、Gameplay/evidence.json、Gameplay.log。急转披风仍偏大；目标生命未下降且未记录护盾，本次不宣称伤害数值验证完成；nosound 未试听，低帧率/多攻速/多人/打包和连射穿透新动作未验。入口、配置、回退及详细边界见 [RogueCombatPolish](RogueCombatPolish.md)。

2026-11-30 16:35 Rogue 披风追加修正：实际审计测试图无风源；仅 BP_Sparrow 的布料惯性 .25、最大偏移比例 .35、突转保护60度，保留布料模拟。第二轮真实 PIE 182帧/8.9秒及四项移动/射击/取消检查通过，多时刻画面确认站定射击时明显上翻已压住；原包、Studio 未由本脚本修改。证据 Saved/RogueBowDown/RogueClothFixed.gif；其他地图风场/极低帧率/长时碰撞未验。详见 RogueCombatPolish 披风章节。

Rogue录像时间更正：先前GIF逐帧毫秒被截断至厘秒，实际播放7.89秒；修正累计时间量化后已读回8.92秒。实时速度展示改看 Saved/RogueBowDown/RogueClothRealtime.gif。游戏速度仍为500cm/s，未调整。此前录像不作为实时速度依据。

2026-11-30 16:43 静态头像更正为 Fab 官方画廊第二张 Rogue 兜帽造型，替换原未戴帽黑金裁图，资产路径仍为 T_SparrowFabPortrait。UE重导入保存及真实PIE角色页画刷引用验证passed，截图已查看；动态展示三个配置保持，Studio未由本脚本保存。详见 RoguePreviewRepair 最新章节及 Saved/RogueHoodPortrait/validation.json。无C++变更，未验多人/打包。

## 2026-11-30 常用测试关卡加入三类新敌人

- 已通过 UE 5.8.2 将黑暗剑士、突袭者、处刑者各一个保存到 `/Game/Maps/L_Prototype`，位于出生点 +Y 方向空地，Outliner `Testing/NewEnemies`。保留原有七个敌人与商人、铁砧、物品；现有导航改为 Dynamic + ForceRebuildOnLoad。
- 保存后重载与渲染 PIE 通过：三类控制器、模型部件、GAS 生命、导航路径；三类分别实际追击并进入攻击状态。已查看渲染截图，证据 `Saved/PrototypeEnemies/placement.json`、`pie.json`、`in-game.png`。
- 未修改 C++、未重编译，未验证完整技能战斗、音效、多人与打包；启动日志仍有既有 Condition failed。放置与验证脚本、坐标和配置边界见 [ARPGEnemies](ARPGEnemies.md)。未提交或推送。

## 2026-11-30 新敌人被动化与四类外观评审

- 已保存 L_Prototype 三个 Prototype_ARPG 样例 AI 关闭；放置脚本默认也改为关闭。最终渲染 PIE 逐个确认 Disabled、玩家附近无寻路/无移动，证据 Saved/EnemyClassReview/passive-pie.json。
- 用户四类关键规定已记录到 AGENTS.md 与 [EnemyClassificationReview](EnemyClassificationReview.md)。精英 1.20 倍、额外层容量、重甲非精英是否有额外层均为待评审方案，正式三个 Definition 未迁移。
- 新建隔离 L_EnemyClassificationReview，使用现有 Undead_Knight 包的完整身体与装备做四组真实模型对比；查看 review_ev-4.png。该包只有已确认的带角开放头盔，本轮未实现筒形盔；普通/重甲轮廓差异仍偏弱，作为候选供用户决定，不替换主地图 DarkKnight 外观。
- 已验证资产骨架、正面渲染、保存/重载、AI 关闭 PIE、LFS 与文档空白检查；未验证完整动作穿插/背面/武器/战斗接入/多人/打包，未改 C++ 或构建，未提交推送。

## 2026-11-30 撤销擅自换包的评审方向

- 用户指出未授权换用 Undead_Knight。该预览作废，不作为候选；旧创建/截图脚本已启动拒绝。AGENTS.md 明确本任务只允许 DarkKnightMaleFemale 及其项目派生资产，缺件必须报告，不能自行换包。
- 重做 `/Game/Enemies/DarkKnight/Review/L_DarkKnightClassReview`：只用原男骑士、原Idle，展示披风材质槽开关与1.00/1.20体型。真实正面、背面、头盔近景已渲染；这不是四类装备已完成，当前包未发现筒形盔替换模型。
- 保存范围为隔离地图与遮蔽披风材质。主地图AI仍关闭，正式战斗参数未改；无C++构建/全技能/多人验证。详见 [正确资源范围与评审](EnemyClassificationReview.md)。

## 2026-11-30 Dark Knight 原始包完整性核实

- 原RAR哈希与导入记录相同；归档/项目232个资产逐路径对比缺失0、多余0。FBX、OBJ、Unity包清单均未发现额外独立头盔或甲胄套装。
- 官方单品页的兼容其他套装与独立合集已核对；不把兼容声明当成包含声明。官方head描述与本地无独立Head文件的差异保留，不声称本地包等于最新交付版本。
- 只读档案/网页核实及文档记录，没有修改Content、导入/换包、构建或PIE。详情见 [原包审计](DarkKnightMaleFemaleImport.md#2026-11-30-原始归档完整性与换装范围核实)。
## 2026-11-30 火焰冲刺短点火声

按用户要求，将两个角色 SurvivalComponent.FireDashSound 的 approaching whoosh 替换为专用 `SW_FireDash_Ignite`：0.32秒、单次、音量0.32，与现有冲刺 Montage 起步事件同步，结束不重复点火。复用已有合法火焰素材的短促起音并淡出；来源、哈希、配置覆盖顺序见 [SurvivalPolishAudio](SurvivalPolishAudio.md)。没有修改 C++ 或其他技能声音。

本轮验证：UE5.8.2编辑器导入/保存成功（0错误，3项既有字段重名/旧Rig加载警告）；独立渲染编辑器回读两个角色引用、0.32秒、0.32音量、非循环全部通过。现有 `smoke_survival_skills.py` 在 L_Prototype 单人渲染PIE通过49项，含火系冲刺500cm、冷却拒绝、墙体、中断与粒子清理；证据 `Saved/FireDashAudio/{configuration,verify}.json`、`Saved/FireDashAudio/PIE/result.json`、`Saved/FireDashAudioPIE.log`。新增WAV/uasset匹配LFS，相关文本diff检查通过。未做人工听感确认、输出音频录制、Sparrow独立PIE、多人、打包或完整Umbra.*；本轮为资产调整，未重新构建C++。未提交/推送。
## 2026-11-30 临时取消冲刺冷却

用户要求暂时取消CD。`DA_BlinkDash`、`DA_GreystoneEvade` 冷却设为0；初次PIE发现原定义校验要求冷却大于0，故补充仅BlinkDash接受非负冷却、零值跳过冷却效果创建。其他技能、动作锁和碰撞规则不变。恢复脚本与覆盖顺序见 [SurvivalSkills](SurvivalSkills.md)。

本轮验证：关闭编辑器后UE5.8.2 UmbraEditor Win64 Development构建成功（`Saved/DashCooldownBuild.log`）；`Umbra.Skills.Survival.Definitions` 1项通过（`Saved/DashCooldownAutomation.log`）。最终渲染单人PIE通过7项，两个角色配置均回读为0，实际Greystone两次冲刺间隔1.22秒、各500cm（`Saved/DashCooldownPreview/pie.json`，`Saved/DashCooldownPIE4.log`）。前3轮PIE失败记录不是通过依据；启动日志有既有Condition failed信息，不宣称全日志零错误。相关文本diff检查通过。未验证Sparrow独立PIE、多人、打包和完整Umbra.*；未提交或推送。

## 2026-11-30 Rogue 脚步与移速同步

已追加中央库Sparrow脚步行，复用5个项目脚步素材；按原包脚轨迹将Sprint参考速度450修正为775cm/s，ABP改为实际速度驱动的连续待机/跑动混合。游戏移速不变。参数、覆盖顺序、回退与证据见 [RogueLocomotion](RogueLocomotion.md)。

UE5.8.2完整构建及资产编译保存通过；正常帧率/30FPS三档250、500、750cm/s真实PIE采集通过，默认速度支撑脚滑动指标约下降88%。脚步分别20/20、21/21接触/派发；四项实际输入战斗衔接回归通过。查看实际游戏截图；相关资产LFS已确认。两次后台录音静音，声音实际可听性和音色/响度仍待前台PIE验收；未验证坡地、多人、Cook或完整Umbra.*。未提交或推送。

## 2026-11-30 敌人头顶异常图标与新敌人毒雾接入

- 已按用户审核方案在 WBP_EnemyHealthBar_01 添加22px火焰/雪花/毒滴，监听真实GAS状态；固定预留高度，不因显隐移动血条。普通/精英骑士及骷髅补齐已选毒雾，保留冻结表现。素材、布局、参数覆盖与脚本见 [EnemyStatusPresentation](EnemyStatusPresentation.md)。
- UE5.8.2 UmbraEditor Win64 Development完整构建通过；四类敌人的真实GAS渲染PIE共84项检查通过，包含护盾/坚韧门控、当次破条、共存、刷新、到期、毒火消耗和死亡清理。已查看骑士多状态实机截图。证据Saved/StatusImplementation/{Build.log,ConfigureRetry.log,PIEVerified.log,pie.json}。初次保存被文件占用阻止；重试成功。初次普通敌人测试夹具容量初始化错误已修复。
- 燃烧仅独立候选，未正式绑定；待实机视觉审核。未验证两角色所有技能逐项施放、多人、打包、多敌人GPU性能。日志有既有启动Condition failed、Niagara及原厂动画警告。

### 2026-11-30 — Free fire pack import
- User-added DeepBlues free pack organized through UE 5.8 under Content/Asset/Fire_EXP_Vol01_Free; 50 assets / 10 Niagara systems loaded in a fresh process, no old-root dependencies or redirectors. See [FreeFirePackImport.md](FreeFirePackImport.md).
- NullRHI loading/reference validation only; rendered preview, PIE and performance remain unverified. Enemy presentation bindings unchanged.


## 2026-11-30 Rogue 快射/穿射机制重新考证（设计修订）

用户明确选新版7箭连射并弹射及新版技能变体。跨站核实Wowhead与Icy Veins技能条目，并对照历史暴雪补丁/旧攻略，区分新版基础弹射、爆炸替换、穿射侧分裂/分身/Ballista。已写 [RogueRangedSkillsDesign](RogueRangedSkillsDesign.md)，废止旧三箭拼接/逐箭收费/默认长起手穿射作为目标设计；既有实现文档保留并加入口提示。

本轮验证仅为公开资料交叉核对、源码与作者配置审计、文档链接及文本检查；新方案没有修改运行时或uasset，没有构建/PIE/试听。项目拟定时刻、选敌与取消规则明确标注为设计决策，不声称已逐帧复刻D4。旧实现仍需按新方案迁移。
# 2026-11-30 — Approved burning binding and elemental reaction review

- Approved original Perfect Fire upper body plus enhanced feet formally bound through `BurningAttachments` to KnightNormal/Elite and SkeletonNormal/Elite; GAS lifecycle owns the five Niagara components. Blueprint tuning remains the configuration source. No reaction gameplay parameters changed. See [binding details](PerfectFireImport.md#approved-production-binding--2026-11-30).
- Full UmbraEditor Win64 Development build succeeded (`Saved/EnemyFreeFireReview/BuildBindingTests.log`). `Umbra.Combat` rerun passed 7/7 (`CombatTestsFinal.log`); Maintenance fixture now clears Toughness for its health-hit scheduling assertions. Initial run was 6/7 before this fixture fix.
- No-screenshot 30 FPS PIE passed on four variants (`Scripts/smoke_burning_bindings.py`, `binding_smoke.json`): shield gate, bones/count, reuse/refresh, expiry/reapply, reaction coexistence, death and destruction cleanup. No new visual design introduced. Network, moving-animation appearance and crowd GPU performance untested.
- [Elemental reaction implementation audit and optimization priorities](ElementalReactionReview.md): existing directional poison→fire rules retained; direct-hit settlement contamination identified as a static risk awaiting a targeted test, status/DOT clocks and future rule changes remain proposals.
# 2026-11-30 — 元素状态修订与临时视觉审核

- 冰冻接入既有易伤标签；玩家直接火/冰解除旧冰冻/燃烧后眩晕 1 秒，结算保留解除一击易伤，不立即附加相反状态。控制沿用现有空中/倒地/霸体优先级。
- 修复直伤技能火毒状态只有特效、没有 DOT：读取实际技能等级解析的附魔 AP 系数，按状态时长分摊，复用 GAS 周期结算；原 Periodic 技能不追加第二份，保留同来源技能覆盖/不同技能独立规则。AP 或系数0仍为0伤害。
- 完整构建通过；相关10个自动化最终通过（初次新用例因无地板 fixture 失败，落地前提修正后通过；最后2项载荷回归再通过）。真实火技能无截图 PIE 验证101直伤后20/20/20跳伤。中毒已自动化验证，未单独实机输入；未验证多人/打包/群怪性能。
- 骑士、骷髅临时预览通过并已查看最终图片：BuffLoop/Vfx_DizzyBlind + Greystone/Stun_Idle 重定向审核副本；同字体字号的下坠漂字三个时刻定格。未绑定正式眩晕资源，漂字默认仍关闭，等用户审核。双向毒火爆炸规则/表现仍待后续定案。
- 详细配置、脚本、日志、图片与边界：[ElementalStatusRevision](ElementalStatusRevision.md)。
- 最终追加：战意普攻附魔保留提供技能定义/等级/已解析 AP 系数，旧式 ExplicitChannels 技能使用自身 AP 系数，同样补齐状态 DOT；普通无技能系数的元素武器不捏造值。`BuildStatusSources.log` 完整构建通过，`StatusAllSourcesFinal.log` 统一回归 **11/11 通过**。新增来源未单独 PIE，视觉审核仍未正式绑定。

2026-12-01 Sparrow动作只读审核：实际导出当前Greystone、RogueBowDown与官方Sparrow三份ABP图，确认当前Rogue虽已做775cm/s步频校准，仍无起停状态机、转向Lean或骨骼分层；详细证据、Greystone可借鉴与不可照搬项、分批修改方案见 [RogueAnimationReview](RogueAnimationReview.md)。本次不改正式动画/代码，不构建、不把旧PIE当本次验收。首轮审计属性异常及异常退出已记录，动画候选元数据单独重跑正常退出；未逐帧验候选片段。


## 2026-12-01 元素基础伤害实施（等待构建）

普通攻击不再取得状态资格；战意附魔普攻是例外，仅授权战意学派。技能与战意状态整段基础值使用 StatusDamageBase，战意命中基础值使用 FocusEnchantmentBase，主动技能直伤与熔岩复用原公式字段。配置及等级表见 [元素基础伤害](ElementalBaseDamageProposal.md)。延迟战意攻击保留捕获的资格与状态公式。此轮不更换或绑定视觉资产。

验证现状：源码修改、定向作者脚本和回归用例已完成；静态 diff 空白检查通过。编辑器仍开启，尚未完整编译、运行新增用例、执行配置保存或 PIE；不得将新增字段视为当前实机已经生效。

## 2026-12-01 英雄经验条恢复

- 底部 WBP_PlayerExperienceBar 恢复原包紫色动态材质控件，沿用 MI_ExperienceBar_Preview → Mat_GUI_ProgressBar_Violet；布局和其他 UI 不变。真实经验经 SetProgressValue 驱动，未变化时不重启脉冲。
- 完整构建、编辑器保存及带渲染 PIE 的 0 / 25% / 升级后 5.952381% 更新验证通过，截图已目视；UI 哈希仅目标 WBP 变化。构建所需的两处现有弓动画工具指针推导错误一并修正。
- 未验证打包、多人及全 UI 回归；启动日志既有 Condition failed 仍在。详细配置边界与证据见 [StaticProgressUI](StaticProgressUI.md)。


## 2026-12-01 毒雾持续形态预览

独立预览资产与敌人蓝图已创建，正式绑定未改。首版生命周期10项通过但视觉过淡，修正参数已写源码，待其他编辑器退出后构建及重跑预览；不能视为完成。详见 [PoisonCloudReview](PoisonCloudReview.md)。
## 2026-12-01 六品质掉落恢复验收

现役装备生成 Profile 已启用显式六品质来源规则，版本1004。普通／魔法／稀有／史诗／传奇／独特分别生成1／2／3／4／4／4条随机词缀。SourceRarity 0使用50:30:15归一化；1使用50/30/15/5%；2使用史诗75%、传奇25%；3使用传奇、独特各50%。项目自制无导入来源模板保留-1，显式回退前四品质50/30/15/5%。精英和Boss标签不再另行覆盖品质，原有等级预算、掉落件数及分类权重保留。传奇威能、独特效果仍为待制作；本轮没有实现精铸或回火玩法。

资产作者实际保存808个定义的来源字段及1个生成Profile；引用Profile的832个定义中包含历史克隆，正常表正权重可达定义为616个（216武器、284防具、116饰品）。可达来源分布为-1:12、1:305、2:270、3:29；来源0目前没有活跃模板，其规则由合成用例覆盖。完整保存清单在Saved/SixRarity/assets.json。未重跑会改动其他战斗配置的完整Balance作者脚本。

固定种子自然抽样结果如下，品质列依次为普通／魔法／稀有／史诗／传奇／独特；这是实际模板构成下的合计，不是每个模板共享的固定概率。

| 来源 | 抽样次数 | 成功装备数 | 六品质件数 |
|---|---:|---:|---|
| 普通表 | 6000 | 597 | 187 / 99 / 67 / 172 / 60 / 12 |
| 精英表 | 750 | 900 | 249 / 145 / 85 / 303 / 102 / 16 |
| Boss表 | 750 | 1500 | 370 / 215 / 104 / 559 / 217 / 35 |

生成失败0。616个模板的3732组允许品质／等级边界覆盖通过，检查足额词缀和来源资格。改前1197个实例完整Record往返保留，其中406件为旧零词缀普通装备；没有自动补词缀、改品质或重掷。这里验证的是实例记录兼容，不代表完整跨会话存档已经实现。

相同普通表种子下，手部＋胸部的学派占比由2/163（1.227%）变为28/163（17.178%）；改后手部14/82（17.073%）、胸部14/81（17.284%）。本轮只重测品质恢复的影响，没有重新校准词缀池；这不是达成40%目标的报告。

五项Automation已执行通过：Umbra.Balance.V1、Umbra.Equipment.LevelTemplates、Umbra.Equipment.SchoolBudgets、Umbra.Items.SixRarity.Assets、Umbra.Items.SixRarity.Rules。主报告Saved/SixRarity/Automation/index.json；存在外网连通性探测超时警告，未导致测试失败。最终缓存TierId名称及补充独立旧实例用例后，完整UmbraEditor Win64 Development构建成功；除耗时的Assets抽样外，其余四项在最终编译版本再次全部通过，结果见Saved/SixRarity/FinalAutomation/index.json。

带渲染PIE通过：复制原型地图敌人类别及其真实掉落表、等级和来源标签，以死亡结算产生地面物，累计1239次死亡产生134件装备，六品质件数45/20/14/38/16/1；分别通过真实拾取、装备、卸下再装备、背包与装备详情词条一致性和打开角色菜单后实例不变检查。测试临时提高人物等级及属性满足穿戴要求，并由测试助手触发死亡，未强制品质或模板。首次原位置尝试缺少有效导航落点，成功测试是在PIE中重建导航并将测试敌人放到合法地面锚点；未保存地图，因此不把它当成所有原地图位置落点的验收。数据Saved/SixRarity/pie.json，截图six-qualities.png已目视确认角色菜单正常显示，六品质完整性以实例记录为准。

改动源码：UmbraItemGeneration.h/.cpp、UmbraBalanceV1Tests.cpp、新增UmbraSixRarityTests.cpp。作者及验证脚本：six_rarity_authoring.py、configure_six_rarity.py、configure_balance_v1.py、smoke_six_rarity.py、report_six_rarity.py。规则和覆盖顺序见[随机装备](RandomEquipmentExpansion.md)与[Balance V1](BalanceV1.md)。汇总Saved/SixRarity/summary.json；Saved为本地证据，不提交。联机、打包、完整Automation集合、所有地图原始落点和精铸／回火玩法均未验证。


### 毒雾角色中心预览更新

独立密度Clamp模块与有限模拟域已实现，骑士/骷髅各32秒预览及刷新清理通过。正式绑定仍待外观审核；定位与参数覆盖边界见 [PoisonCloudReview](PoisonCloudReview.md)。


### 毒雾稀薄版审核更新

保持角色中心与范围，调整预览体积材质的温度不透明度和温度颜色增益后，角色轮廓可见。骑士/骷髅32秒刷新清理检查通过，正式绑定待审核；见 [PoisonCloudReview](PoisonCloudReview.md)。


2026-12-01 22:22：毒雾任务收敛为保留原素材、仅修积累；预览脚本撤销自制材质及参数覆盖。骑士/骷髅各32秒单实例刷新清理通过，但浓厚外观仍在，未宣称视觉修复完成，正式绑定未改。见 Docs/PoisonCloudReview.md 最新节。


2026-12-01 22:39：用户指定截图回退毒雾至CenterBoundReview，附件与历史Knight_30图像素哈希一致。已恢复独立NS_PoisonCenterApproved及配方，撤下后续实验流程；完整构建、Niagara编译及骑士/骷髅各32秒标签PIE通过，各一张图。正式敌人绑定未改，不再继续自动调参。见Docs/PoisonCloudReview.md最新回退节。

- 2026-12-01：已审核中心两倍Large爆炸绑定至骑士/骷髅普通与精英，独立视觉参数800、2秒清理；完整构建及四种敌人无截图PIE生成/中心位置/清理验证通过。规则与音效后续项见 Docs/ElementalReactionReview.md；本次未验证双向反应或音画同步。


- 2026-12-02：毒火双向反应、中心两状态与双DOT消耗、触发击不重附着、①均衡混音中心单次派发已接入。完整构建通过；核心反应/生命周期/状态及伤害音频回归通过，四种敌人双向PIE 8/8，反应/音效派发各8次；无截图。广泛回归EnemyDefenses的两个普攻附冰旧断言仍失败，未修改；详见ElementalReactionReview.md。


- 2026-12-02：正式毒雾接入已审核NS_PoisonCenterApproved及运行时参数/0.8秒渐入，修正旧配置脚本回退源引用问题；不改持续时间。完整构建通过，普通骑士/骷髅各60秒真实技能刷新、精英各8秒与到期/死亡清理通过，无截图。未做本轮GPU密度读回或视觉帧对比。手动时长入口见[ElementalStatusTuning](ElementalStatusTuning.md)，覆盖关系和限制见PoisonCloudReview。


- 2026-12-02：毒火爆炸由固定35点升级为触发技能等级元素基础值与施法AP贡献的50%，开启既有增伤/易伤/抗性/护盾公式，仍不暴击且半径220厘米；补充延迟技能反应快照，战意仅取附魔来源。完整构建及ReactionScalingAcceptance六项测试通过，详细来源、配置与边界见ElementalReactionReview.md。


- 2026-12-02：按用户指定将毒/火/冰时长设为10/7.5/5秒，保存六个正式敌人并同步C++默认值、旧燃烧说明。详细信息状态图标读取统一学派IconColor，补齐缺失雪花引用。完整构建通过，独立PIE三种实际时长和三个运行时颜色均通过，无截图；未跑全Combat回归。详见ElementalStatusTuning.md。

- 2026-12-02：完成毒雾烘焙临时九人预览与本机PIE短测，原版GPU中位687.63ms，最终烘焙11.17ms，无雾10.51ms。仅Review资产，正式绑定未替换；单层雾片遮挡/立体感待用户审核，详见 [PoisonBakedPreview](PoisonBakedPreview.md)。
- 2026-12-02后续：用户批准后，烘焙毒雾正式接入六个既有敌人BP，清空旧流体绑定；中心跟随、相机朝向、0.8秒渐入、刷新复用及结束/引爆/死亡清理。完整构建成功，四类敌人真实技能PIE生命周期通过，九人零流体组件，GPU中位9.31ms、整帧中位21.30ms；三项状态/反应回归全部通过。旧三秒DOT测试显式固定fixture时长，实际时长不变。本轮无截图，未测多人/打包。证据和配置来源见 [PoisonBakedPreview](PoisonBakedPreview.md)。

- 2026-12-02：修正燃烧／中毒 DOT 沿用空 PeriodicAudio 导致旧技能命中声回退的问题。状态拥有的火／毒周期独立使用 Burn／Poison；中央 Poison 行复用已导入 Sizzle12/14 并按目标1秒、全场同族0.15秒限频。完整构建、两项 Audio 与三项状态／爆炸回归通过；骑士燃烧和骷髅中毒真实 PIE 扣血及对应素材派发核对通过，无截图。人工听感、多人／打包、九人音频压力未测。配置入口和证据见 [DamageAudioArchitecture](DamageAudioArchitecture.md)。
# 2026-12-02 技能3/5升空移动中断修复

原因：WASD/点击移动队列发送 `Event.Attack.MovementCommand`，`UUmbraSweepAbility::MovementRequested` 对技能3/5直接调用 Interrupt，提前终止升空/下坠。现在 LeapSlam 或 bSkyRecovery 从已提交施放到真实落地前忽略该移动取消事件；落地后沿用后摇取消及队列执行。技能5右键/Esc取消选点、死亡/眩晕与强制取消仍保留，不改技能数值与资产。

新增 `Scripts/smoke_airborne_input_lock.py`，覆盖技能3/5连续移动与其他技能/冲刺输入、落地表现、技能5选点取消及技能3强制取消。旧 `smoke_sky_recovery.py`、`smoke_recovery_targeting.py`、`smoke_leap_attack_lock.py` 的主动中断场景改为强制取消（False），避免继续依赖已移除的空中移动打断行为。

本轮验证：UE 5.8.2 Development Editor 的 UmbraSweepAbility.cpp 编译通过；链接被其他任务的无窗口 UnrealEditor（Saved/SkillFrameGap/smoke.py，反复重启）占用 DLL 阻挡，完整构建未通过。未停止该外部测试。四个 Python 脚本语法检查通过，改动 diff 空白检查通过。尚未运行新 PIE 回归、Umbra.Skills Automation、实体键盘/多人/打包验证；当前运行的编辑器尚未加载此次修复。待该编辑器退出后完整构建，再在 L_Prototype 执行新增脚本，报告写入 Saved/AirborneInputLock/pie.json。无提交或推送。


## 2026-12-02 技能1火系恢复初始剑气

已通过 UE 保存 DA_BreachSlash，移除 Fire 飞行外观覆盖并沿用 BP_SlashWave_Ezreal；其他学派及战斗配置保留。同步作者脚本与验证断言。无截图 PIE 两例通过，验证范围及未验证项见 Docs/Skill1SchoolVisuals.md。本次无 C++ 改动，未构建或执行伤害数值及元素反应回归。

## 2026-12-02 爆炸击倒正式接入

按已审核临时预览，将毒火双向爆炸从轻微击退改为径向短距离腾空、倒地与起身。普通爆炸和连锁节点均在实际扣血后调用现有敌人控制系统；新增 PoisonFireLaunchSpeed=300cm/s，水平沿用150cm/s，保留韧性/霸体/冰冻规则，允许接管轻击退但不刷新已开始的恢复流程。未自动启用连锁开关、未改爆炸伤害或视听资产。

验证：UE5.8.2 Development Editor 完整构建成功；普通/临时连锁各双向真实GAS PIE，共4例通过，无截图，普通骑士/骷髅和骑士精英完成完整恢复，范围外骷髅精英不受影响。相关自动化5/5 Success（EnemyPoise含1条既有GameplayCue路径警告）。生产PIE首次成功后的立即退出发生关闭异常，测试改为等待PIE结束再退出，连锁运行正常退出。未验证多人、打包、密集性能及所有技能组合。参数入口、证据与细节见 Docs/ElementalReactionReview.md。

## 2026-12-02 战意15秒与攻速实测

DA_BattleFocus.FocusDuration已通过UE保存为15秒，初始化作者脚本同步。一级Focus.Speed现值10%生效：GAS 1→1.1，逻辑周期1→0.9091秒，同段蒙太奇倍率1.084→1.192；连续真实普攻平均发动间隔约1.02→0.93秒，到期恢复1.0及清理表现。未复现普通攻击攻速失效，未擅自增强曲线。剑气左键模式走技能1独立施放/冷却链，代码不读取普通攻击攻速，尚未确认是否为用户观察场景。本轮两次无截图PIE均通过、正常退出，无C++改动，不需构建；未测全武器/等级、多人与打包。证据与配置入口见 Docs/BattleFocus.md 和 Saved/FocusAttackSpeed/。

## 2026-12-02 CombatHUD战意同步复核

新增 Scripts/audit_focus_hud.py 并复用攻速PIE，读取实际CombatHUD.statValue文本。新PIE验证攻速1.00→1.10→1.00、暴击0%→10%→0%，全采样攻速与GAS一致，正常退出，无截图。尚未复现用户反馈，正在确认不同步具体发生于生效/结束还是技能持续时间显示；未修改生产UI或宣称修复。见Docs/BattleFocus.md及Saved/FocusHUD/pie.json。


## 2026-12-02 精铸统一25级升级：实施与验证

按用户最终确认的简化规则实施：现有UpgradeLevel 0～25，默认每级在+0值上增加4%，每次必定升1级，+25倍率2。主词条（武器基础区间／防具固有护甲魔抗）、固定和随机副词条统一读取有效值；取消原武器补正系数的独立升级增幅，人物属性收益曲线保持。X只放大超出1的增量；冷却缩减和资源消耗降低首轮不升级，重量/需求/基础攻速不改。没有新增12级、重点强化、重置或回火规则。旧实例原始掷值和身份保持，既有非零升级实例按新规则得到新的有效数值。

现役铁砧UpgradeButton通过Controller服务端距离／角色检查调用UUmbraUpgradeRules原子事务。真实背包选择支持可穿戴武器、防具、饰品；已穿戴物品先卸下进入背包再强化。材料不足、过期库存Revision、重复请求、非法等级和满级不扣费。精铸页显示升级等级、主词条和副词条前后值、实际锻造石与金币需求；回火页仍为占位。费用及配置边界见[ServiceUI](ServiceUI.md)本日小节。

实际完成UE5.8.2 UmbraEditor Win64 Development完整构建。运行13项相关Automation，最初11通过、2失败；修正新增Values用例缺少派生属性初始化及伤害词缀记录规范化的测试夹具后，两项Umbra.Forge复测均通过。合并最终结果为12项通过、1项既有分类断言失败。失败项Umbra.Items.Tooltip.Classification期待“双手剑／双手斧／双手锤”和旧Unknown类型，现役显示为“重剑／重斧／重锤”及现有分类；本轮没有修改分类逻辑或掩盖该失败。

通过项：Umbra.Forge.Values（六品质×0/1/10/25级，共24组真实GAS生命/护甲、Tooltip、穿脱和记录往返），Umbra.Forge.AtomicUpgrade（真实九种材料连续1～25级的扣费、封顶、旧Revision重放拒绝和旧载荷拒绝），Umbra.Attributes.MultiplicativeWeaponRules、WeaponSoftCaps、Umbra.Equipment.LevelTemplates、SchoolBudgets、Umbra.Inventory.Transfer、Umbra.Items.SixRarity.Rules，以及Tooltip.DefenseSeparation、DefinitionAndScaling、Formatting、IdentityAndRequirements。

带渲染PIE最终通过51项检查：原型地图真实铁砧入口→背包选物→材料不足禁用→真实UpgradeButton事件→服务端扣费→武器0→1、胸甲0→1、武器24→25→装备/卸下→原始词缀、GUID、等级、品质、种子保持→满级按钮禁用且不扣费。测试仅通过编辑器夹具临时授予真实生成装备、材料、金币及穿戴所需等级/主属性，不更改掉落表或保存地图，不把夹具授予说成自然掉落。最终截图已目视检查：真实伤害前后值、副词缀前后值、材料图标和封顶状态均可见。before.png因截图在按钮事件所在帧执行，实际捕获的是第一次强化完成后的下一阶预览，不当作操作前证据。

资产通过UE保存：/Game/UI/Forge/WBP_WeaponUpgrade，以及NativeAccessoriesV1/Items/DA_Item_EquipParamGoods_10100～10107和10140共九种材料说明；无共享角色装备页、背包框、地图改动。代码入口为Items/UmbraUpgradeRules.h/.cpp，实例、装备GE/组件、学派、Tooltip、Controller服务及ForgeMenu接线；编辑器工具UmbraForgeUpgradeEditorLibrary；回归UmbraUpgradeTests及调整后的UmbraWeaponScalingRulesTests。作者脚本configure_forge_upgrade.py，回读audit_forge_upgrade.py，PIE smoke_forge_upgrade.py，未来材料导入说明同步stone_grades.py。配置DefaultGame.ini，原始材料软引用与数量默认值位于UpgradeRules。

证据：Saved/ForgeUpgrade/Automation/index.json、FinalAutomation/index.json、pie.json、summary.json、assets.json、before.png、max-level.png。初次PIE脚本的GetPawn/Guid接口错误已修正，最终退出通过；不冒充首次即通过。作者保存过程一次文件锁重试后成功；编译有既有引擎弃用及非首选MSVC告警。Python语法、定向diff空白检查和目标资产LFS属性检查通过。联机、打包、全量Umbra.*、经济平衡及回火玩法未验证；没有原位强化已装备物品、没有实现完整跨进程存档。


## 2026-12-02 精铸主属性前后值移入对比框

按用户要求，仅调整UUmbraForgeMenu运行时文本分配：武器伤害或护甲／魔抗当前→升级后值放入框内MasterworkComparisonStatus；框外UpgradeRankPreview保留等级和不可升级原因。保留四条副词条的行高与位置，不修改WBP背景、框体、角色页或升级数值规则。成功回执不再覆盖框内主属性文本。

完整UmbraEditor Development构建通过；Scripts/smoke_forge_upgrade.py新增框内主属性、框外无属性断言，带渲染PIE共57项通过，覆盖武器、胸甲和25级封顶，primary-0.png与primary-1.png已目视核查。证据Saved/ForgeUpgrade/pie.json与primary-pie.log。定向diff空白及Python语法通过；本轮为显示修正，未重复Automation数值套件，未验证联机、打包。编译前关闭了本助手先前启动且无窗口的隐藏补给测试进程；没有关闭用户可见编辑器或保存地图。

- 2026-12-02：修正正小额伤害漂字被整数格式显示为0。小于1显示最多两位小数，小于0.01显示<0.01；不改实际伤害或现有样式。完整构建、DamageNumberLogic边界回归通过；骑士燃烧／骷髅中毒PIE实际显示0.27/0.13/0.2且正确扣血，无截图。未测其他语言、多人／打包。见 [DamageNumbers](DamageNumbers.md)。

## 2026-12-02 精铸主属性复用 tooltip 排版与图标

WBP_WeaponUpgrade 顶行改为嵌入现役 WBP_TooltipDamageEntry / WBP_TooltipKeyValueEntry，显示伤害范围、护甲与魔法抗性的当前→升级后值；防具复用 tooltip 的两种图标。运行时读取同一 TooltipDataBuilder，不修改升级计算、共享 tooltip 或其他界面。新增行及 Designer/运行时边界见 ServiceUI。

完整 UmbraEditor Win64 Development 构建通过；UE 作者保存成功（0 errors，2 条既有 Python 字段命名告警）。带渲染 PIE 共 63 项通过，覆盖武器、胸甲、25 级封顶、真实按钮扣费、共享行类型和图标可见性。primary-0.png / primary-1.png 已目视检查，文字与图标未超出框体；副词条区域未移动。证据：Saved/ForgeUpgrade/tooltip-author.log、tooltip-pie.log、pie.json。目标资产 LFS 与定向 diff 空白检查通过。本轮未重复 Automation 数值套件，未测联机、打包及全量资产组合。

## 2026-12-02 精铸／回火三列排版与字体

按审查方案实现属性名称／当前／精铸后三列，主属性17号、防具双行、词条16号、表头14号；数值右对齐、逐行箭头隐藏，保持原框体与右栏。物品标题20号，按钮／消耗标题16号。主属性图标与字体族来自 tooltip；独立 Canvas 列替代旧 ScaleBox 压缩显示，Designer 与运行时边界见 ServiceUI。改动资产仅 WBP_WeaponUpgrade、WBP_ForgeAffixRow；代码 ForgeMenu 和 ForgeUpgradeEditorLibrary，验证脚本 smoke_forge_upgrade.py。

UmbraEditor Win64 Development完整构建通过；UE作者保存成功，既有Python字段命名告警仍在。最终渲染PIE 69项通过，包含真实升级、扣费、封顶、实例不重掷、主属性字体与图标检查；目视核查武器范围、护甲／魔抗、两条主属性＋四副词条及回火页。长标签沿用省略与完整悬浮提示，样例未越框且无滚动条。四副词条截图为展示容量的合成样例，不代表真实生成属性或升级数值。证据 Saved/ForgeUpgrade/layout-author.log、layout-pie.log、pie.json、primary-0.png、primary-1.png、layout-four-affixes.png、layout-temper.png。首次测试字体读取接口有误，修正为get_editor_property后通过；四行样例另冻结游戏避免定时刷新覆盖。定向diff检查与两资产LFS属性检查通过。本次未重复Automation数值套件，未验证联机／打包与所有分辨率、所有装备数值组合。


## 2026-12-04 Sparrow 射击衔接候选

> 后续披风专项已接入：正式 BP_Sparrow 改用同一兜帽网格的 SK_SparrowRogueCloth_Inertia 副本，添加披风专用身体碰撞（排除粗弓胶囊）、阻尼 .08/局部阻尼 .03、转向惯性补偿 .2。布料模拟与已有组件比例保留，ABP/射击逻辑/头像不改。基线、无模拟诊断、单项候选、15 FPS上限和正式入口连续回归完成；正式录像121帧、约9.28秒。急转横甩和后续摆动有所减轻，动画基姿态的跑动抬起保留，不宣称所有姿态零穿插。原包网格和物理资产哈希不变，旧BP有UE备份。本轮无C++改动、未构建、未试听。官方实读差异、对比录像和回退见 [Sparrow 披风专项](SparrowClothReview_2026-12-04.md)。以下射击阶段“披风未修”描述是此前状态。

通过 UE 5.8.2 保存独立 Montage、普攻能力和 PlayerState 候选，调整举弓入场、正常收势尾段与移动取消的视觉混合。官方 EventGraph、正式 Sparrow/Greystone 资产和 GAS 前摇/结算不变。Step6_ShotTransitionA 录到两次真实点击发箭、正常收势及提前移动，近景连续录像约 12.3 秒。补录 B–E 均有未发箭或误选，不能宣称移动中点击稳定性通过，候选尚未替换正式入口。披风翻动、伤害结算与音效试听未验证/未修复；本轮无 C++ 变更未构建。配置、全部失败记录和回退见 [射击衔接候选](SparrowShotTransition_2026-12-04.md)。

### 后续修正与正式接入

独占诊断确认部分漏射来自普攻末端旧遮挡射线抑制箭矢生成；只让 ArrowDefinition 分支交由既有弓口/飞行扫掠处理障碍，保留近战遮挡、起手门控和 GAS 计算。另确认一次即时消失是弓口撞到商人，并补充对应日志。编辑器专用物理输入隔离消除了录制前意外移动，动作仍由真实 Enhanced Input 和游戏能力执行。

完整构建及 Umbra.Rogue.OffenseSnapshot 单测通过。Step6_ShotGuardsD15 验证 15 FPS 上限、2 cm 薄障碍碰撞及前摇取消不补箭；Step6_ShotMovingIsolated 验证约 430 cm/s 移动中点击。随后通过 UE 备份并接入正式 BP_Sparrow、BP_SparrowPlayerState。Step6_ShotFormal 从默认原型地图入口再验证约 380 cm/s 移动点击、两箭碰撞、收势与恢复移动，121 帧连续录像约 9.57 秒；没有临时替换玩家类。官方 EventGraph 保留，原 ABP/Greystone 未改，兜帽/头像/Studio 参数保持。披风翻动仍在，目标实际扣血与音效试听未验收。实际路径、录像、全部诊断和 UE 回退脚本见上方文档；旧候选段落为历史记录。

## 2026-12-05 Rogue RT手调同步

已将用户保存的调灯关卡同步至正式展示蓝图。本次仅全身PortraitCapture位置/旋转存在差异，头像参数已一致。同步校验通过、实际PIE装备页已查看；源地图/静态头像哈希不变。验证进程采集完成后退出码0xC0000005，未认定为干净退出；无C++构建或战斗回归。细节、备份与证据见 [RogueStudioWorkbench](RogueStudioWorkbench.md)。

2026-12-05 01:43 Rogue RT再次同步：按用户新保存关卡更新全身摄像机及两盏灯的位置，主光15000；头像一致。保存/参数保护/源文件哈希核对通过，PIE装备页已目视检查；结束进程仍返回0xC0000005。记录见 [RogueStudioWorkbench](RogueStudioWorkbench.md) 最新条目。无C++修改或完整游戏回归。

2026-12-05 01:52 Rogue RT同步：仅更新全身摄像机位置和角度；参数核对、源地图/静态头像哈希保护及实际装备页PIE检查通过，本轮退出码0。备份/证据见 [RogueStudioWorkbench](RogueStudioWorkbench.md) 最新条目。无C++或战斗改动。

### 2026-12-05 技能5失衡牵引正式化

经用户批准，正式配置与8项真实施放/中断/死亡回归已完成；控制时长统一读取起手升空时间（当前2.05秒），速度250cm/s、加速度450cm/s²，骑士/骷髅普通及精英使用B→C正式派生动画。完整记录、参数来源和未验证项见 Docs/RecoveryLava.md 最新章节。地表风流仍为候选审核，未绑定。证据 Saved/Skill5PullProduction/integration.json。
自动化补充：EnemyPoise通过；EnemyDefenses的两条“未附魔普攻可冰冻”旧断言失败，与当前技能/战意附魔限定规则冲突，详见RecoveryLava最新记录。未修改该规则，不标记全部自动化通过。

## 2026-12-05 Rogue 冲刺/跑停姿态只读复核

核实正式角色实际使用ABP_SparrowTravelStep6，空格闪避仍为Manny无武器MM_Dash重定向的AS_SparrowEvade。确认源动作大幅抬手、约3.02倍压缩播放、.25/.25秒混合与.32秒位移错配，以及底层JogStop回低弓Idle的收势叠加。三个实际输入观察段171帧、源动作轨迹及混合读取完成，两进程退出0；未修改正式资产、未构建/试听/完整战斗验收。原因、条件性风险和分步调整方案见 [RogueDashAnimationReview](RogueDashAnimationReview_2026-12-05.md)。

### 2026-12-05 Rogue 原生快速跨步首版接入

用户选择原生持弓快速跨步后，正式Pawn/PlayerState已改为EvadeNative候选ABP和专用蒙太奇。保留500cm/.32秒位移；步态按现有距离曲线和Run参考速度830cm/s烘焙；修正混入/混出，UpperBody Slot保持底层运动图更新，普通跑停保留下肢并调整低弓收势。网格、布料、RT和技能定义未修改。已存UE回退副本。

候选及正式独立PIE均完成固定30Hz模拟，各605样本/305组截图，退出0；正式生成实例确认新引用，连续帧检查收势未再出现原先过头抬弓。此为首版，不是全战斗/性能验收：Slot0输入未形成有效射击，射击接续、碰墙、多人、60Hz、声音仍未通过验证。无C++修改/构建。失败候选未接入。资产路径、回退方法和证据见 [RogueDashAnimationReview](RogueDashAnimationReview_2026-12-05.md) 后半部分。

### 2026-12-06 技能5地面吸引表现正式绑定

用户批准的白色边界/向内弧线已绑定DA_StoneRecovery.RecoveryPullGroundMaterial，正式材质M_PullGround位于Greystone/Presentation。运行时AUmbraPullGroundVisual使用独立地面网格贴花，避免预览夹具全局切换ReceivesDecals；不改音效时机、伤害、牵引动画。配置来源、接收标签和限制见Docs/RecoveryLava.md最新节。

完整构建通过；8项起手表现生命周期检查通过（Saved/Skill5PullGround/integration.json）；最终新进程地牢真实槽位5检查passed=true，正式绑定读回、正常清理、5794个原接收组件未变（Saved/Skill5PullGroundDungeon/report.json）。旧脚本指针确认落点未成功的首轮失败保留，不宣称完整落地/岩浆回归通过。GPU耗时、多技能并行视觉、多人、打包、Landscape/动态平台未验证。测试只定点截图，无录制/连续截图，进程已退出。

### 2026-12-06 游侠四类箭矢实际对比（视觉待修正）

已用项目 ProjectileHitVFX 接入基础/冰/火/毒飞行与命中外观，基础快射保留 Sparrow 实体箭、基础穿射用原 NS_Arrow。学派来自施放快照；不更改 GAS 伤害和原三箭契约。完整构建与 UE DA 配置通过，Take03 已录 8 个实际能力用例及两段连续 GIF。快射附魔仍偏淡、毒箭偏蓝，不能标为视觉完成；目标生命不变，不能作为伤害验收。新增参数候选尚未构建，检测到普通编辑器窗口后主动停止，等用户保存关闭确认。详情、录像、限制与回退见 [RogueArrowComparison](RogueArrowComparison.md)。未购买新素材，nosound 未试听。

### 2026-12-07 毒穿射主体 N 与巨箭外观候选

按用户选材，正式 DA_PenetratingShot 只将毒系飞行引用换成 NS_MagicLanceShuriken，前后字段对比通过，其余普通表现不变。用户选择先验收表现，不接巨箭技能树。独立 PIE 录制普通 N 及基础/冰/火/毒巨箭候选，巨箭临时 2.5 倍视觉尺寸、火 Tail=3.2，未保存至正式定义。5 次真实箭矢与连续帧已保留；冰尾迹仍较弱，生命周期、声音、伤害结算未通过本轮验收，不能称完整变体实现。配置、复录、回退和媒体路径见 [RogueArrowComparison](RogueArrowComparison.md) 首节。

### 2026-12-07 Rogue 冲刺与转向对齐 Greystone

按用户要求关闭Rogue的站定TravelTurn，使用与Greystone一致的CharacterMovement朝向规则及600°/s转速；冲刺新定义为500cm/.55秒，共享C_GreystoneEvadeProgress，独立持弓动作.7秒、混入.06/混出.12，当前冷却同Greystone为0。保留Sparrow原生步态、原ABP/跑停、加速度/摩擦、布料与RT。已存UE回退蓝图；正式应用与PIE退出0，605样本/305组截图，反向后下一帧移动且同步旋转，持续移动冲刺实测500cm。未做声音、射击接续、多人、完整碰撞/60Hz或Automation；无C++改动。路径/覆盖顺序/局限见 [Rogue冲刺与转向](RogueDashAnimationReview_2026-12-05.md) 最新节。

2026-12-07 Rogue冲刺动作更正：按用户要求，保留Greystone控制/时序，但将快步动画替换为此前AS_SparrowEvade来源的飞身跃进。正式蒙太奇为AirborneEvade/AM_RogueAirborneEvade，保留源腾空骨盆/收腿并修正握弓及低弓恢复。DA、转向、ABP、RT未改。正式PIE605样本/305组截图、退出0，已目视检查腾空和恢复；射击接续/音效/多人/完整碰撞未验。回退副本与细节见[Rogue冲刺与转向](RogueDashAnimationReview_2026-12-05.md)末节。

2026-12-07 Rogue飞身视觉验收撤回、完成只读根因复核：发现root锁定后FK脚与ik_foot目标最高偏离约10.9米，末端满权重Leg IK拉扯腿部。独立不保存的有效A/B（生成节点Scale=0）证实其造成抬脚/混出突落；关闭后仍有落地负脚位，另需修复整身回Idle的无脚接触约束及固定72%待机上肢混合。R2 PIE退出0，三份正式资产哈希不变。本轮未改正式资产；具体证据与分步修复方案见[Rogue冲刺复核](RogueDashAnimationReview_2026-12-05.md)末节。此前流程播放通过不等于视觉合格。

2026-12-07 Rogue现有飞身修正版已接入：正式DashMontage改为AirborneRepair/AM_Airborne_Contact，按正式网格比例重建IK脚目标，增加落地支撑并分阶段调整持弓肩臂。保留500cm/.55秒与原转向，Pawn/ABP哈希不变。30Hz候选605样本/305截图及正式60Hz1205样本/405截图均录制完成、退出0；原十米级目标偏离和约50cm突落消除，但60Hz仍有胶囊落地恢复伴随约6.75cm脚标记起伏，视觉验收未完全通过。未测音效、射击接续、墙边、多人；未运行C++构建或Automation。详见[Rogue冲刺修复与剩余问题](RogueDashAnimationReview_2026-12-05.md)末节。

2026-12-07 Rogue起步/披风/落地后续修正：正式改为AirborneCohesion/AM_Airborne_Cohesive及独立SK_SparrowRogueCloth_EvadeStable，以全身准备包络减小腰胯折角，适度提高披风阻尼、迭代与子步。共享地面冲刺根运动忽略Z累积，避免地板安全余量引发短暂下落及Sparrow举弓恢复。完整构建通过，正式60Hz五段1205样本/405组截图退出0、无Falling/IsInAir；20/35cm台阶、墙、悬崖边四项PIE回归通过，Umbra.Skills.Survival.Definitions成功。ABP未改，RT未写入，有蓝图回退副本；多人、声音、射击抢占与布料性能未验证，最终视觉待用户体验。[制作参数、对照及回退](RogueDashAnimationReview_2026-12-05.md)。


2026-12-07 游侠地面摩擦力对齐Greystone：通过UE仅将正式BP_Sparrow.CharacterMovement.GroundFriction从6改为100，来源为当前BP_UmbraPlayerCharacter默认值。加速度1200、独立刹车开关true及其余移动参数保持原值，因此此项不等于所有减速手感完全一致。显式同步入口Scripts/sync_rogue_ground_friction.py；后续手工编辑Blueprint优先，重跑此脚本才再次复制Greystone值。独立进程重新加载并启动PIE，保存默认值/运行时/Greystone均为100，脚本及PIE进程退出0；未做跑停观感、多人测试，无C++改动或构建。证据Saved/RogueGroundFriction_20261207/{application.json,verification.json}。回退仅将GroundFriction改回6。

## 2026-12-07 游侠移动射击腿部冻结修复

接续 ABP_SparrowMobileCore：纠正最终姿态 True/False 理解反向，将 `原条件 AND NOT CoreBowLayer` 修为 `原条件 OR CoreBowLayer`。保留官方 EventGraph（导出逐字一致）、骨骼遮罩、起停与人工参数；BP、DA、蒙太奇和BlendSpace哈希未变，资源成本保持当前0/0。

UE 5.8.2完整构建通过；修复前后PIE证明 Ground Locomotion 最终贡献从约0.002%恢复至100%，左右腿射击覆盖遮罩为0，组件空间脚运动与连续帧确认迈腿。常规/10倍攻速快射、穿射四组完成。不是用发箭成功代替腿部验收。证据 `Saved/RogueMobile/LegsBefore`、`LegsAfter`、`leg-pose-audit.json`；详见 [移动核心技能记录](RogueMobileCombat.md)。未验联网/打包、坡地与动作精修；nosound未试听。

## 2026-12-07 游侠核心技能攻速与发射方向回归

移除移动时间轴每段固定时长下限，改为绝对阶段截止时间，避免每段积累一帧；保留首次举弓、一次回调最多一箭、伤害/成本快照和取消。恢复旧远端发射平面，仍按每箭当前锁定目标方位瞄准。未写资产，腿部修复和成本0/0保留。

UE5.8.2完整构建通过；11组PIE（1/2/4/8倍、移动、重复点击、取消、15FPS）。快射实际间隔约.235/.122/.060/.033秒，穿射.965/.497/.269/.155秒；完整轮次5/1箭，无同时间戳补射，取消后停止。死亡靶导致末轮拒发单独记录；下半身最终移动权重保持1。仍有原有10倍快照钳制和每帧一箭的帧率限制，不声称无限速。证据 Saved/RogueMobile/SpeedRepair、SpeedAfter；详情及回退见 [移动核心技能记录](RogueMobileCombat.md)。未验联网/打包/坡地/全距离；nosound未试听。

## 2026-12-07 游侠滑步、停步与射击突转修正

保持用户GroundFriction100、加速度1200、减速度2000、独立制动0、移速500和资源0/0。ABP_SparrowMobileCore的JogStop→Idle改为实际Speed<3，混合.08；原收弓Stop源窗口按2.6倍对齐当前.25秒制动。BP新增持弓前/侧/后参考速度380/260/270，减少持弓滑步；移动核心弓激活/释放不再瞬转，按当前Yaw速率渐转，处理披风突转来源，布料参数未改。官方EventGraph导出逐字一致。

UE5.8.2完整构建通过；8组PIE正常/短按停步、快射/穿射、4倍攻速及布料开关对照。修前收弓停住后拖.44秒、快射以331cm/s进入Idle，修后均在0速度同一采样帧进入Idle；低位足部滑移代理241→62cm/s，接近现有收弓水平，不声称完全足底锁定。射击最大采样帧间转角90→约28度。原速对比在Saved/RogueMobile/MotionStopAfter，短按补测MotionStopExtra；配置、证据和局部回退见[Rogue移动战斗记录](RogueMobileCombat.md)。未验全移速、坡地、联网/打包及全环境布料稳定；nosound未试听。
