# 技能5聚集结束后的腾空音效

用户选择 [Superhero flying past](https://uppbeat.io/sfx/superhero-flying-past/162602/42035)，作者GFX Sounds，并明确要求聚集结束后播放。

2026-11-18通过Uppbeat账户下载免费个人自用版本：`superhero-flying-past-gfx-sounds-1-00-02.mp3`。适用[Uppbeat Basic License](https://uppbeat.io/uppbeat-basic-license)，不是CC0；下载页显示Free License for individuals。该许可针对个人自发内容，不能视为团队/客户项目通用授权；若项目转为公司或团队发布，应取得对应许可。保留作者及来源，不独立分发素材。源哈希、时长见Saved/RecoveryLaunchAudio/configuration.json。

## 配置与生命周期

- 原始完整音效通过UE导入`/Game/Asset/DownloadedAudio/GFXSoundsSuperhero/SW_SuperheroFlyingPast`，非循环、ForceInline；不裁短飞行尾音。
- `DA_StoneRecovery.RecoveryLaunchSound`引用此素材，沿用DA音量、衰减与并发设置；旧VanishSound清空，避免原消失阶段重复叠声。
- ASC在技能起始组播时安排一次本地定时播放，延迟读取`RecoveryPullDuration`（当前1游戏秒）。DA覆盖C++默认值；无另一套手填延迟。风场仍使用CastSound，落地Rock Cinematic和吼声引用保持不变。
- 起飞音效由独立音频组件管理，正常消失阶段不会截断它；开始下坠、取消时按RecoveryLaunchFadeOutDuration淡出（默认450ms），死亡/卸载StopSkillAudio停止声音并取消定时器。聚集结束前取消不会补播。
- Scripts/configure_recovery_launch_audio.py仅导入并配置相关音效字段，保存前备份DA。Scripts/smoke_recovery_launch_audio.py覆盖时点、正常落地、聚集取消、选点取消及下坠中断。

验证：UmbraEditor Win64 Development编译成功；UE5.8.2音效导入与DA保存成功（0错误、2条既有Python字段重名警告）；Git LFS规则确认。原件时长2.877778秒，触发延迟1秒，音量0.8，SHA256 e13f2b7b278658db20c2b516567c85996525bab1f36905bcf812d29bd2a335c4。用户随后明确要求不用自动化测试，已停止本任务启动的PIE进程，不宣称自动化通过；保留脚本仅供未来明确要求时使用。人工听感、音频硬件延迟、多人网络及Cook未验证。


## 2026-11-18 提前播放修订

用户要求允许与聚风交叠，并让飞走声段贴合上升表现。新增DA参数RecoveryLaunchAudioLeadTime（秒，默认0），当前保存0.25；实际启动=max(0.001,RecoveryPullDuration-LeadTime)，由1秒提前到0.75秒。读取当前DA的升空特效时点为1.5秒，隐藏时点2.05秒、隐藏后0.4秒转移高空。飞掠素材50ms能量窗口最强约0.4秒，0.2–0.8秒为主要能量区；本次以0.25秒提前量作听感调参，并非已验证音高拐点精确同步。音频长度、音高、聚风时长与动画不修改。脚本configure_recovery_launch_timing.py通过编辑器保存并备份；测试脚本只更新参数读取，按用户要求不运行。

本轮保存结果：代码编译成功，但DA保存因运行中的UnrealEditor占用（Windows Error 32）失败。0.25秒是待保存目标，当前磁盘配置尚未生效；需要用户保存并关闭项目编辑器后重跑configure_recovery_launch_timing.py。未运行PIE或自动化测试。

2026-11-18后续完成：编辑器释放占用后，已成功保存RecoveryLaunchAudioLeadTime=0.25，启动时点0.75秒；证据Saved/RecoveryLaunchAudio/timing-configuration.json。仍未运行自动化测试。


## 2026-11-18 飞升尾音淡出

新增DA_StoneRecovery → Recovery | Lava | Audio → Recovery Launch Fade Out Duration，单位为游戏秒，C++默认0.45，DA保存值覆盖默认值，编辑器可调0.01–2秒。正常播放在素材末尾提前该时长渐弱至静音（短素材最多使用自身时长）；开始下坠、取消或重施放时也使用此时长，替代原0.08秒急促淡出。角色消失不会截断声音，死亡/卸载仍立即停止。原音频资产、音高及0.75秒触发点不变。自然尾音定时回调绑定本次音频组件，不会误淡出下次施法的声音。

本次不运行PIE或自动化，听感由用户自行验收；可重点听完整飞升等待选点、快速确认下落及取消时的尾音。


## 2026-11-18 修正：飞行上升音效整个后半段渐弱

覆盖上一节自然尾音策略：RecoveryLaunchSound的自然播放现在从素材时长50%处开始线性淡出，直到结尾归零。当前SuperheroFlyingPast长约2.8778秒，因此播放约1.4389秒后开始，持续1.4389秒；按键后0.75秒启动时，对应按键后约2.1889秒开始渐弱，约3.6278秒归零。前半段保留原始音量。此前只处理最后0.45秒，未覆盖用户所指的后半段。

Recovery Launch Fade Out Duration现在仅控制提前下坠、取消或重施放的中断过渡（默认0.45秒）；自然后半段的淡出不受该短时长限制。原素材与DA音源引用不改，供应商音频未处理。本轮只编译与静态检查，不运行PIE或试听，最终听感留给用户。
