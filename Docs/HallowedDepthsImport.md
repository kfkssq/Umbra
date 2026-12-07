# HallowedDepths 场景资产导入

> 2026-12-08：用户已要求移除本次上传中的 HallowedDepths。原包目录现已清理，仅预览 Manny 必需的 105 个依赖迁移至 `TeleportationFX/RecoveredManny`；来源与许可记录保留。以下为历史导入记录，旧场景入口已失效，见 [精简结果](ResourceReduction20261208/RESULT.md)。

> 2026-12-02：本地导入暂存/下载副本的当前保留状态以 [清理记录](ProjectCleanup.md) 和清单为准；下文原路径与“保留”描述为导入时的历史状态。正式素材目录保留。

日期：2026-11-29。用户要求导入本地提供的地牢资源，不包含重新搭建关卡、替换默认地图或接入 Boss/遭遇系统。

## 来源与目录

- 原始文件：`C:\baidunetdiskdownload\HallowedDepths.rar`，2,923,454,633 bytes。
- 原始 SHA-256：`6B2E704EC93B3AF8D21309134C1CD63A5ED00C2B1C4DF58EF457C21B0627B534`。
- 压缩包含 656 个 `.uasset` 与 3 个 `.umap`，原始资源根为 `/Game/HallowedDepths`。未附 README、独立许可证文件或 `.uproject`；作者、商店来源与许可证未由该包证实，不能仅凭文件名归属此前候选商品。
- 目标目录：`Content/Asset/HallowedDepths/`，保留原包内部结构。
- 关联引擎：Launcher 安装记录和实际启动日志确认 UE 5.8.2。通过隔离项目 `Saved/HallowedDepthsImport/Stage` 导入原始目录、检查依赖，再由 UE AssetTools 重命名、修复重定向并迁移到 Umbra；不在文件系统改写或重排引用中的二进制资产。
- 本次原压缩包保持原样；隔离项目、日志、哈希与报告保存在 `Saved/HallowedDepthsImport/`，不提交生成数据。

## 主要入口

- `/Game/Asset/HallowedDepths/Levels/LVL_HallowedDepths_Main`：原包完整地牢场景，初始审计 1,380 个 Actor，使用包内第三人称演示 GameMode。
- `/Game/Asset/HallowedDepths/Levels/LV_HallowedDepths_Showcase`：资产展示地图，初始审计 239 个 Actor。
- `/Game/Asset/HallowedDepths/Meshes`：124 个 StaticMesh，包含模块、道具和装饰；具体碰撞统计以编辑器读回报告为准。
- `/Game/Asset/HallowedDepths/Blueprint`：门、锁链等原包蓝图；它们不自动等同于 Umbra 的交互规则。

## 原包问题与处理

1. 17 个 PoseAsset 的 Manny/Quinn 旧路径指向包外 `/Game/Characters/Heroes/Mannequin/Meshes/`。通过 UE API 将预览模型以及旧的软引用重定向源指向包内自带的对应模型；不重烘焙动画、不更改 Umbra 角色。
2. `/Game/HallowedDepths/Demo/ThirdPerson/Maps/ThirdPersonMap` 引用的外部 Actor 文件未包含在压缩包中：`/Game/__ExternalActors__/HallowedDepths/Demo/ThirdPerson/Maps/ThirdPersonMap/C/DK/5YIJDFMK0WBEVGJH4PIDC9`。该演示地图加载后只有 1 个 Actor，不能冒充完整测试关卡。它保留在隔离项目，不迁入 Umbra；主地牢和展示地图不依赖该缺失文件。
3. 已迁入 658 个包：656 个资源、2 张地图。最终目录逐包重新读盘，无缺失的 `/Game` 依赖、无旧 `/Game/HallowedDepths` 依赖、无迁入重定向对象。
4. 源包存在部分 PoseAsset 与源动画 GUID 不一致的警告，记录为供应商演示动画待专项验证；不在本次场景导入中重做动画。
5. `Textures/T_Stones/StoneWall_Crypt_ORD` 与 `T_StoneWall_CryptDamage_ORD` 原始虚拟纹理标记为 false，但其石墙材质使用虚拟纹理采样器。确认引用仅限三个石墙实例、一个虚拟采样母材质及三个子实例后，通过 UE 将这两张新导入贴图的 `virtual_texture_streaming` 设置为 true；不修改像素、压缩方式、材质图或项目全局渲染配置。原项目运行时 `r.VirtualTextures=1`，无需额外开启。
6. `Materials/Master/VertexNanite/Materials/Instances/MI_Displace_TimSheet` 存在源包 `MF_WF_Material_A` 的 Missing input texture 编译问题。注册表无引用者，两张地图的实际 MeshComponent 材质槽均未使用它；保留原件并标记待后续材质修复，不宣称整个素材包所有材质无错误。

## 执行入口与验证边界

- `Scripts/import_hallowed_depths.py`：仅允许在命名匹配的隔离项目中执行；`-HDMode=audit/prepare/relocate/migrate` 分步操作。原路径修复与目标路径迁移有依赖和防覆盖断言。
- `Scripts/verify_hallowed_depths.py`：在 Umbra 中读回资产、检查旧根/缺失依赖/重定向，编译包内普通和动画蓝图，读取网格碰撞统计，渲染两张地图，并执行原包主地图最小 PIE。测试不保存现有项目资产。
- `Scripts/audit_hallowed_materials.py`：只读核对材质警告、虚拟纹理设置和两张地图的实际材质槽；`Scripts/fix_hallowed_texture_flags.py` 仅允许修改上列两张纹理，并在保存前验证引用范围。
- 引擎 `ResavePackages -FixupRedirects` 仅用于隔离项目，不对整个 Umbra 执行批量修复。
- 主地图的第三人称演示不代表已接入 Umbra 的俯视镜头、技能、敌人、奖励或导航。

## 本轮验证记录

- `migrate.json`：658 包通过依赖门槛并由 UE AssetTools 迁入。
- `verification.json`：658 包加载，19 个 Blueprint（含动画/ControlRig）编译状态均为 UpToDate；124 个静态网格中 87 个具有简单碰撞、37 个没有简单碰撞。没有简单碰撞不等于没有复杂碰撞，也不意味着该道具必须阻挡角色；本轮没有逐件手工碰撞验收。
- 两张地图渲染和主地图约 15 秒 PIE；使用原包 `BP_ThirdPersonCharacter`，非正式 Umbra 战斗角色。已检查 `showcase.png`、`main.png`、`main_pie.png` 的实际画面。来源灯光、曝光与浓雾保留，尚未做俯视战斗优化。
- VT 标记修复后的最终新进程证据为 `VerificationAccepted.log` 与 `verification.json`（83.8 秒整轮验证）；该轮不再出现两张石墙纹理的 expects-Virtual 警告。`texture-flags.json` 保存两张纹理和受限引用者记录；早期材质诊断在 `VerificationFinal.log`、`material-audit.json`，后者记录的是修复前的纹理标记。
- `scope.json`：导入前记录的 28,285 个原有 Content 文件大小/修改时间未变；`lfs.json`：全部 658 个新二进制包命中 LFS。没有提交或推送。
- 早期失败没有作为成功验收：预览路径之外还存在 retarget-source 软引用；临时编辑器视图缓存触发重命名提示；首次整体重命名后源演示 ControlRig 产生骨架绑定错误，随后在新进程修复重定向并通过最终读取/编译检查；初版渲染验证发生 Slate 重入，已增加回调重入保护并重跑。旧日志保留。
- 引擎启动 `Condition failed`、既有第三方警告和上列未使用材质问题仍有记录；本轮不宣称日志完全无错误。

未验证项：打包、多人、俯视遮挡适配、全场景玩家导航、长时性能、门/锁链交互完整性、全部源包演示动画。没有 C++ 改动，不以资源迁移冒充完整代码构建。
