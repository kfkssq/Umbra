# 特效资产目录整理（2026-11-16）

四个资源包统一存放在 `Content/Asset`，在内容浏览器中打开 `内容 → Asset`：

| 资源包 | 当前目录 | 查看入口 |
|---|---|---|
| 弹道与命中 | `/Game/Asset/ProjectileHitVFX` | `Demo` 下演示地图；`NS` 下 Niagara |
| 大型法术 | `/Game/Asset/NiagaeaBigVFXPack` | `Map` 下演示地图 |
| Fantasy VFX Collection 2 | `/Game/Asset/FANVFXCollection2` | `1_Scene/Preview_Scene`；`5_ParticleSystem` 下 Cascade |
| Teleportation FX | `/Game/Asset/TeleportationFX` | `Map/Overview` |

今后第三方资产默认导入 `Content/Asset/<资源包名>`，保留包内结构和来源记录。源包依赖固定路径时先在临时工程按原路径导入，再用 Unreal Editor 移动并修复引用。此约定已写入根目录 AGENTS.md；并非修改 Unreal 的通用导入对话框默认路径。

本次使用 UE5.8.2 的 AssetTools 重命名与编辑器保存、删除 API 完成整理。同步更新技能资产引用、脚本与文档路径；没有直接改写二进制内容。移动前备份保留在 `Saved/VFXOrganization/BeforeMove-*`。现有其他 Asset 子目录未重组。

验证：Win64 Development UmbraEditor 构建成功，Rider 工程文件已刷新。1032个实际资源包全部加载成功，加载失败0、缺失硬依赖0；全项目注册表硬/软包依赖中旧目录引用0，旧目录剩余资产文件0。原1035个清单含3个旧重定向，清理后实际内容保持完整。报告见 [资产清单](ExternalVFXValidation.json)，本地日志及备份位于 `Saved/VFXOrganization`。

仍有源资源遗留的28条缺失软引用（预览网格、姿态等），不代表新增断链。未逐张人工验收演示画面，未验证Cook/打包、GPU性能或多人。

最小PIE验证：L_Prototype中真实槽位1输入、瞄准确认、新路径Niagara激活、命中伤害与弹体清理共12项检查通过。报告 Saved/VFXOrganization/PIE/pie.json；未将截图作为人工画面验收。

新增两个包：Asset/__AoeVFX 和 Asset/Barbar，入口与验证见 [导入记录](AoeBarbarianImport.md)。

新增 Slash Trail Elemental：Asset/SlashTrailElemental，见 [导入记录](SlashElementalImport.md)。

新增 Asset/StylizedSlashesVol1，包含5张演示地图，详见 [导入记录](StylizedSlashesImport.md)。

战斗/魔法音效统一存放在 Asset/BattleSoundLibrary，见 [导入记录](BattleSoundImport.md)。
