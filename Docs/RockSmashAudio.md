# 技能3 RockSmash 分阶段音效

## 素材来源

用户选择 A1/B1/C2，三者均为 Pixabay Content License（https://pixabay.com/service/license-summary/）。不得将素材作为独立音效库再分发。项目保存原始导入和派生资产，未修改第三方特效蓝图。

| 阶段 | 原素材与作者 | 来源 |
| --- | --- | --- |
| 砸地 | Hard Heavy Impact — DRAGON-STUDIO | https://pixabay.com/sound-effects/film-special-effects-hard-heavy-impact-515256/ |
| 裂缝展开 | Earthquake Rumble & Cracking — TheMediaGuy / Kalvin Calder | https://pixabay.com/sound-effects/nature-earthquake-rumble-amp-cracking-379298/ |
| 岩石迸发 | Punch a Rock — LordSonny | https://pixabay.com/sound-effects/film-special-effects-punch-a-rock-161647/ |

原素材通过 UE 原生 MP3 导入 Content/Asset/DownloadedAudio/DragonStudioHardHeavyImpact、TheMediaGuyEarthquake、LordSonnyPunchRock，再由 UE 导出 PCM16 准备派生音频。下载文件和 SHA256 见 Saved/RockSmashAudio/Source 与 configuration.json。

## 配置和时序

DA_LeapSlam 的 StrikeVisualClass 为 /Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash。MulticastSkillPresentation 在实际砸地后生成本地特效：中心 PS_Impact_Small_Lava 立即激活，蓝图 Delay .1 s 后启动 PS_BarBar_Chain_Snakes 和裂缝 Timeline，Timeline Finished 激活 PS_BarBar_Ultimate_Impact_Triangle。当前 Timeline 1 s；C++ DA 的 RockCrackDelay=.1、RockCrackDuration=1 与此契约一致。

- t=0：StrikeSound → SW_RockSmash_Slam；沿用实际落地表现入口。
- t=.1 s：RockCrackSound → SW_RockSmash_Crack。
- t=1.1 s：RockBurstSound → SW_RockSmash_Burst。

后两段定时器从本地 VFX 生成时刻计时，绑定 Visual 弱回调；特效销毁则不补播，世界销毁清理定时器。声音在落点播放，不跟随玩家移动，不依赖敌人是否被击中，专用服务器不启动表现音频。已经落地后移动/结束 Ability 不截断仍在进行的裂地表现。保留原 DA_Audio_Default 的敌人 SkillHit 行；不把这三段音效替代敌人受击声。未更改伤害、击飞或第三方蓝图时序。

音量使用 DA_LeapSlam.SkillSoundVolume=.65，衰减/并发来自 SkillAttenuation/SkillSoundConcurrency。音效引用和这些参数由 DA 覆盖 C++ 静默默认值。改变 RockCrackDelay/Duration 时须同步特效蓝图并重跑派生脚本，不能仅改音频或伤害时序。

## 派生处理

均转单声道，不变调、不做额外增益。砸地去除前导静音，源起点 .018021 s，保留2 s；迸发源起点 .336281 s，保留2.5 s。开裂选取最高能量1 s窗口（起点2.34 s），长度随 DA.RockCrackDuration。3 ms淡入；开裂80 ms淡出，其余60 ms淡出。

Scripts/configure_rock_smash_audio.py 通过 UE 完成导入、导出、派生及资产保存，先备份 DA。Scripts/smoke_rock_smash_audio.py 使用真实槽位3输入，核对 AudioComponent IsPlaying 首次出现与三个 NiagaraComponent 实际激活时刻，以及蓝图 Timeline 长度。

## 验证状态

2026-11-18：UE 5.8.2 UmbraEditor Win64 Development 构建成功（存在弃用 API 和工具链警告）；配置命令执行成功（0 errors、2 个既有 Python 字段重名警告）。

有声渲染 PIE 四组通过：命中、空地、砸地后移动、取消选点。读取实际 Visual 的 Niagara 激活状态和 AudioComponent IsPlaying，三段音效首次播放与对应 VFX 首次激活差值最大约25.8 ms，正常热启动场景为0–16.7 ms；实际 Timeline 长度1 s。砸地后移动仍有后续两段，空地完整播放、取消零播放，尾音结束后无残留。Saved/RockSmashAudio/pie.json、timing-summary.json 和 Saved/RockSmashAudioPIE.log 保存证据。

命令行 Automation 同一框架三项全 Success：Umbra.Skills.GreystoneExpansion、LeapRockSmash、RockSmashStages；进程退出0，报告 Saved/RockSmashAudio/Automation/index.json、日志 Saved/RockSmashAudioAutomation.log。日志引擎启动阶段仍有测试队列开始前的 Condition failed 行，不能声称整个日志零错误。六个新 SoundWave 的 LFS filter 已确认；源文件 diff whitespace 检查通过。

未做主观试听、输出录音、多人网络延迟、砸地前强制眩晕/死亡专项或打包验证。这里验证的是本地实际播放状态与 VFX 激活同步，不等同于声卡输出延迟测量。
