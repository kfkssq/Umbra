# AOE / Barbarian 特效资源（2026-11-16）

> 2026-12-02：本地导入暂存/下载副本的当前保留状态以 [清理记录](ProjectCleanup.md) 和清单为准；下文原路径与“保留”描述为导入时的历史状态。正式素材目录保留。

| 资源包 | 目录 | 演示地图 |
|---|---|---|
| AOE and Spell Decal VFX | `/Game/Asset/__AoeVFX` | `/Game/Asset/__AoeVFX/Demo/InterAction_DemoScene_AOE` |
| ARPG VFX - BarbarianWarrior | `/Game/Asset/Barbar` | `/Game/Asset/Barbar/Maps/Showcase` |

查看方式：内容浏览器打开 `内容/Asset`，进入上述目录并双击地图。动态演示可点击播放或模拟；单个 Niagara 可在对应资源编辑器预览。原包 Blueprint 父类、图表交互和演示按键待编辑器确认，不保证原包演示交互与 Umbra 默认角色/UI 隔离。

来源为用户下载目录的 7z / RAR 原包。压缩包SHA256、文件清单统计见 [来源记录](AoeBarbarianSources.json)。AOE含409个uasset和1张地图，Barbar含222个uasset和1张地图，源文件共633个包，其中3个为旧重定向；实际导入630个资源包。压缩包中未发现独立许可文件，原始下载文件保留，来源/授权以原购买下载凭证为准。

通过UE5.8.2临时工程加载原路径，再使用AssetTools重命名到Asset目录、保存依赖，最后用引擎迁移API导入Umbra。临时工程启用NiagaraFluids和网格距离场，与Umbra既有配置一致；未复制源Config或修改项目全局设置。临时副本、脚本及日志在 `Saved/AoeBarbarianImport`。没有替换正式技能或已有资源。

验证：临时工程及Umbra正式工程630个资产均加载成功，硬依赖缺失0，旧目录引用0。原包相机震动Blueprint及生成类软路径已修复。仍保留1条原包缺失软引用：MI_Refraction_Inst → /Game/Test/03/CurveAtlas，未补造测试资源。共53个NiagaraSystem（文件夹或PS前缀不代表Cascade），完整类型与逐包记录见 AoeBarbarianValidation.json。

本轮没有修改C++、模块或Target，未重新构建；未做PIE交互、逐个特效画面、性能、Cook/打包或多人验证。


