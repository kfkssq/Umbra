# Sparrow 举弓—射击—恢复移动候选

## 后续：漏射定位与运行时修正

2026-12-04 独占编辑器复测 `Step6_ShotDiagnostic1`，开启 `umbra.Attack.Log=1`。第二次点击实际选中了同一个 BP_Enemy_Melee_01_C_5，能力连续激活 id=2–5；权威释放计时器每次都返回 `occluded`。此前将未检出箭矢主要归因为光标误选并不准确：至少该路线的漏射已证实是能力末端旧 Visibility 直线遮挡检查抑制了箭矢生成。

`UUmbraBasicAttackAbility::ResolveLogicalStrike` 的直线遮挡现只用于没有 ArrowDefinition 的直接攻击。箭矢仍通过原有 AUmbraArrow 的胶囊中心→弓口球形扫掠、逐帧连续飞行球形扫掠、WorldStatic/WorldDynamic/Pawn 碰撞处理障碍，非可攻击障碍立即销毁箭。没有关闭物理碰撞、起手视线门控或目标/范围/死亡/取消校验，没有改伤害公式、资源、攻速快照或计时器。新增发箭成功/失败与弓口碰撞日志，用于区分“没有释放”和“已释放但立刻撞到障碍”。

完整构建成功，日志 `Saved/SparrowTravelReview/ShotTransitionFix/build2.log`。`Step6_ShotFix1` 相同路线两次权威发箭、两次与目标碰撞，动作录像约 10.47 秒；第二段射后移动继续正常结束。目标 Health 仍 1000，不宣称伤害扣血通过。完整高墙夹具会阻止起手，没有绕过此保护；低障碍与取消回归另行记录。

源码回退基线在 `Saved/SparrowTravelReview/ShotTransitionFix/*.before.cpp`；应逐段撤回本次差异，不能覆盖之后其他人的修改。旧 A–E 原始证据保留。

15 FPS 上限回归 `Step6_ShotGuardsD15` 已通过，179 帧、约 13.85 秒游戏时间：第一箭命中原目标；第二箭明确碰撞 2 cm 厚的 StaticMeshActor_1 薄障碍；第三次在实际 AM_SparrowShotTransition 前摇中移动取消，权威结束记录 resolved=0、intervalCommitted=0，之后没有补发。薄障碍高度处于箭矢飞行范围，不取消原有起手视线门控。此前高墙夹具阻止起手、另外一轮弓口撞到 BP_GideonMerchant 均保留失败/诊断记录，不伪装成薄墙测试通过。

另一次移动补录在脚本发出第一条命令前角色已有速度，不能用来判断玩法输入稳定性。因此编辑器测试库新增显式 SetLabHardwareInputEnabled：仅允许本地 PIE，对该视口 FlushPressedKeys + SetIgnoreInput，仍通过原有 Enhanced Input 注入和真实游戏能力执行；结束恢复输入。它不进入游戏模块，不自动修改普通游戏或其他编辑器窗口。含 UHT 的完整构建 `build3.log` 通过。

## 正式接入（后续阶段）

移动点击隔离测试 `Step6_ShotMovingIsolated` 通过：第一下攻击点击前速度约 429.67 cm/s，原控制器完成停步、目标选择和普攻激活，两箭均命中目标。122 帧连续录像约 9.63 秒；原始游戏采样跨度 9.35 秒，GIF 按每帧 10 ms 精度取整导致时长略有差别。结束恢复物理输入。

通过 UE 将正式 `/Game/Characters/Rogue/BP_Sparrow` 接入已测试的 AUmbraTravelTurnCharacter、ABP_SparrowTravelStep6 和四个原包转身片段；MaxAcceleration 4096→1200、GroundFriction 100→6，其余移动参数保留。BP_SparrowPlayerState 的原普攻类引用改为 GA_SparrowShotTransition；正式 GameMode、地图和原 GA_SparrowBasicAttack 不改。仍使用独立的官方 ABP 副本及上一阶段已保留的 EventGraph，没有重建或删除官方图。

接入脚本 `Saved/SparrowTravelReview/integrate_shot_transition.py`；记录 `ShotTransitionFix/integration.json`。旧 BP 和 PlayerState 由 UE 复制并保存到 `/Game/Characters/Rogue/Review/RollbackShot20261204/`，兜帽网格、Mesh 变换、cloth_velocity_scale=.25、cloth_max_distance_scale=.35 接入前后逐项一致。未改头像或两套展示 Studio。

新进程正式入口回归 `Step6_ShotFormal` 通过：直接打开 `/Game/Characters/Rogue/Maps/L_SparrowPrototype`，不覆盖 GameMode 的 Pawn/PlayerState，实际生成 `/Game/Characters/Rogue/BP_Sparrow.BP_Sparrow_C`。攻击点击时速度约 380.10 cm/s，两次权威发箭及目标碰撞，正常收势与射后移动结束均停稳。121 帧完整连续录像 `Saved/SparrowTravelReview/Step6_ShotFormal/Sparrow_MoveShootMove.gif`，约 9.57 秒，中文字幕仅标记动作阶段，未剪去中间动作或改播放速度。原正式 ABP 与 Greystone 基线哈希仍一致；正式 BP/PlayerState 是本次有意修改。

`Umbra.Rogue.OffenseSnapshot` 现有自动化测试实际执行并 Success，日志 `Saved/Logs/ShotSnapshotAutomation.log`；完整构建日志 `build3.log`。没有运行完整 Umbra 测试集。正式地图训练目标仍 Health=1000，不能将碰撞或快照单测当作该目标扣血验证。全部录制 nosound，未试听。披风翻动仍在；不同攻速、网络、坡道与完整连射/穿透未在本轮验收。

如需回退引用，先关闭编辑器，再用匹配版本 UE 执行 `Saved/SparrowTravelReview/rollback_shot_transition.py`，重新接回旧父类、ABP、两项移动参数和原普攻类；该脚本保留本轮漏射修复。它是备用脚本，本轮没有执行回退，也没有直接替换二进制文件。

以下是初始候选阶段记录；当时正式 BP 尚未接入。

## 实读与配置

实际普攻是 GA_SparrowBasicAttack → AM_BasicBowOfficial → A_BasicBowOfficial。不是直接播放 Paragon 原始完整射击动画：该片段由早期 author_rogue_bow_down 从 Travel_Mode_Idle_BowDown、RMB_Drawback、Primary_Fire_Med 拼接，长 1.1 秒，释放源时间 .466667，放下弓从 .766667 开始。本轮没有重新烘焙该片段，更没有运行会清空 EventGraph 的旧作者脚本。

资产覆盖的 MovementCancelBlendOutTime 实际为 .22 秒，不能用 C++ 默认 .10 秒说明当前表现。前摇比例 .424242，仍由原能力快照和计时器驱动。Montage 播放速度由原能力对齐实际前摇，不是恒定播放时长。

独立资源位于 `/Game/Characters/Rogue/Review/`：

- AM_SparrowShotTransition：引用原 A_BasicBowOfficial。入场混合 .12 → .08 秒，出场仍 .16 秒，曲线 Cubic；BlendOutTriggerTime 从 -1 改为 0，正常播放到片段末端才淡出，避免提前淡出遮掉放下弓尾段。
- GA_SparrowShotTransition：普攻与高速普攻 Montage 改指上述候选，释放源时间仍 .466667；移动取消混合 .22 → .28 秒。混合是表现过渡，移动命令仍立即执行，不增加强制站立等待。
- BP_SparrowShotState：复制现有 PlayerState，只替换 InitialAbilities 中原普攻类，其他配置保留。

使用前一轮 BP_SparrowTravelTurn / ABP_SparrowTravelStep6 作为玩家。官方 EventGraph 保留方式与上一轮一致。弓仍握在手中放低，不是背挂或隐藏武器。

## 验证与复现

UE 5.8.2 实际加载并保存上述三项资源。脚本 `Saved/SparrowTravelReview/configure_shot_transition.py` 禁止覆盖既有候选；审计和作者结果在 `ShotTransition/audit.json`、`authoring.json`。无 C++ 变更，因此本轮未构建。

`probe_shot_transition.py` 在独立编辑器运行真实 PIE，通过 Enhanced Input 点击原场景敌人和地面，记录玩家所有箭矢、Montage 源时间、速度、位移与连续画面。只在进程内覆盖 GameMode 的玩家类与 PlayerState 类，不保存正式地图或 GameMode。环境变量 UMBRA_TRAVEL_CASE 指定全新输出目录名，例如 Step6_ShotTransitionB；末尾 Base 时使用原 PlayerState，可录制对照。

第一轮 Step6_ShotTransitionA 已录到两次真实发箭及碰撞：第一段射后保留 .42 秒收势再移动，第二段射后 .07 秒发出移动命令；两段最终速度归零，无残留转身。近景连续录像约 12.3 秒。该轮第一段是走到停稳后射击，不作为移动中点击敌人的证据。

运行时仅在该进程把既有 IgnoreCooldowns=1 临时设为 0，结束恢复；不保存项目配置，不取消无敌。目标 Health 仍 1000，碰撞不代表伤害结算通过。nosound 未试听。启动日志存在既有 Automation Condition failed 和资源警告，本轮没有运行或宣称完整 Automation 通过。

补录 B、D 没有发箭，C 第一段发箭但第二段没有发箭，均标为 failed。移动相机下的光标投影与靠近训练敌人的地面落点使点击命中不可靠；具体原因尚未完全隔离，不能断言只是脚本问题。失败录像不作为完整衔接通过。E 改为实际速度归零后点击，第一段发箭，第二段仍未检出箭矢，也标为 failed。C 还出现录制开始前的意外移动；同期有其他编辑器进程，外部输入干扰尚未排除，但不能据此认定原因。最终只交付完整通过的 A 录像，后续输入稳定性没有验收通过。

## 限制和回退

连续帧可见披风明显翻动，未修复；举弓仍依赖早期拼接片段，本轮不是新的原生装备状态机。高速攻速、释放前取消、网络与不同武器尚未验证。不能将两次箭矢称为快射或穿透技能验收。

初始候选阶段的回退是使用原 PlayerState 和 BP_Sparrow；正式接入后的回退按上方脚本/备份执行。`ShotTransition/formal_hashes.json` 是接入前检查，不能当作接入后的状态。用户或其他聊天的编辑器窗口未被控制、保存或关闭。
