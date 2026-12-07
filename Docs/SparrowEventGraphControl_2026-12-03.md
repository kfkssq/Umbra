> 后续状态：用户已明确要求直接接入，正式 BP_Sparrow 现已切换。下文为候选阶段记录；当前配置与已知限制见 [正式接入](SparrowGroundIntegration_2026-12-03.md)。

# Sparrow 官方驱动起停对照（2026-12-03）

本轮按用户要求保留官方 EventGraph，先验证持弓移动，再考虑收弓。正式 BP_Sparrow 的 AnimClass 尚未切换；此前收弓候选及披风候选未继续应用。

## 接入范围

新增编辑器工具 UmbraSparrowBaselineLibrary。候选 `/Game/Characters/Rogue/Review/ABP_SparrowEventGraphControl` 直接复制原包 Sparrow_AnimBlueprint，保留 AnimInstance 父类。保留全部官方节点，只有 BlueprintInitializeAnimation、BlueprintBeginPlay、AnimNotify_SaveAttack、AnimNotify_ResetCombo 的执行输出断开，防止依赖示例角色及播放示例开场；所有断开的节点仍在图中供审查。

与 Greystone 一致的是保留官方移动更新、状态机和局部适配方式，不是复制 Greystone 的动作或具体时间。速度、加速度、腾空、瞄准旋转、YawDelta、FullBody 曲线仍由原 EventGraph 计算。没有使用 UmbraOfficialBowAnimInstance，也没有第二套 C++ 变量写入。

原配 idle、Jog_Fwd_Start、JogFwdSlopeLean、Jog_Fwd_Stop、播放率、入口、同步组及过渡规则在 Control 中保持不变。未修改运动参数、布料、伤害、射击、音效、头像和展示台。

## 验证证据

- `Saved/SparrowEventGraphControl/build.log`：初版完整构建成功。
- `build-observer.log`：只读状态观察接口完整构建成功。原生诊断接口独立于动画父类，不修改运行状态。
- `source.txt` / `candidate.txt` / `EventGraph.diff`：姿态图一致、官方节点全部保留；事件图只有四条执行连接及对应反向链接差异。
- `PIE/evidence.json`：首次诊断调用失败；官方内部 getter 未向 Python 暴露。不可作为动作通过证据。
- `PIE2/evidence.json` / `continuous.gif` / `transitions_*.jpg`：修正观测方式后完成约 12 秒连续实际寻路移动，227 帧，包含长移动、短点击和反向移动。

本次启动前先进行系统级进程核实，未发现既有 UE 或构建进程；未关闭用户编辑器。受限环境首个 Build.bat 锁检查等待已取消，随后正常权限构建；没有绕过 Live Coding 锁。

## 已观察到的问题

Control 的长移动约 0.12 秒达到 500 cm/s，JogStart 持续约 1.4 秒才进入 Run。首次记录 JogStop 时速度已经为零，JogStop 仍持续约 1.4 秒。说明恢复官方事件驱动不自动解决当前项目运动节奏与原素材衔接问题；不能宣称官方基准视觉通过。

下一步严格分开：先对照原配链在 30 FPS 下三轮表现，再创建仅调整 JogStart→Run 出口的 StartExit；只有独立比较后才准备 StopExit，后者只在 StartExit 基础上调整 JogStop→Idle 出口。每次保留原动画入口、速率、EventGraph、移动与布料。时间设置是候选调试值，并非 Epic 或 Greystone 推荐值。

## 入口与回退

本轮新增 Review 资产只在专用 PIE 的临时玩家实例上切换。实际入口为 `/Game/Characters/Rogue/Maps/L_SparrowPrototype`；正式启动该地图仍使用原正式角色 ABP，不能误认为候选已经应用。

`Saved/SparrowEventGraphControl/probe.py` 与 `create_timing_case.py` 是独立无人值守会话脚本，结束时会退出它们所在的编辑器，禁止在有用户未保存工作的窗口运行。无声运行，未试听。

结束 PIE 即撤销临时 AnimClass；正式 BP、官方源 ABP、原正式 Sparrow ABP 和 Greystone ABP 按基线 hash 检查。需要移除辅助代码时关闭 UE 后仅撤销本轮两个新增 Source/UmbraEditorTools/UmbraSparrowBaselineLibrary 文件并完整重建；不重置其他修改，不直接删除或替换二进制资产。

尚未验证：完整战斗接入、按住移动输入、多种攻速、射击中断、收弓过渡、披风改善。当前只验证持弓地面移动。

## 本轮完成结果

| 独立候选 | 唯一增量 | 实录起步→跑步 | 实录停步→待机 |
|---|---|---|---|
| EventGraphControl | 四个示例事件断开，原配动作链 | 1.40–1.47 秒 | 1.45–1.50 秒 |
| StartExit | JogStart→Run 改为源时间 .60 秒触发、.20 秒混合 | .37–.39 秒 | 1.40–1.47 秒 |
| StopExit（基于 StartExit） | JogStop→Idle 改为源时间 1.70 秒触发、.20 秒混合 | .33–.40 秒 | .60–.62 秒 |

以上是采样到的状态切换间隔，不包含混合完成保证。StopExit 没改起步设置，采样和原同步组会产生差异；不能把数字一致当动作自然。全部候选保留相同 EventGraph。只读观察接口和单项过渡 authoring 均已完整构建。单项 authoring 初次因 UAnimSequenceBase 指针类型编译失败，修正后完整构建成功，见 build-timing.log。

每个 30 FPS 上限候选录制约 35 秒；原始连续帧、实际时间戳、完整 GIF 和前 12 秒局部放大 GIF 都在 `Saved/SparrowEventGraphControl/{EventGraph30,StartExit,StopExit}/`。采集阻塞导致实际帧间隔变化，GIF 使用实际时间戳，未按固定帧率加速播放。不能称为稳定 30 FPS 录制。路径脚本三轮中有一次长移动命令没有产生新起步，不能把“三轮记录完成”等同三条长路线全通过。按住输入未测试。

结果定位：起步和停步拖尾已分别收窄，仍未达到最终视觉验收。进入停步时速度已归零，位置制动与脚步收势错位仍存在；本轮刻意没有同时改制动。瞬时切换 AnimClass 时出现一次官方图 Divide_DoubleDouble 警告，需区分诊断切换的零 DeltaTime 与正常出生路径，尚未进一步处理。没有宣称 Output Log 无警告。

最终候选路径 `/Game/Characters/Rogue/Review/ABP_SparrowStopExit`。正式角色引用未改；原官方源、正式 Sparrow BP/ABP、Greystone 和模块配置哈希仍匹配批次基线。详见 `validation_summary.json`。保留下一轮单独处理制动/脚步同步的对照基础，暂不进入收弓或技能动画。
