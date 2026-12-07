# Undead Knight 与 Ultimate Hit Reaction System 导入

> 2026-12-02：本地导入暂存/下载副本的当前保留状态以 [清理记录](ProjectCleanup.md) 和清单为准；下文原路径与“保留”描述为导入时的历史状态。正式素材目录保留。

## 2026-11-27 动作适配检查

结论：受击动画具备重定向适配基础，尚不支持直接给骑士使用；完整 IK 受击系统需要进一步适配，未完成运行时验证。本轮仅检查，没有配置敌人或修改二进制资产。

- UE 只读检查 `SK_Undead_Knight` 和 `SK_Undead_Knight_Cloth`，二者共用 `SK_Undead_Knight_Skeleton`，70 骨骼；动作包主要使用 `SK_Mannequin`，Manny 网格为185骨骼（含虚拟骨骼）。双方 Compatible Skeletons 均为空。
- 骑士有 root/pelvis、spine_01..03、四肢及手足 IK 骨骼，具备人形链重定向基础；缺少 Manny 的 spine_04、spine_05、neck_02、大量校正骨骼及受击虚拟骨骼。`CR_IKHitReaction` 中读取到 Manny 层级和受击虚拟骨骼，不能据人形相似就判定可直接复用。
- `Animations/HitReaction` 下175个 AnimSequence 均为 Local Space Additive：含轻/中/重各49、爆炸6、死亡21和Idle1。适配必须验证基础姿势及加法叠加，不能只替换 Skeleton 引用。包内176个蒙太奇的槽位分布为 HitReaction_InPlace 49、HitReaction_RootMotion 125、Arms 1、DefaultSlot 1。
- 现有 `UUmbraHitReactAbility` 通过 GAS 的 `Event.Combat.HitReceived` 播放敌人 `HitReactMontage`；控制组件的 `StaggerAnimation` 使用 DefaultSlot。需要在项目派生动画蓝图中接好相应槽位。多方向/部位/力度选择、Chooser、Control Rig 与位移逻辑不是现有单一蒙太奇配置自动提供的功能；完整接入需保留 GAS 的死亡/霸体/冻结/眩晕门控及既有位移所有权。
- 建议先制作项目专用的重定向副本，验证正面/左右轻受击、重受击和死亡，再决定是否接入完整 IK 系统。未执行重定向、PIE、视觉或 Root Motion 验证，不将结构可行性写成已适配成功。

证据：`Scripts/audit_undead_hit_compatibility.py`；`Saved/ImportUndeadHit/compatibility.json` 与 `compatibility-final.log`（`UNDEAD_HIT_COMPATIBILITY_AUDIT_COMPLETE`）。蓝图内部函数/图未完整读取，Python生成类成员枚举为空不代表组件没有功能。

导入日期：2026-11-26 至 2026-11-27（北京时间跨日）。仅保存第三方资源及演示内容，不替换 Umbra 角色、动画蓝图、伤害或受击规则。

## 来源与目标

| 资源包 | 用户本机来源 | 项目目录 |
| --- | --- | --- |
| Undead Knight，归档标注 4.18+ | `C:/baidunetdiskdownload/Undead Knight/undead-knight-4.18+.rar` | `Content/Asset/Undead_Knight/` |
| Ultimate Hit Reaction System v1.4，归档标注 5.6 | `C:/baidunetdiskdownload/Ultimate Hit Reaction System v1.4命中反应系统蓝图/Ultimate Hit Reaction System v1.4 (5.6).zip` | `Content/Asset/UltimateHitReactionSystem/` |

原始 SHA-256：

- Undead Knight：`8D493710778C4DDD9E42CC9B5486A72A66820B352DC4DDBF7C999EBAEEF7592E`
- Ultimate Hit Reaction：`0DC01E530360B3F7012C472604CB48D338E1188067892AD801DE1AED432A9449`

作者、官方商品链接、许可证及购买授权未随压缩包提供，未据名称推定。骑士包附有指向 `http://cheapcg.com/` 的分发站快捷方式；这不是官方来源或授权证明，未导入该快捷方式。原始压缩包保留在原位置，包外安装教程不作为项目操作指令。

## 处理方式与配置

在 `Saved/ImportUndeadHit/Stage` 建立 UE 5.8.2 临时项目，先按归档原有 `/Game/Undead_Knight`、`/Game/UltimateHitReactionSystem` 根目录解包。使用 [stage_undead_hit.py](../Scripts/stage_undead_hit.py) 在编辑器内迁移至 `/Game/Asset/`，保留内部层级，再通过 `ResavePackages -fixupredirects -projectonly` 修复重定向器，最后用 [migrate_undead_hit.py](../Scripts/migrate_undead_hit.py) 的 AssetTools 迁移。目标目录已存在时迁移脚本拒绝覆盖，不可直接重复运行。

受击系统的 ChooserTable 和 MotionWarping 蓝图节点需要 `Chooser`、`MotionWarping` 引擎插件。`Umbra.uproject` 显式启用两者；已经打开的编辑器需要重启才能加载新增插件。没有修改项目默认地图、输入或现有角色配置。

## 验证入口

[verify_undead_hit.py](../Scripts/verify_undead_hit.py) 在 Umbra 中只读加载两个目录的资产并检查项目包依赖、旧根路径和重定向器，报告写入 `Saved/ImportUndeadHit/verification.json`。临时项目日志和迁移清单位于同一目录。

最终验证：UE 5.8.2 重新启动 Umbra 命令行编辑器，从磁盘成功加载全部 631 个资产（Undead Knight 128，Ultimate Hit Reaction System 503）；项目依赖缺失 0、旧根路径引用 0、重定向器 0。`verify-final.log` 出现 `UNDEAD_HIT_VERIFY_COMPLETE`，退出码 0；没有资产加载/蓝图错误。新增 `.uasset`、`.umap` 使用现有 Git LFS 规则；未提交或推送。

源包遗留 20 处不存在的预览模型软引用，通过 [repair_undead_hit_previews.py](../Scripts/repair_undead_hit_previews.py) 和 UE AssetTools 改为包内 `SKM_Manny` 或 `SK_Mannequin_Arms`；修改清单保存在 `preview-repairs.json`。未引入占位二进制、未修改战斗计算。

早期迁移期间发生缺少插件、同进程重命名引起的材质/动画蓝图/骨架错误；AssetTools 最终迁移还曾抛出 Control Rig 节点解析异常，但全部 631 个包已经写入目标。以上均以重新启动 Umbra 后的最终读盘验证为准，不能把中间日志当作成功结果。Manny 的 14 个 PoseAsset 仍有源动画 GUID 过期警告，保留原姿势内容，未重新烘焙；视觉效果待编辑器确认。

未执行 C++ 构建（本次无 C++ 修改）、完整自动化测试、演示地图 PIE、视觉/布料验证、动画重定向、与 Umbra 战斗规则集成、Cook 或打包。已有 Umbra 编辑器进程未被关闭或重启；需要保存后重启以加载新增插件，再使用受击系统资源。
