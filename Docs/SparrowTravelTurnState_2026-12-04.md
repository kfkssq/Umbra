# Sparrow 低速转身状态候选

独立候选 `/Game/Characters/Rogue/Review/BP_SparrowTravelTurn`，父类 `AUmbraTravelTurnCharacter`，由上一轮 BP_SparrowTravelMotion 通过 UE 复制、重新设父类并保存。正式 BP_Sparrow、正式持弓 ABP、Greystone 不接入此类。

## 实现与配置

新增角色侧转身状态，姿态复用原 ABP 的 Montage 通路。ABP_SparrowTravelStep6、官方 EventGraph、地面状态机均未修改。原图的 `IsAccelerating AND NOT FullBody` 为 false 时选择完整 Slot 缓存姿态；本实现转身时消费本帧移动输入，使运动组件加速度归零，因此整个身体使用转身 Montage。不能仅凭 UpperBody 这个 Slot 名称推断分层行为。

仅此候选子类在 BeginPlay 调整自身 Tick 与 CharacterMovement 的先后关系：先运行父类能力输入，再检查当前帧真实移动输入，最后由 CharacterMovement 处理剩余输入。跟随控制器 Tick，键盘、点按路径、按住输入均经现有 PendingMovementInputVector，不增加命令队列。转身期间原有独立制动处理低速余速，不强行瞬停速度。

|参数|原生默认/候选值|来源与范围|
|---|---|---|
|bEnableTravelTurn|默认 false；候选 true|候选 Blueprint 默认值|
|TurnEntryMaxSpeed|120 cm/s|原生默认 → Blueprint 可覆盖|
|TurnEntryAngle|75°|同上|
|TravelTurnYawRate|360°/s|同上；无效值退出并交还普通移动|
|TurnLeft90/Right90/Left180/Right180|官方 TravelMode 四条动画|Blueprint 资源引用|
|MaxAcceleration/GroundFriction|1200 / 6|继承上一轮候选|

当前仅 Standalone 启用。低速且输入偏角足够大时选择对应左右/90/180 动作，用其单调 DistanceCurve 反查剩余角度对应的源时间，动态 Montage 暂停自主计时，由相位匹配推进。角色以配置转速旋转，同帧更新 Montage 时间；偏角 ≤5° 后退出，放行当帧真实输入起步。约 90°/180° 转身会增加 .25/.5 秒左右的站定转身时间，需要实际手感验收，不宣称没有输入延迟代价。

只接受起点约 −90/−180、终点约 0 的曲线；避免误配 Sprint Pivot 的位移曲线。原始曲线/源帧在 Saved/SparrowTravelReview/TurnSources。正式动画素材未改，未引入新的插件或重写动画 EventGraph。

松开立即取消；目标方向改变超过 35° 时，仅替换自己的转身 Montage，按新输入重新选择；没有输入缓存或转完后自动重放旧指令。只停止自己持有的 Montage，不停止技能/受击新启动的 Montage，也不恢复由战斗拥有的朝向开关。离地、死亡、攻击、移动施法、护盾/专注施法、剑风暴、受击、眩晕、冻结均退出；其他 Montage 抢占也退出。

## 实际验证

### 后续真实普攻、闪避与连续改点

`Step6_TurnCombatB` 已完成真实玩家输入验证，185 帧、约 14.34 秒游戏时间（GIF 量化帧时长约 14.76 秒），正常退出。本轮没有修改运行时 C++、Blueprint 或技能资产，无需重新构建。

- 在点击地面开始自动移动且转身状态仍为 true 时，把鼠标移向原场景敌人，按下真实 PrimaryAction/PrimaryAttackAction 映射；未使用 StartAudioTestAttack 直接激活。下个采样转身已退出，实际播放 `/Game/Skills/Rogue/AM_BasicBowOfficial`，生成归属于玩家的箭矢。日志记录两次箭矢发射并碰撞同一目标；这是普攻流程，不能把箭矢日志中的旧资源 skill=RapidFire 名称当成连射技能已验收。
- 目标 BP_Enemy_Melee_01_C_5 的 Health 从 1000 到 1000，未验证结算伤害；碰撞不等于实际扣血，本轮不修改伤害链，也不宣称完整战斗通过。
- 通过正常移动点击结束自动攻击，再开始转身，用现有第 7 索引技能输入触发闪避。实际闪避位移约 500 cm，配置时长 .32 秒，读取到的表现 Montage 为 `/Game/Characters/Rogue/Animation/AM_SparrowEvade`。转身退出，闪避后速度归零，再等一秒无输入未续跑旧目标。
- 随后短距离点击正常停稳，四次 .25 秒间隔改点后停在最后目标约 18.38 cm 范围内，没有残留转身或续跑。

冷却说明：第一轮 Step6_TurnCombat 在前置检查处终止，因为 Config/DefaultEngine.ini 当前已有 `umbra.Skills.IgnoreCooldowns=1`。第二轮只在独立测试进程将其临时设为 0，启用真实冷却检查，完成后恢复为 1；日志两次赋值可核对。项目配置未保存或改写。当前 DA_BlinkDash 的 CooldownSeconds 原本为 0，原样保留，因此不能声称验证了非零闪避冷却拒绝。没有取消无敌、重置资源或给予测试伤害。

证据：`Saved/SparrowTravelReview/turn-combat-results.json`、`Step6_TurnCombatB/evidence.json`、`turn_combat_b.log`；完整近景录像 `Step6_TurnCombatB/detail_first_cycle.gif`。正式 BP、正式 ABP 和 Greystone 哈希未变；另一个聊天的敌人预览进程未被控制。

此轮只确认动作抢占与输入生命周期，射击前后收放弓的细致视觉、箭矢结算、披风和音效仍需独立处理。nosound 未试听，不将断言通过称为整体视觉通过。

- 完整 UmbraEditor Win64 Development 构建通过；最终日志 `Saved/SparrowTravelReview/turn-state-build4.log`。
- 新保存候选作为实际玩家 Pawn 跑同一路线，正常退出。`Step6_TurnState/evidence.json` 记录 157 帧；25 个转身采样均为零速度。快速反向时剩余角度 −164→0，曲线源时间约 .32→1.00，随后进入 JogStart，速度依次约 93、186、279。
- 连续录像 `Step6_TurnState/detail_first_cycle.gif` 约 12.5 秒，转身时标出 TURN 与曲线相位。原地踏步、身体转向及随后的迈步需按连续帧评审，不能只凭状态或零速度宣称视觉完美。
- `Step6_TurnCancel15` 在 15 FPS 上限下完成转身中松开、改目标、State.Stunned/Attacking/Dead 的标签中断；所有断言通过且正常退出。采样帧率受截图开销影响，15 FPS 是上限。
- 最终九种状态保护回归 `Step6_TurnGuards15/evidence.json` 已完成：242 帧、18.66 秒游戏时间，松开/改目标及九种标签断言全部通过，正常退出。汇总 `turn-state-results.json`；正式 Sparrow、正式 ABP、Greystone 哈希未变。

标签注入是隔离测试夹具，用于验证转身退出，不等同于真实攻击、闪避、施法、死亡全流程。未取消冷却、无敌或重算伤害。本轮未试听（nosound）。

## 限制与回退

仍需验证：实际技能/闪避抢占、不同攻速/移动速度、坡道、多玩家/网络、用户手感和整个角色动作视觉。联网模式明确禁用该原型状态，未声称复制支持。披风翻动、既有初始化零除警告未修复。移动中高速 180° Pivot 不在本轮范围。

候选源类默认关闭，正式角色仍使用原生 AUmbraPlayerCharacter。回退时使用原 BP_Sparrow 或上一轮 BP_SparrowTravelMotion；不要直接删除被新 Review BP 引用的 C++ 类。若需撤回源码，先在 UE 内把候选重新设为原父类或解除资源引用，再关闭编辑器完整构建。未提交、推送或删除旧候选。
