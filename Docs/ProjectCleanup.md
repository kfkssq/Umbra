# 项目废弃文件与本地副本审查（2026-12-02）

后续 2026-12-08 全工程结构/依赖审计与缓存、导入暂存清理见 [ProjectAudit20261208.md](ProjectAudit20261208.md)。下文是 12 月 2 日的历史执行记录，保留范围和验证结果不代表后续状态。

用户授权清理旧地牢样本和已导入资源的本地重复副本。本轮检查 Umbra（不遍历 `.git` 对象）、Downloads、`C:/baidunetdiskdownload`，共126,339个文件，目录扫描未报读取错误；UE5.8.2 初始注册表共30,499个资产包。不代表扫描整台电脑、其他盘或 Epic VaultCache，也不代表逐项人工验收所有素材。

## 已执行

以下删除量按清理前文件逻辑大小计算，共 **42,224,752,426 字节（39.32 GiB，42.22 GB）**；不是按磁盘空闲空间差计算。当前工程的 Binaries、Intermediate、DDC、IDE配置和正式素材保留。

| 类别 | 删除范围 | 大小 |
| --- | --- | ---: |
| 历史构建副本 | 9个历史验证工程中的18个 Binaries/Intermediate 目录 | 27.74 GiB |
| 导入暂存工程 | HallowedDepths、AOE两份、DarkKnightMF、UndeadHit、DarkKnightBlink、SlashElemental、NeutralPacks，共8个 Stage 目录 | 7.72 GiB |
| 已导入下载归档 | HallowedDepths、Dark_Knight、Undead Knight、Ultimate Hit Reaction、Barbar、Perfect Fire，共6个文件 | 3.86 GiB |
| 完全重复的下载音频 | 16个文件，每个在项目内仍有相同 SHA256 的原始文件 | 7.67 MiB |

完整绝对路径、字节数、归档哈希、保留目标及依据见 [ProjectCleanupManifest.json](ProjectCleanupManifest.json)。删除前检查路径边界、重解析点和下载文件哈希；删除后逐项确认路径不存在。未递归删除整个 Downloads 或百度下载目录。

归档与导入后的 uasset 并非字节相同：本轮归档 SHA256 与来源记录核对，迁移完成情况依据已有导入验证报告，当前项目目标目录仍存在。没有重新逐个加载这些包的全部资产。下载音频的16项则是原始文件逐字节哈希相同。已删除归档不再支持原路径直接重新导入；需重新下载或使用留存来源。文档中此前“保留原归档/Stage”属于历史状态，以本清单为准。

## 地牢退役

已通过 UE 编辑器删除以下8张自建地图及6个仅供样本使用的材质：

- AshenMonastery：`L_AshenMonastery_Greybox`、`L_AshenVigil_Demo`、`L_AshenVigil_Rogue`。
- HallowedDepths：`L_HallowedDepths_CombatLab`、`L_HallowedDepths_CombatShowcase`、`L_HallowedDepths_DungeonSkeleton`、`L_HallowedDepths_LinearDemo`、`L_HallowedDepths_ModularSamples`。
- 材质：`M_Greybox_Boss/Floor/Path/Side/Wall` 和 `M_Samples_Backdrop`。

14个包共约25.11 MiB，保留 SHA256 校验恢复副本 `Saved/ProjectCleanup/DungeonRecovery`，所以这部分不计入净释放量。默认地图 `L_Prototype`、角色工作台、敌人审查关卡、SkillLab、供应商原始地图均保留；`Content/Asset/HallowedDepths` 是来源素材包，不随自建样本删除。

执行入口 [cleanup_retired_dungeons.py](../Scripts/cleanup_retired_dungeons.py) 默认只审计，显式 `-ApplyRetiredDungeons` 执行。原生编辑器辅助入口为 `UUmbraAssetOrganizationLibrary::DeleteRetiredDungeonSamples`，限定两个样本目录、资产数量和无外部引用条件。Python强制删除曾返回成功但地图文件仍在，最终改用引擎 `ObjectTools::DeleteAssets` 完成地图删除；以独立进程和磁盘结果为准。没有在文件系统直接改写或移除正式 Unreal 二进制资源。

旧地牢作者/预览脚本和历史文档保留为实现记录，已在主要文档标注退役，不应再次执行生成旧地图。`Source/Umbra/Dungeon` 的 Demo/Cutaway 类型及编辑器历史入口尚保留，不宣称已完成死代码移除；反射类型、脚本工具及后续地图复用需单独评估。

## 已审查但保留的主要候选

| 项目 | 清理前大小 | 保留依据或下一步 |
| --- | ---: | --- |
| `Saved/EquipmentImport/DCX` | 15.26 GiB | 包含 Cache、Runs、Shared；装备导入/重建源是否均可再生尚未逐项证实，不能与正式装备一并清理 |
| `Content/EquipmentImport` | 14.53 GiB | 其中包含正式装备导入数据；目录名含Import不表示废弃 |
| `Saved/VFXImport` | 5.79 GiB | 混合已拒绝 Coloso、旧解包与备份；原始包并非全部在当前项目，需按文件清单进一步核对 |
| `Saved/ParagonMinionsCleanup/Backup` | 4.48 GiB | 上次删除的恢复备份，非当前项目第二份完整资源 |
| `.vs` | 3.09 GiB | 可再生成IDE缓存，未判定为废弃工程；本轮不重置工作环境 |
| `Saved/VFXOrganization/BeforeMove-*` | 约2.44 GiB | 三份旧迁移恢复备份，本轮未删除 |
| `SourceArt`、`SourceAssets` | 见磁盘清单 | 创作源文件、导入原件、许可信息；不能因Content已有成品就全部删除 |
| `Saved/BattleSoundImport/Source` | 0.99 GiB | SoundWave重导入源；Unity归档还有未导入代码、字体等，未按完整重复包删除 |
| SlashTrail/StylizedSlashes 原归档 | 见磁盘清单 | 存在跳过旧Rig或额外FBX/PNG源文件，未按完整重复原件删除 |
| Dark Knight 的FBX/OBJ/Unity版本 | 见磁盘清单 | 文档明确未导入，不在本轮6个归档删除范围内 |

初始依赖审计另得到 **11,242个供应商候选包，约5.95 GiB**。这是“当前根集合未可达”，不是“以后不会使用”：包括Greystone、HallowedDepths、SlashTrail、Teleportation、动作库和音效库。脚本动态路径、未来调参素材和包内演示均可能有用，因此未自动删除。审计把项目自有资产和运行时 Source/Config 路径设为根，遍历硬/软/管理/searchable依赖；Scripts及编辑器工具引用另外记录。此候选数是删除地牢前快照，不能与释放量相加。

## 验证与证据

- 匹配 Launcher 安装记录和 `.uproject` 的 UE5.8.2；`UmbraEditor Win64 Development` 完整构建成功。仅新增编辑器维护方法，未修改运行时战斗规则、模块或Target。
- 新编辑器进程扫描全部注册表：14个目标不存在，剩余包对这些路径的硬/软/管理/searchable引用为0，磁盘文件不存在。
- `L_Prototype` 最小 PIE 8秒通过，存在 `BP_UmbraPlayerCharacter`；未保存该地图。
- 已检查日志；存在既有Python属性同名、旧Rig、Niagara合并以及完整编辑器启动Condition failed等警告/错误，未宣称全项目日志无问题。删除命令最终退出码0。
- 本轮没有完整Automation、战斗交互回归、人工视听、Cook/打包、多人或全资产重导入测试。
- 初始沙箱Git LFS子进程失败；随后正常权限下 `git status` 成功，项目原有大量未提交修改保留。未提交、推送或清理Git历史。
- 执行证据：`Saved/ProjectCleanup/{disk-inventory.json,local-plan.json,deleted-False.json,deleted-True.json,dungeon-recovery.json,dungeons.json,verification.json,verification.log}`。初始资产审计在 `Saved/AssetCleanup/audit.json`。

