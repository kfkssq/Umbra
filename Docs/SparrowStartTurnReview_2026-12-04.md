# Sparrow 低弓起步与转向对照

## 后续：真实候选 Pawn 验证及官方转身素材审计

独立 UE 进程中，只在内存把 Sparrow GameMode 的默认 Pawn 指向已保存 BP_SparrowTravelMotion。实际生成的玩家类经断言确认；不再临时覆盖玩家 AnimClass、加速度或摩擦。候选完成同一路线 PIE、160 帧约 12.5 秒连续记录并正常退出，结果见 `Saved/SparrowTravelReview/saved_pawn_verification.json`，录像在 `Step6_SavedPawnTurn/detail_first_cycle.gif`。此前“保存 BP 尚未实际作为 Pawn 验证”的限制已解除。用户原有普通 UE 窗口未被操作，正式资产哈希未变。

直接读取速度向量后，快速重启起步中的运动/身体朝向差仍记录为约 134°（速度 92）、88°（184）、43°（274），然后对齐。不是只看相邻位置推算。**低速反向问题仍未修复**，不能只给动画加方向门槛而允许角色继续滑行。

新导出的真实图在 `Step6_SavedPawnTurn/OfficialSparrow.txt`、`ProjectGreystone.txt`。两者地面链均没有低速转身/Pivot 状态，进入起步主要由加速条件决定。项目 Greystone 的起步条件另含 Speed>0，另有 Speed>50 的 Idle→Run 捷径，并将起步播放率接到项目 LocomotionAnimationPlayRate；不能把它描述成已经实现了“转身完成再起步”。Sparrow 与 Greystone 保留各自官方姿态图，不能机械复制阈值代替动画相位验证。

通过临时兜帽预览实际读取并逐帧渲染五个原包素材，证据在 `TurnSources/frames`、render.json、curves.json；无资源写入：

|素材|总时长|DistanceCurve 首次变化到归零时间|曲线范围|
|---|---:|---:|---:|
|Turn_Left_90_TravelMode|1.80 s|.133–.600 s|−90→0|
|Turn_Right_90_TravelMode|2.502 s|.068–.868 s|−90→0|
|Turn_Left_180_TravelMode|1.70 s|.200–1.000 s|−180→0|
|Turn_Right_180_TravelMode|1.80 s|.433–1.233 s|−180→0|
|Sprint_Fwd_Pivot180|2.10 s|非同一语义|约 −556.6→669.6|

四个 TravelMode 素材非 additive、RootMotion=false，实际采样根骨朝向不变，身体有踏步；角度曲线在本次导出中单调递增。将前四者的 DistanceCurve 理解为剩余转角是根据端值/动作的推断，尚未证明原 Paragon 运行时具体接法；Pivot 的位移曲线不能当角度。左右有效区间不同，不能用统一固定时长或只播放整段后瞬间旋转 Actor。左侧素材还带 DissolveAmount 常量曲线，接入时必须审核曲线传播，不能顺便改材质。

后续实现边界：只增加低速转身状态，使用真实移动意图与身体偏角选择左右/90/180，协调角色旋转、位移和曲线相位；对松开、目标改变、射击/闪避/控制/死亡有明确退出，不缓存旧目标自动起步。保持原 EventGraph，只追加必要项目输入。UE 自带 AnimationLocomotionLibrary 提供按曲线匹配 SequenceEvaluator 的接口，但本项目未显式启用，插件默认关闭，不能声称已可用。具体接入仍需候选实现和 PIE，而非本轮审计已完成修复。

当前用户普通编辑器窗口仍在运行，未进行需要关闭编辑器的反射/模块改动或构建。本轮完成了真实候选 Pawn 验证和转身数据审计，尚未添加/验证新的转身状态。初始化零除警告仍出现；本轮验证与源素材预览均正常退出，不等于前轮退出崩溃根因已修复。

本轮沿用 ABP_SparrowTravelStep6，完全不修改 EventGraph、动画时序、披风或共享 C++。通过真实输入的同一路线逐项对照实例参数，最终通过 UE 5.8 保存独立 `/Game/Characters/Rogue/Review/BP_SparrowTravelMotion`。正式 BP_Sparrow 及正式持弓 ABP 未切换。

## 原因与改动

官方 Sprint_Fwd_Start 源动画的脚在 .25–.30 秒基本不动，.35 秒开始后移，.40 秒支撑脚后移约 62–67 cm/s。现有起步入口 .25 秒，而角色加速度 4096、最高速度 500，使角色约 .12 秒达到最高速度。原对照在源时间 .41 秒已经跑到 500，脚步尚未跟上位移。

先只把实例 MaxAcceleration 调到 1200：源时间 .40 秒时速度约 185、.56 秒约 371、.64 秒约 465。它减轻起步时提前位移，但没有解决反向滑移。两角色当前正式 CDO 的 MaxAcceleration=4096、GroundFriction=100 相同；相同移动参数不代表不同动画的脚部相位相同。

再独立调整 GroundFriction。原值 100 使速度方向迅速翻转，身体仍受 600°/s 转向限制。测试 3 时反向会减速，但 90° 转弯拖尾过长，弃用。测试 6 时保留反向减速，90° 跟手性更接近原值，因此保存为下一轮候选。

候选配置：ABP_SparrowTravelStep6、MaxAcceleration=1200 cm/s²、GroundFriction=6。保留 MaxWalkSpeed=500、RotationRate.Yaw=600、独立制动摩擦=true、BrakingFriction=0、BrakingDecelerationWalking=2000 及角色到点预测；兜帽网格、布料参数不变。GroundFriction 本轮用于行进中的方向调整，松开后的制动继续走既有独立配置。

## 同路线记录

连续路线：按住起步 → 90° → 180° → 松开 → 短距离点击 → 停步中快速反向重启 → 停止。保持既有点按/长按语义，未缩短长按阈值。每轮约 12.5 秒，30 FPS 上限；实际采集约 13 Hz，不宣称稳定 30 FPS。

|记录目录（均在 Saved/SparrowTravelReview）|加速度|地面摩擦|180° 阶段最大采样朝向差|高速倒滑采样位移|
|---|---:|---:|---:|---:|
|Step6_TurnBase|4096|100|153.7°|44.4 cm|
|Step6_TurnAccel1200|1200|100|133.7°|38.6 cm|
|Step6_TurnAccel1200Friction3|1200|3|72.4°|0|
|Step6_TurnAccel1200Friction6|1200|6|85.8°|0|

测量定义：由相邻采样世界位置估计运动方向，与当前采样角色朝向比较；高速倒滑筛选为速度 >250 cm/s 且朝向差 >90°。不是瞬时速度精确测量，采样相位会影响数值，不能据此证明完全无滑步。摩擦 6 的 90° 最大采样差约 28.2°，摩擦 3 约 47.9°。快速重启仍存在低速朝向差，未称完全自然。

每轮 evidence.json、原始帧和 continuous.gif 保留。最新近景连续录像为 `Saved/SparrowTravelReview/Step6_TurnAccel1200Friction6/detail_first_cycle.gif`，约 12.5 秒；分析脚本 analyze_turn.py 与 turn-results.json 可复核。四轮 PIE 均完成记录并正常退出。

## 保存与验证边界

save_motion_candidate.py 只通过 UE 复制正式 BP 到 Review 目录，再写以上三个差异（AnimClass、MaxAcceleration、GroundFriction）。motion_candidate.json 记录保存结果。verify_motion_candidate.py 在新进程重读默认值；实际路线测试使用正式 Pawn 的等值临时参数，没有把新保存的 Review BP 当作 Pawn 另跑一轮，不混称验证。

本轮无 C++ 改动，无需重新构建。未测不同速度/坡道、射击、闪避、死亡和控制打断；未试听。候选尚未推广，正式资源及 Greystone 的哈希保持基线。回退：继续使用未变的正式 BP_Sparrow；Review 候选未接入正式地图或默认 Pawn，无需删除资产。

## 未解决问题

- 披风反向翻动仍明显，未改布料。
- 初始化切换 AnimClass 的零除警告仍存在。导出图中 K2Node_CallFunction_1190 用 DeltaTimeX 作除数，是需要进一步验证的来源；仅凭静态连线未证明最终根因。本轮未修改官方节点。
- 前轮退出崩溃调用栈含 python311.dll / PythonScriptPlugin，出现在编辑器退出阶段；本轮四轮正常退出不等于已修复根因。
- 候选减小了已测错位，但起步/快速反向的低速脚步与动作自然度仍需连续视觉验收，不凭数值直接推广。
