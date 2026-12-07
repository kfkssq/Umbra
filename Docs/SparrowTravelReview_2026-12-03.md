# Sparrow 放低弓移动候选（2026-12-03）

本轮沿用 Greystone 的增量方式：保留官方 EventGraph、地面状态机及项目既有位移规则，先替换姿态源，再独立校准循环与停步。正式 BP_Sparrow 仍使用已接入的持弓 ABP_SparrowGroundOfficial。本轮 Review 候选不会自动覆盖正式角色。

## 实际读取的官方素材

来源是项目现有 Epic Paragon Sparrow 包，无新增下载。源根 `/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/`。通过 UE 5.8.2 读取并逐帧渲染兜帽网格，不以文件名推定动作适用性：

|用途|素材|长度|
|---|---|---|
|待机|Travel_Mode_Idle_BowDown|9.1667 秒|
|起步|Sprint_Fwd_Start|2.2 秒|
|循环|Sprint_Fwd|2.1 秒|
|停步|Sprint_Fwd_Stop|4.3333 秒|

这些素材是**弓放低、仍握在手中**，不是把弓背到背部。Run 使用原包 `Blendspaces/SprintFwdSlopeLean`，9 个采样保留左右倾斜、上下坡方向。轴字段尚未完整导出，不把采样位置等同于轴配置验证。

源动画图、骨骼位置和 BlendSpace 样本：`Saved/SparrowTravelReview/Source/`。帧序列是源动画预览，不算游戏连续动作验收。

## 分批候选与已发现的问题

候选目录 `/Game/Characters/Rogue/Review/`，名称前缀 `ABP_SparrowTravel`。

1. Step1：只替换 Idle 为低弓待机。
2. Step2B：只替换起步为 Sprint_Fwd_Start，保留入口 .25 秒、出口 .60 秒及 .20 秒混合。
3. Step3B：只替换 Run 为官方 SprintFwdSlopeLean，仍为 1 倍播放。
4. Step4B：只替换停步为 Sprint_Fwd_Stop，保留入口 1.10 秒、出口 1.70 秒及 .20 秒混合。

以上候选均在实际 PIE 内临时切换 AnimClass，记录长距离点击、短距离、反向、按住、松开、快速重启的连续动作，未保存角色或地图覆盖。原始截图、游戏时间、状态机状态、动画源时间、速度和脚部世界坐标在各批 `evidence.json`，GIF 按游戏时间生成。采集开销使实际采样低于设置的 30 FPS 上限，不能称稳定 30 FPS 测试。

早期 Step2/Step3 发现自动过渡阈值随素材长度变化，起步被压缩到约 .08 秒；保留失败记录，不作为接入候选。修正 ReplaceTravelPose，使自动退出规则按旧素材的绝对源时间换算新素材剩余时间；Step2B/Step3B 的实际起步恢复到约 .35–.4 秒。

Step4B 并不代表完成：原地 Sprint 循环中低位支撑脚的后移速度约 768–894 cm/s，中位约 832 cm/s；项目运动速度为 500 cm/s，1 倍循环存在滑步风险。停步素材在原 Jog 的 1.10 秒入口附近支撑脚已接近静止，直接套用使脚部制动与角色减速不同步。

## 下一对独立调整（现已执行，结果见下）

- Step5：Run 专用播放率为既有 `GetLocomotionAnimationPlayRate()` 乘 `500/830`，当前速度下约 .602。830 是本轮脚部采样推测，不是 Epic 声明的标定值。保留官方更新链，在 FullBody 赋值后追加项目取值；不改变角色参考速度（它也用于转向），不缩放起停素材。
- Step6：仅把停步入口调整为 .85 秒、出口 1.50 秒、混合 .20 秒，并在重入时重置。让源素材脚部减速相位覆盖角色约 .25 秒的物理制动。

脚本为 `Saved/SparrowTravelReview/configure_tuning.py`，依次设置环境变量 `UMBRA_TRAVEL_CASE=Step5`、`Step6`，由关联 UE 的 ExecutePythonScript 执行。每次创建新候选、编译保存、导出图和执行 probe；已有候选或输出目录时拒绝重用。编辑器辅助函数需要完整构建；其他聊天的 UE 存活时不得构建或绕过 Live Coding 锁。

本轮结束时城堡验证 UE 进程仍在运行。新增的两个辅助函数已收进 `Saved/SparrowTravelReview/TuningPending/`：包含基于当前磁盘的精确补丁、完整候选文件和原始 SHA256，最后写入 READY.json。经过逐字内容校验后，仅撤回本轮尚未构建的函数新增，避免把未验证反射改动留在共享 Source。待项目空闲时先检查 baseline hashes，再应用补丁、完整构建，依次运行 Step5/6。未关闭、保存或控制其他聊天的窗口。

## 验证边界与回退

### 2026-12-04 候选构建与实录完成

共享 Umbra 主项目空闲后应用 TuningPending 补丁。首次构建因遍历 TObjectPtr 节点使用 auto* 失败，改为显式 UEdGraphNode* 后完整 UmbraEditor Development 构建通过（tuning-build2.log）。旧 READY 是原始冻结交付，不应覆盖当前已修正源码。

通过匹配 UE 分别创建保存 Step5、Step6；脚本逐节点/pin 比较确认 Step5 只在官方 FullBody 更新链末尾追加项目播放率读取，Step6 的 EventGraph 与 Step5 完全一致。现有官方节点、连线与普通 UAnimInstance 父类保留。

|实录|采集帧|游戏时间|实测 Run 播放率|第一次制动速度归零时的源时间|
|---|---:|---:|---:|---:|
|Step5，仅循环校准|202|15.60 s|.602408|1.374 s|
|Step6，另加停步相位|205|15.61 s|.602410|1.157 s|
|Step6_Long15，重新加载候选，15 FPS 上限|245|19.26 s|.602411|1.152 s|

长按补测持续约 4.5 秒、位移约 2082 cm，跨过一个完整循环；随后验证松开、反向及快速重启，所有截图采集成功。源时间增量证实实际 Run 播放率改变，而非只设置了变量。15 FPS 是上限，采集开销下平均采样约 12.7 Hz，不宣称稳定 15 FPS。少量低位支撑脚样本仍有约 22–31 cm/s 世界位移（左右仅 3/5 对），不足以证明消除所有滑步。

逐帧检查起停与重启序列：停步的脚部减速阶段更贴近物理制动；反向时披风仍明显翻动。**这些是可比较候选，不等于最终视觉通过**。未改布料和转向，未测试坡道、不同移动速度、射击/闪避/死亡打断。初始化切换 AnimClass 时日志仍有 Divide_DoubleDouble 零除警告，未定位，不忽略为无问题。

Step5/6 在录制保存后仍有退出崩溃，延后退出没有消除问题；Step6_Long15 日志正常关闭。只能认定最后一轮正常退出，不能称稳定性问题修复。nosound 全程未试听。正式 BP、正式 ABP、Greystone 基线哈希仍一致，尚未推广候选。

最新入口：`Saved/SparrowTravelReview/Step6_Long15/detail_first_cycle.gif`（完整约 19.3 秒，不加速），旁边保存原始帧和 evidence.json；Step5、Step6 目录保留独立对照。汇总 `Saved/SparrowTravelReview/tuning-results.json`。回退仍是使用未变的正式角色；若需撤回辅助代码，只逆向撤销这两个新增工具函数及声明，不能整文件覆盖较早快照。

### 2026-12-04 继续检查

重新比对 Step2B、Step3B、Step4B 的完整 EventGraph，三者与正式持弓基线逐字一致；对应 211、208、208 次截图均返回成功。正式 BP、正式 ABP、Greystone 的原基线哈希仍一致。结果在 `Saved/SparrowTravelReview/continuation_audit_2026-12-04.json`。

加强 configure_tuning.py：Step5 除 Set FullBody 的空 then 出口允许追加连接外，原有每个节点的全部 pin 描述必须逐字保持；Step6 整个 EventGraph 必须相同。probe.py 改为先请求结束 PIE，等 PIE 结束且经过四秒再退出编辑器，避免同帧结束两者；这是退出崩溃的待验证修正，不是已证实根因。两脚本通过 Python 语法检查。

本次反复检查仍有其他聊天的 `UnrealEditor-Cmd.exe`（执行 audit_retired_environment_packs.py -RemoveRetiredPacks）加载项目。未控制该进程，未应用待构建的 C++ 补丁，未启动额外 UE，也没有新的 Step5/6 动作录像。必须等该进程正常结束后再完整构建。

已完成源素材读取与 Step1、Step2B、Step3B、Step4B PIE 记录；未完成 Step5/6 构建和视觉比较。部分会话完成保存/录制后在退出时崩溃，日志保留，不能算完整稳定性通过。

未改布料、射击、连射、穿透、音效或伤害。nosound 会话未试听。未声称披风或全部滑步已修复。当前以正式持弓配置继续游戏；Review 资产没有自动引用到正式角色，因此不需要切换正式资源即可回退。正式角色、正式 ABP、Greystone 的基线 SHA256 位于 `Saved/SparrowTravelReview/baseline.json`。
