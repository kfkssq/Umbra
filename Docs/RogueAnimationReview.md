# Sparrow 动画全面审核与修正方案（2026-12-01）

## 结论与范围

当前 Sparrow 的问题是运动表现架构被过度简化，不能靠继续调整混合秒数、减慢播放或限制披风解决。推荐以官方 Sparrow ABP 的项目内副本为基础，借鉴当前 Greystone 的状态划分、输入采集、缓存姿态与分层方式，重新接入“收弓移动—停步—举弓射击—放弓移动”。不是把 Greystone 的骨架/动作移植给 Sparrow，也不直接恢复第三人称持弓跑动。

此次只读实际 UE 资产、代码并写审查文档；未改正式 Source/Config/Content，未构建、未进行新的 PIE 动作验收。现有新步频校准、脚步音、兜帽外观、Fab头像和手调Studio都作为基线保留。

证据：Saved/RogueAnimationAudit_2026-12-01/ 下 Greystone、SparrowCurrent、SparrowOfficial 的 txt/t3d；audit.json 的角色CDO和图导出；clips.json 的实际动画元数据。第一次审计完成三图导出后，读取动画Python属性失败并在退出时异常终止；未把它记为成功全流程。单独修正后的 clips.py 正常退出0，补齐元数据。图中历史编译消息不等于本次重新编译结果。

## 实际对照

| 项目 | 当前 Greystone | 当前 Sparrow |
|---|---|---|
| 玩家AnimClass | /Game/Blueprints/Player/Greystone_AnimBlueprint | /Game/Characters/Rogue/ABP_RogueBowDown |
| 地面状态 | Ground Locomotion：Idle、JogStart、Run、JogStop | 无动画状态机；两个SequencePlayer直接TwoWayBlend |
| 起步 | Jog_Fwd_Start，起始位置.6秒 | Sprint_Fwd循环按速度混入 |
| 停步 | Jog_Fwd_Stop，起始位置.72秒、不循环 | 速度下降使MovementBlendAlpha归零，无独立减速/重心回收动作 |
| 停步触发 | Run→JogStop使用 !IsAccelerating | 只读速度，不能分辨主动制动、短点按、受阻和急停射击 |
| 可中断 | Start→Stop、Stop→Start、Idle→Run等分支 | 无对应起停状态分支 |
| 跑姿与倾斜 | JogFwdSlopeLean，X=-YawDelta，Jog同步组 | 单Sprint_Fwd，无同步组，无转向倾斜节点 |
| 分层 | LocoPose缓存、UpperBody缓存、LayeredBoneBlend、FullBody选择 | UpperBody Slot直接输出全身；0个LayeredBoneBlend |
| 骨骼过滤 | pelvis深度4，thigh_l/thigh_r深度-1，MeshSpaceRotationBlend | 无骨骼遮罩 |
| 最终处理 | LegIK；另有最终Slot | 无LegIK或等价脚部约束 |
| AO | 有节点但本次读取Alpha=0，不能宣称当前启用 | 无AO |

Greystone Run→Stop混合.1秒，Stop→Idle自动退出混合.4秒，Start→Run自动退出混合.8秒。**这些不是建议直接复制的数值**。读取到JogStart仍LoopAnimation=true，且导出保留自动退出与循环冲突的编译警告；Start→Run的.8秒也不宜直接作为RPG响应时间。不能因为它更成熟就把它当作没有缺陷的模板。LegIK节点存在不等于已有地形射线脚锁/完整坡地适配。

官方 Sparrow 本身也有 Ground Locomotion、JogStart/JogStop、JogFwdSlopeLean、分层及LegIK。现用自建图没有继承这些。当前源码已是后续校准版：SourceRunSpeed=775cm/s、FullStrideSpeed=180cm/s；500cm/s时循环约.645倍，而不是旧450基准的1.111倍。现有脚步校准解决了部分滑步，却不能制造停步动作。

两角色CDO移动参数相同：MaxWalkSpeed500、MaxAcceleration4096、GroundFriction100、BrakingDecelerationWalking2000、BrakingFrictionFactor2、未启用独立制动摩擦、Yaw600度/秒。普通导航到点取消只撤移动意图，不直接StopMovementImmediately；其快速减速由高摩擦等参数共同决定，不能用500/2000简单认定停车需要.25秒。攻击入口则明确StopMovementImmediately，随后BeginPrimaryAttackFacing直接SetActorRotation。需要区分普通停步和攻击急停。

## 根因与优先级

1. **P0：没有真正的起停阶段。** alpha=clamp(speed/180)只会缩短跑姿，speed归零时播放率也归零。手臂、骨盆和脚不能完成独立于位移的收势。EUmbraBowPose目前是表现标签，不是驱动动画状态机的状态。
2. **P0：攻击接管全身且朝向瞬切。** 移动速度清零、角色朝向直接改变，紧接全身射击。腿部刹停、上身举弓与角色转向没有协调；布料突转保护只缓解后果。
3. **P1：起停和循环应采用不同的时间基准。** 当前按实际速度驱动循环是合理校准，但未来不能把同一公式套给Stop：人已经停止位移时，收势还必须继续播放。应像Greystone用稳定参考或阶段进入快照给一次性动画定速。
4. **P1：基础射击仍是程序拼接。** 1.1秒序列将RMB_Drawback前1.8秒压进.25秒（7.2倍局部压缩），再用约.033秒衔接Primary_Fire_Med。即使离弦计时正确，也不保证肩肘速度、脚位和重心连续。须替换/重做动作段，不再把“有插值”当“自然”。
5. **P1：缺少步态相位和转向表现。** 原地跑循环没有与起停共享接触相位；45/90/180度改向只有胶囊旋转，缺少相应倾斜/换脚。
6. **P2：脚部与布料是末端修饰。** 先修运动和朝向，再评估脚锁/IK、披风。不能再靠压小披风摆幅掩盖骨架突转，也不能仅加IK而保留错误步相。

## 实施状态（2026-12-01）

先前 `ABP_SparrowOfficial` 的视觉效果已被用户否决。最新正式类为 `ABP_SparrowLocomotion`，从官方完整基线重新逐项适配，当前证据见 [RogueOfficialBaseline](RogueOfficialBaseline.md)。以下保留审计时的方案，不代表所有精修矩阵均已完成；特别是独立Pivot、支撑脚相位、坡地脚锁和披风约束仍待后续。

## 建议结构

新建项目内候选 ABP_SparrowLocomotionV2（名称为方案，不代表资产已存在），从官方Sparrow ABP复制后定向改造。旧ABP_RogueBowDown保留作回退，不在原包上改图。先在临时PIE候选中对照，验收后才切正式BP。

地面表现：BowDownIdle → MoveStart → MoveLoop → MoveStop → BowDownIdle；MoveStart可被短点按转MoveStop；MoveStop有新输入可立即转MoveStart/MoveLoop，不等整段结束。大角度反向用Pivot/Turn候选分支，只有通过实机审查才启用。禁止人为强制完整4秒停止动画造成控制延迟。

战斗表现：地面姿态保持独立评估；ShotPrepare → Draw → Release → Recover/Lower；释放前取消不发箭，释放后保留已提交箭并恢复移动。移动取消时下肢及时进入起步，上肢以短恢复段放弓。站定射击可按阶段混入有限骨盆/腿部权重，而不是永久全身Slot或永久只动上身。弓、双手、弦和箭的连续关系是遮罩选择的验收条件。

优先级：死亡/强控 > 闪避等已授权全身动作 > 射击表现 > 普通移动；禁止表现状态自行重新激活GAS或补发箭。停步缓冲不等于延迟输入；先保留真实游戏停止/取消语义，只让模型完成短收势。若要改变胶囊制动距离，必须单独评估并作为独立调参批次，不连带修改Greystone。

## 具体实施步骤与参数边界

### 第一批：起停与改向

- 动画实例缓存实际速度、局部速度方向、加速度、移动意图、是否制动、前帧朝向/YawDelta、地面状态及游戏行为优先级。C++提供游戏事实，ABP负责片段、遮罩、过渡；数据读取放游戏线程，不能在多线程姿态图直接遍历Actor/GAS。
- 区分普通到点停步、按键松开、移动受阻、攻击急停，避免速度阈值附近反复Start/Stop。增加进入/退出滞回与短输入识别；数值待实录调，不预设为游戏规则。
- 起步/停步非循环；按剩余时间/有效脚步相位退出。状态切换尽量接同侧支撑脚；同步标记只在确实标注左右触地事件后加入，不以同步组名称代替相位校准。
- 候选表现窗口：MoveStart有效段约.12–.25秒、MoveStop收势约.15–.30秒，作为试调目标，不承诺已找到可用片段。大角度转向在现有前摇内消化；不可新增未同步的攻击等待时间。
- 保留当前775cm/s循环校准作为起点，重新标定新选片段。Stop用进入速度/配置参考的稳定播放率，不跟随当前速度减至0。循环、起停、转向分别暴露参数，明确作者脚本覆盖字段。

### 第二批：停步举弓与取消衔接

- 用真实骨骼分层保留下肢收势，调整骨盆与脊柱权重；Greystone pelvis/thigh过滤仅作结构参考，Sparrow必须重新验证双手、弓和肩线。
- 重新逐帧检查Draw/Release/Lower源姿态，优先选兼容片段并制作项目内派生动作；不再依赖7.2倍压缩的Draw段。
- 在GAS既有前摇/攻速快照时间内安排转向和举弓；不能视觉延迟却让箭提前发，也不能每帧重取攻速使已开始施放变速。极端攻速下缩短准备/降低动作幅度应有明确下限，不能偷偷改伤害节奏。
- 攻击朝向接管需有明确交还条件：取消、失败、死亡、控制、自然结束均恢复移动控制；不新增与CharacterMovement互相争夺Yaw的Tick旋转。
- 移动取消先保证及时响应，再处理上身放弓；不可因为观看蒙太奇恢复段而留下攻击队列或重复箭。

### 第三批：精修与技能衔接

- 加入与转向角速度一致的小幅倾斜；验证官方Lean片段是否适合收弓姿态。
- 恢复适配Sparrow骨架的LegIK，之后再按坡地证据决定是否需要地面射线脚锁/stride warping；不一开始扩张成Motion Matching工程。
- 回查披风惯性/距离限制与60度突转重置是否仍必要，避免重置跳变。脚步音沿中央音效体系，以最终落脚接触去重触发。
- 基础闭环通过后才接三箭连射、穿透蓄力；复用举弓/放弓接口，但保持各自释放契约和独立真实箭轨迹。先不扩大本轮到完整技能系统。

## 原包候选的实际读取与待确认

本次读取到Sprint_Fwd_Start 2.2秒、Sprint_Fwd_Stop 4.333秒、Sprint_Fwd_Pivot180 2.1秒；Jog_Fwd_Start 2.467秒、Jog_Fwd_Stop 2.933秒；TravelMode左右90/180转身约1.7–2.502秒。它们的存在和时长已由UE读取；**本次没有逐帧确认脚位、持弓高度及可裁剪区间**，不可仅凭名字判定适用。候选第一步需在当前兜帽模型上分别记录正面/侧面与topdown连续帧，检查实际重心、脚接触、根位移和收弓兼容性。有效段往往只是整段中的一部分，严禁凭总时长直接倍速拉短。

## 验收矩阵与交付

- 默认移速：Idle→起步→至少两个跑步周期→停步→Idle；短点按、短距离到点、连续点击、按住移动各一组。
- 改向：45/90/180度，起步中松开、停步中再走；检验脚相、胶囊位移与朝向接管。
- 攻击：跑动点击敌人急停、抬弓、离弦、放弓再走；释放前/后取消、连续输入、闪避、控制、死亡。
- 多帧率与速度：默认及30/15FPS、游戏允许的移动/攻速范围；夹具参数必须标注，不拿测试改速录像冒充默认玩法。
- 地形：平地、坡面、台阶边缘、墙边；近远目标与移动目标。
- 每次交付正常时间轴连续录像，附实际速度、加速度、状态、动画时间、脚接触、ActorYaw、箭释放记录。脚滑指标+图像同时看；编译通过、状态切换成功、声音派发都不能替代视觉/试听验收。
- 验收要求：收弓移动不抬成战斗持弓；停车有收势但输入不被锁；短点按不会完整播放长起停；放弓不造成腿部滑行；离弦与实体箭对应；控制打断无残留队列。连续录像需保留真实时基，沿已修复GIF累计量化方案。

回退只切回原AnimClass/本批配置并通过UE保存；反向撤销自己新增的代码hunk，不reset/clean，不替换二进制。正式实施前记录每个目标的当前哈希与参数，防止覆盖并行工作。头像、Studio、技能树背景和其他人工美术参数完全不属于本修正范围。
