# 游侠移动射击与阶段时间轴（2026-12-07）

本次以 UE 5.8.2 实读为基线。用户随后明确“**不用恢复资源消耗**”：正式 DA_RapidFire 与 DA_PenetratingShot 的 ResourceCost 保持磁盘原有 **0**，不应用历史 25/35。成本测试只在独立 PIE 进程临时设置 25，退出恢复，不保存资产。五箭/单箭、零冷却及首次释放扣一次的能力规则保留。

## 输入和目标所有权

- `PrimaryActionStarted` 的地面分支明确取消当前核心弓技能，清除锁定/后续意图，然后沿原点击移动路径执行。释放前取消不扣费，释放后取消不退费。
- `TryBeginManualMovement` 对核心弓模式或正在运行的核心弓技能只停止导航；不清除 `PendingAttackTarget`、不发送原排队移动中断事件。仍经过角色及 GAS 原有控制门控。
- `BeginAttackTarget` 对同一个 PendingAttackTarget 不再提交额外施放；换目标先取消旧核心技能，再保存新目标并按正常起手施放。没有多项施放队列。
- 核心弓模式失去射程或视线时保留有效目标，不自动寻路。正在进行的一轮在下一次释放校验处中止；重新进入射程且视线恢复后由单一攻击意图重新起手。目标死亡/失效清理意图；角色死亡、眩晕和原显式能力取消仍清理定时器。GAS `ScopeLockCount` 延迟结束修复保留。
- `ServerConfirm` 传递 Actor；服务器校验目标身份/世界/可攻击状态/射程与原视线门控。ASC 的 PendingSkillAimActors 仅用于本次激活交接，不混入伤害快照。技能保存弱引用，每箭释放时读当前位置；`AUmbraArrow::Launch` 仍从当前 BowEmitterSocket 到此点计算方向。已发射箭不读取此 Actor，不回收或改投。
- 攻速、分支、附魔和攻击属性仍在原能力激活时捕获。未修改伤害公式、权威命中音效、中央音效门控、箭族去重、扫掠与寿命逻辑。项目弧度仍是首版调校，不是精确暗黑4参数。

## 资产审计与官方图增量

实读正式角色动画类是 `Review/ABP_SparrowTravelStep6_EvadeNative`，不是旧文档中的 ABP_SparrowOfficial。快射确为 Primary_Fire_Fast 的 .4→.6、0→.4 五轮，共 3 秒，PlayRate=2.5、StrikeTime≈.233333、混入 .08 秒；首箭原实际延迟约 .093333 秒，双倍攻速低于混入时长。穿射原蒙太奇混入/混出均 .25 秒。仅这一事实不能证明所有视觉问题均来自混入。

正式增量 `Review/ABP_SparrowMobileCore` 复制当前 EvadeNative 图。原 EventGraph、状态、缓存、LegIK 和分层节点均保留；UpdateAnimation 后增加独立输入缓存分支。最终选择条件已修正为 `原条件 OR CoreBowLayer`（此前 AND NOT 接反，见腿部修复记录），核心弓经过原 LayeredBoneBlend：pelvis 深度4，并排除 thigh_r/thigh_l，MeshSpaceRotationBlend=true。其他动作仍用原选择条件。

JogStart/Run/JogStop 各增加方向姿态选择，原节点与状态机过渡保留。三个 `BS_MobileBowStart/Run/Stop` 使用 Sparrow 原包 Bwd/Left/Fwd/Right/Bwd（-180/-90/0/90/180度）；下肢仍走起步→循环→急停链。方向相对于角色瞄准朝向计算；停止时保留最后有速度的方向，避免后退急停错误跳回正向。循环读取原 GetCastMovementPlayRate，起停保留1倍与原入口比例。尚不应以这些接线断言所有方向脚步已完成美术验收。

仅 BP_Sparrow.Mesh.AnimClass 接入新图；未修改角色移动数值、兜帽、披风、静态头像、两个 Studio 或技能树 UI。

## 统一时间轴和配置

DA 的 `bUseBowPhaseTimeline` 启用新路径，蒙太奇为 `AM_RapidFire_Mobile` / `AM_PenetratingShot_Mobile`，使用 Prepare/Draw/Release/Recover/Hold/Lower 段。`StartBowPhase` 同时设置蒙太奇段和速度、安排该段结束时刻；进入 Release 才调用原 Strike/ReleaseBowArrow。阶段使用同一个绝对截止时间推进，消除每个阶段额外积累一帧的误差。超短展示段可在同帧跨越，但一次回调最多释放一箭；遭遇卡顿时在下一发释放前重新对齐时钟，不追补同帧箭雨。原整个蒙太奇的攻速乘法不再控制此路径。

首次 Prepare=.22秒，不随攻速缩短；五箭之间循环 Draw→Release→Recover。完成一轮进入 Hold=.25秒并归还能力占用；窗口内的下一轮跳过 Prepare，继续拉弦。无人续射则沿 Hold→Lower 放弓。取消则清除持弓续接窗口并停止本技能蒙太奇。混入 .04秒、混出 .08秒。

| DA 参数（秒） | 快射 | 穿射 |
|---|---:|---:|
| BowDrawSeconds | .093333 | .63125 |
| BowReleaseSeconds | .038667 | .135417 |
| BowRecoverSeconds | .108 | .166667 |
| BowMinDrawSeconds | .12 | .35 |
| BowMinReleaseSeconds | .06 | .12 |
| BowMinRecoverSeconds | .02 | .06 |

2026-12-07攻速修复后：三段各按 `基础时间 / 本轮攻速 / 本轮加速变异倍率` 计算，不再应用 BowMin* 固定下限。表中 BowMin* 仅是保留在现有资产里的旧值，不再影响运行时节奏；不清空人工资产。Prepare（首次举弓）与Hold不缩短，续射跳过Prepare。正常快射单箭周期约.24秒，穿射单轮约.933334秒，随攻速缩短。原有GAS攻速快照钳制范围.2～10保持，之后乘加速变异倍率；并非无限攻速。超过实际每帧一箭能力时受帧率限制，不同帧追补全部欠箭。数值是项目配置，不是外部游戏数据。

来源/覆盖顺序：C++默认（新路径默认关闭）→正式 DA 时间字段和 Montage 引用→激活时 GAS 攻速与分支快照。`Scripts/configure_rogue_mobile.py` 显式写以上动画字段、移动施放开关和移速倍率1；保留资源成本、伤害、变异与视觉参数。`configure_rogue_core.py` 已改为保留资源成本，且不把已启用的分段蒙太奇重新压成旧五循环。

## 可重跑入口与证据

先确认没有占用 Umbra 模块的编辑器，再用关联 Build.bat 完整构建 UmbraEditor Win64 Development。新图、反射字段不能用 Live Coding 代替最终构建。

1. 独立 UE 会话执行 `Scripts/configure_rogue_mobile.py`：创建/保存局部项目资产，输出 `Saved/RogueMobile/configuration.json`。不要在用户未保存的编辑器运行，因为脚本结束会退出。
2. 设置 `UMBRA_MOBILE_TAKE` 为新的目录名；可用 `UMBRA_MOBILE_CASES` 逗号分隔选择用例，执行 `Scripts/smoke_rogue_mobile.py`。正式地图为 `/Game/Characters/Rogue/Maps/L_SparrowPrototype`。
3. 用带 Pillow 的 Python 执行 `Scripts/verify_rogue_mobile.py Saved/RogueMobile/<Take>`，生成 audit.json、按实际时间戳编码的原速 GIF、姿态联系图。逐帧 PNG 和原生日志保留，不能只看联系图验收动作。

测试隔离物理输入，模式选择调用已有处理器，敌人/地面点击和移动使用 Enhanced Input 注入；不是人工物理键鼠。夹具只调整 PIE 位置、攻速和资源初值；cost_* 用例在进程临时设置成本，不保存。未关闭冷却或无敌。所有 nosound 录像均未试听。

当前实测：Take01 两项移动射击，快射两轮各5箭、穿射四轮各1箭；移动期间分别8/3次权威发箭，最大蒙太奇权重1，收尾0箭。Take02 包含双倍/10倍攻速、同目标重复点击、换目标、移动目标和15FPS上限；完整轮次箭数正确。同目标只一次 Prepare，换目标出现新 Actor 的 Prepare。Take02 地面取消测试未实际进入地面分支，不算通过。

Take03 保留失败记录：原320cm“地面”落点未进入地面分支；薄墙夹具误用 World.spawn_actor 导致后续中止。最后一轮25→0仍发完5箭，0资源拒绝、加速变异、模式切换与超范围回归已有录制，但不把整批称为通过。Take04 修正为已确认命中 Floor_0 的落点，并使用既有 SpawnSkillTestWall；最终结论以本节后续记录及对应 audit.json 为准。

## 局部回退

通过关联 UE 将 BP_Sparrow.Mesh.AnimClass 恢复为 `Review/ABP_SparrowTravelStep6_EvadeNative`；DA 仅恢复旧 Montage 引用、bCastWhileMoving、移动倍率和关闭 bUseBowPhaseTimeline。原正式蒙太奇未被改写；UE 保存的原 BP/DA 副本在 `Review/RollbackMobileCore`。**不要用备份整份覆盖现资产**，以免恢复用户之后的成本/外观调校。新图/蒙太奇可保持未引用，不直接删除或替换二进制。

源码只撤本次新增的输入/Actor交接、阶段时间轴和动画查询段；首次改动前文本在 `Saved/RogueMobile/Baseline`（部分新增文件/新增字段需按本次差异撤销）。关闭编辑器再完整构建。禁止 git reset/clean、用 HEAD 覆盖工作树、commit/push。回退步骤未执行，以保留当前实现。

## 2026-12-07 移动射击腿部冻结修复（实际姿态验收）

本轮直接接续当前磁盘的 ABP_SparrowMobileCore。此前 Take01–04 的发箭、蒙太奇权重检查不构成下半身动画通过；LegsBefore 实测重现了腿部被冻结。

### 根因与改动范围

最终 `AnimGraphNode_BlendListByBool_16` 的 True/BlendPose_0 实际连接 `LayeredBoneBlend_149`，False/BlendPose_1 连接 `CachedPose_UpperBody` 全身输出。旧作者代码把 True/False 意义理解反了，写成 `原条件 AND NOT CoreBowLayer`，导致核心射击强制走 False，绕过骨骼分层。

`UmbraBowMobileAuthoring.cpp` 改为 `原条件 OR CoreBowLayer`。已经接入的资产通过严格识别已有条件节点进行幂等修复，新建图也采用正确条件。核心以外保留原条件。只保存 ABP_SparrowMobileCore，未重跑广泛配置脚本。UE 中保留修复前副本 `/Game/Characters/Rogue/Review/RollbackMobileLegs/ABP_SparrowMobileCore`。

UE 导出的 EventGraph 修复前后逐字一致；AnimGraph 差异仅 AND→OR 和 CoreBowLayer 接线（保留不再使用的 NOT 节点）。官方状态机、LegIK、起停时间、蒙太奇、方向 BlendSpace、人工调参不变。BP_Sparrow、两个技能 DA、两个 Mobile 蒙太奇、三个方向 BlendSpace 的 SHA256 全部不变，**资源成本仍为 0/0，没有恢复 25/35**。

### 实际权重与动作证据

使用引擎 `GatherDebugData` 的最终姿态绝对权重，而不是仅读取当前状态名。读取引擎运行时生成的骨骼遮罩；脚位置取组件空间，排除角色整体移动。

| 移动且核心射击时 | 修复前 | 修复后 |
|---|---|---|
| 最终骨骼分层分支 | 0 | 1 |
| Ground Locomotion 绝对贡献 | 0.000020（约0.002%） | 1 |
| 快射左脚组件空间活动范围 XYZ/cm | 0.020 / 0.022 / 0.075 | 67.018 / 92.167 / 42.013 |
| 状态实际参与 | 状态变化但几乎不贡献最终姿态 | Idle/JogStart/Run/JogStop 均有实际贡献，Run达到1 |

运行时射击层遮罩：pelvis=0.25，spine_03=1；左右 thigh/calf/foot 均为0，层权重为1。这些是射击覆盖权重，腿的0表示使用移动底层；骨盆仍有原有25%混合，不声称整个下半身所有骨骼均完全独立。遮罩未修改。

UE 5.8.2、UmbraEditor Win64 Development 两次完整构建成功。LegsBefore 为正常攻速快射/穿射；LegsAfter 为正常和10倍攻速的两种技能，共四组。移动核心采样数为64/65/66/64，各组分层与Ground绝对权重均为1；连续帧确认有交替迈腿。脚位移范围只证明动作不再冻结，不代表步幅或足底接触已达到最终美术质量。

证据入口：

- `Saved/RogueMobile/LegsBefore/`、`LegsAfter/`：每帧PNG、evidence.json、按游戏时间戳原速编码的 rapid_move.gif、penetrate_move.gif；After另有两组高攻速GIF。
- `Saved/RogueMobile/leg-pose-audit.json`：实际权重、脚运动范围及遮罩；`LegsAfter/state-contribution.json`：各状态绝对贡献范围。
- `Saved/RogueMobile/LegRepair/`：before.copy、after.copy、EventGraph.diff（空）、AnimGraph.diff、graph-preservation.json、result.json。
- `leg-repair-baseline-hashes.json`、两个 build 日志、legs-before/after/repair.log。

复测：独立UE会话运行 `Scripts/smoke_rogue_mobile_legs.py`，环境变量 `UMBRA_MOBILE_TAKE` 指定不存在的新目录，`UMBRA_MOBILE_CASES` 默认四组；随后在仓库根目录用带Pillow的Python执行 `Scripts/verify_rogue_mobile_legs.py LegsBefore LegsAfter`。局部作者脚本为 `Scripts/repair_rogue_mobile_legs.py`，已有修复时再次调用作者函数不改图。脚本会退出所属编辑器，不在用户未保存会话运行。

输入为 Enhanced Input 注入，夹具仅在PIE中设置角色/靶位置、攻速及资源初值；未保存技能成本、未绕过伤害流程。nosound，未试听。未开展联网、打包、全技能回归、坡地/阶梯、披风或步幅/足滑精修验收；没有声称高攻速所有抬手细节已完成。现有启动日志中的自动化条件报错及既有警告不计作本轮测试通过，本轮以构建、脚本错误数组为空、姿态数据和实机帧为验证范围。

只回退本修复：用关联UE在当前ABP最终条件处将OR恢复AND，并让B接回已有NOT(CoreBowLayer)；或对照 RollbackMobileLegs 副本做这一个图差异，勿整份覆盖后来修改。源码按本轮差异撤回选择条件与可选诊断函数；涉及反射时关闭编辑器完整构建。不要恢复BP/DA成本、使用HEAD覆盖或直接替换uasset。回退未执行。

## 2026-12-07 攻速平台与发射方向回归修复

用户反馈高攻速不再明显加快、发射方式变化。比对当前代码与 `Saved/RogueMobile/Baseline/Source/Umbra/Skills/UmbraSweepAbility.cpp`，确认来自移动时间轴接入，而非腿部分层修正：

1. `max(BowMin*, BaseSeconds / BowCastSpeed)` 将快射最短周期锁成.20秒，穿射锁成.53秒。快射的Draw/Release下限在1倍时已高于基础值；固定下限也使加速变异收益提前消失。
2. 每段相对实际回调时间排下一段，Draw/Release/Recover各积累帧延迟，在高攻速时形成额外平台。
3. Actor锁定路径把Launch的瞄准点从旧远端平面改为敌人中心，改变近距离俯仰及穿过目标后的直线。旧五箭曲线本身没有被改掉。

本轮仅改 UmbraSweepAbility.cpp/.h：三段完整按攻速快照缩放；采用累计绝对阶段截止时间，跨过已到时的展示边界，但每次回调最多释放一箭，卡顿时不堆积同帧补射。首次Prepare=.22仍保留；保持原有.2～10攻速快照范围及之后的加速变异倍率。BowMin*资产值保留但不再控制运行时周期，参数用途见上节。现有资源/分支快照、首次扣费、伤害和取消路径不变。

发射Aim恢复旧公式 `角色位置 + 当前Forward * TargetLineLength + (0,0,15)`；Forward仍在每箭释放前用当前锁定Actor方位更新，保留移动追踪，已发射箭不追踪。快射16cm弧高/18cm横向曲线、0/-1/.65/1/-.65顺序、箭速2400；穿射直线与箭速3200未改。此次未写任何内容资产、资源成本保持0/0。并非宣称坡地高度适配已完成，当前仍是原型平面瞄准规则。

### 本轮实测

UE5.8.2完整构建成功，11组PIE脚本错误为空。正常1/2/4/8倍攻速、移动射击、同目标重复点击、地面取消、15FPS上限均有记录。下表为实际发箭间隔中位数；快射统计同一轮相邻箭，穿射统计相邻轮释放。包含真实帧调度，不是公式预测。

| GAS攻速倍率 | 快射间隔/秒 | 穿射间隔/秒 |
|---|---:|---:|
| 1 | .2351 | .9653 |
| 2 | .1216 | .4969 |
| 4 | .0595 | .2689 |
| 8 | .0333 | .1546 |

完整快射轮次全为5箭、穿射1箭；未出现相同发射时间戳重复发箭，收尾均0箭。地面取消后无新箭。同目标反复点击只有一次Prepare。五组用例末尾有一次Release尝试未产生箭：目标已被真实伤害击杀，近邻样本生命为0，正常拒绝向死亡目标续射；不是丢箭或把未完成轮次算完整通过。对比GIF标记 TARGET DEAD - auto stop，不能把后段停射误作攻速平台。15FPS快射约.0666秒/箭受每帧一箭限制；没有解除已有10倍攻速快照上限，亦未声称无限速或完全消除帧率量化。

移动且核心射击时各档Ground最终贡献均为1，脚部组件空间继续运动；ABP和EventGraph未写。证据：`Saved/RogueMobile/SpeedRepair/audit.json`、`leg-regression.json`、`build.log`、`ability.cpp.diff`/`ability.h.diff`（基于本轮磁盘内容）；`SpeedAfter/evidence.json`及逐帧PNG，`speed-after.log`。连续原速对比为 `SpeedAfter/rapid-speed-comparison.gif`、`pierce-speed-comparison.gif`（1/4/8倍并排，时间对齐，0.1秒采样）。

复测脚本：独立UE执行 `Scripts/smoke_rogue_mobile_speed.py`，使用新的 UMBRA_MOBILE_TAKE 目录名。当前审计 `Scripts/verify_rogue_mobile_speed.py` 默认读取 SpeedAfter；重跑时需对应修改读取目录。测试为输入注入，真实目标会死亡，未增生命或无敌；nosound未试听。未测试联网、打包、坡地、全部距离/碰撞组合和本轮加速变异（公式路径保留但未另测）。启动日志既有自动化条件报错不计为本轮通过项。

回退仅按 SpeedRepair 中的磁盘差异撤本轮两份源文件新增段，保留之后的无关修改；关闭编辑器完整构建。无需恢复任何ABP、DA或蒙太奇，尤其不要回退腿部分层或恢复25/35成本。回退未执行。

## 2026-12-07 地面摩擦、滑步与披风再诊断（只读）

用户修改地面摩擦后仍见滑步与披风异常。本轮通过UE读取当前资产并做四组PIE：收弓/移动快射，各自布料开启与临时关闭。没有保存蓝图、网格、动画、布料或移动参数；关闭布料只是隔离诊断，不是交付方案。

当前正式值：GroundFriction=100，MaxAcceleration=1200，MaxWalkSpeed=500，bUseSeparateBrakingFriction=true，BrakingFriction=0，BrakingFrictionFactor=2，BrakingDecelerationWalking=2000。此前6→100确已生效。但独立制动启用时，松开输入使用独立摩擦而非GroundFriction；恒定减速度仍为2000。调高GroundFriction不等于同步动画足底，也不等于Greystone的整套移动行为（后者独立制动关闭、加速度4096）。不建议为掩盖滑步直接恢复这些差异。

当前持弓循环 CoreBowRate=实际速度/500，满速约1；收弓 TravelRunPlayRate 实际约.602。原包四向Jog源动画低位足部水平速度估算约323～373cm/s，方向之间不同；这些是原动画空间采样，未当作重定向后最终校准值。

实际Run且速度>450的低位脚样本（脚高度在本组最小值+5cm内，相邻帧计算世界水平速度）中位数：收弓65.25cm/s、关闭布料47.06；快射241.28、关闭布料235.96。样本对数16/16/26/27。该指标是低位足部滑移代理，不是精确接触力/足底锁定测量，包含转向和混合。它支持持弓位移/步幅未匹配，布料不是滑步主因；不能由“腿已在动”宣称足底同步通过。后续应单独标定前后左右移动循环、起停重叠及骨盆混合，而非改用户GroundFriction。

当前网格仍为SK_SparrowRogueCloth_EvadeStable；组件速度比例.25、最大距离比例.35、模拟开启、旋转瞬移阈值60°、ResetAfterTeleport=true。实际Chaos配置阻尼.14、局部阻尼.08、惯性虚拟角比例.2、6次迭代/2子步都存在，非丢失旧修正。射击用例记录单帧90°朝向变化，而普通移动两组最大约35°/27°；射击入口/释放及移动瞄准代码存在直接SetActorRotation。90°超过60°布料重置阈值，是应先隔离的明确突变来源；未读取求解器reset事件，不宣称所有披风抖动都已归因此项。布料开关连续帧显示模拟增加披风折叠/回弹；展示分段对胸部/碰撞体是否产生额外不连续还需进一步测量，不能仅凭代码段名认定。

证据：Saved/RogueMobile/MotionClothAudit/asset-audit.json、Chaos配置导出、source-foot-speeds.json；MotionClothCompare/evidence.json、foot-audit.json、cloth-on-off.gif及逐帧PNG；motion-cloth-audit.log。脚本Scripts/audit_rogue_motion_cloth.py。4组脚本errors为空，nosound未试听；本轮不包含修复后的验收、不包含新构建，也未做坡地、联网、完整披风求解器数据采集。

## 2026-12-07 移动、停步与射击转向修正

本轮接续用户明确要求修复停步滑步，同时处理上轮定位的持弓循环与披风突转。仅正式BP_Sparrow的新持弓校准属性、ABP_SparrowMobileCore的JogStop退出/原收弓Stop播放率及必要C++接入发生变化。官方EventGraph导出逐字一致（245713字符）；不替换官方状态机或素材。未修改披风模拟/碰撞/阻尼参数、原包动画、网格、Studio或头像。

### 改动与配置源

- 原自动JogStop→Idle使用长收弓片段的“剩余时长”阈值，换成短的方向停步片段后，移动射击会在约331cm/s时提前进入Idle。退出改为现有ABP Speed<3cm/s，过渡.08秒。保留其他进入/退出状态和旧节点，不删除官方EventGraph。
- 收弓Stop当前源窗口.85→1.50约.65秒，旧1倍播放在角色停住后仍拖约.44秒。该序列节点PlayRate改为2.6，对齐当前500cm/s、2000cm/s²制动约.25秒。没有改移动制动参数。该校准针对当前正常移速，不是完整距离匹配系统。
- 新BP属性 `BowLocomotionReferenceSpeeds`：X前向380、Y侧向260、Z后向270（cm/s），由当前正式网格运行时低位脚运动估算首版校准。核心弓循环用当前速度除以按方向插值的参考值，播放率保持原.1～3安全范围。默认零禁用，其他角色/技能保留原逻辑；收弓参考速度和TravelRunPlayRate未改。起步和方向Stop的动画播放率未直接改写。
- 移动核心弓不再在激活/每箭释放时直接SetActorRotation；Character Tick用当前CharacterMovement的Yaw速率（本角色600°/s）渐转追踪目标。箭矢仍按当前目标方位发射，攻速时间轴、五箭顺序、资源和伤害快照未改。非核心技能、普攻转向不在此改动中。

来源顺序：C++新校准字段默认0→BP_Sparrow三向值→运行时移动速度/方向；ABP原收弓Stop节点PlayRate和JogStop→Idle条件由本轮局部作者入口写入。`Scripts/configure_rogue_motion_stop.py`先保存UE回退副本，拒绝覆盖已有回退；不应无条件重跑覆盖后续人工调参。内部`ConfigureMobileStopExit`有标记保护，已接入时不重复改图。

### 前后实测

| 指标 | 修复前 | 修复后 |
|---|---:|---:|
| 收弓停步：进入Idle比实际静止晚 | .443秒 | 同一采样帧 |
| 移动快射：进入Idle时速度 | 331cm/s | 0 |
| 移动快射低位脚部世界速度中位数 | 241.28cm/s | 62.34cm/s |
| 快射关闭布料对照：同指标 | 235.96cm/s | 51.98cm/s |
| 快射最大采样帧间转角 | 90° | 27.96° |

脚部指标是相邻低位脚样本的世界水平速度，包含转向/混合，不是精确足底接触测量；它支持明显滑步改善，不等于所有脚底锁定为零。收弓持续移动指标约68cm/s，与之前65cm/s接近，此路径未重调。当前路线不再出现过早站姿滑行或停止后长时间播Stop。射击90°突转已消除，测试不再跨过60°布料重置阈值；未读取求解器重置事件，不将此称为所有环境披风问题彻底解决。

UE5.8.2完整构建通过（首轮编辑器工具TObjectPtr遍历类型错误已修，成功日志build2.log）。正常收弓/快射、布料开/关四组PIE错误数组为空，连续对比：`Saved/RogueMobile/MotionStopAfter/travel_move-comparison.gif`、`rapid_move-comparison.gif`，左右修复前/后，按游戏时间对齐原速显示，原始PNG保留。不是只凭状态名或单张截图验收。

当前参数实读与保存后确认：GroundFriction100、MaxAcceleration1200、BrakingDecelerationWalking2000、独立制动true/0、MaxWalkSpeed500；资源成本0/0。操作入口仍为L_SparrowPrototype，WASD移动后松开，技能1/2锁定目标后WASD移动再松开。nosound未试听；未验联网、打包、坡地/阶梯或所有移速组合。

证据与回退：Saved/RogueMobile/MotionRepair含磁盘原文备份、精确源差异、ABP前后导出、EventGraph一致性、application.json及构建/配置日志；MotionClothCompare为修前，MotionStopAfter为修后。通过UE保存的副本位于 `/Game/Characters/Rogue/Review/RollbackMotionStop20261207/`。回退仅恢复ABP这一个退出条件与Stop节点播放率、将BP新三向参考归零，并按本轮差异撤回渐转和速度查询；勿整份覆盖用户后续修改，勿恢复25/35或回退攻速/腿部分层。反射变化关闭编辑器完整构建。回退未执行。

补充回归已完成：`MotionStopExtra`为收弓/快射各三次短按停步（.20/.15/.35秒按压）、穿射常规移动停步、4倍攻速快射。六次短停均在速度0进入Idle，采样帧与实际静止对齐；穿射/高攻速停步亦如此。脚部低位滑移指标分别约61.01/55.91cm/s，最大转角约25.76/27.57°；短按未到满速，不虚报满速步幅指标。完整轮次箭数仍5/1。证据`short-stop-audit.json`、`motion-audit.json`与各用例原速GIF。

本轮补测启动曾等待另一个Build.bat进程的锁；未终止他人构建、删锁或绕过Live Coding，该构建完成后UE正常继续，extra.log保留等待与后续运行记录。8组PIE均结束，错误数组为空；编译和启动中的既有弃用/自动化条件/零DeltaTime警告不计为本轮测试通过。
