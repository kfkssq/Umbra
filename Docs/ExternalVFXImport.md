> 当前状态（2026-11-15）：按用户要求移除Coloso及其附带ParagonPhase资产；石化复苏升空Niagara引用已清空，配置/预览/验证脚本同步更新。下文涉及它们的导入和自动播放记录仅为历史，不代表当前可用资源。保留ProjectileHitVFX与NiagaeaBigVFXPack。

# 外部特效包导入（2026-11-15）

## 内容浏览器入口

| 用户目录 | 项目路径 | 内容 |
|---|---|---|
| a251_魔法弹道 | `/Game/Asset/ProjectileHitVFX` | 弹道、命中 Niagara、贴图/材质及演示资源 |
| a316_法师特效：TRAIL | `/Game/Coloso/Trail` | 轨迹/弹道特效和示例地图 |
| a316_法师特效：精灵包 | `/Game/Coloso/Sprite` | Sprite 特效和示例地图 |
| a316_法师特效：MESH FX | `/Game/Coloso/Mesh` | Mesh 特效和示例地图 |
| ue0861 | `/Game/Asset/NiagaeaBigVFXPack` | 大型法术特效和示例地图；保留源包 Niagaea 拼写 |
| 300+ Flat Icons Skills | `/Game/Asset/Icons/flat_skills_icons_color`、`flat_skills_icons_no_color` | 源包646个图标均有同路径对应文件，保留已有版本，不重复覆盖 |

三个 Coloso 工程共同附带 `/Game/ParagonPhase` 演示角色资源，按原路径去重保留。原包累计4478个资产文件，去重1982个，其中旧版 `Paragon_Proto_Retarget`（Rig类在UE5.8不可加载）不迁移，实际导入1981个包。图标只核对路径存在，不主张与原包逐字节相同。

## 配置与使用边界

- `Umbra.uproject` 启用 `NiagaraFluids`（部分 ProjectileHitVFX 使用流体模块）及 `XRBase`（附带 Phase 演示角色的旧VR重置节点）。未导入源工程的 Config，不覆盖 Umbra 输入、默认地图、渲染设置或 GameMode。
- 资源保持原始参数；尚未接入现有技能。正式技能仍以自身 DA 的阶段引用与 Scale/Offset 配置为准，导入包不覆盖技能调参。
- 使用时双击 Niagara System 预览，再按需要配置 Skill DA 的 `ActiveNiagara` / `StrikeNiagara` / `ProjectileNiagara` / `ImpactNiagara`。同阶段不要同时配置 Cascade 与 Niagara；循环系统用于有清理生命周期的阶段，命中/释放应使用能自行结束的系统。
- 源包演示角色/控制器依赖自己的旧输入映射，存在 Jump、移动和 F1–F16 等未配置输入警告；本项目未新增这些全局绑定。演示地图的交互行为待编辑器确认，不能据此认为正式角色已经使用新特效。

## 来源与保留记录

来源为用户提供的 `C:/baidunetdiskdownload` 六个RAR文件。Coloso三个源工程标注UE5.3；其他纯资产包的原引擎版本未确认。通过本机Launcher安装清单确认UE5.8.2（56702186），在 `Saved/VFXImport/Stage` 临时工程检查，再由该版本编辑器的 AssetTools 迁移并保存到 Umbra。未通过文件系统替换项目已有二进制资产。

源文件及教程/说明仍留在下载目录；解包副本、完整包清单、SHA256和迁移日志在 `Saved/VFXImport`，不提交生成目录。可追踪的来源摘要见 `ExternalVFXSources.json`。未在压缩包中找到独立许可文件；来源、作者和商业使用授权仍以原购买/下载凭证为准，下载目录名称不构成授权证明。

## 验证

可重复只读加载检查：`Scripts/verify_external_vfx.py`，由匹配编辑器以 Python commandlet 执行；输出 `Saved/VFXImport/umbra-validation.json`。

初次源包检查发现8条失效软引用（3条旧纹理路径、5条旧Phase预览网格路径），目标复验仍保留这8条记录，无缺失硬依赖。旧Rig不迁移。新版迁移器曾出现蓝图搜索索引 ensure、地形地图重复加载引用和DialogueWave自定义版本序列化问题；通过同一UE5.8.2的兼容迁移路径（`AssetTools.UseNewPackageMigration 0`，只作用于临时进程）补齐281个未保存资源，未覆盖已存在资源。补齐运行返回0，0错误/0警告。未将此控制台设置写入项目配置。

2026-11-15本轮结果：

- `UmbraEditor Win64 Development` 构建成功，使用Launcher清单对应UE5.8.2；工具链有非首选MSVC版本提示。未改动模块/Target，无需重生成IDE文件。
- Umbra目标工程Python commandlet退出0，1981/1981包加载成功，64个NiagaraSystem、27张World、11个NiagaraEmitter；失败加载0、缺失硬依赖0。摘要见 `ExternalVFXValidation.json`。
- 目标日志0错误/30警告，主要为源包演示蓝图未配置的旧输入映射；没有将演示输入写入Umbra全局配置。
- 初次临时工程迁移日志中 `NS_MeteoriteStraight` 有距离场相关编译警告。Umbra既有 `r.GenerateMeshDistanceFields=True`，目标加载复验没有该警告，但未执行GPU编译/渲染专项验证，不能据此判定该系统最终画面正确。
- `.uasset`、`.umap` 命中现有Git LFS规则；未增加新的二进制扩展类型。没有提交或推送。
- 未运行PIE、视觉比对、GPU性能测试、Cook/打包或 `Umbra.*` 游戏逻辑测试；本次仅导入资源并启用依赖插件，没有接入正式技能。地图演示、蓝图交互与实际特效外观仍待编辑器确认。

视觉验收：打开上述内容目录，分别预览轨迹、Sprite、Mesh、ProjectileHitVFX与大型法术各一个Niagara；检查粒子、材质、透明混合与生命周期。再在独立测试地图PIE验证，GPU流体需要实际渲染，NullRHI加载检查不证明视觉或性能正确。暂不改动正式技能或项目默认地图。

## 2026-11-15 演示关卡自动播放

通过UE5.8.2运行 `Scripts/configure_vfx_demo_autoplay.py`，将Coloso的15张关卡及NiagaeaBigVFXPack的5张单项关卡内LevelSequenceActor.PlaybackSettings.AutoPlay设为true，保存并重新加载检查通过。原循环次数、播放速度、摄像机切换、GameMode与全局输入保持原值；Coloso原为无限循环，大型法术单项原为单次播放。

使用：打开具体演示地图后点击“播放”或“模拟”即启动序列；仅打开编辑地图不会启动游戏时序。大型法术播完后停止并再次播放即可重看。ProjectileHitVFX的ProjectileShowCase地图26个Niagara组件原本均AutoActivate=true，无需修改。MAP_ALL和Projectile_interaction没有直接放置可开启的演示序列，不作为逐项自动展示入口；查看具体效果请选择单项地图或ProjectileShowCase。

脚本只保存发生修改的20张地图，保存前备份位于Saved/VFXImport/BeforeAutoplay-*；全量检查记录为Saved/VFXImport/autoplay-result.json，日志autoplay-configure.log。无C++或模块改动，本轮未重新构建；未逐个检查渲染效果或GPU性能。

补充验证：Projectile_01_Heal在独立UE5.8.2编辑器的NullRHI PIE中自动启动Ex_01_Projectile_SE_Heal，运行时SequencePlayer.is_playing为true。记录Saved/VFXImport/autoplay-pie.json，验证进程已退出。此检查证明自动触发，不证明GPU画面或所有地图视觉正确。

## 2026-11-15 移除 Coloso 与 Phase

用户明确要求删除Coloso，并追加确认删除独立ParagonPhase目录。编辑器审计192个Coloso包和1247个Phase包，唯一外部引用为DA_StoneRecovery.RecoveryAscendNiagara，已清空并保存；技能描述删除“光柱”措辞。配置脚本不再恢复该引用，预览候选移除该资源，自动播放与外部资源验证脚本仅覆盖保留包。原始下载包不删除。删除前完整备份位于Saved/VFXImport/BeforeRemoveColoso-*和BeforeRemovePhase-*。

保留ProjectileHitVFX和NiagaeaBigVFXPack共542个包；删除后加载复验通过，缺失硬依赖0，源包的3条旧纹理软引用仍保留。Docs/ExternalVFXValidation.json更新为当前结果，来源摘要保留已删除包的历史来源标记。删除后PIE发现旧校验强制要求升空Niagara，已将其改为可选视觉效果；运行时原有空值保护保持不变。UmbraEditor Win64 Development重新构建通过，未改模块/Target，未Cook。

最终验证：新进程Asset Registry全项目扫描，指向/Game/Coloso及/Game/ParagonPhase的硬/软依赖均为0；两目录均已不存在，DA_StoneRecovery升空引用为空。构建成功，Umbra.Skills六项通过；渲染PIE完整释放通过（隐藏、2500cm升空、落地伤害/治疗、吼声、镜头/碰撞恢复）。起手中断用例失败于damage before landing，后续隐藏/下落中断未执行，不声明中断测试通过。证据Saved/VFXImport/removal-final-audit.json、removal-automation.log、removal-smoke-fixed.log和Saved/SkyRecovery/pie.json。初次PIE暴露强制特效校验并已修正；未验证打包或多人。
