# 技能5：聚怪、踉跄与熔岩喷发

起手在角色脚下建立持续1秒的7.5米引力场，每0.05秒捕获同层、无遮挡的新进入敌人。以3500cm/s²起始加速度持续向起飞位置牵引，越靠近中心加速度越强（最多2倍），速度上限850cm/s，停在约150cm外（仍遵守胶囊和场景碰撞，拥挤时可能更远）。不会穿墙、跨过没有地面的落差，也不会把敌人传送到玩家后续选择的远处落点。起手取消立即释放本次拉拽控制。

实际Landed保留原震地伤害/治疗/第二段吼声，另创建AUmbraRecoveryLava。其Radius与落点指示器直接共用DA.Radius，当前300cm。符合该地面区域的敌人先踉跄1.6秒；喷发在落地后1.5秒将仍在区域内的敌人以850cm/s原地垂直击飞，覆盖之前的水平速度，不施加径向推力。没有独立喷发额外伤害。原BP_Barbar_Skill_LavaImpactHeavy的Delay=1.5秒由配置脚本读取确认，原厂蓝图不改。

岩浆持续4.5秒，每0.5秒通过UmbraDamage::Apply提交ExplicitChannels Fire伤害：每秒基础12+0.2×施法者AbilityPower，按间隔折算，禁止暴击，仍经过现有魔法防御/火焰抗性、护盾和死亡结算。不是直接修改Health。每次脉冲重新查询当前区域；离开/跨层/被墙隔开后停止受伤，回到区域继续，空中远离地面的敌人不持续受到地面燃烧。区域已落地后独立存在，不随收招取消而销毁；施法者Actor/ASC销毁则清理。到期销毁区域；StrikeVisualLifetime同步4.5秒避免无伤害区域继续显示活跃熔岩。

UUmbraEnemyControlComponent拥有Pulled、Staggered、Airborne状态，通过现有State.Stunned阻止攻击/普通受击动作打断控制；AI暂停导航，实际击飞使用CharacterMovement。控制结束移除自己的Tag计数，死亡时不会恢复走路或站起。霸体目标不接受此控制。当前BP_Enemy_Melee_01的CrowdControl.StaggerAnimation指定同骨架现有HitReact_Front。该素材为additive受击，通过动画蓝图DefaultSlot的动态Montage按素材原速正向播放一次（约0.667秒），使用0.05秒淡入、0.1秒淡出；不切换SingleNode模式，动作结束自然回到待机；1.6秒控制时间独立于短动画，提前击飞或死亡同样清理姿势。没有死亡动画回退、倒地冻结或倒放起身。未配置StaggerAnimation的敌人只执行控制规则，不借用死亡动作；原厂动画不修改。

落点确认后，下坠阶段通过现有M_TargetCircle显示固定在目标地面的橙色圆形指示器，半径直接来自DA.Radius；实际Landed或中断的Phase 0立即清除。选点预览保持原逻辑。岩浆存续期间不显示范围指示器；喷发、飞散火星等原特效装饰不扩大伤害边界。下坠指示器通过现有RecoveryPhase多播生成，但网络验收状态以Progress为准。

## 配置入口

/Game/Skills/Greystone/DA_StoneRecovery → Recovery|Lava。C++给默认值，DA保存值覆盖；Scripts/configure_recovery_lava.py为显式配置入口。主要字段RecoveryPullRadius/Speed/Acceleration/StopRadius/Duration、RecoveryKnockdownDuration（为兼容资产保留序列化名，编辑器显示Landing Stagger Duration）、RecoveryLavaDuration、RecoveryBurnInterval/BaseDPS/APCoefficient、RecoveryEruptionDelay、RecoveryLaunchVertical。改喷发延迟必须同时改项目表现时序（当前原厂Delay固定1.5），不要只改单边。资源消耗继续0。

## 验证入口

Scripts/smoke_recovery_lava.py：完整聚怪/踉跄/燃烧/喷发，范围外安全，离开后停伤和重新进入，起手取消，墙体阻挡，引力期间新进入的目标，击飞前后XY不变，踉跄期间死亡与控制清理；记录Saved/RecoveryLava/pie.json和RecoveryLavaPIE.log。具体当前已验证/未验证项目见Docs/Progress.md。






动画调参：BP_Enemy_Melee_01 → CrowdControl → StaggerAnimation；当前资产 /Game/ParagonMinions/Characters/Minions/Down_Minions/Animations/Melee/HitReact_Front。精确重绑入口Scripts/configure_recovery_stagger.py会校验骨架一致，不改其他技能参数。

最新验证（踉跄版）：UE 5.8.2编译、11项技能/战斗自动化、7场景渲染PIE通过；检查实际站立受击截图和Montage正播/自然淡出，无SingleNode叠加动画警告。未验证多人、打包和其他敌人骨架。


2026-11-18范围收紧：DA_StoneRecovery.Radius由350cm调整为300cm（半径缩小约14%），作为向岩浆坑主体对齐的调参值；实际落地伤害、踉跄、燃烧、喷发及选点/下坠指示器均读取同一Radius。起手RecoveryPullRadius保持750cm。只改此半径使用Scripts/configure_recovery_radius.py；完整岩浆配置脚本同步300cm。未运行PIE，最终坑边视觉贴合待用户自行确认。

## 2026-12-02 吸附动作核查与待审核素材方案

只读审计入口 `Scripts/audit_recovery_pull_animation.py`，结果 `Saved/RecoveryPullReview/audit.json`。临时生成四种敌人的编辑器实例以执行构造逻辑，读取实际mesh/骨架/ABP后销毁，不保存地图或资产；直接读CDO的Mesh为空，不能据此认定正式敌人缺模型。

DA_StoneRecovery实际保存值：Speed850cm/s、Acceleration3500cm/s²、Duration1秒、Radius750cm、StopRadius150cm。吸附每帧StopMovementImmediately后AddActorWorldOffset，基础动画却从GetVelocity读取GroundSpeed；Pulled没有GetControlAnimation分支，因而直接位移可能仍显示待机。当前生成ABP移动支路为Idle/Run二选一，没有方向步行混合。

骑士实际骨架SK_DKM_Full，Anim_DKM_Walk_Alert_Fwd/Bwd/Left/Right及四斜向动作均已读回；四正方向各约1.067秒、非Additive、未启用RootMotion，骨架相同。动画名称只用于筛选：抵抗姿势、足底接触与循环接缝仍需渲染预览。骷髅原包只有Idle/Walk/Run/Death/Prone_To_Stand；Walk1秒、Run0.6秒，与当前骷髅骨架匹配，没有原包后退／侧步。不能靠倒放前进动作代替方向动作。

提交审核的首版：骑士使用现有Alert方向步行，骷髅用同组方向动画重定向到自身骨架并保存项目Review副本；以实际受碰撞限制后的位移驱动步态，保持方向混合相位连续，起止平滑过渡，临近停止圈减速。先不叠加未经确认的上半身受击动作。拉拽速度500cm/s、加速度1400cm/s²；1秒持续时间不变意味着外围目标可能只能被拉近。该阶段仅完成核查；后续接入见下节。

## 2026-12-03 牵引正式接入与断环临时预览

2026-12-04 迟缓步态临时方案：用户反馈脚步像主动快走，新增动画实例 `PullPlayRateScale` / `PullMaxPlayRate`（默认1/3保留正式行为）。`Scripts/configure_sluggish_pull_review.py` 仅复制现有正式ABP为两种敌人的 `Review/Pull/ABP_PullSluggish`，设倍率0.65、最高原速1.25倍，牵引混合进入0.2秒、退出0.25秒。倍率在运行时实际位移/参考步速结果上应用，随后限幅，不修改牵引移动、方向选择或断环；允许身体位移略快于脚步形成拖步，未新增上半身姿态。

配置由ABP类默认值覆盖C++默认；`PullPlayRate` 是C++每帧计算的只读输出。过渡时长属于ABP的 `Umbra pull review` Bool混合节点 `BlendTime_0/1`；显式作者工具仅允许Review路径修改，保存时编译动画图。临时资产独立保存，正式BP不引用它们。`-SluggishPullSmoke` 为无截图测试；`preview_pull_locomotion.py` 加 `-SluggishPullPreview` 在独立编辑器中自动循环四方向、30FPS、最多5分钟，PIE内临时换动画类，不保存地图或敌人。

用户要求继续完成技能后，通过 `Scripts/configure_recovery_pull.py` 将方向混合加入原有 `ABP_DarkKnight` / `ABP_Skeleton`，保留现有输出前的攻击、受击、倒地和起身逻辑。正式 BlendSpace 与骷髅重定向序列保存在各敌人 `Animation/Pull/`，不依赖 Review 副本。普通／精英骑士和骷髅 BP 的 `CrowdControl.bSmoothPull=true`；其他敌人维持原开关值。

配置来源：`DA_StoneRecovery.RecoveryPullSpeed=500cm/s`、`RecoveryPullAcceleration=1400cm/s²`，覆盖 C++ 默认；半径750cm、停止半径150cm、持续1秒均保留。`configure_recovery_lava.py` 同步速度默认，避免再次运行时恢复旧值。动画的 `PullStrideReferenceSpeed=200cm/s` 位于恢复动画实例，按角色缩放修正播放速度，使用碰撞后实际位移而非指令速度。`bSmoothPull` 开启时按剩余距离及剩余时间限制速度，保留水平扫掠和地面检查。

脚下标记已于2026-12-03获用户审核通过。`Scripts/configure_pull_indicator.py` 将预览材质通过UE复制并保存为 `/Game/Skills/Greystone/Presentation/M_PullIndicator`，仅绑定四种骑士/骷髅 BP，不重新应用技能数值。颜色、线宽保持获批材质，世界半径45cm（精英不额外放大）。`CrowdControl.PullIndicatorMaterial/Radius/FadeDuration` 为配置入口，BP保存值覆盖C++默认，运行时读取这些值并通过MID的 `Strength` 驱动0.2秒淡出；修改MID Strength会被运行时覆盖，颜色和线宽由材质控制。

`UmbraEnemyPullIndicator.cpp` 由现有复制控制状态驱动：Pulled时创建并跟随脚底，每敌人只维护一个Decal，连续牵引复用；离开Pulled后淡出销毁，死亡和EndPlay立即清理，专用服务器不创建视觉。只表现牵引控制，没有另加移速减益。共享瞄准材质未修改。预览图/脚本仍保留，但不再作为正式资源依赖。

断环接入时发现上一轮正式骷髅动画复制后未显式保存，补充 `save_loaded_asset` 并补存8个 `Animation/Pull/A_SK_Pull_*`，须通过新进程加载日志核验无缺失动画。此前仅测步态参数的通过结果不能证明动画资源已正确持久化。

联调实际读回：当前 DA 的 `LavaTotalBase=0`、`LavaTotalAPCoefficient` 指向 `CT_SchoolAPGrowth.DirectHit.AP`。空手 AP=0 时岩浆伤害为0，不能据此认定持续伤害失效。本轮未修改伤害公式或数值；曾尝试增加来源快照，但在确认零基础值后撤回该试改。技能默认学派由 `ResolveSchool` 回退为火；不能将未装备学派误认为中性无火版本。测试中另用现有 PIE 装备夹具提供100 AP，验证真实持续扣血，正式武器和技能资产不受夹具修改。

验证入口：`Scripts/smoke_recovery_pull.py` 使用真实槽位5输入，检查四种敌人方向步态、位移、取消、墙体阻挡、晚进入、韧性免控，以及默认火／装备火学派的落地/岩浆/喷发/控制清理；无截图。结果输出 `Saved/RecoveryPullReview/integration.json`。本次构建和资产配置已通过；最终 PIE 结果以该报告及 Progress 最新记录为准。多人客户端方向步态、打包和其他敌人骨架未验证；当前 PullVisualVelocity 在权威端计算，不能将单机步态验收视为客户端步态已接入。

## 2026-12-05 真实技能5时间对齐预览（未正式启用）

入口 `Scripts/preview_skill5_pull_timing.py`。真实槽位5输入启动技能，读取 `DA_StoneRecovery.RecoveryVanishTime / PlayRate`，当前为2.05秒；它表示玩家起手升空阶段结束，不是落地后岩浆喷发导致的敌人升空。选点和落地后的喷发不提前、不扩大范围。

新增默认关闭的 `umbra.Review.RecoveryPullTiming`，仅PIE世界生效。开启时 BeginRecoveryPull 采用上述时间；控制组件使用“剩余距离 / max(剩余时间,0.15秒)”作为期望速度，受原技能速度及250cm/s限制，加速度以原配置与450cm/s²较小者为基准，保留原有近中心倍率、刹车、地面检查、碰撞扫掠。晚进入或被挡住的敌人允许未到中心，绝不传送或超速。关闭开关/非PIE沿用原时长、速度、加速度逻辑；不修改正式DA默认值。

临时脚本仅在内存将RecoveryPullDuration同步为2.05秒，供现有起飞音效调度读取，退出还原；不保存DA。两种临时动画放在 Review/Pull/A_DK_DragSkill5Review 与 A_SK_DragSkill5Review，使用编辑器实际构造后的敌人骨骼（明确检查骨骼数量），B开场0.24秒，0.4秒混合至C，保持到2.05秒；玩家升空时敌人仍在地面，随后0.4秒恢复。真正的后续击倒/升空由原ABP接管。未绑定正式敌人蓝图或ABP。

验证：UE5.8 UmbraEditor Win64 Development完整构建成功（退出0，有现有弃用/类型转换警告）。渲染PIE真实技能5首轮通过，骑士/骷髅分别从近/远两侧进入牵引，约2.062秒同时解除，峰值水平速度182.88/199.81cm/s；约2.196秒进入空中选点，4.330秒落地，两者受伤，5.897秒均进入原喷发击飞，之后控制和岩浆清理通过。证据 `Saved/Skill5PullTimingReview/result.json` 与日志。初轮同侧站位只命中一只，可能涉及敌人碰撞；改两侧后两者通过，未修改伤害范围。该初轮失败不能作为拥挤场景已解决的证明。

场景限30fps、最多10分钟循环，无截图、无录像。当前只验证受控演示场景；美术自然度待用户审核，AI战斗、拥挤、晚进入、取消、冻结、网络、打包和完整自动化回归未验证。不得将本轮结果作为正式接入批准。

## 2026-12-05 已批准的失衡牵引正式接入

以本节覆盖此前临时审核开关及1秒牵引的记录。`umbra.Review.RecoveryPullTiming` 已移除。技能5调用 `GetRecoveryPullDuration()`，天空恢复取 `RecoveryVanishTime / PlayRate`（当前2.05秒），其他技能保留原时长字段；起飞音效读取同一接口。正式 DA_StoneRecovery 保存速度上限250cm/s、基础加速度450cm/s²；同名配置脚本已同步，仍保留原来的近中心加速度倍率、刹车、地面检查、碰撞扫掠与技能范围。

每只技能5目标按剩余距离/剩余时间调整期望速度，受配置上限约束；Pull新增显式可选参数，仅技能5传true，其他调用不改。远处/受阻目标不强制到中心。配置源顺序：技能DA覆盖C++默认；时长由天空恢复时间接口推导；恢复Profile决定姿态资源/保持点/退出混合。

`configure_skill5_drag.py` 通过UE保存项目正式派生动画 `Animation/Pull/A_DK_DragBC`、`A_SK_DragBC`，配置两种 RecoveryProfile 的 Pull/PullHoldTime=2.05/PullBlendOutTime=0.4；四种普通/精英敌人实例均确认引用对应Profile。原厂资源、正式敌人网格和地图不改。原生动画实例通过现有ControlAnimation/ControlTime序列求值支路播放，不再切换SingleNode或靠预览脚本运行。bPullMoving在有效失衡姿态存在时关闭，防止旧步行支路覆盖。ControlBlendTime由运行时控制，并由显式authoring接口连接到既有控制混合节点；其他恢复逻辑不另设固定0.4秒。取消从当时姿态混合回正常动画，死亡直接退出，新控制由原恢复状态接管。

验证：UmbraEditor Win64 Development完整构建成功。新进程加载保存资产的渲染PIE回归 `Scripts/smoke_skill5_drag.py` 全部8项通过：完整真实技能5（四类敌人均牵引/落地/喷发/恢复）、0.12/0.8/1.8秒取消、升空前移动指令保护后显式取消、击倒覆盖、敌人死亡、施法者死亡。检查了正式ABP仍使用、ControlAnimation为正式资源、步行支路未启用、停止位移、控制清理、脚下标记销毁及bControlPose复位。完整施放约2.06秒统一结束牵引。证据 Saved/Skill5PullProduction/integration.json（passed=true）和 Skill5PullProduction.log（干净退出）。测试场景临时强制离屏骨骼刷新，未修改正式性能设置；早期首帧/离屏断言和道具阻挡导致的失败保留在工作历史，不作为玩法缺陷或通过结果。

重要原规则：MovementRequested刻意不打断已承诺的升空过程，移动点击不是取消技能；死亡、控制和显式取消路径会清理牵引。未验证网络、打包、真实AI寻路追击、冻结/解冻和拥挤场景；本轮没有录制或连续截图。

地表新增向内吸引特效尚未批准绑定。用户选择先看资源包现有风流候选：__AoeVFX 的 NS_RangeDecal_Wind，以及 NiagaeaBigVFXPack 的 NS_Tornado_under / NS_Explosion_Wind；已确认均为可加载NiagaraSystem。范围风纹有 User._Size / User._ColorHue，旋风底部有 User.Size；具体观感与是否适合向内运动由独立临时场景审核，不能从命名认定其已经向内吸引。

自动化补充：`Umbra.Combat.EnemyPoise` Success；`Umbra.Combat.EnemyDefenses` Fail，两条失败为 Exact breaking hit can freeze / Overflow hit admits elemental status。检查测试代码发现其Source仍是BasicAttack且无战意载荷，而当前伤害链bStatusEligible只允许Skill或FocusElement。此既有测试预期与当前普攻元素规则冲突，本轮未修改规则或该测试，不宣称完整自动化通过。报告 Saved/Skill5PullProduction/Automation 与 Skill5PullProductionAutomation.log；该命令进程退出0不代表所有测试通过。

风流临时画面核查：`Saved/Skill5WindCandidates/comparison.png` 左侧A为NS_RangeDecal_Wind，表现为冷蓝贴地法阵；中间B为NS_Tornado_under，带紫白风带、碎石、亮点和烟雾，本次仅将预览实例缩放为0.25（原资源未改）。右侧NS_Explosion_Wind在取样画面未形成可比较的可见效果，暂不作为推荐项；不能宣称其运行方向已经验证。建议待用户选择B后，再派生只保留风带、贴地内收的临时版本，未获批准前不修改/绑定。共两次定点截图：首张原始尺寸遮挡候选，第二张调整实例尺度并隐藏无关场景模型；没有录像或连续截图。

### 2026-12-05 地表吸引贴花首版临时审核

用户改为地面贴花并要求先看效果。`Scripts/preview_pull_ground_decal.py` 仅创建 Review/Pull/M_InwardGroundReview：程序化稀疏弧形风纹，灰白偏浅褐，BaseColor贴地着色、不接发光；径向相位随Age增加，波峰向更小半径移动，中心/外缘淡出。每次施法一个贴花，半径读取DA的750cm，年龄由临时脚本驱动。真实槽位5施放仍使用已批准的正式控制/动画，未替换正式技能表现。

独立PIE预览交替正常施放及0.8秒取消，正常2.05秒后用0.2秒淡出，取消后同样0.2秒清理。证据 Saved/PullGroundDecalReview/result.json；最终有效画面 preview.png 已查看。首轮HLSL使用保留字line导致编译失败，已更名并重新编译/预览；首轮默认材质图不作为审核结果。没有录像或连续截图；两次启动各一次定点采样，最终仅展示修正后的图。正式绑定、复杂地形/墙面投射、GPU耗时测试均未完成，等用户审核后再决定。

### 2026-12-05 地表边界实景临时审核

新增 Scripts/configure_pull_boundary_review.py 与 Scripts/preview_pull_boundary_dungeon.py，仅保存独立 Review/Pull/M_InwardBoundaryReview，不绑定正式技能。未改原地图、供应商资源、光照、曝光、正常玩家镜头或已批准的牵引动画。半径读取 DA_StoneRecovery.RecoveryPullRadius=750cm，高差读取 HeightTolerance=120cm。材质 BoundaryWidth=10cm、OutlineWidth=7cm、Glow=0.16、WindOpacity=0.26；Age/Strength/Center/Radius/HeightLimit 和22个距离向量由临时脚本覆盖，其余为材质默认参数。每次一个贴花，2.05秒展示后0.2秒淡出。

64方向在中心地面+60cm对WorldStatic/WorldDynamic做射线，忽略Pawn，以相邻扇区较小距离保守裁切；不是与每个目标脚底高度相关的正式命中算法，不能当作精确范围。利用世界坐标导数限制陡面显示，并限制投射高度；目前只临时排除玩家网格接收贴花，其他角色/道具接收策略未完整验证。

实际在 /Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main 的暗石地、门口台阶各取一次修正后定点截图，Saved/PullBoundaryReview/dark_floor.png、gate_steps.png，report.json error为空，进程正常退出。测试只有视觉贴花，不触发真实技能5，不宣称本轮验证了实际技能命中与范围一致。初轮节点连接失败导致默认材质整片发白；已修正ComponentMask输入连接并为所有连接增加断言，自发光也显式乘遮罩。错误轮次图片不作为审核结果。退出时对已销毁组件增加有效性检查。

已观察：暗处边界清楚，但0.16自发光使边界近白、偏硬；墙角的保守离散采样造成碎段，内部风纹偏弱。建议下一轮减弱边界发光、增强内部风纹，并改进遮挡轮廓连续性；未经视觉审核不正式绑定。不保证任意台阶/多层地图正确，不宣称已通过GPU性能、多敌人、网络、打包或完整玩法测试。无C++修改，未运行构建；没有录制或连续截图。HallowedDepths已退役测试地图未恢复。

### 2026-12-05 按用户反馈简化边界（临时预览）

上一版墙角裁切形成碎段被用户否定。本轮删除64方向射线、距离向量和裁切轮廓，外圈恢复完整750cm最大半径，实际墙体命中规则不变。独立Review材质参照style_aim_indicators.py的M_TargetCircle Preview=1实现：EdgeWidth=3cm、OutlineWidth=4cm、白Tint、OutlineColor=.006、自发光增益.18、白边alpha .96/描边 .86，不修改共享原材质。取消基于表面导数的碎片式遮罩，保持与常规范围圈相同的投射方式。

内部弧线宽12cm、不透明度.8，三个径向周期，以Age*.9推动相位向内移动（半径750时225cm/s）。外圈和弧线Strength共同按原2.05秒展示/0.2秒淡出。参数由configure_pull_boundary_review.py提供；临时脚本只覆盖WorldRadius/Age/Strength。未正式绑定。

验证：两处实景各一张定点截图，Saved/PullBoundarySimpleReview/dark_floor.png和gate_steps.png已查看；内部弧线比前版清楚，外圈不再按扇区产生碎段。report.json error为空，UE进程正常退出。墙脚和杂物侧面的投射仍产生局部折线，需要后续处理接收面；不能宣称任意复杂地形表现已通过。此轮仅检查材质预览，没有真实施法、GPU性能或多人验证；未修改C++，无需构建。没有录像或连续截图，原地图光照和游戏镜头保持不变。

### 2026-12-05 接收面倾斜过滤临时修正

按用户要求保持亮度与其他技能一致：未改上一版Tint、.18自发光增益、边界/描边透明度、弧线宽度/透明度或收缩速度。configure_pull_boundary_review.py新增WorldPosition输入，从屏幕导数求几何表面法线，以abs(normal.z)在.55至.80之间平滑过滤接收面，仅乘Opacity；不恢复64扇区裁切，不修改共享材质或地图接收属性。

验证：Saved/PullGroundOnlyReview两处定点图已人工查看，墙面与台阶竖面的连续折线受到过滤，地面收缩弧线保留；墙脚水平装饰台面仍能接收贴花，出现零星短亮段，不能称为所有非地面接收已排除。report.json error为空，预览进程正常退出，无连续截图/录像。仍为Review资源，尚未正式绑定；未做真实技能施放、性能或多人验证，无C++更改/未构建。后续若要求完全排除墙脚装饰，需要区分接收组件/接收面，单靠倾斜角度无法区分水平装饰和真正地面。

### 2026-12-05 墙柱装饰接收筛选临时验证

用户要求继续清除侧面残留。本轮只修改preview_pull_boundary_dungeon.py的PIE夹具，不改变材质亮度、线宽、颜色、速度或正式技能。以两处实际接收组件清单核查名称，临时排除墙体/柱/Trim/Gate/树根/竖立道具的ReceivesDecals；保留地板、木板、基底与地面碎石，并保留既有材质倾斜过滤。初版仅允许floor/stair导致碎石地面大面积缺线，已放弃；最终为明确排除墙柱装饰的规则。名称筛选只作为该地图临时演示，不作为跨地图正式分类。

改变的原始接收值保存在receiver_changes，切换点位和退出时还原；不保存地图或资源默认值。卸载组件的Python包装可能在IsValid处直接抛TypeError，新增异常保护；首轮清理报错进程37564已单独停止，用户编辑器未关闭。最终报告Saved/PullReceiverReview/report.json error为空，PullReceiverReview_2.log正常退出。

已查看最终dark_floor.png与gate_steps.png：柱脚成排短亮段被排除，碎石地面上的主要弧线保留；地板高差、木板缝和遮挡仍造成自然断开。两次尝试各两处定点采样，没有录像或连续截图。未测试所有场景接收分类、性能、多技能并行、网络或实际施法；仅临时审核，不正式绑定。ReceivesDecals会影响该组件上的其他贴花，因此此夹具不能直接作为正式实现。正式版本需明确接收层/地面标记并验证其他技能兼容，不能无审核修改共享地图接收开关。无C++变化，未构建。

### 2026-12-05 地面小突起连续性修正（临时）

用户要求解决地面小突起显示不全。移除Review材质中基于WorldPosition导数的倾斜透明度过滤及Position输入：此前abs(normal.z)在.55至.80的过滤会误杀碎石斜面、木板短侧边，产生不必要缺口。保留上一轮PIE组件排除、亮度.18、颜色、边界3cm/描边4cm、弧线12cm/.8和225cm/s相位运动。未改共享原材质或正式技能。允许接收的地面组件现在包括短侧边，线条沿真实几何表面连接；物体遮挡和实际空隙仍然可见，不是穿透渲染。

验证：Saved/PullGroundContinuityReview/dark_floor.png与gate_steps.png均已查看；木板和碎石处原先角度裁切的断口明显减少，地面主要弧线连续。组件筛选仍只是当前地图临时规则，不能宣称所有竖面/其他地图均被排除；远处细边局部仍沿实际几何起伏。report.json error为空，PullGroundContinuityReview.log正常退出，两张定点截图，无录像或连续截图。未验证真实施法、多技能共存、GPU耗时、多人或打包；无C++更改，未构建。仍待用户视觉审核，未正式绑定，组件ReceivesDecals临时修改会影响同组件上的其他贴花，不能直接照搬至正式运行。

## 2026-12-06 用户批准地表吸引贴花正式绑定

新增 AUmbraPullGroundVisual，本地表现由ASC已有技能开始/取消组播启动，专用服务器不创建。技能数据新增RecoveryPullGroundMaterial及RecoveryPullGroundFade(.2秒)，正式材质位于 /Game/Skills/Greystone/Presentation/M_PullGround；DA_StoneRecovery引用它。时长来自GetRecoveryPullDuration，半径来自RecoveryPullRadius，Age/Strength/Center/WorldRadius/HeightLimit由C++控制；颜色、线宽、相位和亮度保留获批材质配方。每次施法一个表现Actor，12cm收缩弧线、白边3cm/深描边4cm、发光增益.18。正常结束或取消淡出，死亡/ASC清理立即销毁，另有寿命兜底。不修改伤害、牵引、动画或音频时机。

正式版本不用预览的ReceivesDecals全局开关。它对附近允许的静态地面网格创建只绘制贴花材质的独立表面，使用世界XY绘制圆/弧线，WorldPositionOffset抬高0.15cm避免共面闪烁，不重新添加坡度裁切，因此保留小突起的贴合。副本无碰撞、导航、阴影；静态网格资源共享，不复制二进制网格。实例网格按相交实例创建表现表面。原场景材质、碰撞、接收标记、CustomDepth均不改。性能成本取决于覆盖网格数，尚未完成GPU基准，不能宣称与单个投影贴花等成本。

接收范围：只考虑可见WorldStatic静态网格，排除角色、其他地表表现Actor及隐藏Actor/组件；排除墙/柱/Trim/Gate/树根/竖立道具命名，高于容差上界的非floor/stair泛用模型也排除。组件标签Umbra.PullGround.Exclude优先排除，Umbra.PullGround.Include可覆盖命名与高度排除，但不覆盖WorldStatic/可见性/相交约束。此规则适配当前资源；新地图建议显式标记，不保证任意资源命名适用。动态平台/景观Landscape尚未支持。

作者脚本Scripts/configure_pull_ground.py从审核配方生成独立正式材质；仅传-BindPullGround才保存DA的两个新增字段，不覆盖音效或其他调参。首次PIE结束后保存DA遇到文件占用错误32；测试进程退出后，独立UE5.8 Python commandlet成功保存，BindPullGround.log为0错误/2条既有Python重名警告。正式资产受Git LFS过滤。

验证：UmbraEditor Win64 Development完整构建成功（包含最后接收过滤修正）。Scripts/smoke_pull_ground.py的8项贴花生命周期检查通过：起手牵引完成后清理、.12/.8/1.8秒取消、移动起手保护后显式取消、击倒覆盖、敌人死亡、施法者死亡；Saved/Skill5PullGround/integration.json passed=true。首轮沿用旧指针落点夹具时角色停在空中选点，未触发落地，失败另存initial-target-confirm-failure.json；后续将检查限定于本次地表起手阶段，不把它描述为完整落地/岩浆回归通过。最终接收范围修正之后另做地牢渲染检查，生命周期代码没有再改。

实景脚本Scripts/smoke_pull_ground_dungeon.py直接读回磁盘绑定并触发真实槽位5，检查表面无碰撞、原接收设置不变、正常结束清理；最终结果以Saved/Skill5PullGroundDungeon/report.json和Skill5PullGroundDungeonFinal.log为准。只有定点截图，无连续截图/录像；本轮未验证多人网络、打包、全地图、多技能并行视觉或GPU耗时。

最终实景验证结果：Saved/Skill5PullGroundDungeon/report.json passed=true/error为空，新进程读回正式M_PullGround引用；当前点位创建39个局部表现表面，5794个存活原静态网格ReceivesDecals保持不变。最终定点图已查看，高大基底竖直亮片修正后消失，碎石/木板真实几何仍会造成局部断续和遮挡。Skill5PullGroundDungeonFinal.log正常退出。未完成GPU时间基准，不把表面数量减少等同于性能达标。
