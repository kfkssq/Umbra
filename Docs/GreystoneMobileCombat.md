# 战士技能1移动锁敌与攻速（2026-12-08）

本轮接续磁盘修改，覆盖 [上一轮攻速时序](GreystoneCastCadence.md) 中“持续周期最低 .34 秒”和“逐段相对计时”的描述。独立证据目录 `Saved/GreystoneMobileCombat/`。

## 实际资产与边界

- BP_UmbraPlayerState.InitialSkillSlots[0] → `/Game/Skills/Greystone/DA_BreachSlash` → UUmbraSweepAbility，Execution=Projectile；技能1是普攻替换模式。模式键1再次按下退出模式，按住不会自动创建多份施放。
- 正式动画图 `/Game/Blueprints/Player/Greystone_AnimBlueprint`；攻击蒙太奇 AM_SlashWave 继续使用原 Attack_C_Slow 片段 0～.8 秒。**攻击时专用移动动画 BS_Greystone_CastMovement、样本引用及人工参数保持原样**，未替换为游侠或新建方向动画。
- DA 未保存任何修改：ResourceCost=0、CooldownSeconds=4、移动施法速度倍率=.7、射程1500cm及伤害/分支原样。当前项目原有 `DefaultEngine.ini: umbra.Skills.IgnoreCooldowns=1` 决定全局不执行冷却；本轮脚本没有改此开关。启用冷却后仍遵守原4秒/GAS冷却减免，不能把连续攻击录像解释为强制零冷却。
- 起步/停止片段沿用当前 Greystone 官方状态机：Jog_Fwd_Start 入点 .6 秒、Jog_Fwd_Stop 入点 .72 秒；不复制 Sparrow 的步频、Stop倍率、摩擦或转向。现有参考速度500cm/s、摩擦100、制动2000和转向600°/s均保留。

## 输入、目标与取消

核心弓和符合“移动投射物普攻替换+攻速时序”的技能共享明确的 MobilePrimary 查询/取消入口；保留原 CoreBow 接口。WASD仅取消导航，保留单一 PendingAttackTarget 和当前攻击。重复同一目标点击直接返回，不重置起手、不增加队列；左键换敌先取消旧能力，保存新目标重新起手；地面点击取消当前能力和后续意图，清除锁敌并走原点击移动。

目标 Actor 通过服务器校验及 ASC 临时交接保存为弱引用。每次真正发波前重新检查存活、射程和视线，使用目标此刻位置计算权威方向；表现旋转使用角色现有转向速率渐转，不用网格朝向替代判定方向。投射物仍沿释放方向独立飞行，不继承后续目标更新。

超范围/遮挡：保留有效锁敌并等待，不导航追敌；尚未发出的当前波在释放校验处取消，恢复射程/视线后正常重新起手。投射物保留宽体扫掠、薄墙阻挡、每目标/同族去重、射程寿命限制。目标死亡/失效、玩家死亡/真实控制中断清理当前能力与后续意图；GAS ScopeLockCount 延迟结束修复保留。取消不撤回已发出的波，其既有伤害阶段仍可结算。

## 动画图增量

旧 “Umbra directional mobile cast” 分支在 LocoPose 缓存前用专用循环 BlendSpace 覆盖整段移动状态机。基线实测 Ground Locomotion 最终贡献多为0，虽然脚在运动，起停链仍被绕开。

本轮仅技能1禁用这个整段覆盖，在 Run 状态中接入**同一个现有 BS_Greystone_CastMovement**，保留原 X方向/Y=100/速度倍率来源。原 JogStart/JogStop 的片段和入口不变。仅 MobileWaveLayer 增加 Speed<3cm/s 的 Stop→Idle 出口，混合 .10 秒；原普通移动出口保留。最终分支以“原条件 OR MobileWaveLayer”选取现有骨骼分层。遮罩不改：pelvis深度4，排除两侧thigh，MeshSpaceRotationBlend=true；必须结合运行时权重判断贡献。

原220个节点GUID全部保留，最终249个节点；官方 EventGraph 更新链仍接在新增 Sequence 的原分支。保留官方图、人工节点和其他技能原有分支。AM_SlashWave只调整 BlendIn/Out=.025秒，不改源片段、槽、Notify或动作内容。

## 攻速时序与覆盖

GAS AttackSpeed 在每次激活捕获，保留 .2～10 限制；本次期间变速仅影响下一次。斩切波分支第一项的 Speed 是**飞行速度倍率**，不是攻击频率，仍保留原含义。伤害/附魔/变异继续沿现有 GAS 快照。

持续攻击三个阶段分别为 `.5 / S`、`.09375 / S`、`.78125 / S`，理论整轮 `1.375 / S`；撤掉 Y/Z 最低时长和持续准备下限。仅首次/中断后准备保留 `CastPhaseMinimumSeconds.X=.16` 秒的可读时间；自然完成后 .25 秒续接窗口内不加该下限。窗口属于能力C++配置，显式取消会清除。历史Y/Z字段为兼容保留，运行时不再限制节奏。

准备、释放与结束共享 ActivationStartTime 的绝对截止时间；迟到阶段可以同帧推进，一次施放仍最多一次 Strike。不会逐段追加一帧，也不会补发多波追赶时间。自动攻击在控制器后续帧启动，因此实测还有帧量化/调度开销；原属性10倍上限、首入准备和帧率限制须分开解释。

配置顺序：C++规则 → DA基础时序/首入X值、蒙太奇 → 显式作者脚本（仅图接线与蒙太奇混合）→ 每次GAS快照。旧 `configure_greystone_cadence.py` 会把混合改回.06，旧风格作者脚本可能改基础时序，不应批量重跑。

## 验证入口和夹具

- UE关联5.8.2；完整构建 UmbraEditor Win64 Development。新反射接口不可用 Live Coding 代替完整构建。
- `Scripts/audit_greystone_mobile.py`：只读实际配置与图导出。`Scripts/configure_greystone_mobile.py`：局部作者脚本，勿对用户未保存会话运行，结束会退出其自身编辑器。
- 设置 `UMBRA_WAVE_TAKE` 为新目录、`UMBRA_WAVE_CASES` 为逗号分隔用例，关联 UnrealEditor.exe 执行 `-ExecutePythonScript="<项目>/Scripts/smoke_greystone_mobile.py" -unattended -nosound`。脚本默认 move1/move8；全矩阵见脚本 allcases。
- 输入是 Enhanced Input 鼠标/移动注入，模式选择调用现有处理器，**不是物理键鼠**。PrepareSkillTest仅在PIE冻结靶AI/移动、血量10000、资源100、回复/暴击0；另调整攻速、位置及变异。火冷反应测试未能对玩家造成真实眩晕；另以 State.Stunned 标签注入验证取消边界，死亡用GAS伤害路径；这些测试夹具不保存正式资产，不加无敌、不改成本或冷却。
- `Scripts/verify_greystone_mobile.py Saved/GreystoneMobileCombat/<Take> --gif`（Pillow）：核对释放、GAS接触提交、去重、取消与姿态流，按原始时间戳编码每组完整原速GIF。WaveContact.applied 是GAS接触调用结果，不能把护盾全吸收或原日志的二次去重 `Impact damage=0` 误判为漏发。

## 本轮结果

本轮完整构建成功（build-stop-final.log），Umbra.Skills 自动化 15/15 成功（automation.log）。BeforeGraph 两组记录新输入/攻速代码配旧动画图，不是未改任何代码的完整基线。

实际 Release 时间戳相邻间隔中位数（秒），不是公式预测：

| GAS攻速 | 站定 Acceptance | 移动 Acceptance | 最终图移动 FinalStop |
|---|---:|---:|---:|
| 1 | 1.4122 | 1.3927 | 1.3994 |
| 2 | .7232 | .7182 | 未重测 |
| 4 | .3935 | .3922 | 未重测 |
| 8 | .2214 | .2199 | .2233 |
| 8，15FPS | .3109（FinalStop） | 未测 | 未测 |

所有逐次目标、释放、GAS接触提交时间和间隔见各 Take 的 audit.json；取消、属性、最终姿态、组件空间左右脚与帧时间见 evidence.json。15FPS 高频受调度/帧量化影响，未达到理论 .171875 秒周期，不能宣称性能与帧率无关。未实施每帧补发追赶。

FinalStop：普通/8倍连续移动攻击 Ground Locomotion 与 LayeredBoneBlend 实测权重均为1；腿骨遮罩0、spine03为1。左脚组件空间 XYZ 运动跨度分别约122/109/52cm及124/112/51cm。WASD松开后速度归零至 Idle 状态不超过 .028秒，Idle样本最大速度0；出口仍使用 .10秒姿态混合。原 JogStart节点保留，但最终这两次记录未采到活跃 JogStart，不能声称完整起步链已逐帧验收。

FinalStop 的8倍释放前取消0波，释放后取消1波且之后不再释放；目标死亡组真实HP降至0（t=53.7702），随后无释放，不是高攻速失效。每组收尾投射物0。BoundaryFollowup 三波变异8次释放共24波，未发现同投射物对同目标重复提交；玩家死亡和眩晕标签注入均停攻。Acceptance含站定/前后侧移/起停、重复目标、换目标、地面取消、近距离/范围往返、遮挡/移除、移动靶、施放中变速和模式切换；数据与原始连续帧保留，不能将夹具注入称为真实键鼠。

连续原速GIF：Saved/GreystoneMobileCombat/FinalStop/move1.gif、move8.gif、fast_cancel_before.gif、fast_cancel_after.gif、lowfps.gif、target_death.gif。覆盖完整起手→移动攻击→起停→地面取消恢复移动，帧时长按原始游戏时间编码；nosound未试听。其他用例原始连续帧与时间戳可用 verify 脚本编码。

失败与未验收：Acceptance原第21项因 UpgradeBranch 返回void被误当bool终止，已修复脚本并在 BoundaryFollowup 重跑；火冷反应路径当前针对敌人，未产生玩家真实眩晕，不能用其结果宣称真实控制来源通过。标签注入只验证状态取消边界。原目标死亡夹具HP=1仍受既有防护层保护，初次未击杀，FinalStop已实际击杀。取消后普通移动沿用原Stop出口，实测回Idle约1.28～1.85秒，存在停步拖延；未擅改普通移动。物理键鼠、真实玩家控制来源、低帧率移动、多人、打包和音效试听未验证。最终Stop增量后仅重测上述6组，2/4倍和其他边界属于此前图版本结果。

保护资产哈希复查见 protected-final.json：专用移动BlendSpace、技能DA、Sparrow相关受保护文件保持不变。git diff --check发现的两个文档EOF空行位于本轮未修改文件，不清理他人内容。

## 局部回退

UE中保留 `/Game/Skills/Greystone/RollbackMobile20261207/` 下的正式图和蒙太奇副本。仅对照 graph.diff 撤回新增 MobileWave 分支、Run接线和旧覆盖条件，恢复蒙太奇混合至.06；不要整份覆盖后续人工工作。专用移动BlendSpace和DA未变，无需恢复。代码按 Saved/GreystoneMobileCombat/Baseline 对照本轮局部差异撤回；反射变化先安全关闭编辑器后完整构建。不要 reset/clean、从HEAD恢复整个文件或直接替换uasset。
