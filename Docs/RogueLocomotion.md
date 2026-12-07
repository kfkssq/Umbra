# Rogue 脚步与跑动校准（2026-11-30）

## 原因与实现

实际 BP_Sparrow 使用 ABP_RogueBowDown、Sparrow_Rogue 网格和 CharacterType=Sparrow。脚底接触检测已经启用，foot_l/foot_r 有效；中央 DA_Audio_Default 原先只有 Player.Greystone 的 Footstep 行，匹配失败导致无声。现在追加 Sparrow 专用行，复用项目已有 footstep_01–05，音量0.4、音高0.98–1.04、冷却0.065秒。保留最终姿态落脚检测、5cm接触/12cm抬脚阈值及通知去重；原包静态骨骼高度不能代替运行时地面检测。

Sprint_Fwd 是原地动画。原有 SourceRunSpeed=450cm/s 缺乏步长校准，实际源动画支撑脚向后速度约775cm/s，导致500cm/s移动时动画播放1.111倍而脚步过快。现在参考速度775，默认移动时播放0.645倍；GAS移速和角色缩放未改变。

原先 bMoving 布尔切换替换成 MovementBlendAlpha 连续混合：alpha=clamp(实际水平速度/180,0,1)，播放率=速度/(775*alpha)，停止时为0。低速收短步幅，180cm/s以上完整跑姿；这是姿态混合近似，并非脚锁定、Stride Warping或完整官方运动状态机。保留现有攻击 Slot、普攻释放及取消规则。没有强行播放原包4.33秒停止片段。

## 配置与维护

- C++ `UUmbraBowAnimInstance` 默认 → ABP_RogueBowDown 类默认 → 显式作者脚本。SourceRunSpeed和FullStrideSpeed单位cm/s；速度来自实际水平位移，游戏数值仍由GAS负责。
- `Scripts/configure_rogue_locomotion.py` 保存动画图和中央音效行；`Scripts/configure_rogue_bow_down.py` 已同步775/180并调用新编辑器工具，避免重建恢复旧值。
- `UUmbraRogueLocomotionLibrary` 仅处理指定Rogue图，保留原序列与Slot。运行前完整构建反射类型，勿在加载模块时普通构建。
- 配置证据与逐次备份：`Saved/RogueLocomotion/configuration.json`、`Configuration_*`。未改原Paragon资源、肖像/全身Studio或人工灯光角度。

## 验证

UE5.8.2 UmbraEditor Win64 Development完整构建通过。编辑器编译并保存ABP及音频库成功，两项uasset均为LFS。真实PIE注入移动输入，以250/500/750cm/s临时GAS测试夹具采集脚部世界坐标；未保存测试移速。默认500cm/s时左右支撑脚滑速中位数均值约406→48cm/s，下降88%；250和750档下降约75%和88%。这是有限直线平地窗口的指标，不代表完全消除所有滑步；250档一侧有效样本仅5个。

三档停步后速度和混合权重均归零；20次FootContact对应20次Footstep AudioDispatch（旧基线35次接触、0次派发）。证据由 `Scripts/analyze_rogue_locomotion.py` 写入 `Saved/RogueLocomotion/comparison.json`。已查看默认移速实际游戏截图。首次后台输出录音虽成功写WAV，但波形为静音，不能当作试听通过；后续录音与战斗回归结果另记。

未完成坡地、多人、打包和人工音色/响度验收。回退需在UE恢复原布尔混合及SourceRunSpeed450，并仅移除Sparrow专用Footstep行，避免覆盖其他聊天对中央库的修改；备份仅供参照，不直接替换正在使用的二进制资源。

补充验证：默认帧率与30FPS上限两轮均记录成功，进程正常退出。30FPS测试21次落脚/21次派发，500cm/s左右脚滑速中位数均值约49cm/s，停步速度/权重为0。正常游戏输入回归四项通过（移动、射击出箭、离弦前取消不出箭、离弦后移动），证据 Saved/RogueLocomotion/Gameplay/evidence.json；已查看第30、90、140帧，未将离散截图当作完整动态视觉验收。两次后台WAV均为全零波形，第二次进程级UnfocusedVolumeMultiplier=1仍未解决；当前不能证明实际输出可听，需用户前台PIE试听，不交付静音WAV充当效果。没有据此修改项目全局音量或设备设置。
