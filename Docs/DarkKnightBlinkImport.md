# Dark Knight 01 与 Blink and Dash VFX 导入审查

> 2026-12-02：本地导入暂存/下载副本的当前保留状态以 [清理记录](ProjectCleanup.md) 和清单为准；下文原路径与“保留”描述为导入时的历史状态。正式素材目录保留。

> 当前状态（2026-11-26）：用户要求移除 DarkKnight01。角色包及演示关卡附属数据已通过 UE Editor 删除；BlinkAndDashVFX 保留。下文角色目录、规格及导入记录是历史审查，不代表资产仍在项目中。原始下载压缩包和 Saved 下审查/暂存证据保留。

日期：2026-11-26。引擎：本机 Launcher 登记的 UE 5.8.2，匹配 Umbra 的 5.8 EngineAssociation。

## 来源和目录

用户提供的本机下载文件；没有依据文件名推定其为此前讨论的 Fab 同名商品。压缩包中未发现独立授权文档，作者、商店 URL、授权凭据尚未核实，保留来源为“用户提供”。

| 源文件 | SHA-256 | 目标目录 |
| --- | --- | --- |
| `C:/baidunetdiskdownload/Dark Knight 01.zip` | `8511F780FD3FC0B2BD90CB84226B2AE5411AFC810D7F8A7B2A10F48AEA0C5957` | `/Game/Asset/DarkKnight01/IronSpear_Content` |
| `C:/baidunetdiskdownload/Blink and Dash VFX/BlinkAndDashVFX.rar` | `2796429C07947AAB87FCC7983A3546C3D2A84AC5E4874AA4DEFD213AD90C4C50` | `/Game/Asset/BlinkAndDashVFX` |

先将原始包按原路径展开到 `Saved/ImportDarkKnightBlink/Stage` 临时项目，通过 UE Editor Python 重命名目录、保存资产，执行 UE ResavePackages 修复重定向器，再由 AssetTools 迁移到 Umbra。未用文件系统重排引用中的二进制资产，未覆盖已有目标目录。外部 actor 数据由 UE 迁移管理，位于 `Content/__ExternalActors__/Asset/DarkKnight01` 下。未提交或推送。

主目录资产计数：DarkKnight01 150；BlinkAndDashVFX 142（含10个 NiagaraSystem）。`.uasset` 和 `.umap` 已核实匹配 Git LFS 属性。

## Dark Knight 动画结论

**不满足受击、击飞、击倒、起身的成套敌人动画条件。** 包内模型名为 Iron_Juggernaut；不是根据网上同名角色清单判断。

UE Asset Registry 实际加载得到39个 AnimSequence：11个移动/待机/跳跃相关示例动画，28个 Manny/Quinn 局部关节校正序列；另有28个 PoseAsset。没有战斗攻击、普通受击、重硬直、击飞、倒地或起身序列，也没有 AnimMontage。

11个移动示例为 `Jog_Fwd`、`MM_Fall_Loop`、`MM_Idle`、`MM_Jump`、`MM_Land`、`MM_Run_Fwd`、`MM_Walk_Fwd`、`MM_Walk_InPlace`、`MF_Idle`、`MF_Run_Fwd`、`MF_Walk_Fwd`。`MM_Fall_Loop` 和 `MM_Land` 属于附带的人偶跳跃/下落示例，不能据此认定已有战斗击飞与击倒恢复链。

| 实际网格 | UE读取的LOD0顶点数（不是三角面数） | 材质槽 | LOD数量 | 后处理动画蓝图 |
| --- | ---: | ---: | ---: | --- |
| `Iron_Juggernaut/Meshes/SKM_LowPoly` | 20,304 | 5 | 1 | 无 |
| `Iron_Juggernaut/Meshes/SKM_MidPoly` | 70,673 | 5 | 1 | 无 |

两者使用包内 `Iron_Juggernaut/Meshes/SK_Mannequin` 骨架，附带 Manny/Quinn 示例也引用该骨架。可以作为后续动画适配候选，但尚未验证与项目现有英雄或敌人动作的兼容性。LowPoly/MidPoly 是两个独立网格，并非自动切换的两档LOD。未做同屏性能测试，不能声称已解决批量敌人渲染开销。

## Blink and Dash VFX

10个系统：`NS_Blink_DarkMagic`、`NS_Blink_Fire`、`NS_Blink_Psionic`、`NS_Curse_Blink`、`NS_Dash_Fire`、`NS_Dash_Ghost`、`NS_Dash_Mana`、`NS_Dash_Paladin`、`NS_Dash_Vampire`、`NS_Dash_Wind`。

预览入口：`/Game/Asset/BlinkAndDashVFX/Maps/Overview`。示例蓝图位于 `BluePrints` 子目录。仅导入资源，未接入英雄技能、敌人AI或伤害结算。

## 复现脚本和审查证据

- `Scripts/stage_dark_knight_blink.py`：只允许在指定临时项目中运行，加载清点并由编辑器迁移目录。
- `Scripts/migrate_dark_knight_blink.py`：使用AssetTools迁入Umbra，目标包目录存在则拒绝重跑。
- `Scripts/audit_dark_knight_blink.py`：只读加载、依赖、动画、网格规格及蓝图状态审查。
- `Scripts/preview_dark_knight_blink.py`：修复包内PoseAsset预览网格引用，重新保存导入材质，启动Overview模拟，结束后打开LowPoly网格。
- 本机证据：`Saved/ImportDarkKnightBlink/source-audit.json`、`stage-report.json`、`migration.json`、`umbra-audit.json`、`repair.json`、`preview.json`及各阶段日志。Saved不提交。

首次临时项目加载曾出现附带Manny/Quinn后处理ABP编译错误；经UE保存、重定向修复和重新加载后，两者状态为BS_UP_TO_DATE，Umbra只读审查退出码0。旧第三人称示例角色仍有输入映射缺失警告；不修改Umbra输入配置来适配第三方演示。

当前验证范围和最终引用状态见下方完成记录。未进行C++构建、自动化战斗测试、动画重定向测试或同屏性能测试；此次未改变C++和游戏逻辑。

## 移除完成记录（2026-11-26）

用户要求移除角色。`Scripts/remove_dark_knight.py` 在UE5.8.2中检查157个角色及附属资产的硬/软包引用、管理引用及可搜索名称引用，包外引用为0；随后通过EditorAssetLibrary删除角色演示地图、角色根目录及对应外部actor/object目录。删除后目标范围内剩余文件为0，BlinkAndDashVFX的142个文件SHA-256与删除前完全一致。命令退出码0，`removal.json` 中 `passed=true`。

本次未运行PIE、构建或性能测试；没有修改游戏逻辑、输入配置或原始下载压缩包。历史导入、迁移脚本仅保留复现记录，不应重新执行恢复已撤销的角色；历史预览脚本在角色不存在时会立即停止。
