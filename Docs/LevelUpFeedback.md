# 升级反馈

2026-11-23：用户选定 L1（Bastianhallo / Level up）音效；用户随后提供本机 Vefects.7z，已导入 V1 并配置金色升级特效。

## 运行规则与配置

- `UUmbraProgressionComponent::GrantExperience` 在权威端结算后比较前后等级，仅等级提高时调用拥有者 `ClientLevelUp`。单次经验奖励跨多级合并为一次通知，参数为最终等级。
- 初始化、属性复制、普通经验增长、无效奖励和满级后的奖励不产生升级声音。客户端通知不修改等级。
- `ClientLevelUp` 通过中央音频库 `LevelUp` 事件播放，仅拥有者听到，非空间化；不锁定移动或攻击，不修改经验条内容。
- 声音引用、音量与音高配置在 `/Game/Asset/Audio/Libraries/DA_Audio_Default`：Character 分类，Volume 0.7，Pitch 1.0，无裁剪；事件冷却 0.1 秒。最终增益仍受已有分类音量影响。控制器 AudioComponent 的 LibraryOverride 如存在则优先于默认库。
- 原始导入资产 `/Game/Asset/DownloadedAudio/Freesound/Bastianhallo/SW_LevelUp`。下载的是公开 HQ OGG 试听文件，不冒充登录下载原件；原文件保存在 `SourceAssets/BastianhalloLevelUp/LevelUp-hq.ogg`。
- 来源 https://freesound.org/people/Bastianhallo/sounds/682633/ ，CC0 1.0。机器可读的下载地址、哈希与实际时长由 `Scripts/configure_level_up_audio.py` 写入 `Docs/LevelUpAudioSource.json`。

## 验证

- `Scripts/configure_level_up_audio.py`：UE 导入、时长断言、中央音频库事件配置并保存。
- `Scripts/smoke_level_up_audio.py`：PIE 先加 99 XP 不升级，再加 1 XP 升至 2 级；随后加 400 XP 跨至 4 级，最后再加 1 XP 不升级。日志应只有两次 LevelUpFeedback 和两次 LevelUp AudioDispatch。
- 当前运行结果见 `Docs/Progress.md`；未验证的项目不能由脚本存在推断为通过。
- 多人 PIE、打包与主观音量混音尚未验证；本次配置 Niagara 升级动画，不包含角色骨骼动作。


## Vefects 金色视觉配置

- 来源与归档哈希见 [VefectsLevelUpSource.json](VefectsLevelUpSource.json)。先在 UE 5.8 临时项目按原根加载，再用 EditorAssetLibrary.rename_directory 迁移并运行 ResavePackages fixupredirects；最后将最终目录原样复制到主项目。
- 资源根 `/Game/Asset/Vefects/Level_Up_VFX`；控制器蓝图 `BP_UmbraPlayerController` 的 `LevelUpEffect` 指向 `Shared/Particles/NS_Level_Up_FULL_Custom`，`LevelUpEffectScale=0.7`，蓝图覆盖 C++ 默认值。空引用禁用视觉，保留声音。
- `Shared/Materials/MPC_CustomColor`：Color_01=(1,0.48,0.035,1)，Color_02=(1,0.72,0.20,1)，线性 RGB。同时将所有 Custom 材质实例的 Color 01/Color 02 设置为上述 RGB，保留各自原 alpha。实际粒子使用材质实例向量参数，不能只修改演示用 MPC。
- 与 L1 在同一个拥有者 ClientLevelUp 通知中启动，附着角色根组件并下移胶囊半高，位于脚下；仅本地拥有者显示。自动销毁，另设 6 秒硬性清理，不改变移动/攻击。资源包自带音效未接入。
- 导入包的 Demo 材质引用缺失的 Anime_Stylized_VFX 三张 Metrics_Grid 贴图；保留原包并记录，不影响所选升级系统的递归依赖。演示场景不作为游戏地图。
- 配置脚本 `Scripts/configure_level_up_vfx.py`；PIE 回归脚本 `Scripts/smoke_level_up_vfx.py`。
