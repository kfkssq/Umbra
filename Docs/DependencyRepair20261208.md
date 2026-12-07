# 缺失依赖修复（2026-12-08）

> 后续资源精简：原 HallowedDepths 中 Manny 所需的 105 个依赖已通过编辑器迁移至 `TeleportationFX/RecoveredManny`。精简后的全新扫描为 30,166 个包、0 缺失依赖。下文 32,550 个包等数据是精简前的修复验证，见 [后续记录](ResourceReduction20261208/RESULT.md)。

本轮承接 [项目审计](ProjectAudit20261208.md) 的 62 个缺失依赖资源包，已通过 UE 5.8.2 编辑器接口逐项修复并保存。全新进程扫描 32,550 个 `/Game` 资源包，硬引用、软引用、搜索名称及管理依赖中的缺失 `/Game` 包均为 **0**。原有 3 个兼容重定向器保留。

## 实际改动

完整逐包清单、原缺失路径、属性和处理方式在 [修复计划](DependencyRepairPlan20261208.json)。同一个包可能包含多种属性，以下数量不可相加作为包数。

最终计数、逐包前后哈希和自动化对账见 [修复结果 JSON](DependencyRepair20261208.json)。

- 37 个包的 `PreviewSkeletalMesh`、1 个包的 `PreviewMesh`：修正旧目录或已删除简化网格的预览路径，使用同来源、兼容骨架的现有资源。
- 20 个动画/姿态包的 `RetargetSourceAsset`：原链接已不存在，原参考姿态缓存为空。原生清除死链接并保持空缓存及有效参考姿态，保留烘焙动画/姿态数据。没有将 Quinn 姿态改成 Manny 身材。
- 5 个动画包的 `AnimSequenceLevelSequenceLink.PathToLevelSequence`：清除已经不存在的编辑来源序列链接，保留动画本身。
- 8 个蓝图/控件包的 `LastEditedDocuments`：修正旧目录的编辑器文档记录，不修改图节点、连接或控件布局。
- 7 个材质包：移除 11 条目标不存在且没有纹理名称的 `TextureStreamingData` 旧缓存。保留纹理参数、材质图和实际资源。
- Barbar `MI_Refraction_Inst`：将曲线图集编辑元数据指向现有 `Asset/Barbar/Textures/Curve/CurveAtlas`，保留参数值及曲线。
- 加载后已由引擎解析为有效预览的骨架包重新保存；`BP_WobbleTarget` 的缺失硬导入重新保存后清除，原先解析为 `None` 的材质覆盖保持原状，没有指定其他材质替代。

另通过编辑器复制现有 `Asset/HallowedDepths/Demo/Characters/Mannequins/Meshes/SKM_Manny`，补回 `Asset/TeleportationFX/Demo/Characters/Mannequins/Meshes/SKM_Manny` 预览网格。复制来源为工程内既有 Epic Manny，沿用原资源来源和许可记录，没有下载新资源。绑定 TeleportationFX 的 `SK_Mannequin` 前，161 根骨骼名称、父级和参考变换全部通过检查；复制后材质槽与原网格一致。没有重命名或移动现有资产。

## 数据保护与验证

修复前保存了全部 62 个包的原始工作区副本及 SHA256，并采集所有反射属性、参考骨架和有效重定向姿态快照。备份位于 `Saved/DependencyRepair20261208/Recovery`，不是 Git 旧版本，包含用户当时未提交的资产状态。任何后续恢复都应通过编辑器操作，不直接覆盖二进制。

全量哈希核验覆盖 32,977 个资源、`Source/Umbra` 运行时源码和 `Config` 文件：60 个清单内已有资源文件变化、1 个新预览网格、0 个删除、0 个清单外文件变化。62 个问题包均已处理，其中 2 个随新网格恢复解决且保存后的文件字节未变。技能树背景、UI 外观、玩法参数、其他资源和运行时 C++ 均保持原字节。

保存保护检查曾拦截重定向路径替换后 UE 重建参考姿态缓存的副作用。已通过原生 `ClearRetargetSourceAsset` / `UpdateRetargetSourceAssetData` 恢复原空缓存，逐项验证有效姿态与原始快照一致，再继续处理。没有忽略检查或调整姿态数据来通过验证。

跨进程属性对照另外检查了自动生成的图 GUID、RigVM 结构哈希、临时控制器、MovieScene 签名与旧动画压缩器子对象。动画时间范围从闭区间 `[0,N]` 保存为等价半开区间 `[0,N+1)`；同步标记名称、时刻、轨道一致，只有加载生成的 GUID 不同。详细原始差异与备份对照保存在 `verification.json`、`recovery-comparison.json`；不能把这些原始诊断报告的差异总数等同于玩法变化。

本轮已完成的检查：

- `UmbraEditor Win64 Development` 完整构建成功（UE 5.8.2，`build-final.log`）。
- 14 个动画逐帧对照原始备份：739 帧、69,188 个骨骼变换在 `0.00001` 容差内一致；12 个相关 Blueprint/WidgetBlueprint/AnimBlueprint 编译通过，没有保存编译结果。
- Rogue 渲染 PIE 9/9：普攻、连射、穿透、箭雨、前后取消、墙体阻挡及双目标穿透。
- 默认地图渲染 PIE：发现 47 个敌人；对 Minion 实例播放攻击、受击、死亡蒙太奇均成功，正常结束 PIE。此检查不是逐个验证全部 47 个敌人。
- 独立游戏 `Umbra.UI.WorldPresentation` 1/1 通过，1280×720 渲染视口。
- 全套 `Umbra.*` 自动化 124 项：104 项成功、7 项带警告成功、13 项失败；与修复前逐项状态及每项错误数完全相同，0 新增失败。13 项中 `WorldPresentation` 为 NullRHI 无视口条件，在上述独立游戏验证通过；其余 12 项既有失败仍存在，未通过修改断言或玩法代码消除。完整失败名和计数见结果 JSON，定位见原审计。
- Barbar 曲线材质的标量属性除图集路径外完全一致；62 份恢复副本哈希通过；新增 `.uasset` 的 Git LFS 属性正确。

本轮没有执行全量 Cook/打包、多人验证或所有资源的人工视觉验收。详细证据还见 [进度](Progress.md)。

## 维护入口与证据

- `Scripts/repair_missing_dependencies.py`：默认只读预检；明确传入 `-ApplyDependencyRepairs` 才写资产，已有日志必须 `-ResumeDependencyRepairs` 并校验文件哈希。限定此轮清单，不能当作通用删除/迁移工具。
- `Source/UmbraEditorTools/UmbraDependencyInspection.cpp`：仅编辑器模块的反射检查、限定缓存修剪、恢复网格骨架绑定及死重定向源清除，不进入运行时模块。
- `Saved/DependencyRepair20261208/`：构建日志、逐包前后快照、恢复副本、应用日志、注册表扫描、全量哈希、备份语义对照及回归报告。

未提交或推送 Git，未撤销用户既有修改。
