# Umbra 全项目性能静态审查与优化设计

日期：2026-12-08。目标：**2560×1440、60 FPS、保留现有画面**（用户已确认）。目标 GPU/CPU、内存、存储与画质档位尚未指定。

## 结论与证据边界

现有框架适合继续迭代，不建议为性能推倒重写。优先处理交互关键路径的同步加载、集中初始化及重复 UI 工作，再根据实测优化场景与特效。源代码可以证明某项工作发生，不能证明它在用户机器上占用了多少毫秒。

本轮扫描了 Source/Config 的文件清单、运行时同步/异步加载调用、Tick/Timer、Actor 遍历、UI 刷新、捕获、模块边界与渲染配置；重点阅读角色切换、升级、PlayerState 初始化、技能 UI、掉落标签、AI、预览摄影棚和音频代码，并参考 Architecture/Progress。不是对每一行代码的完整正确性审计。

**未执行** Unreal Insights 抓帧、GPU 分析、PIE、打包测试或构建。未读取二进制 Blueprint 图、Niagara 发射器、材质图、地图实例覆盖值与依赖图；这些均为“待编辑器确认”。历史通过记录不作为本轮验证。未修改运行时代码、配置、资产或玩法。

## 提交基线

审查开始时 HEAD 为 `9b0dbb1a`。Git 完整文件清单统计：1075 个已跟踪修改、7 个已跟踪删除、2930 个未跟踪文件，共 4012 个路径；按顶层分组，Content 3209、Source 210、Scripts 414、Docs 113、SourceArt 62，其余 4 个。数字不含本报告。`git diff --shortstat` 为 1082 files changed / 6998 insertions / 2387 deletions，未包含未跟踪内容。

建议在性能实现前提交一次“优化前功能与资产基线”。只读审查可以先做。不能把当前工作区称作已经通过全量验收的稳定版本，也不应直接无差别 `git add .`。

提交步骤：

1. 如编辑器中还有未保存工作，先保存需要保留的内容。
2. 核对现有 7 项删除的意图与编辑器引用：AshenMonastery 灰盒地图及 5 个材质、HallowedDepths CombatLab 地图。它们是审查前已有删除，本轮不恢复或删除任何文件。
3. 审查新增资产、脚本、SourceArt 来源，以及 `.gitattributes` 新增音频 LFS 规则。已有 `*.uasset`/`*.umap` LFS 规则正确，但尚未验证所有新增二进制类型和 LFS 对象完整性。
4. 按相关功能和资产依赖显式暂存；若难以安全拆分，可做一个真实描述状态的基线提交。排除 Binaries、Saved、Intermediate、DerivedDataCache 和临时产物。
5. 检查暂存清单、删除、LFS、文档与代码的对应关系，再提交。本轮没有暂存、提交或推送。

Git 在受限环境最初无法启动 LFS 子进程；通过获准的沙箱外只读 Git 查询已正常获取状态。这不是已证实的仓库 LFS 损坏。原始清单位于本机 `Saved/PerformanceAuditGitStatus.txt`，不入版本控制。

结束状态复查：除本报告外，Git 又报告了至少 22 个此前未列为修改的第三方资产（StylizedSlashesVol1、TeleportationFX 示例角色/姿态等），两次复查清单还在增长。本轮没有操作这些资产，变化来源未确认，不能宣称工作区已冻结。正式提交前应等待当前资产写入结束并重新核对最终清单；以上 4012 个路径仅为开始时快照。

## 优化具体涉及什么

60 FPS 的单帧时间是约 16.67 ms。CPU 与 GPU 可以流水并行，不应把 Game/Render/GPU 时间机械相加；需要找出决定帧完成的瓶颈和等待链。平均 FPS 不能代表卡顿：平时 8 ms、偶发 100 ms 仍会明显顿一下。

| 方面 | 需要观察 | Umbra 对应工作 |
|---|---|---|
| CPU 游戏逻辑 | Tick、Timer、碰撞、寻路、GAS、动画初始化 | 分解切换/升级；限制全场扫描和重复刷新 |
| 渲染与 GPU | 主场景和额外视图、阴影、Lumen、透明叠加、骨骼 | 测量摄影棚、升级 FX、密集技能及地牢 |
| 加载与 I/O | 包加载、反序列化、依赖、资源上传 | 角色和升级资源按生命周期准备 |
| Shader/PSO | 首次出现的渲染管线准备与等待 | cooked DX12 验证 PSO 覆盖，不能只看 PIE |
| 内存/显存/GC | 常驻集合、瞬时分配、销毁积压、纹理流送 | 预加载增加的内存与卡顿收益一起记录 |
| UMG/Slate | 布局、文本构造、失效、列表和隐藏页面刷新 | 事件通知、脏标记、必要的动态动画更新 |
| 动画/AI/物理 | 骨骼求值、路径重算、碰撞查询数量 | 保持近处战斗精度，优化无效工作 |
| 音频 | 首次解码、流送、并发、重复创建 | 保持伤害声音分流与节流规则 |
| 资源制作/打包 | LOD、材质复杂度、硬引用、Cook 范围 | 编辑器依赖审计、真实发布路径测试 |
| 网络（后续） | 属性复制、带宽、RPC、角色身份 | 当前切换明确只支持 Standalone，不扩大为联网重构 |

## 代码框架评价

**可保留的基础：**

- `Umbra` Runtime 与 `UmbraEditorTools` Editor 模块分开，资产作者工具不应成为运行时逻辑。
- `AUmbraPlayerState` 持有 ASC、AttributeSet、成长、装备、背包、生存和派生属性；Pawn 负责身体与世界表现，角色切换保留独立状态。
- GAS/统一伤害入口负责结算，UI 读取结果；避免为缓存或提速另造伤害计算。
- 音频已有子系统、并发限制和伤害类型语义；掉落网格已有 `RequestAsyncLoad`；ARPG AI 已有 0.1 秒 Tick 和重寻路间隔；摄影棚已有隐藏暂停。这些都不能一概当作“完全没有优化”。
- 切换保留根 UI，已有碰撞/交易/占有失败的保护。需要优化这些过程的成本，保留既有正确性。

**维护风险：**

- Controller 主文件 1311 行、ASC 1282 行、SweepAbility 1116 行、BasicAttackAbility 1059 行。行数不是性能证据，但说明输入/表现/技能分支集中，增加性能问题定位与回归范围。Controller 分成多个 cpp 仍是同一类的职责集合。
- UI 同时使用委托、Timer 和 NativeTick；状态刷新策略不统一，存在重复读取和布局写入。
- 资源准备、就绪判断、持有与释放尚未在所审查的关键路径形成统一约定。软引用本身不会自动异步加载。
- 本次搜索未发现运行时自定义 `TRACE_CPUPROFILER`/`SCOPE_CYCLE`/`CSV_SCOPED` 埋点；引擎仍有自身分析事件，但项目操作需要更明确的时间段。

建议只在测量证明需要时提取角色准备协调、UI 上下文通知与资源生命周期职责。暂不拆大量模块，不建立全项目万能管理器，不改既有战斗规则。

## 已定位的风险与建议

优先级是排查顺序，不是已测得的耗时排名。

### P0：人物切换

证据：`Source/Umbra/UmbraPlayerControllerCharacters.cpp` 的 `SwitchToCharacter` 同步加载 PawnClass 和 PlayerStateClass；首次生成 PlayerState，每次生成新 Pawn，Possess 后销毁旧 Pawn，再刷新 UI 与交易会话。`Player/UmbraPlayerState.cpp::InitializeInventory` 又会同步加载初始物品。`RefreshCharacterWidgets` 递归刷新多个根控件下的嵌套控件。

风险：首次可能出现类及硬依赖加载；重复切换仍有组件注册、动画/材质初始化、GAS 绑定、UI 更新和对象销毁。仅改两行 LoadSynchronous 不一定解决重复卡顿。HUD 身份查询可能已提前加载 StateClass，所以不能断言每次调用都产生磁盘 I/O。

设计：

1. 将“准备资源”和“提交角色切换”分开。进入关卡或确定队伍后异步准备已配置的两名角色必要资源，明确 Ready/Loading/Failed。
2. 持有加载句柄或强引用覆盖队伍生命周期；识别物品等软依赖的独立准备需求，不盲目加载整个 Content。
3. 如果点击时尚未就绪，等待完成；完成后重新验证角色存活、技能、交易、地面和放置条件。使用请求序号/弱引用处理连续点击、取消和 EndPlay，不能把同步函数栈上的 Guard 当成异步保护。
4. 旧 Pawn 保持有效直到新角色提交成功，继续保留失败回滚、各自 PlayerState、相机朝向、ASC 清理、交易会话与 UI 材质实例稳定性。
5. 分别测量 Load、StateInit、PawnSpawn、Possess、WidgetRefresh。若暖切换主要耗在 Spawn，再评估延迟生成或保留休眠 Pawn；默认不先池化角色，避免旧技能/碰撞/AI/音频残留。

### P0：升级反馈

证据：`UmbraPlayerControllerLoot.cpp::ClientLevelUp_Implementation` 在通知时 `LevelUpEffect.LoadSynchronous()`，随后 Spawn Niagara 并设置 6 秒清理。`Player/UmbraProgressionComponent.cpp::GrantExperience` 先 Publish，可能 ApplyGrowth、Equipment Refresh 和广播，然后调用升级反馈。

风险：资源加载、首次 Niagara/PSO 初始化、GPU 透明叠加和属性广播都可能出现在相邻帧。当前代码没有说明卡顿必然来自动画播放；一次经验跨多级只在循环结束后发送一次反馈，不能误诊为逐级重复 Spawn。

设计：在可控制的准备阶段异步加载并保留升级特效；分别捕获成长/装备/观察者通知与 VFX 首次激活。对重复赋值和重复 UI 刷新去重，保留 GAS 数据源。检查 Niagara 本身的发射器/Renderer/材质与包依赖；资源加载完成不等于 PSO 和首帧渲染工作已全部完成。不要靠运行时隐藏播放大特效掩盖问题，也不先删粒子或改外观。

### P1：动态头像与角色预览

证据：`UI/UmbraPartyEntry.cpp` 的动态头像设置 CaptureRate=20；`UI/Preview/UmbraCharacterPreviewComponent.cpp` 每个实例复制 RT、`UpdateResourceImmediate(true)`，开启时立即 CaptureScene，再定时捕获；预览骨骼使用 AlwaysTickPoseAndRefreshBones。隐藏时已有暂停。

风险：两个队伍头像加全身预览可能增加多个渲染视图；实际数量、RT 分辨率/格式与图形开销待编辑器确认。Settings 的缺省尺寸不能当作当前 Blueprint 的真实 RT 尺寸。

设计：记录活跃捕获数量和单视图成本；保留已存在的实例，避免无意义重新设置来源/动画/RT；检查被遮挡页面是否真正停更；将多个捕获错开到不同帧。保持当前清晰度和采样频率为首轮约束。降低 RT、频率或改静态头像属于另行视觉评审项。

### P1：UI 高频工作

证据：`UI/UmbraSkillTreeView.cpp::NativeTick` 每帧遍历节点/技能、查找控件、写文本、字体及槽位；`UI/UmbraSkillBar.cpp` 每 0.05 秒刷新技能并调用 Tooltip 刷新；ProgressionBar/Portrait 等有周期更新。不能据调用名称断言每次都重建 Tooltip，需要继续测量内部路径。

设计：初始化时缓存控件引用；成长/学派/角色/技能变更走已有通知并合并同帧脏更新；固定字体和布局只在构建/上下文变化时设置。冷却进度、闪动等真正连续表现保留更新，只在实际值变化时更新文本。隐藏页停止不必要轮询。切换时通知已注册观察者，验证是否存在嵌套重复刷新，再决定替换全树遍历。

保护：不动魔法阵背景、不改布局或手调参数；所有技能数字继续走既有带下划线富文本；Designer 外观与运行时覆盖点仍要明确记录。

### P1：掉落标签规模增长

证据：`UmbraPlayerControllerLabels.cpp::UpdateCameraManager` 每帧调用布局；扫描全部 WorldItem、对旧状态逐项 `Items.Contains`、将 GUID 转字符串排序，为可见标签执行 ForceLayoutPrepass，再执行避让。`UI/Items/UmbraWorldLabelLayout.cpp` 的候选位置需要与已占位置比较。

风险：掉落越多，集合维护和避让成本越高；屏外物品也先进入扫描/排序。帧更新与镜头同步是有意设计，不能简单把整个流程改成低频 Timer 而导致标签追不上镜头。

设计：事件维护活跃掉落集合；缓存稳定排序键和尺寸，尺寸仅在内容/样式变化时更新；尽早过滤不可见候选；分开“镜头投影/平滑移动”和“重新避让求解”，后者由变化驱动。必要时对避让使用屏幕空间桶。保留点击命中区域、悬停钉住、标签稳定性和镜头完成后的更新时序。

### P1/P2：技能查询、AI、场景遮挡

证据：DirectionalSkillEffect Tick 路径遍历 Pawn；Arrow 弹射候选搜索遍历 Actor；OrbitSword、SkillProjectile、SkillTargeting 多处构造忽略列表或搜索目标使用 ActorIterator。DungeonCutaway 以 0.04 秒间隔检查遮挡并遍历敌人。ARPG AI 已节流 Tick/寻路，不能将它误报为每帧重寻路。

设计：以“同屏敌人×弹体×查询次数”做压力测试；只有成为热点的查询才改为合适碰撞通道、局部 Overlap 或生命周期维护的候选集合。碰撞替换要验证目标集合语义相同，不能漏掉未配置查询碰撞的目标。保留薄墙阻挡、快照、穿透/弹射去重、死亡过滤和每段伤害正确性。AI 先优化无意义重算和错峰，再考虑远距离频率分级。

### P2：渲染、内存、音频与资源

`DefaultEngine.ini` 配置 DX12、TSR、Lumen GI/反射、Virtual Shadow Maps、RayTracing 和 Substrate 支持。配置支持并不能证明每个运行时硬件光追路径都实际开启，也不能说明哪个是瓶颈。UI 输出比例配置不代表当前实际分辨率/内部屏幕百分比。

首轮保持画面：检查不可见对象仍渲染、重复捕获、超界粒子 Bounds、没有必要的更新、资源重复驻留。用实际 GPU 分析确定主场景/头像/特效成本。LOD、材质简化、光照/阴影档位只在对照图评审后采用。

音频库初始化有同步加载且已有并发控制，需检查依赖规模与首播解码。对象频繁 Spawn/Destroy 是 GC 风险候选，不是内存泄漏证据。先捕获长期切换与战斗后的存活对象/内存趋势，再决定短命纯表现对象池；池化必须重置所有计时器、绑定、材料和效果状态。

未发现项目配置显式覆盖 PSO 相关开关，不代表引擎默认禁用了 PSO 预缓存。应在匹配的 UE 5.8 引擎和 cooked DX12 包内核查实际值、覆盖率与残余卡顿。

## 测量与验收设计

固定 GPU/CPU、驱动、RAM/VRAM、SSD、1440p 输出、窗口方式、画质、屏幕百分比、帧率限制、地图、敌人数、掉落数。先用固定条件对比；最终测试必须有声音。记录 `umbra.Skills.IgnoreCooldowns=1` 的当前迭代开关，不擅自改动；压力测试和正常玩法场景分开标识。

| 场景 | 执行 | 记录 |
|---|---|---|
| 静止基线 | 相同镜头至少 60 秒，HUD/角色页分别测 | Game/Render/GPU、捕获数量、P50/P95/P99 |
| 角色切换 | 新进程首次切换；随后双向 30 次；菜单/商店另测 | 每次峰值、Load/Spawn/Possess/UI 分段、内存趋势 |
| 升级 | 首次和重复触发各留时间窗；单次跨多级 | 成长通知、加载、特效 CPU/GPU、音频 |
| 技能组合 | 两角色实际技能、箭雨/弹射/环绕/元素叠加 | 查询数、粒子实例数、帧尖峰、正确命中 |
| 场景规模 | 敌人 10/30/60；掉落 0/50/200，作为测试档位 | 规模-耗时曲线、标签与 AI 热点 |
| 长时运行 | 连续战斗与切换约 15 分钟 | UObject/Actor/RT/音频组件、GC 和内存稳定性 |

每个关键对比至少 3 次。同进程重复触发属于暖样本；新进程首次触发仍可能使用操作系统/驱动缓存，不伪称真正空缓存。不要删除用户 DDC 或驱动缓存来制造“冷启动”；需要时使用独立测试环境。

先用 stat unit/stat gpu 等概览定位，再以 Unreal Insights 的 Timing/Asset Loading、必要的 Memory 与 Slate/Niagara 工具分析。拟增加项目 Trace 范围：CharacterSwitch、CharacterPrepare、PawnSpawn、CharacterUIRefresh、LevelUpGrowth、LevelUpFX、PortraitCapture、LootLabelLayout。建议同时标记请求和资源就绪事件，关联尖峰与业务操作。

PIE 适合快速复现，但编辑器资产缓存、日志和编译会影响结果；使用 Standalone 与 Development cooked 包确认，发布配置再验收。日志中的既有动画蓝图除零警告需在匹配引擎定位并复现后修复，不能把旧文档记录当作本次已确认原因。

候选验收门槛（需在目标硬件实测后定案）：稳定场景 P95 ≤16.67 ms、P99 ≤20 ms；预加载就绪后的切换/升级不出现由该操作引起的 >33.3 ms 帧，>50 ms 尖峰逐个归因。报告同时给平均 FPS、P50/P95/P99、最大帧与 >33.3/>50 ms 次数，不能只给平均数；上述容差不是“每一帧严格 60 FPS”的承诺。记录加载时长与常驻内存，防止只是把卡顿搬到启动或把内存推爆。

功能门槛：双角色成长/装备/资源隔离、切换失败回滚、商店交易与 UI 实例稳定、技能伤害与快照/去重不变、升级只播预期次数、音频/特效无残留。相同镜头对照现有画面；不以降清晰度或削减效果作为默认通过方式。

## 分阶段实施与回退

1. **基线提交与测量**：核对删除/LFS/新增文件，保存当前真实状态；增加最少 Trace 埋点，建立首次/重复切换与升级记录。
2. **资源准备**：角色及升级异步加载、句柄生命周期、失败/取消与就绪处理。单独提交；比较阻塞、内存与准备时间。
3. **UI 与预览**：事件刷新、控件/尺寸缓存、隐藏停更、捕获错峰。单独提交；保持画面与冷却动画，验证所有上下文切换。
4. **规模热点**：按 Trace 排名逐项改掉落标签、查询、AI；每类独立提交并保留相同压力场景。
5. **渲染与发布验证**：cooked 包检查 PSO、纹理/显存、GPU 和音频。需要改变视觉的方案先提供对照，再另行评审。

每阶段保存对应提交号、硬件、设置、Trace 和指标表。验证失败只回退该阶段明确的提交/变更，不清理用户其他工作。实现文件/配置源、覆盖顺序及验证边界同步更新相应功能文档和 Progress。

## 官方参考

- [Unreal Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine)：Timing、Asset Loading 与其他分析入口。
- [PSO Precaching](https://dev.epicgames.com/documentation/en-us/unreal-engine/pso-precaching-for-unreal-engine)：资源加载、PSO 准备和加载阶段等待；具体设置需匹配本地 UE 5.8。
- [Measuring Performance in Niagara](https://dev.epicgames.com/documentation/en-us/unreal-engine/measuring-performance-in-niagara)：特效测量方式。

在线文档可能默认显示较新引擎版本，本报告不将其默认参数直接写入项目配置。
