# ParagonMinions 清理（2026-11-27）

用户明确批准按 `Saved/ParagonMinionsCleanup/approved-plan.json` 清单清理，先备份，保留现有敌人及其依赖。范围仅限 `/Game/ParagonMinions`，不迁移资源，不改变现有敌人配置，不清理其他资源包。

## 清单与保留规则

UE 5.8.2 注册表共扫描到 2,106 个包：清单删除 2,054 个（4,811,131,366 字节），保留 52 个。包外所有项目资产及 Source/Config 中的路径作为根，递归保留硬引用、软引用、管理引用和 searchable names 依赖。执行前重新计算，要求与批准清单完全一致。

现有敌人入口为 `/Game/Blueprints/Enemies/BP_Enemy_Melee_01`，使用 `Minion_Lane_Melee_Core_Dawn`。保留其动画蓝图、攻击/死亡/受击蒙太奇引用的序列、BlendSpace、共享骨架、材质和纹理。少量 Dusk 资源是共享骨架的预览网格和当前网格的物理资产依赖，不能按文件夹名称一并删除。保留资源路径不变，原 Paragon 来源不变。

删除清单含 FX 1,453 项、Buff 等其他 Characters 231 项、Down_Minions 209 项、Global 68 项、Prime_Helix 50 项、Dusk_Minions 33 项、White_Camp_Minion 10 项。这里的数量为包数，不是怪物种类数。

## 备份与执行

- 脚本：`Scripts/cleanup_paragon_minions.py`。默认只审计；显式 `-ApplyMinionCleanup` 才删除，且必须匹配已批准清单。
- 所有待删文件先复制至 `Saved/ParagonMinionsCleanup/Backup/Content/ParagonMinions/`，逐个比较 SHA-256。完整校验通过才开始删除。
- 校验清单：`Saved/ParagonMinionsCleanup/backup-manifest.json`；执行结果：`result.json`；日志：`delete.log`。
- 删除通过匹配版本 UE：最终流程先加载候选，再调用 `UmbraAssetOrganizationLibrary.DeleteUnusedMinionAssets`，确认路径限于 ParagonMinions、所有注册表引用者均在待删集合内，使用 `ObjectTools::DeleteObjectsUnchecked`（编辑器普通删除内部路径），避免强制删除的引用替换崩溃。两个 UE5 已无对应类型的旧 `Rig` 使用 `DeleteObsoleteMinionRigs` 调用原生 `ObjectTools::DeleteAssets`，仅允许两个固定路径、类型确为 Rig 且无剩余引用时执行。没有直接在文件系统删除 Unreal 二进制资产。未移动资产，因此没有新增移动重定向器。
- 备份位于被 Git 忽略的 Saved，保留它期间不会释放对应磁盘空间；本轮不删除备份。不提交或推送。

历史 `preview_enemy_control_pose.py`、`preview_enemy_stagger_pose.py` 是比较多种原包候选动画的临时工具，其中未采用动画随本次清理移除，不能再按原候选全集运行。当前敌人的 Death_A、HitReact_Front、Attack_A 及正式配置脚本所用引用保留。

## 验证

执行后使用 `Scripts/verify_paragon_minions_cleanup.py` 在全新 UE 编辑器进程中重新扫描引用、加载保留资产及五个直接引用它们的项目资产，并在 L_Prototype 运行敌人攻击、受击、死亡蒙太奇 PIE。

本轮实测通过：磁盘及新进程资产注册表均准确剩余 52 项；2,054 项删除清单均已移除；全项目没有指向缺失 ParagonMinions 包的引用，保留资产与直接引用者全部加载成功。RenderOffscreen 渲染 PIE 检测到 7 个敌人，测试敌人仍使用 Dawn 网格且动画实例存在；攻击、受击、死亡蒙太奇启动成功，时长分别为 1.0、0.667、2.133 秒，正常结束 PIE。证据为 `verification.json`、`verification.log` 和 `final-summary.json`。

`UmbraEditor Win64 Development` 构建通过，最终日志 `build-safe-delete.log`。为构建编辑器辅助函数，修复已有 `UmbraEnemyRecoveryAuthoring.cpp` 的 `auto*` 无法从 `TObjectPtr<UEdGraphNode>` 推导的问题，仅将循环变量显式声明为 `UEdGraphNode*`。文本差异空白检查通过；未新增二进制资产。

过程限制与日志：早期强制删除在示例地图/引用替换阶段崩溃；最终普通删除完成后，进程内仍持有被删对象，旧 `result.json` 的存在性检查误报，因此以磁盘核对和重启后的 `verification.json` / `final-summary.json` 为最终证据。脚本已改为删除后检查磁盘，不再用仍持有对象的进程判断包存在性。验证日志保留项目既有启动 Condition failed、Greystone 输入轴/动画、导航和另一个包的 Gideon 旧 Rig 警告，不声称全日志无错误。未验证声音输出、人工逐帧外观、完整 Automation、多人和 Cook/打包。
