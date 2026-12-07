# 跃击瞄准原型

## 使用边界

本次在空的第8技能框添加独立“跃击瞄准测试”，绑定数字8；保留已有技能配置与按键。未给已有跃击或斩切波增加瞄准。不购买素材，使用新建参数化贴花与已有 Greystone Ability_R 动画建立独立蒙太奇。原型DA始终要求 ResourceCost=0。

操作：8进入瞄准，再按8取消；鼠标选落点；左键确认；右键/Esc取消。确认点击及其释放被消费，不下发移动/普攻。瞄准时停止自动移动，手动移动被拦截。按其他技能键取消预览后保留该技能原行为；菜单、死亡、眩晕、换角色清理指示器。瞄准不激活技能，不产生冷却、动画或声音。

## 参数与编辑入口

`/Game/Skills/TargetingPrototype/DA_TargetLeap` 是独立数据源：

- bTargetedLeap=true，仅此DA启用；现有资产字段默认false。
- LeapDistance=600cm：大圈和距离校验共同使用。鼠标超距时夹到边界。
- Radius=220cm：落点小圈和实际360度范围伤害共同使用；保持既有目标中心判定与HeightTolerance，不扩大敌人碰撞体。
- TargetMaxHeightDifference=100cm：当前地面与目标地面的最大高差。
- CV_TargetLeap：归一化0..1时间，Z方向最高220cm；48段折线。预览胶囊扫掠与RootMotionMoveToForce读取同一曲线。LeapHeight不控制此路径，修改轨迹应编辑此CurveVector；LeapDuration=.75s控制实际运动时间。
- AM_TargetLeap：独立引用Ability_R的蒙太奇，StrikeTime=.15s后起跳；动画源不修改。
- M_TargetCircle：圆边与填充由UV计算，Tint/LineWidth/Fill/Invalid参数；蓝色大圈、绿色有效落点、红色叉号无效落点。实际发生落地判定时短暂显示同半径金色圈。
- ResourceCost=0，不改动已有技能的消耗。测试技能保留独立1秒冷却字段；现有 IgnoreCooldowns 调试开关仍生效。

覆盖顺序：DA保存值覆盖C++默认；原型配置脚本写入上述初值。人工调整后不要重复执行配置脚本覆盖调参。材质只表达范围，不负责游戏判定。

## 代码职责

- `UUmbraSkillTargetingComponent`：本地选择、输入消费、指示器、确认请求与反馈。`UUmbraTargetingPrompt`：显示操作说明和无效原因。
- `AUmbraPlayerController::InputKey`：在普通鼠标动作进入Enhanced Input前消费瞄准按键，并消费同一次按下的释放，防止确认后接着移动。UI命中路径不允许确认；取消逻辑独立。
- `AUmbraPlayerCharacter::AbilityInputTagPressed`：只拦截已授予且明确启用目标选择的技能；原有技能照旧。
- ASC确认：根据服务器已授予的Spec读取Definition，重新校验目标；目标以SpecHandle暂存，只供这一次同步激活消费，激活成功/失败均清除。
- `UUmbraSweepAbility`：只有bTargetedLeap分支消费确认落点。起跳前再查一次障碍；RootMotionMoveToForce经CharacterMovement碰撞移动，结束后转Falling，等待真正Landed事件再调用现有GAS伤害链。不是Teleport。

## 合法性和范围一致性

1. 地面选择射线查询WorldStatic/WorldDynamic，忽略角色自身，不把Pawn当落地表面。
2. 距离检查、地面高度/可行走坡度检查、落点完整胶囊阻挡检查、整段弧线48次胶囊扫掠。
3. 本地预览可以夹紧距离；服务器确认不接受超距目标，重新命中的地面位置偏差超过5cm拒绝，防止过期地面。
4. 移动中仍执行角色碰撞。被动态障碍阻断无法到达时取消，不在旧目标点制造伤害。实际落地与选择点水平偏差超过5cm时取消判定。5cm是运动误差容限，不是伤害半径补偿；金色圈位于实际落地处。
5. 半径边界使用敌人中心，已有高度容差和视线遮挡仍适用；小圈表示几何覆盖区域，不保证被墙隔开的目标受伤。

空中受打断会清理任务并恢复下落，避免遗留Flying。真实落地前不发生技能伤害。高差/斜坡的可落性采用保守胶囊检查，某些看似能站的边缘可能显示无效；不自动寻找远处替代落点。

## 配置与验证

`Scripts/configure_targeting_prototype.py` 必须通过匹配版本UE执行。只保存新原型资产、IA_Skill8、IMC追加映射、玩家输入绑定、PlayerState新增槽和技能栏第8槽预览。修改已有资产前备份至Saved/SkillTargeting/Backup。第8槽或Eight键已被其他内容占用时脚本停止，不覆盖。

`Scripts/smoke_targeting_prototype.py` 为不保存关卡的PIE验证，检查真实输入路径、鼠标投影、取消无移动、超距夹紧、落地位置、范围内外伤害、零消耗、路径阻挡及死亡清理。截图与报告写入Saved/SkillTargeting。

2026-11-13验证：UE5.8.2 UmbraEditor Win64 Development构建成功；Rider项目文件刷新成功；Umbra.Skills自动化6/6通过。最终带渲染PIE报告`Saved/SkillTargeting/pie.json`的33项断言通过，包含实际鼠标投影、左右键按下/释放消费、取消无位移、600cm夹紧、实际空中轨迹和落地、220cm边界内外伤害、障碍拒绝、死亡清理及Resource=0。输入由测试脚本注入引擎路径，未做物理键鼠人工手感验收。

已查看最终`Saved/SkillTargeting/targeting-preview.png`确认两圈和技能栏上方提示可见。指示器由独立本地可见Actor承载，避免PlayerController默认隐藏导致Decal不显示。新进程资产回读通过，原有六技能均未启用目标选择。日志仍有启动阶段`Condition failed`输出，不声称全日志无错误。

多人、打包、大规模性能、各种复杂台阶与移动平台尚未验证。首轮仅实现跃击圆形选点；本次新增扇形/条形见下节，原有技能接入仍留待后续。

## 2026-11-13 扇形与条形独立原型

新增第9槽（9键）和第10槽（0键），第8槽跃击保留。两个新槽均按键进入瞄准、鼠标选方向、左键确认、右键/Esc取消；再次按对应技能键取消。原有技能定义未开启bTargetedDirection。

| 资产 | 形状与默认参数 | 执行 |
| --- | --- | --- |
| `/Game/Skills/TargetingPrototype/DA_TargetSector` | Radius=300cm，ArcDegrees=120° | 确认后0.25秒出手，扇形内目标各结算一次 |
| `/Game/Skills/TargetingPrototype/DA_TargetWave` | TargetLineLength=800cm，TargetLineHalfWidth=100cm（全宽200cm） | 确认后0.25秒发波，TargetWaveSpeed=1000cm/s，从近到远推进，每目标最多一次 |

两个定义ResourceCost=0，独立CooldownTag，CooldownSeconds=1；现有IgnoreCooldowns开关仍有效。复用现有技能动画的独立蒙太奇副本，不修改原技能资产或原蒙太奇。当前表现仅用于判定测试，未新增音效。参数配置优先级仍为DA保存值覆盖C++默认；`configure_directional_targeting.py`是初始配置脚本，人工调参后不要重复运行覆盖。

`M_TargetDirection`直接用世界XY、ShapeOrigin与ShapeForward计算扇形/矩形，避免贴花UV朝向与角色方向不一致。预览与实际效果从同一个DA读取Radius/ArcDegrees/TargetLineLength/TargetLineHalfWidth；材质不决定伤害。绿色区域表示几何覆盖，鼠标距角色不足10cm时不能确定方向，显示无效；波覆盖角色前方0..Length，左右HalfWidth，不增加敌人胶囊半径。

服务端再次验证选择并锁定施法起点/方向。前摇中若被水平推移超过5cm取消；确认后移动鼠标不会改变方向。`AUmbraDirectionalSkillEffect`由确认后的释放事件创建，扇形一次结算，波使用30cm前沿带随时间推进、帧间扫过区间补齐，保持目标中心判定并去重，经既有GAS伤害链结算。波发出后独立完成，不随施法者后续移动转弯。效果结束销毁贴花Actor。

判定约定与既有近战一致：HeightTolerance限制高度，WorldStatic/WorldDynamic世界几何射线阻挡的目标不受伤；其他敌人不截断穿透波。地面图形表示无障碍时的几何覆盖，不绘制墙后阴影；不会对墙后目标制造穿墙伤害。此原型是可穿透多个敌人的直线波，不采用旧投射物碰撞盒/自动追踪，避免敌人胶囊扩大预览范围。

`Scripts/smoke_directional_targeting.py`在新进程带渲染PIE检查保存配置、鼠标投影、按键消费、旋转方向、角度/半径/宽度/长度内外边界、背后目标、取消、推进时序、单目标去重、墙后遮挡、零消耗与效果清理。报告和截图写入Saved/DirectionalTargeting。建议以-RenderOffscreen运行，避免编辑器弹窗和桌面鼠标干扰；脚本在瞄准阶段逐帧定位测试光标，仍经过真实InputKey按下/释放入口。

本轮最终验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/DirectionalBuild.log）；Umbra.Skills 6/6成功（DirectionalAutomation.log）；独立新进程离屏渲染PIE 17场景、263项断言全部通过（DirectionalTargeting/pie.json）。包括鼠标方向与世界方向一致、确认后移动鼠标不改变出手方向、取消无伤害/位移、59°/61°角边界、299/301cm半径边界、99/101cm半宽边界、799/801cm长度边界、7°旋转远端角落、背后目标排除、墙后遮挡、穿透两目标、每目标至多一次、零资源及Actor清理。6米处首次命中发生在确认后约0.84秒（0.25秒前摇+0.6秒传播，帧时序容差）。

已查看最终扇形/条形预览及波推进截图；新进程检查前8槽引用保留、现有六技能未开启方向瞄准。日志仍有既有启动Condition failed、原版蓝图输入轴/动画和Niagara元数据警告，不声称全日志无警告。本轮未验证多人网络、打包、复杂地形、物理键鼠手感及大规模性能；未重复执行跃击全套PIE。

## 2026-11-15 实际技能接入与跃击调整

实际第1槽斩切波启用方向预览，第3槽跃击震地启用落点预览：数字键进入，鼠标选方向/位置，左键确认，右键/Esc取消。第2槽持续旋风与第4/5/6槽自身技能保留原输入；第8/9/0槽独立原型继续保留。两项实际技能资源消耗均为0。原技能动画、音效、特效资产引用不替换。

- `/Game/Skills/Greystone/DA_BreachSlash`：bTargetedDirection=true，M_TargetDirection；TargetLineLength=900cm，TargetLineHalfWidth=135cm，全宽270cm。保留原前摇、1000cm/s飞行速度和命中第一个目标即消散。定向模式禁止自动追踪/加速，飞行时间由Length/InitialSpeed推导；实际目标中心必须在同一个矩形内，敌人胶囊不扩大判定范围。世界障碍仍能截断波，预览不绘制墙后阴影。
- `/Game/Skills/Greystone/DA_LeapSlam`：bTargetedLeap=true，bDistanceScaledLeap=true；原450cm距离、300cm落地半径保留。TargetLeapMinHeight=240cm，LeapHeight=480cm，LeapDuration=1秒。高度为`Lerp(MinHeight, LeapHeight, Clamp(距离/LeapDistance,0,1))`，这里是相对起终点连线的弧顶偏移；不同地面高度会叠加起终点高差。前摇和原蒙太奇不改。
- 跃击预览检查与实际移动使用同样的48段抛物线，运行时生成CurveVector供RootMotionMoveToForce执行。bDistanceScaledLeap=false时仍读取原TargetLeapCurve，兼容第8槽旧原型。
- 起跳至真实落地期间，角色胶囊和Mesh忽略Pawn通道，额外将现有Pawn加入本次移动忽略列表，避免敌人模型以其他对象通道阻挡。预览落点/路径同样排除Pawn。墙体、地形碰撞继续有效。落地、中断及能力结束统一恢复原通道响应，并且只撤销本次新增的忽略项。
- 震地特效与落地音效位置来自Landed的Hit.ImpactPoint；DA EffectOffset由旧的(0,0,-90)改为(0,0,0)，不再从角色中心减固定胶囊高度。技能伤害仍只在真实落地后经GAS触发。

C++默认由DA覆盖。实际技能配置入口为`Scripts/configure_actual_targeting.py`，仅保存上述两个DA，修改前备份至Saved/ActualTargeting/Backup；重复运行会覆盖本节初始参数。测试脚本`Scripts/smoke_actual_targeting.py`使用离屏渲染PIE，证据保存至Saved/ActualTargeting。本轮结果见下方验证记录。

2026-11-15验证：UE5.8.2 UmbraEditor Win64 Development构建成功，Umbra.Skills 6/6自动化通过；新进程离屏渲染PIE11场景、993项采样/断言通过（Saved/ActualTargeting/pie.json）。实际1技能验证135cm半宽内外、900cm射程内外、取消和零消耗；实际3技能验证近/远跳、经过放大的敌人碰撞体、墙体路径拒绝、中断无震地、空中Ignore与结束后Block恢复、落点一致、原震地粒子组件位于选定地面8cm容差内。1米选点实测弧顶293.51cm，4米选点453.51cm；原型起跳前的零消耗也保留。

已查看leap-apex.png与leap_far-impact.png截图。实际动画/SFX/VFX引用来自修改前资产回读Saved/ActualTargeting/before.json，配置脚本只保存两个实际DA。构建/回归日志为ActualTargetingBuild.log与ActualTargetingAutomation.log。未验证多人网络（包括动态曲线的网络同步）、打包、复杂台阶/移动平台、动态生成的特殊碰撞敌人及人工音画手感；启动日志仍有既有Condition failed等输出，不声称全日志无警告。

### 2026-11-15 跃击施放期间防普攻打断

LeapSlam从提交后到能力结束（前摇、飞行、落地收招）忽略本地普攻点击、目标攻击入口与服务器普攻意图；避免左键被解释为移动取消技能。普攻不在这段时间排队，结束后可重新攻击。施放期间临时授予State.SuperArmor，普通受击反应不能抢占蒙太奇，伤害计算不变；死亡/眩晕及原有主动移动中断逻辑不改。结束或取消按独立GameplayEffect句柄移除保护，避免清掉其他来源的霸体。

验证入口：Scripts/smoke_leap_attack_lock.py，在实际技能前摇/飞行/收招期间交替注入攻击点击和Event.Combat.HitReceived，复用近/远跳、敌人碰撞、墙体及主动中断验收。最终结果见Progress。

## 2026-11-16 白色瞄准预览

`Scripts/style_aim_indicators.py`通过UE编辑器重建并保存`/Game/Skills/TargetingPrototype/M_TargetCircle`与`M_TargetDirection`；旧资产备份在`Saved/AimStyle/Backup`。只调整材质和预览组件配色，不保存技能DA，不修改资源消耗与命中规则。实际1/3槽以及8/9/0槽原型共享新样式。

- 有效目标：白色边线、向内深色描边、低透明填充；扇形/条形带方向箭头，跃击落点带圆环、四向刻度与中心点。
- 无效目标：范围与标记转红，箭头/落点标记换为叉号。沿用现有目标有效性检查和禁止确认规则。
- 几何继续读取技能DA的Radius、ArcDegrees、TargetLineLength、TargetLineHalfWidth与LeapDistance，箭头与描边限制在形状内部；抗锯齿向内过渡，不增加判定范围。预览仍表示完整几何覆盖，墙壁仍可能截断实际发波，不新增遮挡阴影。
- 参数来源：材质默认EdgeWidth=3cm、OutlineWidth=4cm、MarkerSize=32cm；组件在创建动态材质时覆盖Preview=1、有效Tint=白色、落点Fill=0.03。跃击最大范围圈Strength=0.55、Fill=0.015、ShowMarker=0；落点ShowMarker=1。每帧以DA覆盖形状尺寸与位置，以有效性覆盖Tint/Invalid。Preview默认0，保留释放后原有圈/波绘制分支；原释放效果的金色运行时Tint继续有效。
- 调样式：编辑上述材质参数默认值；Fill、Strength、Tint等被组件覆盖的值需在UmbraSkillTargetingComponent中调整。重新运行生成脚本会覆盖材质图与默认参数。

验证入口：`Scripts/smoke_aim_style.py`，证据在`Saved/AimStyle`；五场景分别是实际发波、实际跃击、原型扇形、无效发波方向、受墙阻挡的跃击。截图时冻结目标更新以稳定取景；无效跃击在验证碰撞拒绝后隐藏测试墙的画面，便于检查叉号，墙体碰撞不关闭。

2026-11-16本轮验证：UE5.8.2 UmbraEditor Win64 Development构建成功（Saved/AimStyleBuild.log）；Umbra.Skills自动化6/6通过（AimStyleAutomation.log）；最终离屏PIE五场景32项断言通过（AimStyle/pie.json）。已逐张检查白色条形箭头、白色扇形箭头、白色跃击落点及方向/跃击红叉截图，最终新进程日志无这两个材质的编译失败或Python异常。材料重建期间的旧图临时编译错误已修复。验证了数字技能输入打开、右键取消、无效目标拒绝确认和零资源；没有重跑实际伤害全边界PIE、多人网络、打包、复杂地形或人工鼠标手感，不将历史测试算作本轮结果。

## 2026-11-16 跃击剑身落点地裂

实际技能3的DA_LeapSlam改用`/Game/Asset/Barbar/Blueprints/BP_BarBar_Skill_GroundCrack`。StrikeEffect和StrikeNiagara清空，使用蓝图时不再绘制旧落地黄色圈；释放前的范围预览保留。音效、动画、零消耗与伤害判定不变。

落地时读取角色网格`FX_Sword_Top`的世界XY，以实际着地点Z上下300cm做地面射线，忽略Pawn；命中点作为地裂起点，方向沿施法朝向。插槽或射线失败退回实际落地点。这里只改变表现位置，伤害仍以实际角色落点为中心，不能把向前延伸的装饰裂纹当作新增伤害范围。

StrikeVisualClass由DA配置，EffectOffset=(0,0,0)，EffectScale沿用DA原值，StrikeVisualLifetime=8秒。C++通过表现多播在非专用服务器端创建无碰撞临时Actor并清理。素材蓝图自身含分段Niagara（约0.08秒间隔）及镜头震动，未修改供应商素材。资产审计见Saved/GroundCrack/audit.json；配置脚本Scripts/configure_leap_groundcrack.py只保存该DA，修改前备份到Saved/GroundCrack。

复验：Scripts/smoke_leap_groundcrack.py在实际3槽确认跃击，检查唯一地裂、剑身XY与地面Z、旧粒子为零、无碰撞、8秒清理、零消耗、空中中断无地裂，并保存落地截图。复杂地形上的剑身投影与人工音画同步仍需手动验收。

## 2026-11-16 熔岩坑与裂痕共用判定

本节替代上一版“地裂仅为装饰、伤害仍以角色为中心”的规则。实际技能3现在命中剑身熔岩坑圆形与向前矩形的并集；圆形/矩形交集中的同一目标仅经GAS结算一次。裂痕与坑同时在落地时结算一段伤害，不增加持续灼烧或多段伤害。旧动画、蓝图分段表现、音效、8秒清理及零资源消耗沿用。

配置唯一来源是DA_LeapSlam：bLeapGroundCrack=true，Radius=150cm，LeapCrackLength=900cm（从坑中心量起），LeapCrackHalfWidth=128cm，LeapContactOffset=(206,32,0)cm（角色落点前方/右方）。范围依据现有蓝图的地面主体包络调校：裂痕贴花中心X=440、半长480、半宽128；四段Niagara的X=230/360/520/710；熔岩坑半径按实际渲染校准为150cm。透明纹理边缘和火星烟雾没有精确的硬边界，预览表示规则边界，不逐像素描摹随机粒子。新材质M_TargetGroundCrack绘制圆形与矩形并集及方向箭头，边线抗锯齿向内，不扩大命中区。

鼠标仍选择角色落点，最大跳跃距离仍为450cm；前方圆形显示剑身预计着地处，矩形跟随跳跃朝向。接触偏移按现有蒙太奇落地帧标定，避免每次动画求值时序使预览/结算位置漂移。GetLeapImpactOrigin在预览和实际落地共用；ResolveLeapImpactGround使用同样的世界地形射线投影，忽略Pawn，无合适剑身落地表面时拒绝释放/结束施法。没有选定方向的原地跃击保留角色朝向。改动画或模型后应重新校准接触偏移；StrikeGroundSocket用于旧模式，复合模式使用标定偏移。

ContainsTarget在地面中心坐标系内测试圆形或矩形；Overlap查询半径覆盖矩形最远角，按Actor去重，继续使用现有GAS伤害链、目标中心与HeightTolerance规则、可攻击检查和视线遮挡。存在墙体时仍可能阻挡伤害，预览未绘制遮挡阴影；大体型敌人仍以Actor中心判断。数值均为世界厘米，EffectScale保持(1,1,1)，EffectOffset保持零；修改特效缩放时必须重新校准几何，不能只修改视觉缩放。

维护入口：Scripts/configure_groundcrack_shape.py只创建/保存M_TargetGroundCrack和实际DA，备份在Saved/GroundCrackShape/Backup，不改第三方蓝图或共享圆形/方向材质。Scripts/smoke_groundcrack_shape.py验证实际按键3、左键确认、右键取消、边界内外、旋转、重叠仅一次、近远与原地跃击、预览参数/实际特效位置及零消耗。自动化新增Umbra.Skills.LeapGroundCrack，最终验证结果见Progress。

## 2026-11-16 技能3改用RockSmash（当前）

本节替代上文熔岩坑＋前方矩形的实际技能配置。DA_LeapSlam现在使用/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash，bLeapRockSmash=true、bLeapGroundCrack=false。指示器改回以剑身接地点为中心的圆形，Radius=500cm、ArcDegrees=360；不显示前方条带，不再造成旧条带的超出圆形部分的伤害。范围按RockSmash环绕碎岩布局标定：外圈组件中心约400–430cm，圆形包络取500cm；飞溅烟尘不是额外判定。

沿用LeapContactOffset=(206,32,0)与共享地面投影，预览/特效/伤害中心一致；外层最大跃击距离圈仍为450cm。UsesLeapContactFootprint将圆形RockSmash和可选复合地裂模式共享的接触位置逻辑集中，ContainsTarget对RockSmash使用原圆形判定。两种模式互斥。落地单次GAS伤害、零消耗、8秒视觉清理不变；完整素材的延迟碎岩爆发不附加第二次伤害。旧GroundCrack素材和参数保留，不删除供应商资源。

配置入口Scripts/configure_leap_rock_smash.py，只保存技能3的DA并备份旧版本到Saved/LeapRockSmash；共享M_TargetCircle无需重建，技能5的RockSmash配置不受影响。旧configure_groundcrack_shape.py属于历史方案，运行会恢复旧模式，使用当前脚本恢复本节配置。复验入口Scripts/smoke_leap_rock_smash.py；自动化Umbra.Skills.LeapRockSmash覆盖八方向圆边界与旧裂痕排除，原复合形状测试通过临时定义副本保留。

## 2026-11-18 RockSmash贴花外沿校准（当前）

实际技能3的Radius由500cm改为590cm，预览与伤害同步；剑身接地点中心、零消耗及单次伤害数值不变。旧5米圈穿过外圈碎岩的地面基部，本轮通过实际施放时保留青色预览叠图确认。外圈11个Decal_Center_outer组件的地面纹理包络按“组件中心到原点的水平距离＋组件贴花半宽×缩放”测量，最大586.369cm，向上取整至10cm得到590cm。此值贴合主要地面碎岩/贴花轮廓，空中石尖、飞溅火星及烟雾不作为扩大伤害的依据；供应商纹理本身是不规则形状，不声称圆线逐像素重合。

Scripts/calibrate_leap_rock_smash.py在UE中读取当前StrikeVisualClass的外圈贴花，计入当前EffectScale的XY统一缩放，只保存DA_LeapSlam.Radius；备份与测量明细在Saved/RockSmashFit。若将来改素材或缩放，重新运行该脚本校准。非均匀XY缩放会拒绝圆形校准。完整配置脚本configure_leap_rock_smash.py默认半径也同步为590，避免重跑时退回旧500。

Scripts/preview_rock_smash_fit.py在PIE里使用同一预览MID叠加实际特效，俯视、关闭运动模糊/镜头震动，捕获落地后0.35/1.2/2.5秒并执行圆边界/旧裂痕排除/近远原地/取消测试；调试相机和青色贴花不保存到游戏资产。边界测试从当前DA读取R，以R-1/R+1cm检查内外，避免调参后还测试旧499/501cm。最终结果见Progress。

## 2026-11-18 RockSmash平面结构预览（当前）

技能3的LeapImpactIndicatorMaterial改为项目材质M_TargetRockSmash。中央坑使用半径约147cm的破碎坑沿与暗色凹面；三道有宽窄变化的折线裂痕从坑沿向外连接；11块不规则岩石足迹构成外圈，带淡色内部棱线。布局生成脚本直接读取供应商蓝图的三处Decal_Crack中心和11处Decal_Center_outer中心/半宽，保持其角度、距离和疏密，构成可读的平面示意，而非精确复制随机立体石块/火星。三道裂痕方向不是等分120度，采用素材本身布局。

C++为接触型跃击选择LeapImpactIndicatorMaterial，并向MID传递ShapeOrigin、ShapeForward和PresentationScale；世界坐标转为施法局部平面后绘制，整体随方向旋转，按EffectScale.X还原视觉尺度。外圈仍读取DA.Radius=590cm作为完整伤害边界；坑、裂痕、石块之间的空白不代表免伤区域，内部细节仅预告特效布局，不改变整圆单次伤害、零消耗或落地位置。有效预览白色，无效仍跟随红色Tint并显示中心叉号。最大跃击范围圈继续使用原M_TargetCircle，不加入内部图案。

配置入口Scripts/configure_rock_smash_plan.py，通过UE新建/更新M_TargetRockSmash，仅保存该项目材质与技能3的材质引用；不改供应商素材。完整技能配置脚本在该材质存在时引用它，否则退回基础圆形。生成脚本会重建材质图并备份原资产，布局来源与备份记录Saved/RockSmashPlan/layout.json。PresentationScale由DA覆盖，WorldRadius由DA.Radius覆盖；坑大小和图案线宽在生成脚本中配置。更换蓝图布局后需重新生成。

验收入口preview_rock_smash_plan.py，在0度/90度分别捕获纯预览和叠加实际VFX的俯视截图，同时回归13个伤害边界/输入场景；青色叠图和俯视相机仅用于PIE验证。smoke_leap_rock_smash.py兼容独立材质并验证ShapeOrigin/ShapeForward。

## RockSmash 三段伤害（2026-11-18）

技能 3 的 `bLeapRockSmash` 不再执行旧的落地整圆伤害。落点、朝向仍与剑接触点及指示器一致；资源消耗保持 0。

- 落地 t=0：中心坑半径 150 cm，结算一次。
- t=0.1 至 1.1 秒：三条裂痕沿指示器六段折线逐步展开，半宽 25 cm；已展开部分在这一阶段有效，每名敌人最多受伤一次。
- t=1.1 秒：外侧岩石环（内半径 300 cm、外半径 590 cm）瞬间结算一次，对存活且实际损失生命/护盾的 Character 向外施加水平 650 cm/s、向上 600 cm/s 的速度。

每一段独立使用 DA_LeapSlam 原有 Damage 配置，经 UmbraDamage/GAS 处理护甲、暴击等；不是三段均分原伤害。处于裂痕与岩石环交叠处的敌人可能受到两段伤害；中心、裂痕和环之间空白处安全。按各结算时刻敌人中心点的位置与高度判断，保留遮挡检查。无持续岩石圈伤害。

`AUmbraRockSmashImpact` 为服务端独立地面结算 Actor，落地生成后不随技能后摇取消而消失；落地前取消不会生成。失去有效施法者则停止。施法者死亡但 Actor/ASC 仍有效时已生成的地面效果继续。原始第三方 Blueprint 仍只做表现，没有修改。

配置来源：`UUmbraSweepDefinition` 的 Leap|RockSmash 默认值 → DA_LeapSlam 覆盖。PitRadius/CrackHalfWidth/RingInner 是特效本地 cm，乘 EffectScale.X；Radius 是世界 cm。要求 XY 等比缩放。RockCrackDelay=.1、RockCrackDuration=1 对应原 BP Delay .1 + Timeline 1 秒；若改特效时序须一起调整。裂痕路径取自三块 Decal_Crack 的中心方向，并与 M_TargetRockSmash 的折线一致；这是可读的几何判定带，不是按贴图透明像素逐像素碰撞。

生成指示器：在 UE 5.8 执行 `Scripts/configure_rock_smash_plan.py`；运行时同源传入三个区域尺寸，保留坑、三裂痕及十一块岩石轮廓，新增环内边界与裂痕判定带，去掉整圆底色。

验证入口：`Umbra.Skills.RockSmashStages` 几何自动化；`Scripts/smoke_rock_smash_stages.py` 实际技能 PIE 检查阶段次数、延时、空白区、圈外、旋转、取消及径向向上击飞。脚本不保存地图或测试设置。

### 2026-11-18：简化指示器与扩大跃击距离（覆盖上节造型/距离参数）
中心坑采用半径 150 cm 的规则圆，圆边透明度 .95、内部 .13；岩石环仅保留 300/590 cm 的两条圆边（透明度 .22），环内填充 .035；三裂痕采用直矩形条（边 .25、填充 .065），移除岩石多边形、内部刻面与锯齿裂痕。其余区域透明。裂痕方向/长度仍取原特效三块 Decal_Crack，半宽仍为 25 cm；服务端同步改为相同直条，从本地 130 cm 处按原时序向外展开。中心坑、环形伤害与三段时序不变。
DA_LeapSlam 的 LeapDistance 从 450 提高至 900 cm；TargetLeapMinHeight 从 240 至 300 cm，LeapHeight 从 480 至 800 cm。高度仍按选点距离线性插值，以抛物线轨迹到达顶点；不改变原施放动画时间和 LeapDuration。允许的 LeapHeight 校验上限调整到 1000 cm。
运行 Scripts/configure_rock_smash_plan.py 会在 UE 中保存以上材质和技能配置；最新值以本节与该脚本为准，旧的初始化脚本可能覆盖手工调参。验证使用 Scripts/smoke_rock_smash_simple.py（包含近跳与 900 cm 远跳轨迹采样）。


## 2026-11-18 移除技能瞄准提示文字

普通技能与技能5飞升后瞄准均不再创建屏幕文字提示Widget，移除“左键确认 / 右键或Esc取消”及目标状态文字。地面指示器、有效/无效颜色、输入逻辑和冷却数字保持原有行为；TargetStatus仍保留供内部校验与诊断读取。
