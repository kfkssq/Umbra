# 技能5：上指消失与高空震地

入口：`/Game/Skills/Greystone/DA_StoneRecovery`。按数字5起飞，飞升后鼠标选择落点，左键确认下落，右键/Esc取消并回到起飞位置。没有施法距离及相对高差限制，仍要求可站立地面与完整下落通道。资源消耗保持0，原有治疗比例、震地伤害及冷却仍走GAS。

## 阶段与素材

1. 使用BP_Teleport_4实际引用的TeleportationFX版`Ability_Ultimate`项目副本，播放上指动作，前0.9秒保留角色原皮肤；1.0动画秒启动Overview实例的`NS_Teleport_Start_10`，0.9秒开始原材质散开，2.05秒隐藏角色。
2. 原地隐藏停留0.1秒，保留传送起手特效。素材来源见[Teleportation导入记录](FantasyTeleportImport.md)，无需恢复Coloso。
3. 飞升至原地上方4200cm并保持隐藏，打开圆形落点预览，等待左键确认。确认后从选定落点上方4200cm显形，同时播放Rebirth首段吼声，播放原动画Fall段，以1.43秒位移加末端物理接地（约1.49秒）下落。瞄准时镜头固定在起飞地面，确认后移到目标地面上方；人物起点高于默认摄像机，空中忽略Pawn碰撞，保留场景阻挡。
4. 实际落地事件切到Land段，同时治疗、震地判定及`BP_Barbar_Skill_LavaImpactHeavy`重型熔岩特效，并播放第二段大吼（首段不重播）。确认落点前取消无吼声；确认后中断淡出已经开始的吼声，未落地不产生震地收益或熔岩落地特效。

专用项目资产`A_StoneRecovery_Teleport`锁定根骨，关闭动画根运动，由C++位移驱动实际胶囊；`AM_StoneRecovery_Sky`分为Point(0)、Fall(2.75)、Land(3.333333秒)。Fall可循环等待真实接地，Land只在Landed事件跳入。原Paragon动画不修改。

## 调整入口与优先级

`UUmbraSweepDefinition`的Recovery|Sky仅提供默认值，实际以DA中保存值为准：RecoveryVanishTime使用动画秒数，实际延迟除以PlayRate；RecoveryHiddenDuration和RecoveryFallDuration使用游戏秒数；RecoverySkyHeight使用厘米；RecoveryAscendScale为无单位倍率，当前(1,1,1)。`StrikeTime`保留旧定义兼容值，不驱动此模式落地。

若调整上指节奏，先预览专用动画，修改消失时间；若调整下落姿势，在专用Montage修改Fall/Land边界。C++根据段长度与下落时长调整Fall播放速度。不要开启该动画的根运动，否则会和实际胶囊位移重复。

`UUmbraSweepAbility`负责阶段、通路检查、位移、落地GAS结算和取消；ASC的RecoveryPhase组播负责隐藏、光束及本地镜头固定/恢复。起飞上空通道在消失前检查；落点通过Targeting组件在本地与服务器共用EvaluateRecoveryTarget检查，挡住下落通道或地面无效时显示红色，保持等待。实际接地点偏离确认点超过12cm不结算。中断时清理光束、恢复可见性/镜头/碰撞；已进入高空但尚未落地则回到原始位置。

`Recovery|Sky → Recovery Aim After Ascent`在DA中启用；关闭可恢复旧版自动原地落下。`TargetIndicatorMaterial`使用现有M_TargetCircle，指示器半径直接取伤害Radius（当前350cm），不显示施法范围圈；LeapDistance与TargetMaxHeightDifference不参与此模式。瞄准没有自动确认超时，也不增加地图镜头拖动功能，只选择当前鼠标能射线命中的有效地面。确认RPC带本次飞升令牌，过期确认/取消不能影响下一次释放；取消不返还已经开始的冷却。

## 验证入口

- `Scripts/configure_sky_recovery.py`通过UE编辑器保存配置；修改前备份到`Saved/SkyRecovery/Backup`。重复执行会覆盖本页列出的调参值，不应在人工打磨后随意重跑。
- `Scripts/configure_recovery_targeting.py`：只启用飞升后选点、引用现有圆形材质、保持0消耗及更新描述。
- `Scripts/smoke_recovery_targeting.py`：当前真实Enhanced Input槽5与鼠标按键回归，检查等待确认、近/远/抬高落点、无效地面、屋顶、右键/Esc及中断恢复。证据为Saved/RecoveryTargeting/pie.json与RecoveryTargetingPIE.log。
- `Scripts/preview_recovery_targeting.py`：保持组件Tick开启，以屏幕鼠标射线选点，经过Controller.InputKey确认并检查实际落地，输出cursor.json及live-cursor-preview.png。
- `Scripts/smoke_sky_recovery.py`：旧版自动原地落下的历史脚本，不适用于当前等待选点模式；其历史结果不能作为新版验证。
- `Saved/SkyRecovery/pie.json`、`SkyRecoveryPIE.log`及`skill5-*.png`为本机运行证据；最终验收状态见[进度](Progress.md)。

尚需人工试听混音、完整动作衔接验收；多人网络延迟、Cook及非默认摄像机高度未覆盖。

2026-11-16替换：RecoveryTeleportCurves引用CV_RecoveryTeleport，其XYZ逐条复制BP_Teleport_4的Dissolve、Strength_VertexNoise、Color Opacity曲线及切线。当前RecoveryTeleportMaterials为空，ASC不替换角色材质、不修改原MID参数。此前复制原蓝图17槽M_Metal导致白模，已纠正；保留曲线资产供可选材质模式使用，当前仅使用阶段时钟启动红焰。RecoveryAscendStartTime为动画秒，服从PlayRate。原蓝图的1秒演示启动等待、6秒循环不接入游戏。原蓝图3.3秒定时落地特效改为真实Landed事件；其余伤害、治疗、位移规则保留。骨架切换前逐骨核对名称及父级，不进行动画重定向。

## 2026-11-16 Overview红焰实例纠正

用户指定的第五个角色是Overview大纲标签BP_Teleport_4、对象BP_Teleport_4_C_1。实例覆盖Niagara=NS_Teleport_Start_10、End_Teleport=NS_Teleport_End_10、Scale=(1,1,1)、Color Teleport=(155,0,0)。类默认Start/End是绿叶，不能代替地图实例。原图表真正播放的是Ability_Ultimate，实例Asset字段Ability_R并未连接到该播放节点。

配置脚本现在加载Overview只读取得该标签唯一实例的特效引用与缩放，不保存地图。使用原红焰粒子呈现消失，不再照搬演示白色M_Metal或用其替换角色贴图；动画与25米下落、最高点吼声、落地GAS及0消耗保留。smoke_sky_recovery.py逐帧断言材质引用始终等于释放前，并验证Start_10/End_10。

## 准备吼声与RockSmash落地（历史版本）

吼声随RecoveryAscendStartTime启动，当前0.8动画秒/PlayRate，角色仍在地面；最高点和落地不重播。无传送曲线的兼容模式在消失/起飞阶段播放。

DA_StoneRecovery.StrikeVisualClass=/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash；StrikeEffect/StrikeNiagara清空，StrikeGroundSocket=None，EffectOffset=(0,0,0)，EffectScale=(1,1,1)，StrikeVisualLifetime=8游戏秒。沿用现有视觉蓝图生成通路，实际Landed的ImpactPoint为生成位置；关闭碰撞、非复制本地表现，不引入额外伤害。蓝图BeginPlay启动熔岩冲击和裂纹时间轴，随后触发大碎岩爆发，8秒兜底销毁。保留供应商蓝图原有时序，不再叠加Teleport_End_10。来源见[Aoe与Barbar导入记录](AoeBarbarianImport.md)。

增量脚本Scripts/configure_recovery_rock_smash.py只改落地表现和描述，保留人工调参；完整初始化脚本已同步。当前PIE脚本覆盖准备阶段吼声、单个RockSmash在地面接触后生成、后续大爆发、清理以及三个阶段中断，证据见进度。

## 原素材化粒过渡（当前）

当前启用项目副本M_RecoveryFireDissolve，源自Asset/TeleportationFX/Material/M_Metal。原遮罩、噪声UV、顶点偏移和发光连接保留；材质图改动为BaseColor从白色常量改为0.015暗底，并在原OpacityMask上减去1.8×原color Opacity曲线，防止过渡出现白色整模。角色化粒是供应商材质的遮罩/顶点散开视觉，并非运行时将模型转为独立Niagara粒子。

RecoveryTeleportMaterials的17槽指向此副本，RecoveryTeleportColor从Overview的BP_Teleport_4实例读取为(155,0,0)，火焰Niagara仍直接引用原NS_Teleport_Start_10，不改供应商资产。RecoveryMaterialStartTime=0.9动画秒，先保留正常皮肤、待红焰覆盖后才切换；原曲线强度在2秒达到2171.5，RecoveryVanishTime延后至2.05秒以显示完整散开。RecoveryHiddenDuration缩至0.4游戏秒，默认PlayRate=1时显形/下落时间仍为2.45秒。

散开期间临时扩展网格BoundsScale至至少12以容纳原WPO，散开阶段关闭拉伸几何体投影，显形或任何中断时恢复原材质、BoundsScale及原CastShadow值。原准备吼声、RockSmash、GAS、0消耗保持。配置脚本configure_recovery_dissolve.py仅保存项目副本及相关表现字段；完整初始化脚本会在副本存在时保留该模式。当前效果有意在传送阶段成为红色发光轮廓，起手及恢复后使用原皮肤。

验证脚本增加散开中断（1.5秒），并把隐藏中断移至2.2秒；采样红色参数、顶点偏移曲线强度及正常起手皮肤，结束检查恢复。上文禁用材质的说明为前一版白模修复历史，当前以本节为准。

## LavaImpactHeavy砸地替换（当前）

DA_StoneRecovery.StrikeVisualClass现为/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy，替换RockSmash。原供应商蓝图BeginPlay播放PS_Impact_Sword和弱震屏，1.5秒后激活PS_Impact_ExplosionHeavy_LavaPuddle、强震屏及0.25秒RadialBlur。保留原两段视觉时序；伤害和治疗仍只在真实落地时结算一次，熔岩没有额外持续伤害。

仍以Landed.ImpactPoint生成一次，Offset=0、Scale=1、StrikeGroundSocket=None，视觉Actor无碰撞、8秒清理。准备吼声、余烬起飞材质、25米下落与0资源不改。增量替换脚本configure_recovery_lava_impact.py；完整初始化configure_sky_recovery.py已同步。旧configure_recovery_rock_smash.py仅作历史记录，重跑会还原旧特效。

## 确认落点后吼声（2026-11-18，当前）

启用Recovery Aim After Ascent时，ResolveVoice由MulticastRecoveryPhase的Phase=2（服务器接受落点并开始下落）播放一次。上指、红焰飞升、等待选点均不播放吼声，右键/Esc或无效落点不触发。落地不重播；下落中断仍淡出声音。RecoveryAscendStartTime只控制飞升特效，不再控制该模式的吼声。声音资源与音量仍在DA_StoneRecovery的ResolveVoice、SkillVoiceVolume和SkillAttenuation调节。未启用落点选择的旧兼容模式保持原准备时机。下方/上文旧版准备吼声说明仅为历史记录。

## 两段吼声与接地同步（2026-11-18，最新）

现使用010录音派生的首段与落地段，42米起落点、1.43秒位移，接地约1.49秒。确认开始首段；真实Landed同时启动第二段大吼与熔岩冲击，不再把完整随机Cue从头播放。优先以本节和[吼声同步配置](RecoveryRoarSync.md)为准，前面“落地不重播”仅指不重播首段。新字段RecoveryLandingVoice与ResolveVoice分别配置两段。本地语音使用2D避免高空超出衰减范围，其余监听者保留空间声。

2026-11-18新增：起手引力聚怪、实际落地击倒/燃烧、1.5秒第二段喷发原地垂直击飞，覆盖旧的仅表现岩浆行为。参数与验证见 [RecoveryLava](RecoveryLava.md)。


## 2026-11-18 飞升红焰与瞄准提前（当前时序）

通过编辑器将DA_StoneRecovery.RecoveryAscendStartTime从实际保存的1.5动画秒改为1.0动画秒，让原NS_Teleport_Start_10整段（含后半段聚集上升）提前0.5秒，与1秒聚怪结束衔接。供应商Niagara内部时序不改。RecoveryVanishTime保持2.05动画秒，保留角色完整化粒；RecoveryHiddenDuration由0.4游戏秒改为0.1游戏秒。PlayRate=1时，瞄准由按键后约2.45秒提前到2.15秒；一般公式为RecoveryVanishTime / PlayRate + RecoveryHiddenDuration。

增量入口Scripts/configure_recovery_ascent_timing.py仅保存这两个DA字段，先备份至Saved/RecoveryAscentTiming/Backup；完整初始化与化粒配置脚本同步该时序。C++默认值由DA覆盖。验证入口Scripts/smoke_recovery_ascent_timing.py，覆盖实际特效启动、瞄准开放、完整落地、右键取消及下坠中断。运行证据Saved/RecoveryAscentTiming/pie.json。
