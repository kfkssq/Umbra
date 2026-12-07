# 技能5风场聚集音效

2026-11-18：用户选择 A2 Cinematic Whoosh Reverse 2。能量汇集与风场聚集合并为一个声音。

- 作者：floraphonic；[原始素材](https://pixabay.com/sound-effects/film-special-effects-cinematic-whoosh-reverse-2-235603/)，[Pixabay Content License](https://pixabay.com/service/license-summary/)。保留来源，禁止作为独立素材重新分发。
- 下载原件：`floraphonic-cinematic-whoosh-reverse-2-235603.mp3`；SHA256 `3a25e18fb7196d16d97c4db8b19b9f0ed121ee054624554f2c28ebc009e4fb44`。
- 原始资产：`/Game/Asset/DownloadedAudio/FloraphonicReverseWhoosh/SW_CinematicWhooshReverse2`，3.48秒。
- 使用资产：`/Game/Skills/Greystone/Audio/Recovery/SW_Recovery_WindGather`，取原件2.24–3.24秒，不变调；40ms淡入、30ms淡出。用最高20ms能量窗口作为收束端点，此为波形定位，尚未经人工听感确认。
- `DA_StoneRecovery.CastSound`替换原`SW_RecoveryCharge`。按键启动技能和拉拢时播放一次，持续1秒，与当前`RecoveryPullDuration=1`一致；非循环、ForceInline，沿用DA当前`SkillSoundVolume=0.8`与衰减/并发配置。没有新增独立能量汇集声。
- 配置源优先级：DA引用及音量覆盖类默认值；裁剪长度在执行脚本时读取DA的拉拢时长，之后修改时长须重新裁剪。取消由现有CastSound通路淡出80ms。腾空、下坠、落地和吼声引用均保留，腾空新素材待用户选择。

`Scripts/configure_recovery_wind_audio.py`通过UE5.8.2导入并保存，修改前备份DA到`Saved/RecoveryWindAudio/Backup`；配置报告为`configuration.json`。两项新资产由Git LFS管理。无C++改动，不需要编译。

`Scripts/smoke_recovery_wind_audio.py`使用真实槽5按键验证风场单次开始、吸拢期间播放、音频组件在1.5秒完成容差内结束（记录实际完成时刻）、选点不重播，并回归近/远高差落地、选点取消、下坠中断及Rock Cinematic落地同步。结果写入`Saved/RecoveryWindAudio/pie.json`，日志`Saved/RecoveryWindPIE-Settled.log`。

验证状态：导入保存通过（0错误，2条既有Python字段重名警告）；PIE四场景全部通过，观察到组件结束于按键后1.125–1.151秒，文件本身为1秒。初次立即读取声音早于Enhanced Input处理；第二次1.15秒组件回收阈值过紧；第三次跨高差测试瞬移后未等待监听器更新。保留前三次失败报告，最终脚本在测试传送后稳定0.5秒，并记录组件实际结束时间，使用1.5秒完成容差。最终日志另有启动阶段既有Automation Condition failed，不作为本次PIE结果。未做人工听感/硬件音频延迟、多客户端或Cook验证。


