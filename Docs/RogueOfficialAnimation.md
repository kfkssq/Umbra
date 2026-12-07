# Sparrow 官方 ABP 接入与验收（2026-12-01）

> 本文记录的 V2 视觉效果已被用户否决，下面的行为检查不是视觉验收。当前已从官方基线重新逐项适配，正式引用改为ABP_SparrowLocomotion；最新实现、对照及限制见 [RogueOfficialBaseline](RogueOfficialBaseline.md)。不要重跑本文旧作者脚本覆盖当前接线。

## 当前接线

`BP_Sparrow.Mesh.AnimClass` 已通过 UE 5.8.2 保存为 `/Game/Characters/Rogue/ABP_SparrowOfficial`。该资产由原包 `Sparrow_AnimBlueprint` 复制、重设父类为 `UUmbraOfficialBowAnimInstance` 后定向配置；不是旧的双动画自建图改名。原包资产没有修改。参考 Greystone 实际图，保留官方地面状态机 Idle/JogStart/Run/JogStop、可中断过渡、Jog 同步组、缓存姿态、真实 LayeredBoneBlend、全身切换、LegIK。原第三人称角色 Cast/绑定 EventGraph 移除，由 native adapter 提供速度、加速度、落地、转向等事实；保留项目中央落脚音频。

源与图审计：`Saved/RogueAnimationAudit_2026-12-01`；最终实际读取图：`Saved/RogueOfficialV2/OfficialAdapted.txt`。方案历史见 [RogueAnimationReview](RogueAnimationReview.md)。官方结构存在不等于脚锁、支撑脚同步或所有技能已验收。

## 动作与配置

- 收弓仍指手持弓放低。Idle 使用原包 Travel_Mode_Idle_BowDown；Run 用项目 BS_BowDownLean，三个 Jog 倾斜样本替换为原包对应 Sprint 样本，实际转向角速度驱动 Lean。原包起停在兜帽模型上逐帧预览后，Start 取 Sprint_Fwd_Start 的 0–.45s 编成 .30s；Stop 取 Sprint_Fwd_Stop 的 .35–1.10s 编成 .45s。派生轨道固定 root，不改变游戏位移。
- 起停非循环；完成过渡 .10s，回 Idle .14s。进入/退出移动意图时记录 `StartStopPlayRate=MaxWalkSpeed/TransitionReferenceSpeed`（参考500，限制 .6–1.8），不随停车速度降至零。循环单独按实际速度/775cm/s 播放；新图没有旧 Idle/Run 混合，因此取消旧低速混合补偿。没有更改角色500cm/s移动速度、4096加速度或制动参数。
- 普攻使用新 `A_BasicBowOfficial` / `AM_BasicBowOfficial`；举弓 .10s，接实际 Drawback 前 .60s，至 .40s 完成拉弦，.40–.433s接释放，.4667s离弦，.7667–1.1s放弓。仍是项目内派生编排，不能称为原包原生完整动作。去掉旧版将1.8s压到.25s的处理。
- 基础射击进入真实上身骨骼分层，下肢继续地面起停；其他蒙太奇保留全身路径。GA原有施放快照、前摇/攻速、取消、伤害和实体箭权威不改。脚部IK保留官方节点，尚无新地面射线脚锁。
- `BP_Sparrow.PrimaryAttackTurnDuration=.14s`，在既有前摇的一半以内完成平滑朝向接管；默认0保留其他角色原行为，结束/取消清除。不是新增攻击延迟。
- 配置顺序：C++ 默认 → BP/GA 默认 → 显式执行 `Scripts/configure_rogue_official_animation.py`。该脚本会覆盖以上动画引用/时序、图节点、播放率及 Rogue 转向参数；手调时不要无意重新运行。头像、Studio、技能树美术不在该脚本范围。

## 官方披风读取结果

实际读取 `SparrowPlayerCharacter`：ClothVelocityScale=1、ClothMaxDistanceScale=1、TeleportRotationThreshold=0、TeleportDistanceThreshold=300、ResetAfterTeleport=true、布料模拟开启；已读角色/ABP中没有发现单独的风摆修正逻辑。Rogue皮肤实际ClothingAsset的Chaos配置存在点式风模型和约束。不能由此声称官方已经解决当前 topdown 突转问题。

本批保留当前 Rogue .25/.35/60度/Reset=true 的组件配置，未重写原包布料约束、碰撞或禁用模拟。真实连续帧仍能看到急转时较大横摆；应单独做约束/碰撞及转向对照，不能以减小摆幅冒充彻底解决。证据 `official_cloth.json`、`OfficialCharacter.txt`、`OfficialRogueCloth.t3d`。

## 已验证与限制

完整 UmbraEditor Development 构建成功：`Saved/RogueOfficialV2/Build.log`、`BuildAdapter.log`。首轮 PIE 发现旧蓝图数值类型适配遗漏导致未进入 Run，失败证据保留 `FirstPIEFailure.json`；修正支持 float/double 后重跑。

最终默认实录 `Gameplay/evidence.json`：239帧、约11.9秒，全部实际视口抓帧。真实装备/EnhancedInput点击，未改生命、无敌、攻速或冷却；检查通过：地面移动、实体箭、释放前移动取消无新箭、释放后恢复移动、四个地面状态、反向和75cm短距离起停。每帧检查无错误方向范围技能Actor。已逐段查看移动、射击、取消、反向的连续取样帧。GIF `RogueOfficialRealtime.gif` 按累计时间边界编码，总11.94s，不能按单帧截断加速。

30FPS同一行为测试通过，172帧，证据 `Gameplay30/evidence.json`；15FPS同一路径184帧、12.27秒通过，证据 `Gameplay15/evidence.json`。额外900cm路径15FPS测试在 await_cancel_after 等待蒙太奇时超时；其原因未定位，可能与目标点击/视野有关，保留 `Long15Failure.json/.log`，不计入通过结果。默认及15FPS进程退出0；配置和30FPS运行在日志写完正常退出后返回 -1073741819，原因未定位，不能称编辑器全程无异常。无声音运行，未试听。当前证据不覆盖死亡/控制/闪避、高低攻速、多人/Cook、坡地台阶、薄墙、移动靶、多目标和连射/穿透新动作；箭碰撞不等同于完整伤害数字验收。没有启用独立Pivot/Turn动作分支，也没有声称支撑脚相位精修完成。

## 用户验收与回退

打开 `/Game/Characters/Rogue/Maps/L_SparrowPrototype`，PIE，正常装备起始弓。点击地面观察起跑和到点收势；点敌人看举弓离弦，再点地面；分别在离弦前后取消，最后试短点按和反向。该图为当前实际录制入口。

回退只通过 UE 把 BP_Sparrow 的 AnimClass 切回 ABP_RogueBowDown、PrimaryAttackTurnDuration恢复0；GA_SparrowBasicAttack两套蒙太奇列表恢复AM_BasicBowDown，并将VisualStrike override键恢复对应旧蒙太奇（值28/60）。其他周期/前摇保持本批之前设置。不要运行更早的整套作者脚本回退，避免覆写并行校准。新资产可保留未引用；不替换二进制、不reset/clean。代码如需回退只撤销本批hunk，保留其他修改，关闭编辑器完整构建。
