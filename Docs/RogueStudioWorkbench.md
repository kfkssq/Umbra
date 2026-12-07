# Rogue 实时 Render Target 调灯台

## 入口与使用

- 地图：`/Game/Characters/Rogue/Maps/L_RogueStudioWorkbench`。
- 头像实例：`Tune_Rogue_Portrait`，输出 `/Game/Characters/Rogue/UI/Debug/RT_RoguePortrait_Debug`。
- 全身实例：`Tune_Rogue_FullBody`，输出 `/Game/Characters/Rogue/UI/Debug/RT_RogueFullBody_Debug`。

打开地图，不进入 PIE。打开所需 RT 并拖为独立窗口，与关卡详情面板并排。关卡视口保持 Realtime（Ctrl+R 开关）。在 Outliner 选择对应实例，在组件列表选捕获组件调相对位置、旋转、FOV；选灯光组件调位置、强度、颜色。两个人物相距 3000 cm，避免默认灯光相互影响。

捕获实例已开启 Capture Every Frame / Capture on Movement，使用独立调试 RT 和 Render Scene Primitives。空关卡中两套摄影棚空间分离，无需运行时 ShowOnly 列表；Mesh 在编辑器可见并开启编辑器动画更新。无须修改正式头像 RT，也无须启动游戏。

调整完保存当前关卡即可保留实例参数。参数尚不会自动同步到正式 `BP_RoguePortraitStudio` / `BP_RogueFullBodyStudio`。完成调试后只将人物、摄像机和灯光的需要参数同步到正式蓝图；**不要直接 Apply All Instance Changes**，否则会连调试 RT、实时捕获开关及实例捕获列表一起带入正式蓝图。用户完成后可交由 Codex 做范围受限的参数回写。

## 重建与验证

`Scripts/open_rogue_studio_workbench.py` 在完整 Unreal Editor 的 Python 环境运行。已有地图和实例会复用，不重置灯光/构图；仅配置调试所需捕获与可见性。`-WorkbenchVerify` 配合 `-ExecutePythonScript` 用独立 Editor 渲染验证并退出；普通调用打开两个 RT 编辑器。

验证输出位于 `Saved/RogueStudioWorkbench/verification.json` 与实际 RT 像素截图。`Scripts/verify_rogue_workbench_live.py` 重新加载已保存地图，在不调用 CaptureScene 的情况下临时关闭再恢复灯光、比较两套 RT 的输出亮度，结果保存为 `live-verification.json`，不保存临时灯光变化。

正式蓝图、PlayerState、游戏 RT 和静态 Fab 头像不由此脚本修改。它是专用编辑器调灯地图，不是战斗或 PIE 验收地图。最初 ShowOnly 配置出现黑图，现已改用空间隔离的场景捕获；此前失败日志不作为通过证据。

## 2026-11-30 验证

UE 5.8.2 实际渲染的头像、全身 PNG 均已查看，均为兜帽角色。独立进程重新加载已保存关卡后，不调用 CaptureScene，按编辑器属性变更流程关闭并恢复四盏灯：两张 RT 的平均 RGB 总值依次为 68.56/22.59 → 0.00/0.86 → 69.65/22.78，实时响应测试通过。脚本在每次属性编辑后重新查找组件，避免 Blueprint 实例重建造成旧引用失效。临时灯光修改未保存。新地图与两个 RT 的 LFS 属性已检查。

没有执行战斗 PIE、C++ 构建或手动窗口布局验证。用户需在现有编辑器打开地图与 RT 窗口；本次未使用 computer-use 操作当前窗口。

## 首次手调同步（2026-11-30）

用户确认初次编辑完成后，`Scripts/sync_rogue_studio_tuning.py` 从已保存的调灯地图读取实例参数，通过 UE 编译保存两套正式 Studio 蓝图。同步范围为 Mesh 相对变换与展示动画、Capture 相对变换/FOV/投影/后处理、既有灯光组件的位置/亮度/颜色等参数。正式 TextureTarget、捕获频率开关、捕获来源、显示模式和 ShowFlags 均逐项保护，未将 Debug RT 或编辑器专用可见性复制回正式蓝图。

Unreal Python 返回的结构体可能引用原组件内存，蓝图编译重建后该引用会失效；同步脚本先用 `StructBase.copy()` 建立独立快照，再写入和编译校验。两套蓝图与源参数匹配的最终记录为 `Saved/RogueStudioWorkbench/latest-sync.json`。首次写入前的完整蓝图备份位于 `Saved/RogueStudioWorkbench/Sync_20261130_155725/`，后续重试备份另存时间戳目录，不覆盖原备份。调灯地图不由同步脚本保存或修改。

正式 UI 的独立验证输出写入 `Saved/RogueStudioWorkbench/SyncPIE/Sparrow/`，与旧基线分开。它检查 HUD、装备页与连续待机显示，不代替完整战斗回归或音效试听。

本次同步最终结果：两套蓝图编译、保存、参数匹配和正式捕获配置保护检查通过；真实 PIE 的 HUD、装备页、稍后帧采集通过，进程退出码 0。已查看装备页实际截图，动态头像与全身角色可见，Fab 静态头像保留。未执行完整战斗回归、音效试听或 C++ 构建（本次无 C++ 改动）。源调试地图时间戳仍为用户保存时的 15:54:47，没有被同步过程覆盖。

## 切换角色后的静态回退问题

用户后续在 `L_Prototype` 中切换到 Rogue，日志重复出现 `Preview TextureTarget RT_RoguePortrait is already assigned to another capture`。这表示预览初始化拒绝共享 RT，HUD 保留了 `CharacterPortrait` 的 Fab 静态回退，并非将动态头像配置主动改成截图。此前同步验收只覆盖 Rogue 直接开局，未覆盖此切换路径。

运行时预览改为复制蓝图 RT 的尺寸/格式等设置，每个组件独享临时 RT；蓝图的摄像机、灯光和展示动画仍然生效，正式 RT 资产继续用于作者配置，界面 MID 绑定临时输出。编辑器调灯 RT 不变。此规则也防止场景展示 Actor 与界面、切换时新旧界面、多个本地预览争抢同一 RT。

专项回归脚本：`Scripts/verify_portrait_character_switch.py`，覆盖 Greystone 开局 → Rogue → 打开装备 → 后续动画帧 → Greystone → Rogue。输出 `Saved/PortraitSwitchRegression/`，检查实际 Image 材质资源、捕获归属及骨骼变化；`-PortraitAudit` 只记录修复前状态，不将静态回退当作通过。

修复前真实 PIE 审计确认 `L_Prototype` 已放置 `BP_RoguePortraitStudio_C_1`，占用 `RT_RoguePortrait`。切换后的 HUD Image 资源确实是 `T_SparrowFabPortrait`，不是动画停止的误判。场景中原有 Greystone 摄影棚及 Rogue 摄影棚均保留；不删除用户场景对象。运行时 RT 隔离修改已通过 UmbraEditor Win64 Development 完整构建。

修复后专项 PIE 通过（`result.json`）：Rogue 切换后与再次切回均使用 MID，Greystone 保留原材质路线；各捕获目标互不共享；HUD 与全身待机骨骼在后续帧发生变化。已查看实际装备页截图，HUD 动态头像和 Fab 静态身份图各在正确位置。进程退出码 0，修复后日志 RT 冲突告警为 0。未验证打包、多人、锻造页或长时间内存压力；本次未改展示蓝图、静态头像和地图资产。

## Rogue 展示亮度提升（2026-11-30）

按用户要求参考 Greystone 提亮 Rogue。通过 UE 读取 Greystone 两套灯光作为参考；材质、兜帽遮挡、灯距不同，不机械复制同一个强度值。Rogue 头像主光 6000→8400，补光 3000→4800；全身主光 10000→14000，补光 4500→7200。仅修改既有灯光强度，不改构图、灯位、色彩、材质、静态头像或 RT 管理方式；调灯关卡的同名灯光覆盖值一起更新。

执行脚本 `Scripts/brighten_rogue_studios.py` 是一次明确的比例调光操作，重复执行会再次提亮，不是重建入口。首次保存因其他任务的 UE 进程占用资产失败，未把失败当成功；等待其他进程退出后完成保存。原始蓝图和地图备份在 `Saved/RogueStudioLighting/20261130_183102/`，变更记录 `Saved/RogueStudioLighting/latest.json`，真实 UI 复验输出 `Saved/RogueStudioLighting/PIE/`。

保存与角色切换/装备页/动态材质/待机骨骼专项 PIE 通过，已目视检查 Rogue HUD 与装备页实际截图。首张截图原命名为 greystone-hud，但延迟执行截图时已切换 Rogue，故更名 rogue-hud，不作为 Greystone 实机对照证据。Greystone 本次参考来自实际蓝图参数读取与历史已验证画面；未做两英雄统一曝光的量化匹配。无 C++ 改动，本次没有构建，也未执行完整战斗回归。

## 再次手调同步（2026-12-05）

用户保存调灯关卡后请求同步。通过UE5.8.2运行现有 sync_rogue_studio_tuning.py，保持用户当前编辑器打开，仅在独立隐藏进程读取已保存地图。本次头像同步字段与正式蓝图一致；全身PortraitCapture相对位置由(342.733714,82.506728,81.180858)改为(421.562851,-19.525860,81.180858)，旋转由Pitch0/Yaw-166改为Pitch2/Yaw-182.5。灯光及其他同步字段没有差异。

两套蓝图编译保存、参数逐项匹配和正式捕获设置保护均通过。源地图及Fab静态头像前后SHA256一致。正式蓝图保留LFS。写入前备份与变更清单在 Saved/RogueStudioWorkbench/Sync_20261205_012314；本次日志、保护哈希与PIE证据归档在 Sync_20261205_Request。PIE采集报告passed，已查看装备页实际截图，完整人物可见且HUD肖像存在。验证进程完成采集与Editor shut down/Log file closed后返回-1073741819（0xC0000005），故不报告进程干净退出；未定位退出阶段异常，不能扩大为完整引擎/战斗回归通过。本轮无C++修改，无重新构建。

用户原编辑器未重载内存中的正式资产；若仍显示旧构图，应保存无关工作后重启编辑器，从磁盘重新载入。避免在旧实例内存状态下重新保存正式Studio覆盖本次同步。

### 2026-12-05 01:43 再次同步

再次读取用户01:42:20保存的地图。正式全身PortraitCapture改为位置(371.449310,-20.671465,84.470171)、Pitch0/Yaw-183.1；KeyLight位置(183.846641,-132.603179,141.004552)、强度15000；FillLight位置(140,-2.109055,184.107925)。头像同步字段没有差异。两套蓝图保存、参数/保护字段核对通过，源地图与静态头像SHA256不变。备份 Sync_20261205_014334，独立本轮证据 Repeat_20261205_014259（均位于Saved/RogueStudioWorkbench）。PIE报告passed，已查看装备页截图，人物完整可见；进程仍在结束阶段返回0xC0000005，未宣称干净退出。仅资产同步，无C++构建、战斗或音效回归。

### 2026-12-05 01:52 同步

读取01:51:14保存的调灯关卡，全身PortraitCapture相对位置更新为(348.767662,-82.855882,84.470171)，Yaw=-193；头像、灯光无同步差异。两套正式蓝图保存及参数/捕获保护核对通过，源地图及Fab静态头像哈希不变。备份Sync_20261205_015232，独立证据Repeat_20261205_015202（Saved/RogueStudioWorkbench下）。PIE报告passed，已查看实际装备页画面，本轮进程正常退出0。无C++构建或完整战斗回归。
