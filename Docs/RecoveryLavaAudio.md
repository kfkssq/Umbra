# 技能5：岩浆坑与喷发音频

2026-11-18 接入用户选择的 A8 和 B1。来源、许可证、下载文件哈希见 [RecoveryLavaAudioSources.json](RecoveryLavaAudioSources.json)。A8 为 Mixkit 的 Bubbling volcano lava flow（2444），原长60.147秒，按 Sound Effects Free License 使用；B1 为 SFXMint Volcano 02，原长3.476秒，AI生成、CC0。付费 A4 未导入。

原始资源分别保存在 `/Game/Asset/DownloadedAudio/MixkitLava/SW_BubblingVolcanoLavaFlow` 和 `/Game/Asset/DownloadedAudio/SFXMintVolcano/SW_Volcano02`。项目版本在 `/Game/Skills/Greystone/Audio/Recovery/`：`SW_Recovery_LavaLoop` 从A8的1–7.1秒生成6秒循环，循环边界交叉淡化100ms，SoundWave启用Looping及PlayWhenSilent；`SW_Recovery_LavaEruption` 使用B1，2ms淡入、30ms尾淡出。本次阈值检测没有裁掉B1头部。

## 实际触发与生命周期

`MulticastSkillPresentation` 创建本地落地特效后，为该实例注册 `UUmbraRecoveryLavaAudio`。它绑定 `PS_Impact_ExplosionHeavy_LavaPuddle` Niagara组件的 `OnComponentActivated`，在真正激活的一刻启动持续声和一次喷发声。当前蓝图从BeginPlay延迟1.5秒激活该组件，特效实例生命周期4.5秒；声音没有另建一个计时器。首次激活后不因可伸缩性重新激活而重复喷发。

持续声覆盖该岩浆组件激活到系统完成或特效实例销毁的区间；结束后0.35秒淡出。切图/结束游戏立即停止循环。音频组件由World拥有，避免特效Actor销毁直接掐断淡出。喷发声为独立一次性音效，允许自然播放尾音。技能收招不影响已落地岩浆；现有风场、起飞、下坠、Rock Cinematic和吼声引用均保留。不共享技能Concurrency，因此这两个声部不会通过该并发组互相替代。

## 调参入口

`DA_StoneRecovery → Recovery → Lava → Audio`：

- `RecoveryLavaLoopSound`、`RecoveryEruptionSound`：两段音效引用。
- `RecoveryLavaLoopVolume = 0.65`、`RecoveryEruptionVolume = 1.0`：各自乘以原有 `SkillSoundVolume`。
- `RecoveryLavaFadeOut = 0.35`：消失后的淡出秒数。
- `RecoveryLavaAudioComponentName`：绑定的Niagara组件名。更换特效时需同步更新；找不到组件会记录警告，不使用猜测的计时回退。

C++默认值由DA覆盖；`Scripts/configure_recovery_lava_audio.py`是显式导入/配置入口，仅保存上述音频参数，并核对原有音频引用未改。喷发时刻跟随蓝图实际激活事件；若改蓝图时序，仍需按原玩法契约同步 `RecoveryEruptionDelay`，以保持击飞同步。

## 本次验证

UE5.8.2 UmbraEditor Win64 Development编译成功。UE编辑器命令行完成四个SoundWave的导入/保存和DA配置保存；日志0错误，2条现有Python重名警告。读取并核对原蓝图Delay→Niagara Activate连线、1.5秒延迟及4.5秒实例寿命，检查原有八个音频引用不变，新增二进制资产由Git LFS规则覆盖。

按用户要求没有运行自动化测试。本次未进行PIE试听、音量主观验收、多人或打包验证。手动验收：释放技能5并确认落点，观察岩浆组件喷发时B1起响；区域持续时A8播放，特效消失后0.35秒内淡出；确认落地音效与喷发声叠加且再次施法无残留循环。
