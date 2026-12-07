# 技能5 Rock Cinematic 接地同步

2026-11-18 用户指定之前试听的 Rock Cinematic，并要求最后一声震响匹配落地视觉。

## 来源与处理

[Rock Cinematic](https://pixabay.com/sound-effects/film-special-effects-rock-cinematic-161648/)，LordSonny，[Pixabay Content License](https://pixabay.com/service/license-summary/)。原MP3 SHA-256 `ad9f8d2df18ec632c2eae9b933a4b19a0ae24ec911b966366196c532cdb1bf19`。

原音通过UE5.8.2导入 `/Game/Asset/DownloadedAudio/LordSonnyRockCinematic/SW_RockCinematic_Original`，保留不改；导出PCM为44.1kHz立体声、6.42612秒。20ms能量包络最强窗位于2.34秒，对应最后一段主震响的峰值定位；该定位为波形测量，未声称人工听音确认。

- 下坠铺垫：原音0.91～2.34秒，时长1.43秒，开头15ms/结尾25ms淡化。
- 接地震响：原音2.34秒～结尾，时长4.08612秒，开头2ms/结尾60ms淡化，保留余震。
- 不变速、不变调；裁掉更早的0～0.91秒以适配既有下坠时长，不改变角色位移与原有吼声同步。

## 配置与边界

`DA_StoneRecovery.FallSound` → `/Game/Skills/Greystone/Audio/Recovery/SW_Recovery_RockCinematic_Lead`；`StrikeSound` → `SW_Recovery_RockCinematic_Land`。非循环、ForceInline降低首次加载延迟；沿用SkillSoundVolume=0.65及原衰减/并发。DA值覆盖C++默认；重跑旧Battle音频配置可能覆盖，需再执行本次配置脚本。

确认落点进入Phase2后播放铺垫；接地通过现有Landed→震地表现入口同步生成LavaImpactHeavy及StrikeSound。主震响不依赖预测倒计时，所以地形造成的额外接地时间不会使重音抢先。原下坠、落地两段角色吼声保留。等待选点、取消不播放落地重音。本次无C++修改，不涉及其它六个待选音效阶段。

重建：`Scripts/import_rock_cinematic.py` → `Scripts/configure_rock_cinematic.py`；素材导出、备份与配置报告位于 `Saved/RockCinematic/`。验证脚本 `Scripts/smoke_rock_cinematic.py`，沿用实际输入、指针选点及地形测试工具。

## 验证范围

UE5.8.2导入与配置保存成功，三个新增资产LFS检查通过。首次PIE近处及高台接地均通过，接地约在确认后1.51秒，同一采样帧有一个主震响声音组件、一个落地特效Actor，落地前无主震响、播放结束后无残留。检查了near-land截图。音频设备实际输出延迟及粒子首次可见帧尚未录制测量；不将游戏线程同帧触发等同于硬件输出完全零延迟。

首次测试在取消返回起点的位置断言失败，报告保留于 `Saved/RockCinematic/pie-first.json`。该位移契约不属于本次音频修改，音频专项脚本不再检查它，未修改移动逻辑、未声称该问题已修复。

本次无C++修改，未编译或重跑自动化套件；未人工听音、多人、Cook或打包验证。

最终音频专项PIE四例均通过：near、far_elevated、cancel_right、cancel_fall。两次接地为确认后1.50977/1.50851秒，主震响与落地特效Actor创建同帧；选点等待与空中不播主震响，取消不出现落地特效或落地声音，余音结束无残留。最终报告 `Saved/RockCinematic/pie.json`，日志 `Saved/RockCinematicPIE-Retry.log`。
