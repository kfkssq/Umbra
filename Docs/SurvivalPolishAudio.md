# 生存技能声音来源

2026-11-29。三个新增短声音由Scripts/configure_survival_polish.py使用标准库正弦、衰减包络和固定随机种子生成，无外部录音样本。作者：Umbra项目程序合成；属于项目自建资源，不附带第三方素材许可或来源网址。配方可重现，原始WAV与导入SoundWave同时保留。

| 用途 | 源文件（Content/Skills/Survival/SourceAudio/） | SoundWave（/Game/Skills/Survival/Audio/） | 秒 | SHA-256 |
|---|---|---|---|---|
| 喝药气泡 | SW_Drink.wav | SW_Drink | .52 | e0307ac4d3439bf9a3a352209abe0f0bfcc2fe458866e54da9386f166b041a9e |
| 拾取短响 | SW_Pickup.wav | SW_Pickup | .16 | 5da787d61fa06755846b55b209ec9338fa74f8bb91a42b72cff2252a98b699d5 |
| 冲刺摩擦 | SW_EvadeBrush.wav | SW_EvadeBrush | .25 | fbef2e4c684b15e372207e1bbbb4bd87f0758d1388d56056d0dfd76c7bc032b4 |

WAV为22050Hz、单声道、16bit；专用路径配置Git LFS。导入由匹配UE编辑器AssetImportTask执行。生存组件调用音量依次.6/.45/.45；落脚复用已有/Game/Asset/Audio/Asset/character/footstep_02，火系复用已记录来源的SW_ApproachingWhoosh_Original。声音只作表现，不参与治疗或伤害结算。

本轮运行使用-nosound，验证了引用及不同事件的独立配置，尚未人工试听、比较混音或验证多人空间音效。不能将生成/导入成功等同于暗黑声音还原。

## 2026-11-30 火焰冲刺点火声

验证：编辑器保存和独立回读通过；L_Prototype现有单人PIE脚本49项通过。启动日志另有13条 `LogAutomationTest: Error: Condition failed`，不将脚本通过宣称为整个编辑器零错误；未人工试听或录制音频输出。

`/Game/Skills/Survival/Audio/SW_FireDash_Ignite` 替换火焰冲刺原 approaching whoosh。复用现有 `SW_OrbitSword_FireImpact` 解码 PCM 的前 0.32 秒，单声道、8ms 淡入、100ms 淡出，不变调、不循环；SoundWave.Volume=0.32。源素材为 DRAGON-STUDIO 的 Fire Spell Impact，来源、许可证与原素材链见 [OrbitSwordAudio](OrbitSwordAudio.md)。供应商原件和其他技能音效未修改。

配置源：`Scripts/configure_fire_dash_audio.py` → 两个角色 `BP_UmbraPlayerState` / `BP_SparrowPlayerState` 的 `SurvivalComponent.FireDashSound`。运行时沿用 `MulticastDash(bStart=true,bFire=true)`，与冲刺 Montage 起步同次调用播放一次，结束不重复播放；普通起步衣物声和落脚声保留。没有新增伤害音频事件。SoundWave 音量乘现有播放倍率 1；修改该音量后，重跑配置脚本会恢复 0.32。

派生 WAV：`Content/Skills/Survival/SourceAudio/SW_FireDash_Ignite.wav`，SHA-256 `50192974a409b50b23d630828526da07d3d018d0e286284b4e534be95b9ce539`。通过 UE 5.8.2 编辑器导出、导入、保存；配置前备份在 `Saved/FireDashAudio/Backup`。`-VerifyFireDashAudio` 为独立进程只读验证模式，检查两个保存引用、时长、音量和非循环。
