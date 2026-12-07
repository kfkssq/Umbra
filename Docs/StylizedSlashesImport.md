# Stylized Slashes Vol.1 - Niagara（2026-11-16）

目标目录：`/Game/Asset/StylizedSlashesVol1`。演示地图位于 `Maps`：

- `Map_StylizedSlashesV1_CrossSlashes`
- `Map_StylizedSlashesV1_EzrealSlashes`
- `Map_StylizedSlashesV1_GroundSlashes_ShowcaseAll`
- `Map_StylizedSlashesV1_GroundSlashes`
- `Map_StylizedSlashesV1_KassadinSlashes`

内容浏览器进入上述目录，双击地图后播放或模拟。效果造型、演示交互及蓝图行为待编辑器确认；没有替换正式技能或修改全局GameMode。

来源：用户下载目录 `VFX_0238_刀光剑气斩击特效Stylized Slashes Vol.1 - Niagara/Stylized Slashes Vol.1 - Niagara 5.0+.rar`，SHA256见 [来源记录](StylizedSlashesSources.json)。源包150个uasset和5个umap，另含16个FBX及44个PNG源文件；原始归档及临时解压副本保留。未发现独立许可文件，授权/归属以原购买下载凭证为准。

使用项目对应UE5.8.2，在临时工程按原路径加载，再通过AssetTools整理到Asset并迁移到Umbra。不直接改写二进制，不复制源Config。日志与临时工程位于 Saved/StylizedSlashesImport。

验证：临时工程与Umbra中155个资源均加载成功，缺失硬依赖0、旧目录引用0；包含34个NiagaraSystem和5张地图。完整清单见 [验证报告](StylizedSlashesValidation.json)。原包保留1条缺失软引用：BP_Niagara_Respawner → /Game/MagicAbilitiesVol2/Blueprints/BP_Niagara_Respawner，没有补造该外部资源。未修改C++、模块或Target，未重新构建；未做PIE、逐个画面、性能、Cook/打包或多人验证。

