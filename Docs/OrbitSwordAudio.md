# 技能 2 飞剑三层音效

## 素材与署名

- Large sword swing — Squirrel_404，https://freesound.org/people/Squirrel_404/sounds/737748/ ，CC BY 4.0：https://creativecommons.org/licenses/by/4.0/ 。派生素材转单声道、首尾淡化，必要时限制到旋转周期的 90%，不变调。原作者合成使用 Sword_whoosh_sound.mp3 — Artninja，https://freesound.org/people/Artninja/sounds/700220/ （CC BY 4.0），以及 Weapon, Sword, Metal sword, Swing, fast, impact — julianmateo_，https://freesound.org/people/julianmateo_/sounds/522701/ （CC0）。发布时保留以上署名、来源、许可证和修改说明。
- Fire Burning Loop — midimagician，https://freesound.org/people/midimagician/sounds/249418/ ，CC0：https://creativecommons.org/publicdomain/zero/1.0/ 。原始 IMA ADPCM WAV 由 UE 解码为 PCM16，50 ms 交叉淡化接缝用于循环。
- Fire Spell Impact — DRAGON-STUDIO，https://pixabay.com/sound-effects/film-special-effects-fire-spell-impact-393921/ ，Pixabay Content License：https://pixabay.com/service/license-summary/ 。原始 MP3 由 UE 解码，转单声道，从最强 10 ms 能量块前 30 ms 开始保留最多 650 ms（不超过周期的 80%），3 ms 淡入、40 ms 淡出；不变调。不得将原素材单独作为素材库再分发。

第三方原始导入分别位于 Content/Asset/DownloadedAudio/Squirrel404LargeSword、MidimagicianFire、DragonStudioFireSpellImpact。原下载文件保留 Saved/OrbitAudio/Source；导入和派生通过 UE 5.8 Editor 执行，未直接改写 uasset。

## 配置与生命周期

- DA_SwordStorm.SustainPulseSound → SW_OrbitSword_Pass：OrbitPeriod 每圈触发一次，单组件不堆叠；帧卡顿不补播遗漏圈。旋转周期改变时触发周期自动跟随；若周期小于素材长度，应重跑派生配置脚本以避免硬截断。
- DA_SwordStorm.OrbitLoopSound → SW_OrbitSword_FireLoop：独立 FlameAudio 附着剑身。首次有效 Tick 在定位后淡入，存活期间持续播放，召回/超时/死亡/眩晕退休时 100 ms 淡出，Actor 销毁时停止。与短暂召唤 Ability 的 ActiveSound 分离。
- DA_Audio_Default 中 SkillHit/SwordStorm 行 → SC_OrbitSword_Impact_6/37/68：每个 Cue 的 Mixer 同时播放原 SwordOnFlesh 对应变体和 SW_OrbitSword_FireImpact。三种 Cue 继续使用既有随机/避免紧邻重复逻辑，每次命中都有刀剑和火焰两层，非二选一。Mixer 两输入增益均为 1、Cue 增益 1、库行音量 .42；沿用 GAS 真实伤害入口和既有限频/衰减/并发规则。

调参源为 DA_SwordStorm；C++ 默认 OrbitPassVolume=.3、OrbitLoopVolume=.15，被 DA 值 .6/.3 覆盖，最终乘 SkillSoundVolume=.65 得到 .39/.195，比首轮各提高 2 倍（约 +6 dB）。盘旋和火焰使用 SkillAttenuation；持续底声独立于瞬态技能并发组，防止命中事件抢占循环。命中音量沿用音效库行 .42。其他技能音效配置不变。

脚本：Scripts/import_orbit_audio.py → Scripts/configure_orbit_audio.py（最后自动执行 configure_orbit_audio_mix.py，保持最新混音）→ Scripts/smoke_orbit_audio.py。单独调当前混音用 configure_orbit_audio_mix.py。配置保存前备份 DA 与音效库；最新配置报告 Saved/OrbitAudio/mix-configuration.json，PIE 报告 mix-pie.json。ConfigureOrbitImpactLayers 仅在编辑器创建/回读验证 Mixer 图，不改变运行时音频系统。

## 首轮接入验证（2026-11-18，调音前）

- UmbraEditor Win64 Development（UE 5.8.2）构建成功；存在原有弃用 API 和工具链版本警告。
- 三个原素材已通过 UE 导入并导出 PCM；派生音频已生成并保存为资产。
- 首次配置保存因运行中的编辑器占用 DA_SwordStorm 失败（Windows Error 32）；用户关闭编辑器后重跑成功，OrbitAudioConfigure2.log 报告 0 errors、2 个既有 Python 字段重名警告。三个引用均已保存。
- 保存后的配置：周期 1.05 s、持续 10 s；破空 0.674331 s，燃烧循环 16.13725 s，命中爆燃 0.65 s（原始起点 0.18 s）；最终盘旋/燃烧线性增益 .195/.0975，命中音量 .42。
- 本次有声设备/渲染 PIE 五组通过：命中并召回、空转、自然到期、死亡、前摇取消。逐帧 AudioComponent IsPlaying 检查燃烧存活期持续播放、结束后无残留；破空触发间隔 1.04694–1.05597 s，与 1.05 s 周期一致。日志验证命中爆燃分发分别为 5/0/10/3/0 次。证据 Saved/OrbitAudio/pie.json、dispatch.json、Saved/OrbitAudioPIE.log；命中分发不等同于主观听感确认。
- 相关自动化 3/3 Success：Umbra.Audio.ContextSelection、Umbra.Audio.SilentAndRatePolicy、Umbra.Skills.GreystoneExpansion。通过命令行运行同一 Automation 框架；报告 Saved/OrbitAudio/Automation/index.json，日志 Saved/OrbitAudioAutomation.log，退出码 0。
- 两个测试进程的引擎启动阶段均记录 LogAutomationTest: Condition failed（测试队列开始前），不能称整个日志无错误；本次指定测试与 PIE 断言均通过。
- 新资产 LFS filter 已核对。未做主观混音试听、多人、眩晕专门场景或打包验证；默认飞剑持续 10 s，短于 16.13725 s 燃烧素材，实际跨循环接缝播放未在这次 PIE 覆盖。

## 音量与双层命中修正验证（2026-11-18）

本轮 UmbraEditor Win64 Development 构建成功，配置保存成功（OrbitAudioMixConfigure.log：0 errors、2个既有Python重名警告）。新编辑器进程回读验证三种 Cue 均为 Mixer→原刀剑变体+FireImpact，两个输入增益1且不循环，Cue音量1；DA音量倍率 .6/.3 正确。

有声渲染 PIE 五组全部通过：命中召回、空转、自然到期、死亡、前摇取消；双层 Cue 分发分别5/0/10/3/0次，三种变体均在日志中出现，持续燃烧/每圈破空及结束清理断言通过。证据 Saved/OrbitAudio/{mix-configuration,mix-pie,mix-dispatch}.json、Saved/OrbitAudioMixPIE.log。新 Cue 的 LFS 属性已核对。图结构和实际 Cue 分发已验证，未单独采集混音输出或做主观听感确认；本轮未重跑上一轮3项自动化、未做多人或打包验证。
