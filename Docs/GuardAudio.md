# 技能4：护盾生成音效

2026-11-18 用户确认 ryusa 的 Magic spell shield on whoosh build up 2.wav。

## 来源与署名

- 原作：[Magic spell shield on whoosh build up 2.wav](https://freesound.org/people/ryusa/sounds/531094/)，作者 ryusa。
- 授权：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。发布游戏时须在音频鸣谢中保留作者、作品来源、许可证及修改说明。
- 建议署名：`Magic spell shield on whoosh build up 2.wav — ryusa — https://freesound.org/people/ryusa/sounds/531094/ — CC BY 4.0 — 原音未剪辑，仅导入 Unreal Engine。`
- SHA-256：`448ac3b74fafbf6dbb80b345c3dd8fa13d97d1b2cee37df2a67c22d7d7b70d1f`。
- 原始 WAV：44.1 kHz、16-bit、立体声、2.74576 秒；未裁切、变调或归一化。

## 配置与触发

- UE 导入资产：`/Game/Asset/DownloadedAudio/RyusaMagicShield/SW_MagicShieldOn`，非循环、RetainOnLoad。
- `/Game/Skills/Greystone/DA_Guard.CastSound` 指向新素材，覆盖旧 `SW_ShieldRaise`；DA 保存值优先于 C++ 默认。
- 保留 SkillSoundVolume=0.65、既有空间衰减与并发设置。
- `GrantGuardShield → MulticastSkillActiveEffect(true)` 设置护盾值、生成 `P_Shield_01_01` 后，通过已有 CastSound 入口附着角色播放一次。音效不随举盾动画结束截断；护盾提前清理时按原逻辑淡出。
- 生成声首次接入仅替换 CastSound；消散声后续配置见下节。ActiveSound、ShieldHitSound 保留既有值。
- 配置脚本：`Scripts/configure_guard_audio.py`；备份和读回报告：`Saved/GuardAudio/`。

## 验证

- UE 5.8.2 导入与保存成功，命令行退出码0；日志0错误、2条既有 Python 字段重名警告。
- 有声音设备的实际按键4 PIE通过：音效与Shield值同一采样帧开始（输入后0.01836秒），只播放一次，最后观测播放时间2.78866秒，5秒护盾到期后无声音残留。结果见 `Saved/GuardAudio/pie.json`，日志 `Saved/GuardAudioPIE-Retry.log`，脚本 `Scripts/smoke_guard_audio.py`。
- 首次测试在进入PIE前因Python使用 `sound.looping` 报属性错误；改为 `get_editor_property('looping')` 后重跑通过。启动阶段既有 Condition failed 日志不作为本次通过的证据，不声称日志全零错误。
- 新资产的 Git LFS filter 已核对为 lfs。
- 本次无 C++ 修改，未重新编译；未验证主观混音、多人同步及 Cook/打包。

## 2026-11-18 消散音效

用户选择第2项 [Curse Magic Debuff 02 — SFXMint](https://sfxmint.com/sounds/magic-debuff-02)，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，页面标注 AI 生成。原 WAV 实长1.50664秒（页面有效声音约1.3秒），44.1kHz立体声；原音直接导入，未剪辑变调。SHA-256：`e0addc3c771e77c0a5a7d12502154677873b44cff9ef25d539928b3470ee59cd`。

- 新资产 `/Game/Asset/DownloadedAudio/SFXMintMagicDebuff/SW_CurseMagicDebuff02`，非循环、RetainOnLoad。
- `DA_Guard.EndSound` 与 `ShieldBreakSound` 均指向新资产；CastSound保留ryusa生成声，普通受击声保留。
- 自然到期：`ExpireGuardShield` 播放EndSound一次，最终音量0.65×0.45=0.2925。
- 吸收值耗尽：`NotifyGuardAbsorbed(true)` 播放ShieldBreakSound一次，最终音量0.65×0.85=0.5525；清除到期计时器，避免随后重复。
- 死亡、卸载及换角色属于原有静默清理，不添加消散提示。无C++修改。
- 脚本 `Scripts/configure_guard_end_audio.py`；备份及读回 `Saved/GuardAudio/end-configuration.json`；验证脚本 `Scripts/smoke_guard_end_audio.py`。
- 本轮验证：UE5.8.2导入保存成功（0错误、2条既有Python警告）；有声PIE真实按键4的自然到期与GAS伤害耗尽两例均通过，新声仅在Shield归零后播放、各一次、无残留，到期计时未造成耗尽后二次播放。结果 `Saved/GuardAudio/end-pie.json`，日志 `Saved/GuardEndAudioPIE.log`。新资产LFS检查通过。未编译或重跑自动化套件；未主观试听、未测多人或打包。
