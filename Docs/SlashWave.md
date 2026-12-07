# 斩切波（1技能）

> 2026-12-07：技能1新增按 GAS 攻速快照驱动的准备/释放/收招阶段。当前资产、最低动作时长、覆盖顺序和本轮验证见 [Greystone 攻速时序](GreystoneCastCadence.md)；下面早期时序记录属于历史，不覆盖该文档。

2026-11-13 用户指定将1技能改成斩切波，并允许该技能使用慢速第三段普攻动画。它取代旧破阵斩，2–6技能不变。

## 资产与参数

- 配置仍为 `/Game/Skills/Greystone/DA_BreachSlash`，内部 SkillId 保留 BreachSlash，避免破坏已有技能栏/输入引用；显示名为斩切波。
- 新蒙太奇 `/Game/Skills/Greystone/AM_SlashWave` 引用 `Attack_C_Slow`，编辑器确认0.8秒、Notify为空；使用1.0播放速率，不修改供应商动画。
- 出手时刻 `StrikeTime=0.38s`（实际时间除以PlayRate）；从近身扇形伤害改为投射物，伤害沿现有GAS链结算。沿角色施放朝向直线飞行，转向率0同时禁用初始自动瞄准。
- 速度1000cm/s，寿命0.9s，从发射点飞行约900cm。ProjectileRadius=45cm、ProjectileHalfWidth=135cm：前向盒体半尺寸(45,135,45)，逐子步扫掠；这是对可见弧形的宽体近似，并非逐像素碰撞。
- 单次命中敌人或世界阻挡后消散，不穿透；出手前取消不发射，发射后取消收招不撤回已飞出的冲击波。角色至发射点也检查同样宽度的障碍。
- 原有伤害配置与冷却保留，资源消耗0，按键1不变。旧近身挥击特效清空，避免出现两次攻击反馈。
- 弧形外观使用 Engine Plane + 项目新建 `/Game/Skills/Greystone/M_SlashWave`：双面、Unlit、Additive，程序化弧形遮罩；WaveColor调整颜色，ProjectileMeshScale调整尺寸。没有引入外部素材。
- 发射声继续使用 swordswing_slow，起手沿用已配置的发力语音；真实命中仍走SkillHit。落点使用现有Greystone冲击粒子，不重复播放额外ImpactSound。

## 调整与维护

C++只提供可复用投射物表现/宽体扫掠，具体配置在DA，材质外观在M_SlashWave。球形投射物保持HalfWidth=0。配置脚本 `Scripts/configure_slash_wave.py` 在UE保存并备份修改前资源到Saved/SlashWave/Backup；脚本会覆盖1技能上述字段，人工打磨后不要随意重跑。旧native-kit整组迁移增加保护，遇到斩切波时拒绝恢复旧版1技能。

验证记录见 Progress；检查脚本 `Scripts/smoke_slash_wave.py`。需要人工最终确认挥剑到发射的手感、亮度与音效混音。

本轮验证：Development编译成功；Umbra.Skills 6/6；新进程PIE正面、侧缘、范围外、墙体、取消、直线6/6。已查看渲染截图确认外观。未验证多人、打包、人工听感与逐帧动作手感。

## 2026-11-13 前摇与挥剑速度接口（当前配置）

打开 `/Game/Skills/Greystone/DA_BreachSlash`（显示名斩切波），停止PIE后在Details修改并保存，重新PIE即可，不需要重新编译C++。

| 编辑器字段 | 当前值 | 调整效果 |
| --- | --- | --- |
| Timing → Windup → Windup Duration | 0.65秒 | 抬剑蓄力实际持续时间，增大则前摇更长 |
| Timing → Windup → Windup End Time | 0.25秒 | 原动画0～0.25秒作为准备动作；通常先保持不变 |
| Play Rate | 0.65 | 前摇结束后挥剑/收招的倍率；越小越慢，不再影响前摇时长 |
| Strike Time | 0.38秒 | 原动画中释放冲击波的帧位置；不是按键后实际秒数 |

当前：原动画0～0.25秒在0.65秒内播放（约0.385倍速）；后续动作0.65倍速。实际发波时刻=`WindupDuration + (StrikeTime - WindupEndTime) / PlayRate`，即约0.85秒，完整0.8秒原动画约1.50秒。发波音效随实际发射事件，不会仍在旧0.38秒播放。

建议先只改Windup Duration（0.5～0.8秒）和Play Rate（0.55～0.85）。需要重新选择蓄力动作截止帧时再改Windup End Time；必须满足 `0 < WindupEndTime < StrikeTime < 蒙太奇长度`。Windup Duration上限3秒；关闭分段前摇时将两个Windup字段都设为0，恢复StrikeTime/PlayRate旧规则。非法配置会拒绝激活。

Blueprint可调用Get Release Delay读取计算后的实际发波延迟。前摇通过降低动画前段速度实现，不是先站着等待；前摇计时器在取消/死亡时清理。该功能仅允许投射物技能启用，其余技能默认两个字段为0。

实现：UUmbraSweepDefinition保存参数并计算时序；UUmbraSweepAbility以准备段速度启动蒙太奇，前摇结束后通过ASC切换播放速度。参数来自DA（覆盖源码零前摇默认），无额外ini或蓝图覆盖。仅修改1技能的四个时序值，保存脚本Scripts/configure_slash_wave_windup.py。重新运行配置脚本会覆盖手动打磨参数。

本次前摇验证：Development构建成功、技能自动化回归通过；渲染PIE 7/7，首次发波0.86～0.87秒，前摇源动画进度约0.11秒，前摇内两种时机取消均无投射物。已查看前摇截图；多人/打包/主观手感未验证。

## 当前发波帧：挥剑中段（2026-11-13校正）

逐帧预览Attack_C_Slow的0～0.25秒后发现，旧StrikeTime=0.38已经接近收招；前摇区间截止0.25也包含了主要挥剑动作。以剑向前挥过的0.175秒姿势为当前发波点，而不是用完整0.8秒片段的时间中点。

当前DA_BreachSlash：StrikeTime=0.175，WindupEndTime=0.10，WindupDuration=0.65，PlayRate=0.65。覆盖上文首版时序数值。真实发波延迟约0.765秒；完整动作约1.73秒。前摇真实时长和后段速度保留，仅重新划定源动画准备段与发射帧。

继续人工微调发波点时调整Strike Time（源动画秒）；Windup End Time保持0.10，且必须小于Strike Time。发射声和波同一事件触发。保存脚本Scripts/align_slash_wave_release.py仅改两个帧位置，旧DA备份Saved/SlashWave/DA_BreachSlash-before-mid-swing-*.uasset；两个整套配置脚本同步此默认值，避免重跑恢复旧帧。

源姿势证据：Saved/SlashWave/motion-review.json与pose-0～8.png，0.175秒对应pose-5.png。预览脚本Scripts/preview_slash_wave_release.py，不保存关卡或供应商动画。

本次验证：7项行为PIE与独立发射姿势同步用例均通过；首次出现投射物时蒙太奇位置与0.175秒目标误差小于0.04秒。未改C++，未重复构建；多人和打包未验证。

## 当前飞行特效：已导入声刃（2026-11-15）

- 1技能DA_BreachSlash的Projectile Niagara改为`/Game/Asset/ProjectileHitVFX/NS/NS_SonicBlade`，Projectile Mesh / Material / Cascade Effect清空，避免旧弧形平面叠加。
- 选择已接入ProjectileHitVFX的声刃类资源，没有新增元素伤害或选用火焰/冰晶/雷电主题。原素材仍有明显蓝白能量辉光，不等同于纯白无色特效；已对比SonicMoonPray，其预览也为蓝白风格。
- 仅保存上述四个飞行表现字段。脚本逐项断言伤害结构、蒙太奇、前摇/发射时刻、瞄准范围/宽度、速度/寿命、资源消耗、原语音/剑风/命中特效保持不变。保留当前方向瞄准与范围伤害行为，本文早期“碰到首个目标消散”是历史版本。
- 现有命中特效继续使用原配置，不使用预览中试验的NS_Hit_Blade；供应商Niagara资产未修改，原平面材质未删除。来源与许可记录沿用[ExternalVFXImport](ExternalVFXImport.md)。
- 调整入口：DA_BreachSlash → Presentation/Niagara → Projectile Niagara。需要改粒子颜色或形状时，应先在编辑器复制供应商系统到项目目录再编辑；旧M_SlashWave与ProjectileMeshScale不再控制当前Niagara外观。
- 配置脚本`Scripts/configure_slash_wave_vfx.py`仅替换飞行表现；原DA备份`Saved/SlashWaveVFX/DA_BreachSlash-before-vfx-*.uasset`，字段保留证据`configuration.json`。历史平面配置脚本增加保护，避免覆盖现有导入特效。
- 原生Niagara公开Python接口未暴露用户参数集合，审计记录了此限制；未猜测参数名或声称完成去色。此轮无C++变更，不重复构建。

正式配置验证：新进程读回与渲染PIE 6/6通过（中心、宽度边界内/外、距离边界内/外、取消），确认NS_SonicBlade组件实际激活、投射物清理、零消耗。已查看早期/后期飞行截图。无C++变更，未重编译；多人/打包/主观混音未验证。

## BarBar 投射物表现（2026-11-16，覆盖上文声刃配置）

斩切波现在使用 `/Game/Skills/Greystone/BP_SlashWave_BarBar`，父类为 `/Game/Asset/Barbar/Blueprints/Projectiles/BP_BarBar_Projectile`。编辑器审计确认原版发射蓝图为其传入 `PS_Projectile_Ground`；继承蓝图同样配置此系统，Speed=0、LifeTime=10，避免默认空 Projectile 和 0.2 秒提前关闭。原包不修改，保留其火星/烟雾外观，不新增元素伤害。来源见 [AoeBarbarianImport](AoeBarbarianImport.md)。

原生 AUmbraSkillProjectile 负责移动、碰撞、GAS 伤害及销毁；本地表现蓝图禁用碰撞、自主移动、Actor Tick、复制，命中/到达距离/父投射物销毁时一并清理。独立的原版 Delay 不决定战斗寿命。旧 Niagara/平面表现引用清空。

调整 `DA_BreachSlash → Projectile → Visual`：
- Projectile Visual Class：当前继承蓝图。
- Projectile Visual Rotation：Pitch=0、Yaw=0、Roll=90，将波体绕发射轴转为水平。
- Projectile Visual Reference Width：特效缩放为 1 时的标定全宽，单位厘米；数值越大，最终表现越小。
- 实际均匀缩放 = `2 × Target Line Half Width / Projectile Visual Reference Width`。当前指示器全宽 270 cm；以后调整 Target Line Half Width，表现随之变化。粒子烟雾边缘会随时间扩散，不能视为精确伤害边界。

配置脚本 `Scripts/configure_barbar_wave.py`；只替换表现配置并断言原时序/伤害/瞄准/速度参数保留，备份在 Saved/SlashWaveVFX。审计脚本 `Scripts/audit_barbar_projectile.py`；运行验证 `Scripts/smoke_barbar_wave.py`，青色短线仅是测试中指示器两侧的对照标线，不在正常游戏显示。

本次标定：Projectile Visual Reference Width=500 cm，当前缩放 270/500=0.54。已查看水平旋转后的渲染截图，主体宽度与两侧 270 cm 标线接近；随机火星和烟雾不作严格轮廓边界。验证：UE 5.8.2 UmbraEditor Win64 Development 构建成功；Umbra.Skills 6/6 成功；最终保存配置的渲染 PIE 6/6 成功，覆盖中心、宽度内外、距离内外、取消，另检查蓝图 Niagara 激活、原包移动组件关闭、清理、零消耗。日志存在既有启动 AutomationTest Condition failed、旧 Paragon 输入映射和音频缓冲警告，不宣称零警告。未验证多人、打包、主观音频。

## 纯弧形波版本（2026-11-16，覆盖此前烟雾火星说明）

在编辑器内复制 `PS_Projectile_Ground` 为项目资产 `/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly`；只启用 `Projectile`，关闭 `sparks_front`、`sparks_Back`、`Lava_Splashes`、`Lava_SplashesLocal`、`Trail_Small_A`、`Trail_Small_Ground`、`Smoke_Thick_L`、`Smoke_Thick_R`。`BP_SlashWave_BarBar` 的 Projectile 改为此副本，父类仍是原版 BP_BarBar_Projectile。供应商资产未改动。配置脚本同步更新，重跑不会恢复烟雾/火星。

编辑器工具 `FilterWaveEmitters`：空列表仅审计；非空列表仅允许编辑 /Game/Skills 下的 Niagara，用精确名称选择启用发射器。审计记录 `Saved/SlashWaveVFX/arc-only-emitters.txt`，脚本 `audit_barbar_emitters.py`。斩切波时序、伤害、资源消耗仍沿用现有配置。

最终配置保持 Roll=90、参考全宽 500 cm，按当前指示器全宽 270 cm 得到 0.54 缩放。已查看实际飞行后段截图：仅剩橙色辉光弧形，无火星/黑烟，主体与两侧宽度标线基本对齐。颜色沿用原弧形材质，未强行去色。新进程加载确认只有一个发射器启用、蓝图引用正确、Niagara 激活、水平旋转及宽度公式正确；渲染 PIE 6/6 通过（中心/宽度内外/距离内外/取消），包含零消耗、自主移动关闭与销毁清理。证据：Saved/BarbarArcPIE.log、Saved/SlashWaveVFX/pie.json、flight-late.png。Development Editor 构建成功；未验证多人、打包或主观音效。启动时已有告警仍存在，不宣称零日志错误。

本轮 Umbra.Skills 自动化 6/6 成功，见 Saved/BarbarArcAutomation.log。

## 火星、拖尾与对称轴校正（2026-11-16，覆盖纯弧形版本）

按用户要求，项目 Niagara 现启用 Projectile、sparks_front、sparks_Back、Trail_Small_Ground 共 4 个发射器。黑烟、Lava_Splashes/Lava_SplashesLocal 仍关闭；Trail_Small_A 保持原版禁用状态。为保持现有引用，资产仍名为 NS_SlashWave_ArcOnly，该名字不再表示只有一个发射器。

原版网格 SM_Projectile_Ground 自身对称轴偏斜：只读 OBJ 导出后，对 1681 个唯一顶点进行平面镜像拟合，约 11.5 度补偿可显著改善左右对称。项目副本 Projectile → Mesh Renderer → Meshes：Rotation.Pitch=-11.5，Yaw/Roll=0，PivotOffset=(0,0,-4.26)，PivotOffsetSpace=Simulation。只改渲染器变换，原始网格和供应商系统不改动。整体 Roll=90 保持水平，参考宽度 500 cm 与指示器全宽 270 cm 的缩放关系保持不变。主体两端视觉基本齐平；保留原网格细节与火星随机散布，不宣称每个粒子左右镜像。

后续微调入口：打开 NS_SlashWave_ArcOnly，选 Projectile 的 Mesh Renderer，调整上述网格旋转和 Pivot Offset；不要通过修改整个投射物的 Roll 来抵消网格自身倾斜。编辑器辅助函数 AlignWaveRenderer 只允许改 /Game/Skills 的系统；configure_barbar_wave.py 已同步这套配置，重复运行不会恢复烟雾或旧倾斜。

本轮已验证：Development Editor 构建、渲染 PIE 6/6（中心命中、宽度边界内外、距离边界内外、取消），检查 4 个发射器配置、实际 Niagara 资产激活、270 cm 缩放关系、零消耗与清理；已查看飞行早期/后期截图，后期图显示火星、拖尾及对齐弧形。证据 Saved/BarbarAlignedPIE.log 与 Saved/SlashWaveVFX/pie.json、flight-late.png。未验证多人、打包、主观音频。材质辉光保留橙色。

本轮 Umbra.Skills 自动化 6/6 成功，证据 Saved/BarbarAlignedAutomation.log。

## 飞行提速与宽拖尾（2026-11-16）

当前 Initial/Max Speed=1264.8648 cm/s（原1000，提升约26.5%），900 cm飞行约0.71154秒。发波延迟仍0.76538秒，完整动画发波后剩余0.96154秒，其中末尾0.25秒混出。为满足提速，选择在收尾混出开始时抵达最远点：`FlightTime=(MontageLength-StrikeTime)/PlayRate-BlendOutTime`，`Speed=TargetLineLength/FlightTime`；到达约为施放后1.47692秒。完整动画结束约1.72692秒，不能将两者称为同一时刻。前摇、发波帧、动画速度、伤害、范围和零消耗均未改。命中目标或墙体仍可提前结束飞行。

Trail_Small_Ground 为世界空间发射器，其 InitializeParticle.Ribbon Width 从25改为270 cm，与当前波/指示器全宽一致；保留原拖尾的寿命、淡出、火星及弧形对称变换。不要把这里误设为渲染器参考宽度500：500是弧形缩放标定值，270是本次拖尾的实际宽度。Niagara的宽度曲线和淡出仍影响尾部外观。

调整方法：运行编辑器脚本 `Scripts/configure_wave_speed_trail.py` 可按当前技能数据重新计算速度/寿命与拖尾宽度。脚本只保存DA的速度/寿命和项目Niagara的拖尾宽度，并断言动画/伤害/前摇/瞄准字段未变；备份在Saved/SlashWaveVFX。手改指示器宽度、Play Rate、Strike Time或Blend Out后需重跑此脚本重新同步，它不是运行时自动绑定。参数审计脚本 `Scripts/audit_wave_timing_trail.py`，编辑器辅助函数 TuneWaveTrail 只允许操作项目技能副本。

本轮验证：Development Editor构建成功；正式配置渲染PIE 6/6成功，新增最远点时序采样：首次投射物0.76688秒、最后位置897.33 cm、消失1.47638秒，符合预期1.47692秒（测试容差100ms）。同时验证命中/范围宽度边界、取消、零消耗和清理；已查看宽拖尾截图。证据Saved/WaveSpeedTrailPIE.log、Saved/SlashWaveVFX/pie.json与speed-trail.json。未验证多人、打包及主观音频。

本轮 Umbra.Skills 自动化 7/7 成功，证据 Saved/WaveSpeedTrailAutomation.log。

## 颜色层次与拖尾衔接（2026-11-16）

审计原版 PS_Projectile_Ground 与项目副本：弧形/拖尾 8 项颜色及 Alpha Rapid Iteration 参数一致；此前未降低 RGB。原弧形材质 MI_Flare_Spike 的 Depthfade=100 cm，拖尾使用 Niagara DefaultRibbonMaterial；拖尾宽度从25扩大到270后，原材质呈大面积浅色带。删除黑烟改变了与背景的对比。颜色还可能受不同场景曝光/色调映射影响，本轮未量化两个关卡的曝光差，也未修改全局曝光。

已确认的错位因素：Trail_Small_Ground 为世界空间粒子，但 Ribbon FacingMode=Screen（随相机朝向），SystemLocation.Offset=(50,0,5)，CurlNoiseForce.Noise Strength=100。现在偏移和噪声均清零，FacingMode=Custom，RibbonFacingBinding 绑定 User.WaveTrailNormal；默认局部(0,1,0)补偿当前表现Actor Roll=90，让拖尾平面水平。不要将此值当成世界坐标法线。改整体Roll后需要重新验证此补偿。

项目内材质：
- MI_SlashWave_Arc：复制原 MI_Flare_Spike，Depthfade=15 cm，减轻靠近几何表面时的透明淡化，保留原纹理/RGB。
- M_SlashWave_Trail：专用Unlit/Translucent、双面且启用NiagaraRibbons用途；颜色由ParticleColor输入，宽度边缘软化，Alpha仍随原粒子寿命变化。
- MI_SlashWave_Trail：TrailColorGain=1，TrailOpacity=0.45，给宽拖尾单独调整色彩和透明度。早期试验0.2/0.65偏暗，非最终配置。

仍启用弧形、火星、拖尾4个发射器，黑烟和熔岩关闭。弧形对称轴、270 cm宽度、1264.8648 cm/s速度、时序及伤害均保留。调整脚本 Scripts/configure_wave_color_alignment.py 只保存项目Niagara和新材质，原包及关卡不保存；备份在Saved/SlashWaveVFX。审计脚本 audit_wave_color_alignment.py，presentation-original/current/aligned.txt 与 color-alignment.json记录证据。打开对应MI可直接调整局部参数，无需改场景灯光。

本轮最终验证：UE5.8.2 UmbraEditor Win64 Development构建成功；Umbra.Skills自动化7/7成功；最终保存配置的渲染PIE6/6成功，包含实际宽度缩放与最远点时序、命中边界、取消、零消耗、清理。已查看最终飞行截图，修复后的日志无本轮新材质NiagaraRibbons用途缺失/材质编译失败。证据Saved/WaveColorAutomation.log、Saved/WaveColorAlignedPIE.log、Saved/SlashWaveVFX/pie.json、flight-late.png。未验证多人、打包、全部相机角度或原版展示关卡曝光逐项一致；原有启动警告不在此次范围。

## EzrealSlash02 剑气（2026-11-16，当前配置）

技能1现在使用 Stylized Slashes Vol.1 的 NS_EzrealSlash02。项目副本为 `/Game/Skills/Greystone/FX/NS_EzrealSlash02_Projectile`，通过 BP_SlashWave_Ezreal 接入 DA_BreachSlash；原包保持不变。原特效沿自身 Y 轴移动，直接接入会叠加原生投射物位移。项目副本将 User.SlashVelocity 设为0，发射器使用局部空间，表现Actor Yaw=90、Roll=0，将飞行交给 AUmbraSkillProjectile。保留原材质、颜色与10个发射器。

调速入口：打开 `/Game/Skills/Greystone/DA_BreachSlash`，展开 **Projectile**，同时修改 **Projectile Initial Speed** 与 **Projectile Max Speed** 为相同值，单位 cm/s；当前均为1264.864746。直线剑气要求 Acceleration=0、TurnRate=0。射程由 Targeting → Target Line Length 决定（900 cm），飞行时长由射程/初速度计算；例如1800 cm/s对应0.5秒。修改速度会改变剑气抵达终点与动画的相对时机。不要使用 Niagara 的 User.SlashVelocity 调整实际命中速度。

重建当前表现配置使用 Scripts/configure_ezreal_wave.py；它保留当前速度、动画、伤害、范围和零消耗。此前 configure_barbar_wave.py、configure_wave_color_alignment.py、configure_wave_speed_trail.py 的视觉说明属于旧Barbar方案，不适用于当前Ezreal特效。


本轮验证：UE5.8.2 Development Editor 构建成功；Umbra.Skills 7/7成功；最终Yaw=90保存配置的渲染PIE 6/6成功，覆盖命中、宽度/距离边界、取消、零消耗与表现清理，已查看最终飞行截图，弧形在前、拖尾在后。证据 Saved/EzrealAutomation.log、Saved/EzrealFinalPIE.log、Saved/SlashWaveVFX/ezreal-config.json、pie.json、flight.png。未验证多人、打包、全部画质/相机方向。

## 按键直放与1500 cm射程（2026-11-16，当前配置）

技能1的 DA_BreachSlash → Targeting → Quick Cast 已启用，Target Line Length 从900改为1500 cm。按1时采样鼠标地面方向并直接走原有服务器目标验证/技能激活流程，不创建指示器或瞄准提示，也无需左键确认。方向在按键时锁定，随后移动鼠标不会改变本次剑气；原有前摇、挥剑中段发波仍保留。鼠标位于UI、无地面命中或过近而无法确定方向时不施放，不遗留瞄准状态；冷却、死亡、眩晕和动作互斥沿用现有约束。

新参数 Quick Cast 默认false，仅本次技能1资产启用；其他方向技能和跃击保留原先预览/确认操作。关闭它可恢复原瞄准流程。此参数仅支持 Targeted Direction；无预览时配置验证不再要求指示器材质。目标读取在 UUmbraSkillTargetingComponent::UpdateCursorTarget 统一处理，服务端仍调用 ActivateTargetedLeap 进行已有的授权校验。

保存前读取到用户当前速度为1500 cm/s，本次保持该值，1500 cm飞行约1秒，因此到达最远点会晚于旧版动画收尾时刻。Projectile Lifetime同步为1秒；实际直线射程/飞行时长仍由 Target Line Length / Projectile Initial Speed 控制。宽度270 cm、EzrealSlash02表现、伤害和零消耗不变。配置脚本 Scripts/configure_wave_quickcast.py 只保存此技能的数据资产；其他旧900 cm条目是历史记录。


本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功；Umbra.Skills自动化8/8成功；渲染PIE五个剑气场景通过（命中、宽度内外、1500cm射程内外），同时验证按键后移动鼠标不改变发射方向、无确认状态、零消耗和投射物/表现清理。另验证技能3仍打开预览且右键可取消。已查看实际剑气截图。证据 Saved/WaveQuickCastAutomation.log、Saved/WaveQuickCastPIE.log、Saved/SlashWaveVFX/quickcast-config.json、quickcast-pie.json。未验证多人、打包、UI悬停/无地面输入的实际画面；这些输入的拒绝路径仅代码检查。

## 更快挥剑、剑气与移动施放（2026-11-16，当前配置）

DA_BreachSlash：Play Rate从0.65改为0.8；Timing → Windup → Windup Duration从0.65改为0.5秒。Strike Time=0.175、Windup End Time=0.1（源动画秒）未改，仍在同一挥剑姿态发波。实际按键至发波从约0.765秒缩为0.59375秒。Projectile Initial/Max Speed均从1500增为1800 cm/s；射程1500cm不变，飞行约0.8333秒。配置脚本 Scripts/configure_wave_mobile.py 保留Ezreal表现及其他技能。

Animation → Cast While Moving启用，默认false。移动施放不清除自动移动/当前速度；通过技能持续期间的State.Skill.MobileCasting效果放行控制器移动输入，同时保留State.Attacking对其他攻击的互斥。移动指令不再中断此技能，死亡/眩晕仍中断。结束或中断时移除移动施法效果。施放期间暂时关闭Orient Rotation To Movement，保持按键方向与挥剑朝向一致；结束恢复原值（死亡保持死亡状态），剑气从发波瞬间角色位置沿原锁定方向生成。没有改动画蓝图骨骼分层。

本轮验证：UE5.8.2 Development Editor构建、Umbra.Skills自动化8/8通过；渲染PIE六个剑气场景通过，包括移动前摇期间持续位移、移动中成功生成剑气、方向锁定、结束恢复Orient Rotation To Movement、射程/宽度边界、清理，以及技能3原预览取消回归。移动场景总位移约1518.5cm（包含施放前后），不能当作仅动画期间的位移；前摇期间另单独断言位移>30cm。已查看移动发波截图。证据 Saved/WaveMobileAutomation.log、Saved/WaveMobilePIE.log、Saved/SlashWaveVFX/mobile-config.json、mobile-pie.json、mobile-moving.png。未验证多人、打包、移动中死亡/眩晕及全方向动画腿部混合；本轮未修改动画蓝图。

## 移动施放减速与方向步态（2026-11-16，当前配置）

DA_BreachSlash → Animation → Mobile Cast Move Speed Multiplier=0.7，正常500cm/s时施放期间为350cm/s。新UUmbraMobileCastEffect通过GAS MoveSpeed乘法Modifier应用，仅作用于Cast While Moving技能，默认倍率1不改变其他技能。使用既有StormHandle随EndAbility移除，包括取消/中断，不用缓存MaxWalkSpeed再强制写回；因此施放期间基础移速变化仍会正确保留。角色移动组件继续订阅GAS数值。

编辑器审计确认原Greystone_AnimBlueprint的Run状态固定使用JogFwdSlopeLean，已有UpperBody和骨骼分层；AimOffset节点Alpha=0，单独启用瞄准偏移不能补足侧跑/后跑腿部。现新增项目副本 `/Game/Skills/Greystone/BS_Greystone_CastMovement`，来源原厂Locomotion_BS，包含Jog_Fwd、Jog_Left、Jog_Right、Jog_Bwd；X=-180..180度，输入角度为角色Yaw坐标系中的实际水平速度方向，启用首尾环绕；Y固定100选择跑步样本。仅移动施放且在地面、有速度时替换LocoPose的基础移动姿势，进出混合0.1/0.15秒，其余情况继续原Locomotion/AimOffset路径。保留原UpperBody分层和LegIK，不启用额外躯干AimOffset扭转。

GetCastMovementDirection、GetCastMovementPlayRate和UseDirectionalCastLocomotion在EventGraph游戏线程缓存到CastMovementDirection/PlayRate/Active，AnimGraph只读取缓存变量。步频使用实际速度/角色Locomotion Animation Reference Speed（默认500cm/s），Clamp 0.1..3；减速时同步降低步频。它是现有素材的四向方向混合，不是Motion Warping或脚部锁定，斜向混合和起停仍可能有残余滑步。

配置脚本 Scripts/configure_mobile_locomotion.py 仅保存项目动画蓝图、项目BlendSpace副本及技能1倍率，原Paragon资源不保存。审计 Scripts/audit_mobile_locomotion.py；修改前资产备份在 Saved/MobileLocomotion。恢复普通移动逻辑由MobileCasting效果自动结束控制。

本轮验证：UE5.8.2 Development Editor构建成功；Umbra.Skills自动化8/8成功；最终保存资产的渲染PIE六场景通过（前/右/左/后、中断、施放期间基础移速变化）。运行节点输入约0/+90/-90/180度，对应BlendSpace采样计算分别为Jog_Fwd/Right/Left/Bwd；500基础移速期间GAS及MaxWalkSpeed均350、播放倍率0.7，结束恢复500；基础移速在施放中改650时为455、倍率0.91，结束恢复650。编辑器测试从实时节点过滤坐标重新计算采样权重，不读取引擎私有采样缓存。已查看侧移与后退截图；最终PIE日志未见本轮Accessed None或动画线程不安全调用警告。

证据 Saved/MobileLocomotionAutomation.log、Saved/MobileLocomotionPIE.log、Saved/MobileLocomotion/pie.json、left.png、back.png；新BlendSpace LFS属性通过。未验证多人/Cook打包、所有斜向与坡面、逐帧脚底锁定；本轮仅四向混合与速度匹配，不声称完全消除所有滑步。

## 快速施放弹道预测（2026-11-18，当前配置）

DA_BreachSlash → Targeting → Show Projectile Prediction=true，仅适用于Quick Cast + Targeted Direction的Projectile技能，要求Target Indicator Material（当前M_TargetDirection）。本地控制器组件维护独立预测Decal，不设置Definition瞄准状态、不捕获输入，按1直接施放保持不变。可用时显示浅蓝路径；前摇期间按原GetReleaseDelay锁定发射方向并变淡金色，起点随角色当前位置移动，发波/冷却期间隐藏。其他技能瞄准、角色菜单、死亡/眩晕、非地面状态隐藏；未锁定时鼠标在UI、没有地面或离角色太近也隐藏。结束游戏销毁表现Actor。

长度/宽度直接读取Target Line Length/Target Line Half Width，当前1500/135cm，全宽270cm。预测以当前角色位置+15cm为投射物起点，使用与原生剑气一致的盒体尺寸/世界对象类型扫掠，并按ContainsTarget的目标中心规则截断至首个可攻击Pawn；材质在角色脚下投影。预测是当前场景快照，不预测敌人未来移动，不将前摇期间角色速度外推为未来发射位置，不改变伤害/命中判定。地面贴花无法完整表示空中高差。客户端预览不代替服务端实际命中。

配置脚本Scripts/configure_projectile_prediction.py仅启用技能1显示并在缺失时补原指示器材质；其余战斗和表现参数不改。关闭Show Projectile Prediction即可恢复无预览的快速施放。演示/机制脚本Scripts/smoke_projectile_prediction.py；备份与报告Saved/ProjectilePrediction。

本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功，Umbra.Skills自动化8/8通过。渲染PIE验证完整1500cm/270cm预览、600cm敌人中心截断、墙体表面与投射物半长合计55cm净空（墙中心400时预览345cm）、其他技能预览互斥/取消恢复、前摇锁向与移动起点更新、真实剑气沿预览方向发射、发波/冷却隐藏、无确认输入及无残留瞄准状态；已查看预览和锁向截图。证据 Saved/ProjectilePredictionPIE.log、Saved/ProjectilePredictionAutomation.log、Saved/ProjectilePrediction/config.json、pie.json。未验证多人/打包、移动目标未来位置、高差复杂地形及菜单/死亡隐藏的实际操作；预测仅当前场景快照。

## 移动挥剑持续面向选定终点（2026-11-18，当前行为）

技能1激活时记录世界坐标朝向点：Origin + 初始Forward × TargetLineLength。移动施放期间角色每帧按当前位置到该固定点计算Yaw，而非一直保持最初的Yaw；松开/移动鼠标不修改该点。朝向点和启用状态由服务端记录并复制，拥有者与服务端更新朝向，模拟代理使用角色复制移动。施放正常结束/取消时清除锁点状态，仍由现有逻辑恢复Orient Rotation To Movement；死亡不会强制恢复行走转向。

前摇预测线使用同一个初始理论终点重新计算方向，起点随角色移动。LaunchProjectile在发波瞬间再次计算到固定点的方向，并让角色与剑气一致；飞出的剑气保持直线，不再追踪角色/鼠标。原1500cm射程、1800cm/s速度、前摇和70%移速不改。锁定点是初始理论终点/朝向参考：实际飞行长度仍从发波时的位置计算，所以移动后实际最远停点不一定恰好是锁定点。此逻辑仅用于移动施放的方向型投射物，其他技能不启用。

当前专项验证脚本 Scripts/smoke_wave_endpoint_facing.py，替代旧“始终保持初始角度”的移动发波断言。

本轮验证：UE5.8.2 Development Editor构建、Umbra.Skills 8/8成功。渲染PIE验证移动时角色朝向与固定理论终点误差小于约2度，横移累计转向15.00度（因此不同于旧固定Yaw），前摇预测方向同点、剑气发射后的直线指向同点、施放结束恢复移动转向，以及墙/敌截断、其他技能预览互斥和冷却隐藏回归。已查看锁点截图；更新旧smoke_projectile_prediction.py断言以匹配新行为。证据 Saved/WaveEndpointFacingPIE.log、Saved/WaveEndpointFacingAutomation.log、Saved/WaveEndpointFacing/pie.json。未验证多人延迟/复制顺序、打包、穿越朝向点或瞬移、此次改动后的死亡/眩晕实际操作。

## 斩切波普攻模式（2026-11-18，当前输入规则）

技能1 DA_BreachSlash → Targeting → Toggle Primary Attack Mode=true。按1切换模式，不立即挥剑，不消耗/启动技能冷却；再按1恢复原近战。模式开启时技能栏1键标记金色（有名称控件时显示“斩切波·开启”）。模式状态属于拥有者SkillTargetingComponent，由服务端校验/复制并回传结果，死亡/技能移除时关闭，不持久化。切换清除原攻击目标/队列，已开始的动作允许正常结束。

开启后点击敌人：GetPrimaryAttackRange及目标范围判断读取Target Line Length，当前1500cm，目标中心进入射程即可调用斩切波，不追到近战距离。超出射程按既有Chase设置追入范围。沿用现有Enable Auto Attack：开启则冷却后重复向该目标发波；关闭则单击一波。旧基础攻击/连击RPC在模式中拒绝，发波走拥有者目标技能RPC与服务端GAS校验。近处敌人也使用斩切波；关闭模式恢复原近战连击/范围。

Shift+左键（左/右Shift均支持）在模式开启时向点击方向发一波，不要求敌人、不生成地面移动指令。它清除当前连续攻击目标，故不会自动重复空放；已有手动移动仍允许。普通空地左键仍按原规则移动/交互，其他技能不更改。范围、伤害、0.59375s发波延迟、70%移动倍率、1800cm/s剑气、4秒冷却保持当前资产值；切换模式不会清除已有冷却，因此不能靠开关绕过冷却。调节攻击频率仍编辑DA_BreachSlash → Cooldown Seconds，本轮未将其改成普攻攻速公式。

预测指示器现在仅实际开始发波后的前摇出现；待机、模式刚开启、两次攻击间隔不显示。锁定世界点/移动朝向和首敌墙体截断沿用上一轮行为。配置脚本Scripts/configure_wave_attack_mode.py，当前入口级PIE脚本Scripts/smoke_wave_attack_mode.py；以前直接按1施放的脚本属于旧输入方案。

本轮验证：UE5.8.2 Development Editor构建、Umbra.Skills 8/8与渲染PIE输入烟测17项通过。900cm敌人无需近战追击，约0.604/4.617秒连续发波并命中；关闭模式恢复近战，Shift+左键单发朝向鼠标且不发起移动，前摇显示与其余时段隐藏均通过，已查看截图。证据Saved/WaveAttackMode/pie.json、WaveAttackModePIE.log、WaveAttackModeAutomation.log。未验证多人、死亡重生、右Shift、关闭自动攻击、超射程追击、移动手感或打包；旧移动施法专项未在新输入入口下重跑。
## 2026-11-18 挥剑声音与释放同步

DA_BreachSlash.StrikeSound 当前为 `/Game/Asset/Audio/Asset/Attack/swordswing_fast_01`，
替换旧 SW_WaveRelease。仅此字段变化；蓄力WaveCharge、剑气飞行DeepHeavy、实际命中音保留。
该声音仍排除在普通攻击的Player.Greystone / AttackSwing两变体列表之外。

同步沿用 LaunchProjectile → MulticastSkillPresentation，与实际剑气生成共用释放时刻，
不是按1切换模式时播放。现有蒙太奇StrikeTime=0.175秒、WindupEndTime=0.1秒、
WindupDuration=0.5秒、PlayRate=0.8，因此实际释放延迟为0.59375秒。
声音音量沿用SkillSoundVolume=0.65，Pitch=1，衰减/并发沿用技能DA；不新增动画Notify或重复计时器。
导出原音测得5%峰值阈值起音约11.7ms、最强10ms能量窗口约50ms，保留原始波形及音高。

配置脚本 `Scripts/configure_skill1_swing.py` 通过UE备份并保存，仅修改StrikeSound；
如重跑旧configure_battle_skill_audio等全量音效脚本，最后再执行本脚本以恢复用户选择。
烟测 `Scripts/smoke_skill1_swing.py` 检查切换模式静默、声音/投射物同帧及蒙太奇位置、前摇取消。
证据目录Saved/Skill1Swing；本轮结果见Progress。
