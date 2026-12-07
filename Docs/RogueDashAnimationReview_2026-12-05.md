# Rogue 当前ABP与冲刺末尾抬弓审查

**当前入口（2026-12-07）：** 保留Greystone控制方案与飞身跃进，正式动作`AirborneCohesion/AM_Airborne_Cohesive`，游戏网格`SK_SparrowRogueCloth_EvadeStable`。本版继续修正起步躯干、披风和落地举弓，详见末节。前文Contact版本、快步方案、.32秒冲刺、站定转身及旧引用是历史基线。

最初进行只读诊断；用户随后授权修复。下方诊断是原始基线，后续候选验证独立记录，不能把候选生成视为正式接入。

## 当前实际资源

2026-12-05在UE5.8.2实际读取正式BP_Sparrow及PIE生成实例，AnimClass均为 `/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6`，网格 `SK_SparrowRogueCloth_Inertia`。虽然路径含Review，它已被正式角色引用。当前父类保留官方事件驱动，不是旧ABP_RogueBowDown或UmbraOfficialBowAnimInstance写变量方案。

地面链为Travel_Mode_Idle_BowDown → Sprint_Fwd_Start → SprintFwdSlopeLean → Sprint_Fwd_Stop。停步源入口.85秒，约1.50秒触发退出，混合.20秒。保留UpperBody Slot、分骨骼混合及FullBody缓存；选择条件是IsAccelerating AND NOT FullBody。FullBody由动画曲线值大于0计算，不等于「任意Montage正在播放」。AO_idle节点Alpha为0，不应无证据把抬弓归咎于瞄准偏移。

空格冲刺仍引用 `/Game/Characters/Rogue/Animation/AM_SparrowEvade` → `AS_SparrowEvade`。原作者入口 `Scripts/retarget_sparrow_evade.py` 从Manny的Unarmed/Jump/MM_Dash重定向，非Sparrow原生持弓冲刺。实际蒙太奇长.966667秒，混入/混出各.25秒（Hermite Cubic），BlendOutTriggerTime=-1，AutoBlendOut=true，Slot=UpperBody。源序列没有浮点动画曲线。

## 原因与证据

1. **原动作手臂姿态不适配持弓。** 源姿态逐帧采样：左手高度从源0秒约99.8cm，到.3–.4秒约145.1–149.7cm；右手峰值约180cm。进一步拆分可见骨盆也从约93cm升到151cm，不能把这50cm全算作手臂主动上举；后段手相对骨盆仍有明显抬升。它是带腾空重心的无武器源动作与持弓姿态共同造成的问题，不能只靠改ABP状态名或删除一次射击事件解决。源姿态采样是动画骨架空间，不是角色世界高度。
2. **时序严重挤压。** 实际DashDuration=.32秒，bUseAuthoredDashTiming=false，SurvivalComponent用.966667/.32≈3.02倍播放整段动画；各.25秒混入/混出相对于短冲刺过长。实录激活后约.04秒能读到active montage，约.11秒已不再被GetCurrentActiveMontage返回，符合提前进入混出。该getter不返回不代表骨骼已完全无贡献。自然结束又调用Montage_Stop(.08)，应与自动混出统一设计，不能让两个结束规则分别控制。
3. **跑动后冲刺混出了额外的地面收势。** run_dash实录冲刺时底层进入JogStop，速度约在相对2.20秒归零，JogStop仍继续到约2.53秒才进入Idle；低位弓随停步源动作回到待机高度。run_stop无闪避也出现同类停步抬弓：源1.0秒左手约82.9cm，1.5秒97.7cm，待机约103.4cm。这段是收势姿态变化，不能误判为发起攻击。
4. **全身权重存在条件性风险。** Dash源无FullBody曲线，实录FullBody始终false；有加速度时图会选择分骨骼路径。此次主要结束窗口IsAccelerating=false，因此这不是已证实的本次抬弓主因，但持续移动输入下可能出现上身闪避/下身跑步混合，需要专项录制。

本次没有普攻/技能射击Montage，只有闪避及真实移动产生的临时转身Montage。摄像机俯视且部分帧背对角色，已查看实际帧，但不据此宣称所有局部穿插已逐帧看清。

## 建议实施顺序

### 先修空格闪避的动作合同

保持500cm/.32秒玩法不动，先建立独立Sparrow持弓闪避候选。不要只把当前动作播放更快：当前原动作自身的大幅抬臂要在项目副本里修正，或换成经检查适合持弓的源动作；胸、肩、肘、握弓手及弦手需要一起约束，不能简单把旧Idle上身贴到整个动作而丢失躯干前倾。

首版测试混入.04–.06秒、混出.08–.12秒，配合位移结束和落脚相位，统一自然结束/被打断的规则。这些是候选范围，不是已验证最佳值。现用动作未修正前不能只缩短混合，否则原本被混合遮住的抬手会更明显。不得用延长混合掩盖坏姿态。

冲刺期间明确走全身路径，选择项目专用冲刺状态/标签或有界FullBody曲线；结束按当前输入进入Run或低弓Idle/短恢复，不机械接普通JogStop。保留官方事件图与其他状态，不全局强设FullBody=true。普通移动停止不受冲刺专用路径影响。

### 再处理正常跑停的低弓衔接

对照SprintStop源.85–1.50秒与Travel idle姿态。优先在项目副本中保留下肢制动，调整上身收势到同一个低弓待机终点；或选择更合适的源窗口，并以支撑脚和重心检查出口。不能仅缩短JogStop到0秒、瞬时切Idle。稳定后再试.15–.20秒混合，避免拖尾和浮脚。

当前物理停稳后仍播放约.3秒收势，部分是正常恢复，是否保留由连续画面中的脚、重心决定；不是只看速度归零就强制切状态。Run参考速度、启动、转身、布料本轮不联动重调。

### 验收

- 站定→闪避→站定；移动→闪避→继续移动；移动→闪避→松开；普通跑停。
- 向前、侧向、反向与碰墙；检查是否出现上下身路径切换、滑脚、弓穿身/披风。
- 30/60FPS及低帧率，记录Montage权重/源时间、FullBody、地面状态、脚/手位置；侧前方近景连续录像，不以日志代替姿态验收。
- 冲刺抢占射击/射击接冲刺时不补发旧箭；不改变伤害、费用、无敌和资源逻辑。

## 本次验证边界

正式入口独立PIE采集171帧，三个观察段为idle_dash、run_dash、run_stop，截图均成功，进程退出0；不保存测试地图/角色覆盖。通过真实技能/移动输入，隔离并恢复当前测试视口硬件输入；仅测试相机临时拉近。没有修改冷却、伤害或属性。每段之间有测试传送及朝向重置，可能触发临时转身，因此不把段落开头当自然连续动作，也不宣称距离/碰墙已通过完整回归。

只读源动作与混合参数提取命令进程退出0。证据 `Saved/RogueDashReview_20261205/{audit.json,graph.txt,CurrentABP.t3d,evidence.json,source-audit.json,Editor.log,Source.log}`，脚本同目录。当前动作和地图未保存，本轮没有C++构建，没有声音试听、多人或完整战斗测试。以上调整是待实施方案。

## 修复候选记录

- `Scripts/configure_rogue_evade_repair.py` 通过 UE AnimationDataController 创建项目动画副本，不修改原包。Python 不能写只读 PlatformTargetFrameRate，最终按各源资产原有压缩采样率烘焙，避免 60Hz 模型与原压缩采样率不一致的引擎断言。失败资产未接入正式角色。
- 第一版 `Animation/EvadeRepairV2` 使用原重定向动作、原生低弓手臂和地面高度拟合。真实 PIE 四段采集成功，但近景仍呈明显腾空收腿，视觉审查拒绝。它不是交付版本。证据 `Saved/RogueEvadeRepair/Candidate/evidence.json` 和 `detail_*.png`；同时记录了持续方向输入下 FullBody 曲线和蒙太奇权重。
- 第二版 `Animation/EvadeRepairNative` 改用 Sparrow 原生 Sprint_Fwd 完整步态，保留脚与骨盆关系，不做高度拟合；0.32 秒位移窗口后向原生低弓待机恢复。此版改变为短促跨步的展示方向，仍需视觉评审，不能宣称是原生持弓闪避素材。
- 普通跑停候选保留原 Sprint_Fwd_Stop 下肢、脊柱及状态出入口时序，仅在项目副本中平滑调整肩臂和弓骨骼到原生低弓待机。候选 ABP 仅替换 JogStop 源，事件图文本逐项比较一致。
- 测试脚本 `Scripts/review_rogue_evade_repair.py` 使用隔离 PIE 和真实输入，临时覆盖当前进程 CDO，不保存正式角色或地图。近景相机、补光和输入隔离仅属于测试。渲染导出会降低实际采样频率，`t.MaxFPS 30` 不是达到稳定 30FPS 的证据；当前不能宣称已验证 30/60FPS。

## 原生快速跨步接入（用户已选择此方向）

正式 Pawn 的 Mesh Anim Class 指向 `/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6_EvadeNative`；PlayerState 的 SurvivalComponent 指向 `/Game/Characters/Rogue/Animation/EvadeRepairNative/AM_RogueEvadeLowBow`，Use Authored Dash Timing=true。应用脚本 `Scripts/apply_rogue_evade_repair.py` 校验两份正式资产 SHA256 后才保存，未改网格、布料、RT、技能定义和冲刺距离/时长。

动画配置来源及顺序：

- 位移仍由既有技能定义的 DashDuration=.32、DashDistance=500 和 `C_EvadeProgress` 控制，运行时规则不变。
- 作者脚本读取以上定义/曲线，将距离进度换成 Sprint_Fwd 源时间（距离/830cm/s，与当前 Run 的参考速度一致）。这是烘焙时配置；以后改位移曲线/距离或 Run 参考速度，需重新烘焙并验收，不能以为资产会自动同步。
- 序列按源30Hz采样保存，实际长.5秒；.32秒后向原生低弓待机恢复。蒙太奇混入.04、混出.10，自动混出从位移结束附近开始；正常结束不再被旧.08秒外部停止覆盖，被中断仍走现有停止路径。
- FullBody曲线只存在于专用冲刺序列。ABP的 UpperBody Slot 打开 Always Update Source Pose，保证满权重冲刺期间底层JogStop仍推进，继续移动时可在混出阶段进入JogStart。事件图对照保持一致，未强设全局FullBody。
- 跑停仍使用原来的入口、退出与混合时间，替换的是项目内 `AS_RogueStopLowBow`。此动画只调整原生肩臂/弓收势，保留下肢制动。

候选R2使用 `-UseFixedTimeStep -FPS=30`，五段605个骨骼/状态样本、305组截图，进程退出0。已检查冲刺进入、恢复的连续帧接触表及普通跑停近景；没有再出现原先腾空收腿或过头抬弓。持续输入下，满权重时JogStop源时间继续推进，混出期间转入JogStart。它是固定步长模拟验证，不是性能达标报告。

限制：第五段Slot 0输入没有产生可确认的射击蒙太奇，**冲刺接射击没有验收通过**。尚无碰墙、多人、60Hz、声音试听或全战斗回归。测试补光不用于判断最终材质和RT；第一轮原生候选完成采集后进程退出0xC0000005，R2已干净退出0，不能将前一次算作干净通过。正式引用的独立复验结果另见下方补记。

回退只需在UE内恢复三项：Pawn Mesh Anim Class=`ABP_SparrowTravelStep6`；PlayerState SurvivalComponent Dash Montage=`AM_SparrowEvade`；Use Authored Dash Timing=false。应用前完整蓝图副本保存在 `/Game/Characters/Rogue/Review/EvadeRollback_20261205/`，原引用记录 `Saved/RogueEvadeRepair/application_before.json`。不要用旧整份副本覆盖后来新增的无关修改。失败的 `Animation/EvadeRepair`、被拒绝的 `EvadeRepairV2` 与对应Review ABP均未被正式引用。

正式复验补记：独立重开进程，不传候选覆盖开关，从已保存的正式 BP/PlayerState 加载并生成角色，确认实际新AnimClass及蒙太奇、原网格、500cm/.32秒参数。605个样本、305组截图全部记录成功，退出码0；查看正式冲刺连续帧接触表，恢复阶段未见原来的过头抬弓。证据 `Saved/RogueEvadeRepair/Formal/{audit.json,evidence.json,graph.txt,dash_contact_sheet.png}`，日志 `Saved/RogueEvadeRepairFormal.log`。资产作者与正式应用命令均退出0；3份脚本AST通过，新动画/ABP/回退副本均匹配Git LFS。没有C++修改或C++构建；射击接续、碰墙、多人、声音、60Hz仍未验收。当前已打开的其他编辑器未被关闭或控制，须重新加载资产/重开项目后体验新版本。

## 2026-12-07 对齐 Greystone 冲刺与转向

读取正式 Greystone 后制作，而非套用历史文档值。当前 Greystone 的冷却资产值是0，并非早期文档中的5秒。两者现在共用角色移动组件的朝向规则；Rogue 的 `Enable Travel Turn` 关闭，不再消费移动输入进行站定90/180度转身。RotationRate 与 Greystone 相同为600°/s，OrientRotationToMovement=true、UseControllerDesiredRotation=false。仍保留原父类但关闭可选功能；无需重设父类或C++变更。Rogue已有1200加速度、6地面摩擦与跑停、布料等参数不属于本次转向规则调整，未套用Greystone的4096/100。

新资源位于 `/Game/Characters/Rogue/Animation/GreystoneMotion/`：

- `DA_RogueEvade`：从Rogue原定义派生，只对齐Greystone实际的距离500cm、位移时长.55秒、冷却0，以及共享曲线 `C_GreystoneEvadeProgress`。
- `AS_RogueEvade`：Sparrow原生Sprint_Fwd按实际曲线的距离进度和830cm/s参考步速采样；.55秒后恢复低弓Idle，总长.7秒，30Hz源采样，根运动关闭。保留原生持弓快速跨步，不将Greystone持剑动画或骨架直接套给Rogue。
- `AM_RogueEvade`：仍用Rogue的UpperBody槽；混入.06、混出.12、自动混出阈值-1，独立动作时序=true，与当前Greystone一致。普通结束允许收尾继续，中断仍由共用SurvivalComponent处理。

正式BP_SparrowPlayerState第8格引用新DA，SurvivalComponent引用新Montage。ABP、网格、RT、其他技能、Greystone资产不由本脚本写入。脚本 `Scripts/configure_rogue_greystone_motion.py` 是一次性应用入口，会先创建回退蓝图，重复应用会主动停止，避免覆盖备份。重新烘焙需显式处理备份和当前配置；共享曲线/距离变化不会自动重烘焙已保存动画。

回退：`BP_Sparrow.EnableTravelTurn=true`，PlayerState第8格Definition恢复`/Game/Skills/Survival/DA_BlinkDash`，SurvivalComponent的DashMontage恢复`EvadeRepairNative/AM_RogueEvadeLowBow`；UseAuthoredDashTiming仍true。完整回退副本在`/Game/Characters/Rogue/Review/GreystoneMotionRollback_20261207/`。精确基线与应用记录位于`Saved/RogueGreystoneMotion_20261207/`。不要用旧整份蓝图覆盖后续无关修改。

本轮验证：作者命令与正式PIE均退出0；正式实例加载新DA/蒙太奇，对Greystone的时长、距离、曲线和当前冷却值做一致性断言。五段固定30Hz模拟共605样本、305组截图成功，TravelTurning始终false；反向输入后.033秒已有40cm/s速度，同时每帧转20度（600°/s），不再先站定转完。持续移动冲刺样本实测500cm，峰值约1359cm/s，符合平滑起止曲线；站定场景仅位移250cm，该段不作为满距验收，未扩展调查环境裁剪原因。已查看冲刺中段和低弓恢复近景；未出现旧腾空动作。证据`PIE/evidence.json`及`RogueGreystoneMotionPIE.log`。未做声音试听、射击接续、完整碰撞/多人/60Hz回归；没有C++修改/构建或本轮Automation运行。新资产/备份均为LFS，Python AST检查通过。旧.32秒作者脚本增加时长保护，不允许用它重新覆盖当前.55秒方案。

## 同日更正：恢复飞身向前跃进

用户明确要求以前的飞身向前跃进，不采用快速跨步。`Scripts/restore_rogue_airborne_evade.py`从原`AS_SparrowEvade`（Manny MM_Dash已完成的Sparrow重定向）制作独立副本`/Game/Characters/Rogue/Animation/AirborneEvade/AS_RogueAirborneEvade`，正式PlayerState的DashMontage切为同目录`AM_RogueAirborneEvade`。

保留源动作骨盆腾空与收腿，不再拟合为贴地步态。动作时间按Greystone的准备/主体/落地/恢复四段映射，最终仍长.7秒；肩臂混入72%原生低弓姿态，手部/弓局部使用原生握弓姿态，.55秒后平滑回到低弓Idle。FullBody曲线覆盖这次动作，根锁定、禁用动画根运动，实际位移仍由现有角色移动组件负责。

这次仅写入新动画/蒙太奇与PlayerState的蒙太奇引用，不改DA_RogueEvade的500cm/.55秒/曲线，也不恢复站定转身，不调整ABP、跑停、布料、RT。原快步蒙太奇保留；回退只需把PlayerState.SurvivalComponent.DashMontage改回`GreystoneMotion/AM_RogueEvade`。应用前PlayerState副本位于`/Game/Characters/Rogue/Review/AirborneRollback_20261207/`。证据目录`Saved/RogueAirborneEvade_20261207/`。

本轮正式PIE验证完成：五段固定30Hz模拟，605样本/305组截图，作者及PIE进程均退出0；实际播放新飞身Montage。已查看腾空、落地与恢复近景，确认使用腾空收腿而非循环步态，恢复回低弓待机；转身仍无站定等待。未做射击接续、音效、多人、完整碰撞/60Hz验证；没有C++改动或构建。新资产匹配LFS，作者/测试脚本AST通过。

## 用户否决飞身观感后的根因复核（只诊断，未修资产）

用户反馈当前动作非常诡异。上一节只证明源动作已切换且流程播放，不能代表视觉验收通过；此前对落地、IK和上下身协调的审查不足，视觉通过结论撤回。

**确认的主因：末端Leg IK追踪不一致的脚目标。** 正式ABP在FullBody/Slot之后仍有Alpha=1的Leg IK，以ik_foot_l/r驱动foot_l/r。当前飞身动画将root固定到Idle，并重新采样、混合整个动作，却没有在最终FK姿态基础上重建IK脚轨道。只读序列采样：约.533秒，左脚位置(10.68,74.26,26.86)cm，IK目标(10.07,-1012.36,9.57)cm，两者相差1086.75cm；右侧同样超过10米。原重定向序列也存在这类目标/脚轨迹分离。不能把这种带旧补偿的IK轨道直接交给Sparrow满权重Leg IK。

**同场景A/B验证：** 原实际PIE较低脚骨相对待机脚位峰值约119.78cm；独立进程只临时将Leg IK AlphaScaleBias.Scale设0后降至93.92cm。原收尾两帧（1.467→1.500秒）脚位56.30→4.78cm；关闭IK后为-8.07→-0.73cm，说明错误IK造成了明显的腿部形变和混出突落，但关闭IK后仍有负脚位，因此并非完整修复。这里都是角色组件空间相对待机脚位，不能直接当世界空间碰地深度。动作序列直接采样与游戏最终骨骼数据也不能混作同一种采样结果。

第一轮仅设置节点Alpha=0被暴露引脚默认值重新覆盖，生成节点实际仍为1，故该轮不算“关闭IK”对照。R2生成节点确认Scale=0，五段605样本/305组截图、退出0；未保存ABP或角色，三份正式资产前后SHA256一致。证据`Saved/RogueAirborneDiagnosis_20261207/{poses.json,before_hashes.json,after_hash_check.json,NoLegIK_R2/PIE/evidence.json}`；脚本`audit_rogue_airborne_pose.py`、`diagnose_rogue_evade_no_leg_ik.py`。后者仅供隔离诊断，禁止当作正式关闭全部IK的配置入口。

**第二个已确认的问题：落地恢复没有脚接触约束。** 烘焙在最后.15秒将全部骨骼直接插值到Idle，不固定支撑脚。源序列采样最低脚位约低于Idle支撑11.93cm；无IK的真实PIE也出现约-10.14cm的相对脚位。仅修IK不会消除这部分恢复问题。

**上肢协调的制作风险：** 整段肩臂固定72%混入Idle、手/弓局部100%使用Idle，与跳跃胸腰/双腿并无分阶段协调。这会保留握弓关系，却不能保证起跳、腾空、落地都自然；需要实际持弓姿态编辑。不能仅调混合时长就宣称解决。当前读取的Greystone加权序列也不是代码注释中的12cm最低脚弧，不能以代码意图代替实际资产测量。

建议实施顺序（待实施）：
1. 在独立候选中，完成root锁定、骨盆/腿部处理、恢复后，用最终FK脚的组件空间变换重建ik_foot_l/r，并转换回各自父骨局部空间；检查全段目标差与动画混合边界。若需要暂时抑制Leg IK，只针对冲刺并按脚接触阶段恢复，不全局禁用走跑IK。
2. 保留飞身向前跃进，重新校准准备→腾空→落地→恢复相位。落地建立支撑脚约束、骨盆与膝盖补偿，避免最后整身拉回Idle。保持当前500cm/.55秒规则和转向；位移结束、落脚、视觉恢复分别有明确时刻。
3. 按阶段修肩、肘、腕和胸腰，保持握弓接触和飞身前倾，不再整段固定72%套Idle；检查弓/腿/披风穿插。
4. 先提交原版本/仅修IK/完整修复三个候选的相同输入、相同侧面与俯视连续对照。验收站定与移动冲刺、保持方向/松键、反向、射击抢占、墙边及30/60Hz，记录脚目标误差、脚接触与蒙太奇混出。通过后再接正式。当前仅有根因对照，不宣称修复完成。

## 现有飞身方案修复接入

用户授权按现有方案修正。作者脚本`Scripts/repair_rogue_airborne_contacts.py`生成两个独立版本：`AirborneRepair/AS_Airborne_IKOnly`仅修目标用于对照；`AS_Airborne_Contact`为完整修复。正式PlayerState只替换DashMontage为同目录`AM_Airborne_Contact`。没有保存或修改ABP、角色Pawn、Leg IK全局开关、转向、技能定义、网格、布料或RT。

制作与参数：

- 用原飞身源制作.7秒/30Hz动作，采样原始局部轨道时关闭重定向补偿，避免把平移补偿重复烘焙。保留原.55秒位移与现有Greystone进度曲线。
- 完成FK、根锁定和恢复后，再以正式`SK_SparrowRogueCloth_Inertia`的实际重定向比例求脚位，转换回`ik_foot_l/r`父骨局部空间保存。两次求解分别负责原始动画和运行时目标空间，不能把未重定向的原始肢体比例当实际目标。保存后逐帧目标复读最大误差约0.000005cm，已消除原十米级偏移。
- 腾空期间IK目标跟随最终FK脚；.42–.55秒渐变到原生低弓Idle的支撑脚位置，.55秒后固定在角色组件空间，配合停止位移保持落地支撑。继续使用原ABP的Leg IK解腿，不全局关闭、不强制改胶囊运动。
- 肩臂待机混合由准备期.8逐渐降至飞身中段.5，落地后回到1；手/弓维持握持姿态，胸腰保留源动作发力。替代原全程固定.72。身体.55–.7秒恢复时足部仍有支撑目标。
- `repair_rogue_airborne_contacts.py`会重写上述派生动画/蒙太奇，已接入后重跑就会影响正式表现，必须重新验收。`apply_rogue_airborne_contacts.py`仅做一次性正式引用切换，有旧引用和回退快照保护。

实机30Hz候选对照：仅修IK进程退出0，121样本/61截图；完整候选五段退出0，605样本/305截图。原版混出末段脚位56.30→4.78cm、仅修IK后仍有约-10cm落地偏差；完整修复的落地及混出脚底接触标记相对待机高度偏差约0.04cm，左右脚目标在恢复阶段稳定。已查看相同阶段的三行接触表和落地近景，保留腾空收腿，消除原异常伸腿和突落。证据`Saved/RogueAirborneRepair_20261207/{IKOnly,Contact}/PIE/`及`comparison.png`。这是受控输入检查，不等于所有玩法/美术问题已验收。

测量口径更正：运行时脚位用`GetSocketTransform("foot_l/r")`。正式网格存在同名足底socket，分别附着Foot_L/foot_r，局部位置偏移-9.6cm/+15cm；并非直接读脚踝骨。此前将这组运行时数据称为“脚骨”不准确；它适用于比较脚底接触，但不能直接与序列FK脚踝或IK目标当同一点比较。十米级错误来自独立骨姿态测量，仍成立。元数据已保存于本轮`application.json`。

回退仅需将PlayerState的DashMontage改回`AirborneEvade/AM_RogueAirborneEvade`。本次原PlayerState快照位于`/Game/Characters/Rogue/Review/AirborneRepairRollback_20261207/`。其他控制/定义保持现状。正式60Hz步长复验另附结果。

正式60Hz固定模拟步长复验：未覆盖CDO，直接读取已保存正式引用，五段1205样本/405组截图，进程退出0，实际播放`AM_Airborne_Contact`，所有样本TravelTurning=false。脚目标拉扯和原约50cm混出突落未再现；但不能将30Hz的约0.04cm支撑偏差推广到60Hz。60Hz在位移结束后胶囊Z从90降到87.82再回到89.65cm，混出期间左脚接触标记相对初始约抬高6.75cm；已查看该阶段近景，仍存在小幅落地恢复起伏。需继续排查运动结束后的地面恢复与基础姿态混合，当前是已接入的修正版，不是完整视觉验收通过。证据`Saved/RogueAirborneRepair_20261207/Formal60/PIE/`。这是固定模拟步长验证，不是实际渲染60fps性能测试。

三份本轮作者/应用/复验Python脚本AST通过；正式Pawn和ABP哈希与诊断前一致。未修改C++、未执行构建或Umbra Automation，未试听或验射击接续、墙边、多人。启动日志有引擎初始化前`LogAutomationTest: Condition failed`记录，未将退出0解释为自动化通过；本轮PIE脚本结果为recorded、无脚本异常。

## 起步披风、躯干折角与落地举弓的后续修正

用户继续反馈起步披风抖动、蹬地上下身夹角不自然、落地短暂举弓。前一版只解决脚目标，不能视为这些问题也已解决。

- 地面冲刺的MoveTo根运动目标包含地板/胶囊安全余量，原本把该Z差也转成速度。60Hz出现短暂下落，正式Sparrow ABP的IsInAir连接跳跃/落地分支，混出时露出举弓恢复动作。`UmbraSurvivalAbility.cpp`仅对现有地面冲刺源设置`IgnoreZAccumulate`，让CharacterMovement处理地板和台阶；不强制Walking，不掩盖真正离地。此共享修正也作用于Greystone的地面冲刺，需台阶/墙/边界回归。
- 独立`AirborneCohesion/AS_Airborne_Cohesive`以.14秒全身准备包络同步骨盆、脊柱与腿部进入源动作，源动作最大权重.82；.44–.62秒统一恢复。肩臂待机权重.65，.38–.56秒回到1；握弓和布条局部轨道采用原生低弓参考。保留腾空收腿、.7秒蒙太奇、.55秒/500cm规则及上一版正式网格比例IK目标重建和落地支撑。参数来源为`Scripts/repair_rogue_airborne_cohesion.py`，不是ABP或运行时覆写。
- 披风独立副本`SK_SparrowRogueCloth_EvadeStable`：全局阻尼.08→.14、局部阻尼.03→.08、迭代2→6、子步1→2。保留惯性缩放、碰撞、最大运动范围和模拟开关；不修改原网格、官方资源或RT。配置入口`Scripts/configure_rogue_evade_cloth_stability.py`，副本内配置对象路径已检查；不应重新执行旧布料脚本覆盖本版。求解精度提高有性能成本，未做性能基准。

首轮候选60Hz实机五段1205样本，无Falling或IsInAir；位移末尾胶囊Z稳定89.65cm，脚底稳定，消除了上一版下落分支介入。已检查蹬地、腾空、落地近景。完整构建UmbraEditor Win64 Development通过；候选、正式接入与地面边界回归分别记录，后续结果如下。

披风候选五段1205样本/405组截图，进程退出0，已检查起步和展开连续帧。相同60Hz站定冲刺：t=.9秒时骨盆→头部连线相对竖直倾角由62.2°降至39.4°（不是直接测量某个腰关节）；落地1.3–1.65秒弓口最大逐帧Z变化由12.42cm降至2.49cm。披风保持模拟，未对粒子抖动做定量测量，不承诺所有帧率或极端转向下零穿插。

`smoke_rogue_grounded_dash.py`使用真实输入与临时台阶/墙/边缘场景，无属性或冷却覆盖，20/35cm台阶各完成约500cm，墙与边缘各约250cm停止，四项通过且进程退出0。`Umbra.Skills.Survival.Definitions`成功，报告在`Saved/RogueAirborneCohesion_20261207/Automation/`。完整构建成功；编译仅有引擎已有弃用警告。

已通过UE将正式Pawn网格与PlayerState冲刺蒙太奇分别改为本版候选，ABP保持原引用；原蓝图快照在`/Game/Characters/Rogue/Review/AirborneCohesionRollback_20261207/`。回退显示引用：网格换回`SK_SparrowRogueCloth_Inertia`，蒙太奇换回`AirborneRepair/AM_Airborne_Contact`；共享根运动修正是独立C++变更，需单独回退本次IgnoreZAccumulate一行并重新编译，不能回滚整个含有其他未提交工作的文件。作者与应用脚本均属于显式写入入口；不要在手工编辑后不经比较直接重跑。RT、灯光、原布料资产和官方动画未写入。

正式保存后复验完成：固定60Hz、站定冲刺/移动冲刺/跑停/持续方向冲刺/反向五段，1205样本、405组成功截图，退出0；没有临时覆盖角色CDO，实际网格与蒙太奇均为本版，全部样本Falling=false且IsInAir=false。正式ABP哈希与修正前一致；新二进制资产与回退副本匹配LFS，五个本轮Python脚本AST和受影响文件diff检查通过。证据`Saved/RogueAirborneCohesion_20261207/{Formal60/PIE,Traversal,Automation,application.json}`，同帧旧/新对照`cohesion_comparison.png`。未试听、未验多人、斜坡组合与射击抢占，也未测布料性能；固定步长不代表实际60fps性能，最终动作观感仍由用户验收。
