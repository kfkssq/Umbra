# Castle of Eternal Mist 导入与流程核验

> **2026-12-04 已移出项目。** 用户确认整包清理，主体资产已通过 Unreal 删除，对应外部 Actor/Object 数据及 Stage/Recovery 临时项目已清理。来源记录、截图和报告保留，本次未操作下载目录。原始 `Content.rar` 在清理开始时存在，但最终复查时原路径已不存在，原因未确认，不能声称最终文件保留状态已验证。本次导入新增的四个 PCG/Volumetrics 插件条目已撤回。下文是历史验证记录，查看路径不再有效。

## 来源与范围

用户于 2026-12-03 指定本地 `C:\baidunetdiskdownload\Content.rar`，大小 5,104,821,087 字节，SHA256 `06F525CB96F7977AF4E3F346AA3BB6C193A180D78510733C0D095247FA8A4E36`。包内根目录为 CastleofEternalMist，与此前 Lordenfel 包不同。本地压缩包本身不证明商用授权或官方版本号。

使用项目关联的 UE 5.8.2。先解压至 `Saved/EternalMistImport/Stage` 独立项目，再经 Unreal 资产重命名、引用修复和迁移到 `/Game/Asset/CastleofEternalMist`；外部 Actor/Object 包由 Unreal 管理。未修改默认启动地图或接入 Umbra 战斗逻辑。

## 原包包含什么

注册表内共有 1,665 个主体包，其中 903 个静态网格体、40 个 Blueprint、27 个 World。World 数量包括建筑组件、光照场景与工具参考图，不是 27 个完整关卡。

- `Maps/CastleofEternalMist_Day`：源图实际加载 7,181 个 Actor，含 72 个 LevelInstance、城堡建筑和地形；自带第三人称 GameMode、角色和一个 PlayerStart。
- `Maps/Overview`：源图 810 个 Actor，资产陈列图。
- `BP/PackedLevels/PL_Crypt`：源图 169 个 Actor，其中 155 个 StaticMeshActor；没有自带灯光、出生点或 GameMode。导入后的俯视预览主要呈现平面地面、台阶和残墙基础构件，不能仅凭 Crypt 名字称为装修完整的地下城。实际网格包括 12 类墙体/残墙/楼梯，整体静态网格边界约 58.1 × 71.3 米，高度范围只有约 2.94 米；见 `Saved/EternalMistImport/crypt-inventory.json`。
- 其余打包组件包含门、墙、塔、桥、柱廊等。

原图 Actor/蓝图类型审计未发现敌人、Boss、战利品或任务流程；主图未发现 NavMeshBoundsVolume/RecastNavMesh。角色能试玩与战斗流程完整是不同结论。地下墓室组件也不能单独视为完整地牢关卡。

## 源包缺失与兼容处理

- 17 个演示 PoseAsset 的 Manny/Quinn 预览引用指向包外路径，通过编辑器改为包内对应骨骼网格体。
- ActorTagger 工具参考图材质的缺失地板网格软引用改为引擎 DefaultTexture，仅影响工具预览。
- `MF_IDMask`、`MF_DirtGeneric`、`MF_DetailNormal` 三个未被引用的函数依赖其他作者项目中缺失的资源。原文件保留在隔离项目，迁移时排除；不伪造缺失函数或材质。
- 在项目中启用素材依赖的 PCG、PCGExternalDataInterop、PCGGeometryScriptInterop、Volumetrics 插件。
- 首次跨目录搬迁出现演示 ControlRig/动画绑定及临时重复 AnimGraph 错误。更重要的是，普通目录重命名漏迁 World Partition 外部 Actor；首次 1,662 包迁移不能视为完整地图导入。
- 已从原压缩包建立独立 Recovery 项目，使用 UE `WorldPartitionRenameDuplicateBuilder -Rename` 逐张搬迁 25 个分区地图，全部退出 0，目标外部 Actor 共 9,296 个文件。原包另有无对应 World 的 `Wall_Ruin_A` 遗留 Actor，不作为有效地图迁移。随后通过 Unreal 移动其余资产、修复引用并覆盖本次导入的不完整文件。复现脚本：`Scripts/recover_eternal_mist_worlds.ps1`。

## 验证记录

最终验证于 2026-12-04 完成。完整证据保存在 `Saved/EternalMistImport`；作者与检查脚本为 `Scripts/import_eternal_mist.py`、`Scripts/verify_eternal_mist.py`。

- 正式位置：`Content/Asset/CastleofEternalMist`；对应外部包位于 `Content/__ExternalActors__/Asset/CastleofEternalMist` 与 `Content/__ExternalObjects__/Asset/CastleofEternalMist`，由 Unreal 搬迁。
- 共 1,662 个主体资产、9,296 个外部 Actor、4 个外部 Object 文件，合计 10,962 个文件、5,247,180,168 字节；全部匹配 Git LFS。
- 新进程实际加载全部 1,662 个资产；48 个 Blueprint 派生资产编译未发现 ERROR。主体资产依赖检查没有缺失 Game 包、旧素材根目录引用或重定向器；虚拟纹理已开启（`r.VirtualTextures=1`），没有修改渲染配置。
- 主图重载 7,181 Actor、PL_Crypt 重载 169 Actor，与原包审计一致。地图截图：`main.png`、`play_start.png`、`play_walk.png`、`crypt_structure.png`。墓室截图用了未保存的临时检查灯光，不代表作者原有照明。
- PIE 使用作者 `BP_ThirdPersonGameMode` / `BP_ThirdPersonCharacter`，角色正常落地为 Walking。原出生点在高塔平台，首次直行约 5.6 米后越过边缘，触发高度下降保护而停止测试；保留 `verification-first-walk.json`，不将其误报为碰撞丢失。
- 后续平台内短距离测试记录约 79.48 厘米移动，保持 Walking；另一段输入记录为零位移，不能声称完整往返路线通过。最终 `verification.json` 为 passed，复用首轮已完成的资产审计，仅复测短距离移动和墓室。未声称全图行走或全路线连通通过。
- 主图文件验证前后 SHA256 一致；没有保存测试灯光、地图或编译产生的临时变更。未接入 Umbra 玩家/俯视镜头/敌人/奖励，也未调整默认启动地图。
- 恢复迁移过程中出现 FindInBlueprintManager 的内存索引 ensure，命令退出 1，但文件迁移和数量检查通过；随后正式项目新进程资产检查、蓝图编译与 PIE 已通过。项目启动仍有既有 Automation `Condition failed`，后续出现音频设备切换错误；不能称日志零错误，声音表现未验证。
- 未进行全图连通、敌人寻路、战斗空间、Boss/奖励、打包、多人或完整 Automation 回归；本次无 C++ 变化，没有运行 C++ 构建。
- 原有 Content 基线 31,838 文件未发现删除；唯一时间戳/大小变化为并行角色任务的 `BP_Sparrow`，本次脚本未写入它，也未回退其他任务改动。未提交或推送。

## 结论与打开方法

**这是有作者完整布景和第三人称试玩入口的城堡环境包，不是具有打怪推进、Boss 战和奖励的完整地牢流程关卡。** 可作为后续战斗演示的环境基础；入口、可走路线、导航、俯视遮挡及战斗流程仍需单独制作与验证。

在 UE 内容浏览器打开 `Content → Asset → CastleofEternalMist → Maps → CastleofEternalMist_Day`，点击 Play 可使用作者第三人称角色。原出生点为高塔观景平台，前方是边缘。`Maps/Overview` 是陈列图，`BP/PackedLevels/PL_Crypt` 是基础拼装组件。已开启插件的旧编辑器实例需要重启才能完整识别依赖；本次验证使用了新进程，没有关闭其他任务的编辑器窗口。
