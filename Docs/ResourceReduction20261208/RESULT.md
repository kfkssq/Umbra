# 01、02 资源精简执行结果（2026-12-08）

仅执行用户选定的 01 HallowedDepths、02 Gideon，范围来自本次未推送锚点 `6b3f9b91` 的上传候选。其余编号保留，未按“未引用”推断扩展删除范围。

| 项目 | 结果 |
|---|---|
| HallowedDepths | 原目录 658 个文件移除；其中 105 个 Manny 依赖经 UE 编辑器迁移保留 |
| Gideon | 删除 1,831 个商人无依赖资源；保留 132 个商人依赖资源 |
| 净减少 | 2,384 个资源文件，5,141,473,557 字节（4.788 GiB） |
| 其他已有资产变化 | 仅 TeleportationFX 的恢复版 SKM_Manny 更新迁移后的引用 |

## 保留与来源

`/Game/Asset/TeleportationFX/Demo/Characters/Mannequins/Meshes/SKM_Manny` 仍需原 HallowedDepths 的骨架、材质、动画及控制绑定资源。105 个依赖从 `/Game/Asset/HallowedDepths/Demo/Characters/Mannequins/` 迁移至 `/Game/Asset/TeleportationFX/RecoveredManny/`，保留相对目录与来源，不将其误记为 TeleportationFX 原厂内容。原包来源、原始压缩包哈希继续见 [导入记录](../HallowedDepthsImport.md)。未推断或新增授权许可。

Gideon 保留清单见 [02-Gideon-KEEP.txt](02-Gideon-KEEP.txt)，包括商人网格、材质、骨架、休闲待机、四个转身动画、三个对话音频及其依赖；132 个文件 SHA256 与清理前完全一致。

## 实施与保护

所有资产迁移、保存与删除均经 UE 5.8.2 编辑器接口完成。先检查整批待删资源无保留资源的外部引用，再删除内部相互引用的集合；未使用 ForceDelete 替换保留对象引用。资源对象计数可大于文件数，按实际文件与注册表包核对结果。

本地 `Saved/ResourceReduction20261208/Recovery/` 保留全部 2,622 个原文件及 SHA256 清单，不提交生成目录。复现脚本为 `Scripts/reduce_hallowed_gideon.py`；它依赖本地审批计划和备份清单，并限制目标路径及迁移范围。编辑器辅助代码随项目保留。构建时暴露的同名 `Place` Unity 编译歧义，已用三处显式命名空间限定修正；未修改技能布局参数。

## 验证

- `UmbraEditor Win64 Development` 完整构建成功。
- 全新编辑器进程扫描 30,166 个 `/Game` 包，缺失依赖 0；HallowedDepths 原目录资源 0，Gideon 精确保留 132 个。
- 商人蓝图编译为 `BS_UP_TO_DATE`。
- 105 个迁移资源及预览网格的归一化属性核对：骨架、姿态和重定向姿态数据无变化；生成 GUID 与编译缓存差异单独记录。
- 28 个迁移动画、220 帧、33,000 个骨骼变换与原文件比较通过，最大误差为 0（容差 0.00001）。
- Git 差异确认 2,489 个原文件删除、105 个迁移文件新增、1 个预览网格修改；其他 Content、运行时 `Source/Umbra` 和 `Config` 无变化。

商人渲染 PIE 41 项检查通过，涵盖待机、转身、招呼语音及重复节流、悬停、靠近后对话、商店切换、退出与 HUD 恢复、铁砧交互和碰撞。首次测试使用 `-nosound` 导致语音检查无效；第二次受编辑器后台限速影响，悬停时序失败。启用声音并临时禁用测试进程的后台限速后，全部检查通过，未修改游戏行为以迎合测试。

独立交易渲染 PIE 37 项检查通过，涵盖现有商品目录、报价、金币补差、原子结算、装备身份与属性保留、堆叠、重开库存及过期报价拒绝。未执行全量 Cook/打包、多人、完整自动化套件或全部资源人工视觉验收；以上检查不能替代完整游戏验收。

主要验证结果及迁移路径归档在 [result.json](result.json)。完整本地证据保存在 `Saved/ResourceReduction20261208/`：`final-verification.json`、`migration-result.json`、`animation-validation.json`、`scope-verification.json`、`GideonPIE/pie.json`、`TradePIE/trade-pie.json` 及各编辑器日志。候选 manifest 与编号清单是清理前快照，已删除路径不表示当前缺失依赖。
