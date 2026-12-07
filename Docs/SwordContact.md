# 剑气命中：Sword Contact (with swipe)

用户选用 ultraaxvii 的 [Sword Contact (with swipe)](https://freesound.org/people/ultraaxvii/sounds/591155/)，页面许可 CC0。原始 WAV 为44.1 kHz、32-bit浮点、双声道，约2.571秒。来源校验及处理参数见 [来源记录](SwordContactSources.json)。

原音通过 UE 导入 `/Game/Asset/DownloadedAudio/UltraaxviiSwordContact/SW_SwordContact_Original`。项目版本位于 `/Game/Skills/Greystone/Audio/SW_SwordWave_Contact`：取最强10 ms能量窗口前15 ms至原录音末尾，平均为单声道、转16-bit PCM，3 ms淡入、30 ms淡出，不改变音高，峰值超过0.9时才衰减。该自动选择帮助把主要撞击靠近起点，不代表人工听感验收。

接入仅替换 `DA_Audio_Default` 中 `SkillHit + SkillId=BreachSlash` 现有行的 Sounds。真实GAS伤害结算通过 `FUmbraDamageAudio::Dispatch` 触发，取代此前的 Air_Hit 变体；保留该行原音量、音高范围、衰减、并发和冷却。组件音频库覆盖优先于默认库，覆盖库自行提供同技能匹配时需另行配置。

不增加 DA_BreachSlash.ImpactSound，避免真实命中双播。撞墙、最大射程消失或取消不因此播放剑刃命中声；受伤/暴击等独立反馈仍按原逻辑处理。飞行仍使用 [Whoosh Deep Heavy](DeepHeavyWhoosh.md)，不保存技能DA或更改玩法。

`Scripts/configure_sword_contact.py` 在UE编辑器内导入并保存。原始下载文件放在 `Saved/SwordContact/Source/591155__ultraaxvii__sword-contact-with-swipe.wav`，备份、派生WAV及配置报告在 `Saved/SwordContact`。清理Saved后重新下载原音可重建。全量音频初始化或 configure_audio_refinement.py 可能覆盖本选择，重建时最后运行本脚本。避免在另一个编辑器占用音频库时运行命令行保存。

`Scripts/smoke_sword_contact.py` 在独立带音频PIE中读回配置，检查真实命中及施放前取消；输出 `Saved/SwordContact/pie.json`。同时检查日志中的 AudioDispatch：命中用例应恰有一次 SW_SwordWave_Contact、取消用例应为零，且无旧Air_Hit。该日志证明声音调度，不等同扬声器录音或主观混音验证。实测结果见 [Progress](Progress.md)。

## 当前覆盖：Epic Spell Impact

用户随后选择了第③项 Epic Spell Impact，Sword Contact 已不再是剑气当前命中声音。见 [当前命中配置](EpicSpellImpact.md)。本页保留历史处理与回退入口。
