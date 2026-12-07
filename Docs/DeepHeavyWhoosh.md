# 剑气飞行音效：Whoosh Deep Heavy

2026-11-18 用户选用 Qvantor 的 [Whoosh Deep Heavy](https://freesound.org/people/Qvantor/sounds/877977/)，页面许可 CC0。通过已登录的 Freesound 下载原始 WAV，48 kHz、24-bit、双声道，约3秒。来源和校验值见 [来源记录](DeepHeavyWhooshSources.json)。

原音通过 UE 5.8.2 导入 `/Game/Asset/DownloadedAudio/QvantorWhooshDeepHeavy/SW_WhooshDeepHeavy_Original`。项目飞行版本为 `/Game/Skills/Greystone/Audio/SW_SwordWave_DeepHeavy`，仅绑定 `DA_BreachSlash.ProjectileSound`。

当前实际参数为1500 cm距离、1800 cm/s速度，即0.833333秒飞行。配置脚本按当前 DA 参数选取原录音最高能量窗口，本次从0.33秒开始；双声道平均为单声道，输出48 kHz/16-bit，首尾各15 ms淡化，不改变音高或增加增益。保留原录音供重新制作，未用加速压缩3秒音频的方法。

播放沿用投射物 FlightAudio：生成时播放，跟随剑气，碰撞/销毁停止；不循环。增益仍为 DA 的 SkillSoundVolume × 0.35（当前0.2275），衰减沿用 SkillAttenuation。起手、释放、语音、命中声音及玩法参数保持原值。

配置入口：`Scripts/configure_deep_heavy_whoosh.py`；原WAV需放在 `Saved/DeepHeavyWhoosh/Source/877977__qvantor__whoosh-deep-heavy.wav`，派生WAV、配置报告和修改前备份也位于该 Saved 子目录。清理 Saved 后如需重建须重新下载原录音。先运行全量技能/音频初始化，再运行本配置，否则旧脚本可能恢复 SW_WaveFlight。运行脚本会重新计算裁剪窗口。

验证入口：`Scripts/smoke_deep_heavy_whoosh.py`，独立带音频编辑器 PIE 检查磁盘引用、空飞播放及结束、实际命中时停止、释放前取消无飞行声，不保存关卡。结果见 [Progress](Progress.md) 的本次记录。组件播放验证不等于主观试听通过。
