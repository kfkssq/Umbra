# Lordenfel 导入与原场景预览

> **2026-12-04 已移出项目。** 用户确认整包清理，`Content/Asset/Lordenfel` 已通过 Unreal 删除，隔离导入项目 `Saved/LordenfelImport/Stage` 也已清理。来源记录、截图和报告保留；本次未操作下载目录。原始 7z 在清理开始时存在，但最终复查时原路径已不存在，原因未确认，不能声称最终文件保留状态已验证。下文是历史导入记录，查看路径不再有效。

2026-12-02，用户指定导入 `C:\baidunetdiskdownload\Lordenfel Castles & Dungeons RPG pack.7z`，用途为查看作者已经搭好的环境。没有授权替换现有战斗地图，故不改变项目启动地图、角色、敌人或 HallowedDepths。

## 来源与落盘

- 作者：Mana Station；[Fab 商品页](https://www.fab.com/listings/dc586f34-0ca3-442e-af97-ef6ecef5c709)。用户提供的本地压缩包，不由商品页下载。
- 原文件大小：2,533,934,137 bytes。
- SHA-256：`2BDA3A07B75E4F1854A6C584C2818C2BEF975F6CC45A88E86E9610A0D7D51906`。
- 许可/购买凭据未随本轮验证；不推定额外授权，保留原压缩包和解压内容。
- 原引用根 `/Game/Lordenfel`，隔离项目 `Saved/LordenfelImport/Stage`；目标 `/Game/Asset/Lordenfel`。通过 Unreal 重命名/修复引用及迁移 API 迁入，不直接移动已引用二进制资源。
- 本机匹配引擎：UE 5.8.2。没有更改 C++，无需编造代码构建结果。

## 此压缩包实际包含什么

832 个 Unreal 包：532 StaticMesh、136 Texture2D、58 MaterialInstanceConstant、15 Material、7 MaterialFunction、24 Blueprint、45 FoliageType、8 LandscapeLayerInfo、3 ParticleSystem、2 MapBuildDataRegistry、2 World。

| 地图 | 用途 | 隔离项目读回 Actor 数 |
|---|---|---:|
| `/Game/Asset/Lordenfel/Maps/MP_Overgrown_Ruins_01` | 原作者完整废墟环境场景 | 4,854 |
| `/Game/Asset/Lordenfel/Maps/MP_Overview_Map_01` | 模型/资源总览 | 543 |

商品页面提到后续更新的 32 个 CompleteRooms，但本压缩包没有该目录；不要把商品最新版功能当成本地已经拥有。已读回的 24 个蓝图为门、宝箱、贴花和带灯火道具，不是 32 个完整房间预制件。蓝图功能以实际编辑器验证为准，宝箱不自动等同于 Umbra 装备仓库。

主场景没有 PlayerStart，也没有地图 GameMode 覆盖。此次以编辑器浏览原场景为主，不把直接点击 Play 当作已接入 Umbra 战斗的验证。

## 操作与证据

- `Scripts/import_lordenfel.py`：隔离项目 `-LFMode=audit/relocate/migrate`，依赖检查、防覆盖保护。迁移前在隔离项目执行 ResavePackages/FixupRedirects。
- `Scripts/verify_lordenfel.py`：Umbra 中逐包读回、检查旧根/缺失依赖/重定向、编译蓝图，并渲染两张地图；不保存原作者地图。
- `Saved/LordenfelImport/` 保存压缩包哈希、导入前 Content 文件快照、分阶段 JSON 报告和场景截图。生成数据不提交。
- 最终验证 `verification.json`：832 个资源全部读回、24 个 Blueprint 编译状态均为 UpToDate，无缺失项目依赖、无旧根引用、无重定向资源；两图分别读回 4,854/543 个 Actor，已检查 `main.png`、`overview.png` 实际渲染。整轮 225.69s。没有启动 PIE。
- `lfs.json`：全部 832 个包命中 LFS。首次 PowerShell stdin 检查混入 CR 导致假阴性，改为参数批次重新核对通过；不是资源属性异常。
- `scope.json` 核对原有 30,972 个 Content 文件，发现 2 个毒雾烘焙资源在同期变动；进程确认另一个编辑器正在运行 `bake_poison_preview.py`。本导入脚本未写入这些资源，也未回滚并行任务的变更。不能宣称整个共享工作区完全未变。
- 首次命令行审计查询视口返回 None（命令行无视口），改为 Actor/依赖审计后两图加载通过，没有修改资源来绕过错误。
- 当前项目 `r.AllowStaticLighting=False`，GI/反射为 Lumen。保留包内两份原烘焙光照数据和灯光配置，但项目内显示不保证与原作者烘焙版本完全一致。本轮未改变全局渲染设置，截图中主场景已正常显示；未对全部室内区域做照明验收。

## 查看方法

内容浏览器进入 `Content/Asset/Lordenfel/Maps`，打开 `MP_Overgrown_Ruins_01`。视口按住右键并用 WASD 飞行，Q/E 升降，右键按住时滚轮调整飞行速度；选中物体按 F 聚焦。要查看全套零件打开 `MP_Overview_Map_01`。不要在预览时保存不需要的灯光或构图改动。

未验证：俯视镜头遮挡适配、玩家导航、门/宝箱业务交互、战斗/Boss/奖励、打包、多人、长时性能。此次不重装修、不重新生成地牢布局。
