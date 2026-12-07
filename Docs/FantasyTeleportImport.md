# Fantasy VFX Collection 2 与 Teleportation FX（2026-11-15）

## 当前入口

| 包 | Content目录 | 导入数量 | 特效类型 | 演示地图 |
|---|---|---:|---|---|
| FANTASY VFX COLLECTION '2' | `Asset/FANVFXCollection2` | 185 | 89个Cascade ParticleSystem | `/Game/Asset/FANVFXCollection2/1_Scene/Preview_Scene` |
| Teleportation FX | `Asset/TeleportationFX` | 308 | 24个NiagaraSystem及附带蓝图/角色演示资源 | `/Game/Asset/TeleportationFX/Map/Overview` |

Fantasy粒子位于`5_ParticleSystem`，使用Cascade编辑器预览，接入技能时选对应Cascade字段，不能填入Niagara字段。Teleportation的Niagara可按需要接入Niagara阶段字段。此次只导入素材，没有替换正式技能、修改GameMode或全局输入；原包蓝图父类/图表行为及地图交互待编辑器确认。未保证打开地图就会自动运行演示。

## 来源与处理

源文件位于用户的`C:/baidunetdiskdownload`：Fantasy ZIP与Teleportation的`5.3+Teleportation FX.rar`。同目录5.2版未重复导入。源工程5.3，通过本机Launcher记录对应的UE5.8.2（56702186）迁移。来源SHA256、工程信息和导入数量见[来源摘要](FantasyTeleportSources.json)。压缩包未发现独立许可文档；保留原下载文件，许可/作者归属以原购买下载凭证为准。

- Fantasy压缩包外层为`FantasyVFXCollection2`，原始内部依赖要求`/Game/FANVFXCollection2`（现已通过编辑器迁至`/Game/Asset/FANVFXCollection2`）；在新临时工程按原始引用路径准备，避免错误目录产生大量断链。
- `2_Texture/ue.uasset`为0字节文件，非有效UE资产，未导入。
- Fantasy预览地图引用未随包提供的`4_StaticMesh/Test/Idle`，加载时还尝试读取不存在的`/Game/FantasyVFXCollection/0_Scene/PreView_Sq`。在临时副本通过编辑器加载并保存地图清理无效引用；没有凭空补造原作者演示动画/序列，原压缩包保留。单个粒子可独立预览，演示完整性不作保证。
- Teleportation附带的`Demo/Mannequin/Animations/ThirdPersonRun`缺失所需UE4骨架；编辑器注册表确认无其他资源引用它，因此跳过，未替换骨架或改造动画。
- 使用UE5.8.2的AssetTools兼容迁移路径（只在本次进程设置`AssetTools.UseNewPackageMigration 0`），保留包路径、不覆盖现有资产。未复制源Config，没有新增插件或修改项目配置。
- 临时副本与完整迁移日志保存在`Saved/NewVFXImport`，不提交生成数据。

## 本轮验证

- 493个包迁移完成，目标文件缺失0；迁移commandlet 0错误/0警告。
- 更新`Scripts/verify_external_vfx.py`检查保留的四个特效包，共1035个包全部加载成功，失败0、缺失硬依赖0；目标日志0错误/22警告，包含既有弹道演示的旧输入映射警告。
- 目标仍有29条源包缺失软引用：既有大型法术包3条，新增Teleportation附带角色的预览网格/姿态等26条。完整列表与资产类型清单在`ExternalVFXValidation.json`。这些资源加载成功不等于演示角色和动画全部可用。
- 新增`.uasset`、`.umap`均匹配既有Git LFS规则。
- 未验证渲染画面、PIE演示交互、GPU性能、Cook/打包或多人。本轮未更改C++/模块/Target，未重新构建。未恢复已删除的Coloso或ParagonPhase资源。

