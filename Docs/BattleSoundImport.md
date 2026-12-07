# Battle Sound Library - Magic Melee - Fantasy RPG（2026-11-16）

目录：`/Game/Asset/BattleSoundLibrary`。Unity包版本为文件名所示4.2.0.1；解包WAV后通过UE5.8.2 AssetImportTask导入SoundWave，没有运行Unity代码或转换Unity预制体/ScriptableObject。

| 分类 | 音频数 |
|---|---:|
| Combined_Clips__Battle | 2925 |
| Combined_Clips__Magic | 218 |
| Battle | 300 |
| Battle_1 | 345 |
| Magic__Mono | 156 |
| Magic__Stereo | 156 |
| UnityDemoAudio | 45 |

推荐先试听Combined_Clips__Battle和Combined_Clips__Magic中的组合成品；其他目录包含可进一步组合的分层素材及示例音频。保留源层级，只将UE不允许的路径字符替换为下划线，已检查无重名冲突。内容浏览器可点击SoundWave播放按钮或双击打开试听。本次未绑定技能、生成SoundCue/MetaSound或更改既有音频设置。

来源为用户下载目录中的同名unitypackage，SHA256见 [来源记录](BattleSoundSources.json)。归档包含4145个WAV、57个Unity asset、7个C#、2个字体和1个组合工具说明；非音频内容未导入项目。原包保留，未发现独立许可文档，授权/归属以原购买下载凭证为准。

源WAV含16/24位、44.1/48/96kHz、单/双声道。提取源文件、原始路径到目标包映射及日志在 Saved/BattleSoundImport；SoundWave重导入源路径指向该提取目录，如清理Saved需从归档重新提取后指定源文件。

验证：4145个SoundWave全部导入并可重新加载，失败0、零时长0；导入时长与源文件实际PCM数据长度差异均在0.02秒以内。全部资产匹配Git LFS规则，见 [验证报告](BattleSoundValidation.json)。源包2975个WAV的头部声明长度超过实际文件数据，UE按可用数据截取读取，问题列表见 [源文件审计](BattleSoundSourceWaveAudit.json)。该检查不能证明原音频尾部完整，也不能代替试听，原包未修改。本轮没有修改C++、模块或Target，未重新构建；未逐条人工试听，也未验证游戏内混音、空间化、PIE或Cook/打包。

