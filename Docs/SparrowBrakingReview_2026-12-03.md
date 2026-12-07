> 后续状态：用户已明确要求直接接入，正式 BP_Sparrow 现已切换。下文为候选阶段记录；当前配置与已知限制见 [正式接入](SparrowGroundIntegration_2026-12-03.md)。

# Sparrow 持弓制动对照（2026-12-03）

本轮接续保留官方 EventGraph 的 StopExit 候选，只处理位移与停步收势配合，不调整动画、最高速度、加速度、减速度或披风。正式角色及 Greystone 的资产默认值未改变。

## 实读与原因

编辑器读取 `/Game/Characters/Rogue/BP_Sparrow` 与 `/Game/Blueprints/Player/BP_UmbraPlayerCharacter`：两者 MaxAcceleration=4096、GroundFriction=100、UseSeparateBrakingFriction=false、BrakingFriction=0、BrakingFrictionFactor=2、BrakingDecelerationWalking=2000、MaxWalkSpeed=500。不能说 Sparrow 的移动参数与 Greystone 不同。

普通地面点击到点只 CancelAutoMove，不调用 StopMovementImmediately；长按松开 ResetPrimaryActionState 后不再输入。战斗强制停止属于另一条链，本轮保留。UE 5.8 CharacterMovementComponent.cpp 的 CalcVelocity 选择行走摩擦或独立制动摩擦，ApplyVelocityBraking 再乘摩擦因子；因此原配置会用很强的行走摩擦制动。

## 单项试验与低帧率反证

Baseline 与 Separate 都临时使用 `/Game/Characters/Rogue/Review/ABP_SparrowStopExit`。Separate 唯一移动差异是 UseSeparateBrakingFriction=true，仍使用原有零独立摩擦和 2000 减速度。在普通录制中，基准 JogStop 样本速度均已归零，Separate 记录到约 348→196→44→0，动画收势与位移减速重叠。

Separate 的 450 cm、90 cm、反向 450 cm、急停重启 350 cm 路线最终误差约 3–6 cm。15 FPS 上限复测却在短点按、急停重启越过目标约 19 cm、22 cm，因此拒绝把“仅独立制动摩擦”直接应用。Separate15 记录点击注入的按下至释放约 .077 秒，小于现有 .25 秒长按门槛。

基准首次短点按出现卡帧与大位移，不能用它宣称短点按对照通过；后续记录具体按下/释放时间。FPS 是上限，截图采集导致实际间隔变化，不宣称稳定输出帧率。GIF 按实际采样时间展示。

## 下一项独立修正

`AUmbraPlayerController::bUsePredictiveAutoMoveBraking` 默认 false，只有测试实例打开。启用且最后一段地面点击路径、没有待拾取/交互/攻击目标、地面移动且独立制动摩擦为零时，用下一输入步预测距离加减速距离判断何时停止输入。减速度和移动速度读取现有 CharacterMovementComponent，不增加第二套移动速度来源。

预测仅用于停止输入，仍由 UE 移动组件减速；不直接修改速度、不传送、不改伤害，不改变点按/长按门槛。拐角和交互接近沿用原规则。预测步长最多 .1 秒，严重卡顿、碰撞、坡面及高速增益另需验证。正式控制器未启用，Greystone 不受此默认关闭分支影响。

配置优先级：C++ 默认 false → 控制器 BP 默认 → 本轮 PIE 临时实例 true。候选 CharacterMovement 的独立制动开关通过未保存的 CDO 在 PIE 创建前设置；结束测试并退出独立会话后撤销，未保存到 BP_Sparrow。

## 证据、入口与回退

`Saved/SparrowBrakingReview` 保存默认值实读、baseline hashes、各路线 evidence.json、连续帧/GIF、comparison.json 和完整构建日志。完整构建已成功，存在已有弃用警告；瞬时切换动画类仍出现一次官方图零 DeltaTime 除法警告，不称日志无警告。

`probe.py` 是专用无人值守 UE 会话脚本，会载入 L_SparrowPrototype、临时启用候选、运行真实输入测试后退出该会话；禁止在用户有未保存工作的窗口执行。环境变量 UMBRA_BRAKE_CASE 选择 Baseline、Separate、Separate15、Predict15。使用已核实的 UE_5.8，-ExecutePythonScript 指向此脚本。全部运行 nosound，无试听。

回退：测试实例退出即恢复正式资产行为，预测开关默认为关闭。若撤销新增源码，只应用交付包的反向差异，关闭 UE 后完整构建；不要覆盖整份控制器文件或丢弃其他已有修改。`before/` 保存本轮改动前的磁盘文本，仅用于差异审查。旧 create_review.py 已显式阻止执行，避免生成缺少到点预测的旧候选。

## 最终复测结果与保留问题

完整反射构建成功，见 build-predictive.log。Predict15 首次在长移动、短点按、反向移动通过到点范围检查，但约 .08 秒墙钟间隔的快速重启异常提前停在距目标约 223 cm，不能称该轮通过。该异常未被丢弃。

PredictRetry15 改用游戏时间安排阶段，并保证释放跨越两个输入帧（设置 .15 秒），游戏代码与上一轮完全相同。四条路线最终误差分别 13.15、54.42、43.20、19.30 cm，均未越过目标，均在原 60 cm 到点范围；四条路线最终速度均为零，记录 14 个速度非零的 JogStop 样本。短点击 90 cm 仅移动约 35.6 cm，因为原到点范围保留为 60 cm，并非精确到鼠标坐标。连续帧与 GIF 在 PredictRetry15 子目录。

状态：候选改善了已观察的瞬停与常规低帧率到点问题，尚不作为完整正式验收。快速重启首次异常究竟来自测试输入跨帧或其他输入命中路径，未完全证明；不能因为重跑通过就宣称修复了所有极短间隔输入。保留进一步实机输入验收。未测试高速移速增益、超过 .1 秒的严重卡顿、墙边/坡面和交互接近的实机回归；新分支显式排除交互与战斗，但静态排除不等于实机验证。

本轮没有创建新 uasset，没有切换正式角色，也没有保存未保存窗口。当前正式行为保持原状；默认关闭的新控制器字段仅在专用测试中启用。未继续接收弓、披风或技能。所有原有基线二进制 SHA256 均一致。
