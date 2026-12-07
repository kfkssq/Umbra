# 技能5独立下坠破空音效

2026-11-18用户选择D1，要求由远及近、最尖锐声段对齐实际落地，独立于现有音效播放；明确不运行自动化测试。

## 来源与许可

- [Whoosh, approaching white-noise into a fast pass](https://www.zapsplat.com/music/whoosh-approaching-white-noise-into-a-fast-pass/)，页面作者Music For Video，文件名`orlando_lanzini_whoosh_049.mp3`。
- 用户登录后通过下载按钮取得Basic免费MP3。[ZapSplat Standard License](https://www.zapsplat.com/license-type/standard-license/)允许游戏中嵌入使用及编辑，Basic要求署名。发布鸣谢应包含：**Sound effects obtained from https://www.zapsplat.com — Music For Video**。不可独立分发素材。
- 原件资产`/Game/Asset/DownloadedAudio/MusicForVideoWhoosh/SW_ApproachingWhoosh_Original`；源哈希和剪辑证据写入`Saved/RecoveryDescentAudio/configuration.json`。

## 同步方式

原件6.989592秒、44.1kHz立体声。噪声没有稳定基频；使用1024点Hann窗、10ms步进的功率谱质心，在RMS大于最大值25%的有效窗口中寻找最高亮度，锚点2.81秒、质心约1499Hz。它是最尖锐声段的客观近似，不等于已经人工确认的音高。

- `RecoveryDescentWhoosh`引用`SW_Recovery_DescentWhoosh`：裁取峰值前1.43秒的逼近段，附加0.25秒较弱的峰前纹理用于接地误差缓冲；实际接地会切断该缓冲。
- `RecoveryDescentArrivalSound`引用`SW_Recovery_DescentArrival`：从2.81秒锚点开始的原始峰值与尾音，1ms淡入；由真实Landed后既有MulticastSkillPresentation触发，取消不会触发峰值。
- 下坠开始Phase2播放独立组件，Phase0结束逼近段；落地表现随后播放峰值。与CastSound、FallSound、StrikeSound、ResolveVoice、RecoveryLandingVoice完全独立，没有共用并发限制抢占既有声道。引用和音量仍来自DA；沿用SkillSoundVolume与SkillAttenuation。
- 声源固定在选定落点，通过原始渐强包络表现由远及近，避免42米高空超出衰减范围导致开头被剔除。取消、重放、死亡清理独立组件。
- 原始素材不变调；若改变RecoveryFallDuration，需重跑配置脚本更新裁剪长度。缓冲只有0.25秒，超长物理接地延迟可能出现逼近段结束后再落地的间隔。

## 工具与验证

Scripts/import_recovery_descent_audio.py通过编辑器导入原件；Scripts/analyze_recovery_descent_audio.py离线分析波形；Scripts/configure_recovery_descent_audio.py通过编辑器保存两段资产与DA，先备份DA。这些是素材处理与配置，不是自动化测试。

本次UmbraEditor Win64 Development编译成功；UE5.8.2导入和配置保存成功，日志RecoveryDescentConfigure.log为0错误、2条既有Python字段重名警告；三项新资产确认Git LFS规则。逼近段1.68秒，峰值尾音3.725578秒，源SHA256 e1a26ee96154151de3bc3902aee978af5dc611d8de7db0894cfda5b6d989ceb8。未运行PIE或自动化测试，未验证人工听感、硬件输出延迟、多人网络或Cook。

