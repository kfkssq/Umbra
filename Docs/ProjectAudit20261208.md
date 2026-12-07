# 项目审计与清理（2026-12-08）

后续修复更新：本报告发现的 62 个缺失依赖资源包已逐项处理，重新扫描 32,550 个包的缺失 `/Game` 依赖为 0。下文保留审计当时的历史发现；当前修复范围和验证证据见 [缺失依赖修复](DependencyRepair20261208.md)。

本轮按用户“完整审核项目，清理废弃文件，清洁项目”的要求，检查当前 Umbra 工程的磁盘内容、源码与脚本、配置、文档链接、Git/LFS 和 Unreal 资产注册表，并清理可确认的生成文件和已完成导入的暂存工程。未修改游戏规则、UI、人工调参或正式 Content 资产；未提交、推送或重置 Git。

这是一轮全工程范围的结构、依赖与自动化检查，不代表逐行人工审查全部代码、逐资产视觉验收或全量 Cook。没有根据文件名、零引用或“旧”字样直接删除源码/资产。

## 清理范围

- `DerivedDataCache`：可再生成的本地派生缓存。
- `Intermediate/Build`：旧编译产物；清理后重新构建当前 Win64 Development Editor，旧 DebugGame/其它编译缓存不再一并留存。
- `Scripts/__pycache__`、`Scripts/EquipmentImport/__pycache__`、`Scripts/tests/__pycache__`：Python 字节码缓存。
- 根目录 `files.txt`、`UpgradeLog.htm`：旧文件清单与生成的 IDE 升级报告。
- 根目录 `ource`：意外遗留的旧 `UmbraArrow.h` 内容，不属于 Source 构建输入，也未找到精确路径引用。正式头文件 `Source/Umbra/Skills/UmbraArrow.h` 保留。
- `Saved/TheDungeonsImport/Stage`、`Original`：已完成导入的两个暂存工程，2,524 个文件，8,229,113,753 字节。正式 1,108 个资产包仍存在，当前注册表中该资源包没有缺失依赖。保留原压缩包 `C:/baidunetdiskdownload/Content.rar`，实测 SHA256 为 `5CD14DA144E3A39C8E4EFC74176FCD4E4F66ADCC1A875DBFEA4F216253CC4564`，与导入来源记录一致。原包并不与迁移后的资产字节相同；重新迁移须使用保留脚本重建暂存环境。

主项目缓存及根目录文件共 3,209 个文件、10,572,884,215 字节；与两个暂存工程合计移除 **18,801,997,968 字节（17.51 GiB）**。扣除重编译生成的缓存及根目录小文件恢复副本后，清理目标范围的逻辑大小净减少约 **14.28 GiB**。这不等于磁盘空闲增量，也未抵扣新增审计报告或无关目录的变化；具体口径和前后大小见 `Saved/ProjectCleanup20261208/net-cleanup.json`。

所有递归删除均限定明确的工程内绝对路径，并检查重解析点。没有执行 `git clean`。根目录文件恢复副本在 `Saved/ProjectCleanup20261208/RootFileRecovery`。

## 审计结果与保留事项

扫描约 166,212 个文件（不遍历 `.git` 和三个 Content 目录联接）。其中 Source 497、Scripts 1,112、Docs 265、Config 6 个文件参与分类检查；脚本计数不包含 bin/obj/字节码缓存。Python AST 未发现语法错误；受检查文本未发现合并冲突标记；现有 Docs 相对 Markdown 文件链接未发现缺失目标。四个超长 ShaderDebugInfo 路径初次读取大小失败，随后通过 Windows 扩展路径逐项复查成功，均为零字节调试哈希标记，保留原样；初始错误和复查结果均留档。

32,549 个 `.uasset`/`.umap` 均配置 Git LFS filter；生成目录没有已跟踪文件。清理前正常 Git 状态有 1,708 条记录，其中 920 条 Unreal 资产记录；均为已有工作，不按本次变更处理。初次沙箱 Git LFS 子进程失败，随后正常权限下重新记录状态，未关闭 LFS 或修改 Git 配置。

资产注册表检查覆盖 32,549 个包，以项目自有资源和运行时 Source/Config 字面路径为根，递归遍历硬、软、管理及 searchable 依赖。20,518 个包可达；12,031 个供应商包不在这一根集合中可达，约 9.10 GiB。**不可达不是废弃证明**：动态拼接路径、作者工具、后续调参和供应商演示仍可能使用，全部保留。

发现 **62 个包指向 30 条注册表中不存在的 `/Game` 路径**，完整包名见本轮 JSON 记录。主要分布为 TeleportationFX 25、ParagonMinions 7、Mannequins 7、classic-rpg-ui 7、ParagonSparrow 5，另有若干 VFX 与 Rogue PhysicsAsset。注册表依赖缺失不等于当前战斗必然失败；需要按硬引用、软引用及预览数据区分，不能批量替换或删除。尤其保留当前游侠骨架/物理资产及用户指定供应商素材。

第二次独立注册表查询进一步确认：1 个包有缺失硬引用，61 个包有缺失软引用。硬引用来自 `/Game/LevelPrototyping/Interactable/Target/BP_WobbleTarget`，目标为不存在的 `/Game/DemoTemplate/_Core/MI_Intro_Colorway`；本轮注册表未找到该 Blueprint 的引用者，Source/Config/Scripts 字面路径也未找到它。应在编辑器中检查其材质用途后决定修复或退役，不能仅据零引用擅自替换美术。其余缺失软引用含骨架预览、动画编辑源和供应商示例路径，仍需逐项编辑器确认实际属性，未宣称全部无害。

发现 3 个重定向器，暂保留兼容路径：

- `/Game/Items/Armor/DA_Armor_1730_Hands`
- `/Game/ParagonSparrow/Characters/Global/MaterialLayers/Metal/T_Kurohane_Metal_Tiling_D`
- `/Game/UI/CharacterMenu/WBP_AttributeMenu`

未执行全工程 FixupRedirectors，因为需要结合字符串路径、脚本和引用包保存范围逐个确认；不能把现有兼容入口直接当垃圾删除。

`Saved/DamageBucketsValidation/Content`、`Saved/DerivedStatsValidation/Content`、`Saved/PreviewRegression-20260929/Content` 是指向正式 Content 的目录联接，不是三份可释放约 40 GiB 的资源副本。它们及历史源码快照均保留。

保留 Rider 配置、`.vs`、当前可运行 Binaries、Saved 自动保存/恢复资料/验证报告、装备提取源与缓存、VFX 迁移备份、SourceArt、SourceAssets、许可证与来源记录。Saved 混有不可证明可再生的导入源，不能整目录清空。旧地牢反射类型和历史作者脚本亦保留：本轮没有证据证明不存在 Blueprint 或动态使用。

## 本轮验证

所有当前证据位于 `Saved/ProjectCleanup20261208/`；本文件明确区分本轮验证与历史记录。

- 已完成只读注册表命令行审计：退出成功，0 error、2 条 Python 属性导出同名 warning。
- Python 工具测试：`Scripts/tests` 9/9、`Scripts/EquipmentImport` 55/55 通过。
- 关联 Launcher 安装记录中的 UE 5.8.2，清空旧编译缓存后 `UmbraEditor Win64 Development` 完整重建成功，179 个步骤，358.47 秒。保留非首选 MSVC 版本和已有 API 弃用警告；不宣称零警告。清理前的增量构建亦通过，但不以其替代本次完整重建。
- 默认地图 `/Game/Maps/L_Prototype` 的 NullRHI、nosound PIE 启动检查通过，产生 `BP_UmbraPlayerCharacter_C` 并保持运行 8 秒，进程退出码 0，未保存地图/资产。仅证明启动与玩家实例存在，不证明视觉或全部战斗正确。日志含 13 条启动阶段 `LogAutomationTest: Error: Condition failed`，以及动画蓝图、导航等警告，不能宣称日志无错误。
- 全套 `Umbra.*` NullRHI 自动化实际执行 124 项：104 项成功、7 项成功但有警告、13 项失败、0 未运行，测试总时长约 738 秒。完整结果在 `Automation/index.json`；其中 `WorldPresentation` 明确要求带渲染的游戏视口，首次失败不直接视为产品缺陷。
- 失败项全部补测：前 4 项在新的 NullRHI 进程复现；其余 8 项数据/UI 问题在启用渲染的编辑器中复现。编辑器 Automation 在测试前会结束 PIE，因此 `WorldPresentation` 再改为 `-game -RenderOffscreen` 独立游戏验证，1280×720、DPI 0.666 下通过，0 warning、0 error。综合不同适用环境，**124 项中 112 项通过，12 项失败仍可复现**；这不是一轮全绿测试，也不是 12 个产品缺陷均已完成根因确认。
- 本轮不包含全资产加载/重新导入、全量 Cook/打包、联网、人工视听、物理键鼠操作或所有玩法流程验收。

## 自动化发现的待处理问题

以下是实际测试断言失败，不据此直接判定是产品缺陷还是测试约定过时。清理未修改相关玩法实现、正式数据或断言；应在后续修复中先确认当前规则，再分别修正实现/数据/fixture，不能为了通过测试直接改战斗数值。

| 测试 | 观察到的失败 | 定位 |
| --- | --- | --- |
| `Umbra.Attributes.DebugInputAndWidget` | 调试伤害后面板生命预期 90，实际 100 | [UmbraAttributeDebugInputTests.cpp](../Source/Umbra/Tests/UmbraAttributeDebugInputTests.cpp)，第 70 行 |
| `Umbra.Combat.EnemyDefenses` | 恰好破防及溢出伤害后的冰冻标签断言不成立 | [UmbraEnemyDefenseTests.cpp](../Source/Umbra/Tests/UmbraEnemyDefenseTests.cpp)，第 72–73 行 |
| `Umbra.Items.Generation.ProductionAssets` | 防具/盾不应生成攻击词缀的断言多次失败 | [UmbraProductionLootTests.cpp](../Source/Umbra/Tests/UmbraProductionLootTests.cpp)，第 199 行 |
| `Umbra.Items.RandomBaseline.TransferAndEffects` | 注入中断后回滚返回值、背包实例、装备副本、GE 与力量恢复断言失败 | [UmbraRandomEquipmentBaselineTests.cpp](../Source/Umbra/Tests/UmbraRandomEquipmentBaselineTests.cpp)，第 220–228 行 |
| `Umbra.Items.Tooltip.Classification` | 双手剑/斧/锤的旧名称断言与当前重剑/重斧/重锤文案不一致；旧测试剑类型 Unknown 断言失败 | [UmbraItemTooltipUITests.cpp](../Source/Umbra/Tests/UmbraItemTooltipUITests.cpp)，第 45、82 行 |
| `Umbra.Loot.Armor1730Definitions` | 无词缀、无主属性需求的旧断言与资产数据不一致 | [UmbraArmorLootTests.cpp](../Source/Umbra/Tests/UmbraArmorLootTests.cpp) |
| `Umbra.UI.CombatInfo.LiveBinding` | 暴击比例绑定断言失败 | [UmbraCombatBindingTests.cpp](../Source/Umbra/Tests/UmbraCombatBindingTests.cpp)，第 118 行 |
| `Umbra.UI.Equipment.PreviewLifecycle` | 全身预览 RT 指向、关闭后保留及覆盖保护断言失败 | [UmbraEquipmentTests.cpp](../Source/Umbra/Tests/UmbraEquipmentTests.cpp)，第 137–153 行 |
| `Umbra.UI.Items.TooltipHover` | 同一格替换物品后的 GUID 不符合预期 | [UmbraItemTooltipHoverTests.cpp](../Source/Umbra/Tests/UmbraItemTooltipHoverTests.cpp)，第 206 行 |
| `Umbra.UI.Items.TooltipLayoutStability` | 剑/锤绘制图标比例一致性断言失败 | [UmbraItemTooltipUITests.cpp](../Source/Umbra/Tests/UmbraItemTooltipUITests.cpp)，第 408 行 |
| `Umbra.UI.Items.TooltipLifecycle` | 独立防御行预期 1，实际 2 | [UmbraItemTooltipUITests.cpp](../Source/Umbra/Tests/UmbraItemTooltipUITests.cpp)，第 184、225 行 |
| `Umbra.UI.Items.TooltipTitleColor` | 标题稀有度红/绿颜色预期，实际均为白色 | [UmbraWorldItemInteractionTests.cpp](../Source/Umbra/Tests/UmbraWorldItemInteractionTests.cpp)，第 229、233 行 |
| `Umbra.UI.WorldPresentation` | 首次 NullRHI 编辑器缺少游戏投影视口；后续带渲染的独立游戏补测已通过，不列为未解决失败 | [UmbraWorldPresentationTests.cpp](../Source/Umbra/Tests/UmbraWorldPresentationTests.cpp)，第 23–33 行 |

其中装备转移回滚涉及物品与属性一致性，应优先复核故障注入是否仍有效及真实失败路径是否正确回滚。本轮未模拟实际玩家丢物，不把该测试失败描述为已经确认的玩家物品丢失。

另发现一个可明确定位的性能风险：[UmbraLootTable.cpp](../Source/Umbra/Loot/UmbraLootTable.cpp) 的 `Select` 在装备掉落概率判断之前，每次调用 `ValidateTypeGroups`，遍历全部启用模板并对每个模板执行 `UmbraItemGeneration::Validate`。模板规模增长时，即使本次没有掉落装备也承担全表校验成本。本轮批量掉落测试耗时较长，但没有单独 profile 此函数，不能把全部测试时长都归因于它；建议后续基准测试后，把完整资源校验与运行时选择分开，并保留资产修改后的失效机制及随机序列约定。本轮不做可能改变随机行为或校验时机的优化。

前四项已在新编辑器进程中定向复测，4 项均再次失败。`ProductionAssets` 中同一词缀限制断言累计失败 14,056 次，属于 1 项测试的重复覆盖，不是 14,056 项独立测试。复测命令进程返回 0，但 JSON 报告 `failed=4`；自动化通过与否以测试报告为准，不以进程返回值替代。

## 证据

可版本化的摘要与缺失依赖列表见 [ProjectAudit20261208.json](ProjectAudit20261208.json)。本地详细证据：`inventory.json`、`cleanup-plan.json`、`cleanup-result.json`、`stage-plan.json`、`stage-result.json`、`dungeons-archive.json`、`audit.json`、`registry-health.json`、`dependency-types.json`、`lfs-attributes.json`、`broken-doc-links.json`、`net-cleanup.json`、`failure-summary.json`、构建/自动化/PIE 日志。测试报告分别在 `Automation`、`Retest`、`RenderedRetest`、`WorldPresentation` 子目录。旧清理记录见 [ProjectCleanup.md](ProjectCleanup.md)，不要将两轮释放量重复计算。
