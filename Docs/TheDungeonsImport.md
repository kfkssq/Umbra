# THE DUNGEONS 导入

日期：2026-12-04。用户指定本地压缩包导入，范围为作者环境资源及原版地图，不接入角色、敌人、Boss 或奖励流程。

## 来源

- 作者/产品：Meshingun / THE DUNGEONS；[官方产品页](https://www.fab.com/listings/f4b42271-f82d-4758-a573-da321eb32b7b)。产品页身份来自此前检索，本次执行以本地文件审计为准。
- 文件：`C:/baidunetdiskdownload/Content.rar`，7,974,428,401 bytes。
- SHA256：`5CD14DA144E3A39C8E4EFC74176FCD4E4F66ADCC1A875DBFEA4F216253CC4564`。
- 这是新替换的 THE DUNGEONS 压缩包，与之前同名的 Castle of Eternal Mist 压缩包不同。未操作原压缩包。无法仅凭本地内容确认购买许可或官方最新版本号。
- 原始路径 `/Game/TheDungeons_MGS`；目标 `/Game/Asset/TheDungeons_MGS`。

## 导入处理

先解压至 `Saved/TheDungeonsImport/Stage`，使用项目匹配的 UE 5.8.2 处理二进制资产。

1. 修复 13 个组合蓝图指向作者旧 `/Game/ThirdParty/Meshingun/Dungeon` 路径的地图软引用，使其指向包内同名地图。
2. 修复 Overview 序列指向模板 `{NameOfPack}` 地图的软引用。
3. 不迁入无人引用的 `LS_PhotoShoot_Sequence`：它引用本包缺失的 Hospital 地图。原件留在暂存项目与源压缩包。
4. 两张 TombWall 组合地图使用外部 Actor，但并非 World Partition。分区搬迁工具检测后拒绝且退出异常；随后使用引擎 `ConvertLevelsToExternalActors -internal -nosourcecontrol` 将 Actor 内置保存，再通过资产 API 搬迁。没有手工修改二进制内容。转换日志各保存 1 个地图包。
5. 包中 MedievalCastle、ThirdPerson 等无关外部 Actor 残留不作为导入内容。只迁移本包实际依赖。
6. 启用引擎内置 `MovieRenderPipeline`，供作者自带的渲染队列/渲染配置加载。未更改默认地图、全局渲染参数或战斗配置。
7. 目录搬迁后，首次主图复查发现只加载 10 个 Persistent Actor。重新从压缩包读取原主图的流送设置，经 UE API 恢复 7 个 AlwaysLoaded 子关卡、原点变换与编辑器颜色并强制保存主 World。独立进程 `Check4.log` 确认主图恢复为 4,991 Actor，两个内置模块分别 72、22 Actor。

## 打开方式与内容

在内容浏览器打开 `Content/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main`。模型总览为同目录下 `Overview/LV_Overview`。

原包主体 1,109 个资产，其中 582 个静态模型、43 个 Blueprint、2 个 EditorUtilityBlueprint、23 个 World。23 个 World 包括组合模块、子关卡和总览，不代表 23 个完整独立地牢。

源地图审计：主地图及已加载子关卡共 4,991 Actor；`SubPart_00` 743 Actor；`LV_Overview` 603 Actor。主图加载 8 个 Level（含 Persistent），有 2 个 PlayerStart、2 个 NavMeshBoundsVolume、1 个 RecastNavMesh。主地图未指定 GameMode。导航对象存在不证明全路线可走；本包不等于完整敌人—Boss—奖励演示。

## 验证记录

正式项目新 UE 进程验证通过（`final.json`、`Final.log`）：1,108 个资产全部加载，45 个蓝图编译状态无 ERROR；注册表硬/软包依赖无缺失 `/Game` 资产，无旧 `/Game/TheDungeons_MGS` 依赖。主图 4,991、SubPart_00 743、Overview 603 Actor 与源审计一致；两张内置模块分别 72、22 Actor。最终日志未检出 `Error:`、缺失脚本包或 MapCheck Warning。1,108 个文件逐项检查 Git LFS 属性通过。源压缩包末尾复查存在，大小和修改时间保持一致。

此次是 NullRHI 命令行资源与地图加载验证，未进行渲染截图、视觉验收、PIE 行走、全路线导航、战斗、Boss、奖励、打包或全套 Automation；没有 C++ 变化，未执行 C++ 构建。其他正在使用的编辑器会话未关闭或操作；已开启的会话可能需要重启才能加载本次新增的 Movie Render Pipeline 插件。

审计和修复报告位于 `Saved/TheDungeonsImport/`；可复查脚本 `Scripts/import_the_dungeons.py`。迁移必须在暂存项目执行，`final` 模式只读检查正式项目。2026-12-08 项目清理已删除 `Saved/TheDungeonsImport/Stage` 与 `Original` 两个临时工程；原始压缩包仍保留，重新核对 SHA256 与上述来源记录一致。正式项目 1,108 个包仍存在，当前注册表无缺失依赖；本次清理未重复执行逐资产加载或蓝图编译。导入报告与脚本保留，需要重跑迁移时须先从原包重新建立暂存工程。详见 [本轮项目审计](ProjectAudit20261208.md)。没有提交或推送。
