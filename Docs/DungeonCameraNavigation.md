# 地牢镜头与导航（2026-12-05）

## 镜头

`AUmbraPlayerController.CameraPresentation` 为 C++ 默认组件。滚轮向上拉近、向下拉远；中键旋转保留。角色菜单、商店等服务界面或属性调试面板阻止世界镜头滚轮输入。

中档不是写死的 900 cm：首次接管每个角色时读取 Blueprint / 实例最终的 `CameraBoom.TargetArmLength`，保存为该角色本次会话的中档。近档默认 0.75 倍，远档 1.30 倍；0.20 秒平滑切换。切换角色保持当前档位，以新角色自己的原距离为基准。

配置入口为控制器蓝图的 `CameraPresentation` 组件：`NearMultiplier`、`FarMultiplier`、`ZoomDuration`。覆盖顺序为 C++ 默认 → Blueprint 组件默认 → 实例值；运行时组件根据档位写入 SpringArm 长度。中档基础值仍由角色 CameraBoom 配置。俯角、FOV、旋转速度未修改。

## 天花板剖切

采用保持战斗镜头距离、局部移除遮挡几何的方案。SpringArm 的碰撞收缩解决镜头碰撞，但会缩短距离，并不适合用来保持本项目的战斗视野：[Epic SpringArm 说明](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-spring-arm-components)。这是本项目的实现选择，不声称复刻某款游戏的内部算法。

- 自动识别 `Asset/TheDungeons_MGS` 内 `_Ceiling` / `_Roof_` 及配套 `_Trim_` / `_Column_` 静态网格组件；实际截图证明单独隐藏拱顶后，檐口和立柱仍会挡住主角，因此这些构件也仅在遮挡时剖切。其他资源可加 Actor 或组件 Tag `UmbraCameraRoof`，`UmbraCameraKeep` 排除。
- 使用组件包围盒与相机—角色视线检测；默认周围余量 180 cm，脱离遮挡后等待 0.35 秒恢复。每秒刷新候选，兼容后续加载的子关卡。
- 仅加入本地 PlayerController 的隐藏组件列表，不改变源材质、Actor 隐藏状态、碰撞、导航或技能伤害射线。无碰撞天花板也能识别。
- 地面点击、拾取、服务交互和技能鼠标落点射线忽略本组件已剖切的几何；攻击命中、墙体阻挡等游戏规则仍使用真实碰撞。
- 当前是整组件隐藏／恢复，不是材质渐隐。超大合并网格、同一实例化组件内多个屋顶、跨层结构需逐处检查；主角周边之外的整个大厅不保证全部敞开。`Clearance`、`RestoreDelay`、`bEnableRoofCutaway`、`bRecognizeTheDungeonsRoofs` 均在该组件配置。

## THE DUNGEONS 导航

目标主图 `/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main`。仅本次明确授权修改该图的导航；作者几何及灯光不改动。

编辑器脚本 `Scripts/configure_the_dungeons_navigation.py` 根据加载子关卡的 Floor / Ground / Stairs / Bridge 组件范围分组，调用 `UUmbraDungeonNavigationLibrary` 创建真实刷体导航范围。新增范围标签 `UmbraDungeonNav_<index>`，放在 Persistent Level 的 `Umbra/Navigation` 文件夹；保留原范围，采用项目支持代理配置并构建静态 Recast。

本工具是显式运行的作者脚本，会按几何重新设置导航范围，不是运行时自动调参。代理源为项目 NavigationSystem SupportedAgents；静态导航需在几何/碰撞改变后重建。等待地图加载的 AsyncLoadLock 解除后，调用编辑器 BuildAIPaths 正式构建，而不是在 load_level 当帧请求构建。没有自动搭桥、删除碰撞或补充跨越连接。

## 验证

UE 5.8.2 完整构建通过（`Saved/CameraPresentation-Build2.log`、`DungeonNavigation-Build2.log`，最终檐口/立柱修正 `CameraPresentation-Build3.log`）。原有其他工作区修改未回滚。

最终独立 PIE 报告 `Saved/DungeonCameraNavigation/report.json` 通过，日志 `Saved/DungeonCameraNavigation-Editor9.log`：

- 通过真实 `InputKey` 滚轮按下/释放路径验证 675 / 900 / 1170 cm，初始中档、近远边界及返回中档正确。
- 实际出生点自动剖切 13 个建筑组件；临时无碰撞屋顶进入视线增加 1 个隐藏项，离开后恢复，碰撞状态保持不变。测试屋顶未保存到地图。
- 已查看 `cutaway_before.png` / `cutaway_after.png`：角色能从拱顶及檐口立柱遮挡中显露。当前是整构件剖切，非渐隐材质。
- 4 个新增区域，加上作者原有 2 个范围，共 6 个 NavMeshBoundsVolume；静态导航构建并保存。除主地图外，还保存了容纳原导航 Actor 的 `Cinematic/Map/LV_Cinematic`。未改场景模型材质、灯光、全局启动地图。
- 44 个地面抽样点成功投射导航；最终 20 组查询为 15 条完整路径、5 条局部路径（按该次加载顺序抽样）。不能声称全图连通。没有为分离场景、障碍或缺碰撞擅自补桥/连线。
- 角色在 PIE 中沿一条查询成功的导航路线实际移动 650.8 cm，未掉出地面。
- 新命令行进程只读回读 `readback.json` 通过：未调用重建，20 组路径状态与保存前一致，Recast 为 Static，无测试屋顶。脚本 `Scripts/verify_the_dungeons_navigation.py`。
- 两张修改地图的 Git LFS 属性检查通过。无提交或推送。

未验证全图逐房间行走、大体型 Boss 的导航代理、完整战斗/多人/打包、全套 Automation、所有旋转角度与跨层屋顶效果。出生点、远景白边、作者原有空 Mesh / 旧资产及 Nanite 透明材质警告不在本次修改范围。

使用：打开 `LV_Dungeon_Main`，编辑器视口按 **P** 查看绿色导航区域；PIE 中滚轮切换三档，中键旋转仍保留。配置入口见上文。

## 起点洞窟防遮挡样板（2026-12-05，第二轮）

用户实测指出旧版整组件硬隐藏反复跳变、普通岩石洞顶漏判。已在原 `LV_Dungeon_Main` 的五个导航投射位置重现，原图截图为 `Saved/CutawaySample/baseline_0..4.png`。此前出生点验证不能代表低顶洞窟连续行走。

直接在现有主图添加 `Umbra_Cutaway_EntranceCave_Sample`（`Umbra/Camera` 文件夹，原生 `AUmbraCutawayRegion`），不另建关卡。测试区域中心 (-32000,-26050,-250)、半径 (2500,3150,2250) cm。区域内逐渐启用剖切，离开区域外扩 250 cm 后恢复，默认过渡 0.45 s。三档缩放和原中键旋转规则保留。

第一轮“所有岩石按高度整体剖切”在逻辑测试中通过，但实际截图暴露洞壁破口和空背景，因此未作为视觉通过结果；证据保留于 `Saved/CutawaySample/Round1/`。第二轮明确顶棚 `_Ceiling/_Roof_` 按区域处理，岩壁、立柱和横梁采用相机至角色的渐变局部窗口，保留外围结构。窗口半径由镜头处 180 cm 过渡到角色处 420 cm，边缘宽 60 cm；角色中心以下 60～20 cm 逐步停止裁切，保护地面。这些窗口数值目前是样板 C++/材质常量，尚未开放 Designer 调参。`CutHeight` 是明确顶棚的世界高度下限，并与角色中心 +140 cm 取较高值平滑变化，避免爬坡时切穿地面。

原材质不修改。新材质在 `/Game/Camera/DungeonCutawaySample/`，完整复制父实例链并仅追加 OpacityMask 属性，使用 DitherTemporalAA 和 ShadowReplace；阴影保留与最终画面需实机检查。Python 的 SetMaterialAttributes 属性修改在 UE 5.8 触发数组断言，改由 `UUmbraCutawayEditorLibrary::ConnectSampleOpacityMask` 原生连接，不拆解重建材质所有通道。

`MaterialVariants` 明确匹配原材质与测试材质。运行时仅替换区域相交的普通静态网格材质，排除实例化群组及 `UmbraCameraKeep`；组件加临时 `UmbraCameraManaged`，不再交给旧版硬隐藏。离开 PIE 恢复材质与标签。碰撞、NavMesh、伤害射线不改；鼠标选点和技能预览使用 `TraceVisible` 跳过被完整裁切的三角面，保留同组件未裁部分，不整组件穿透。活跃区域的鼠标查询使用复杂碰撞。

配置优先级：C++ 默认 → 主图区域实例属性；动态材质参数由区域运行时覆盖，不应在材质实例里手调 Fade/Camera/Focus 作为运行时配置。初次作者脚本 `Scripts/configure_dungeon_cutaway_sample.py`，局部窗口修订脚本 `Scripts/refine_dungeon_cutaway_sample.py`；后者是显式作者操作，不会启动时自动执行。禁用区域 `bEnabled` 可对照未裁切效果；恢复到旧系统应通过编辑器移除区域 Actor，原场景材质未保存替换。

验证脚本 `Scripts/smoke_dungeon_cutaway_sample.py`：真实地图五点截图、三档各 12 个方向、边界滞回、淡入淡出中间值、碰撞保持、洞内导航移动。最终结果另见本节后续验证记录。样板仅面向单人本地视角；未覆盖全图、跨层、多视口/多人、所有敌人及技能预警。区域外保留旧逻辑；未将尚未验收的样板推广全图。

局部窗口后界修正：窗口到达角色焦点平面后，在射线参数 1.0～1.08 内归零；鼠标只跳过焦点前方的完整裁切表面。防止圆头窗口切掉角色后方墙体。第二轮（修正前）证据保留于 `Saved/CutawaySample/Round2/`：511 个材质槽、421 个普通网格组件，36 次朝向/距离采样旧硬隐藏数量均为 0，边界滞回、淡入淡出中间值、碰撞不变和约 986.6 cm 洞内寻路通过。此结果不能代替最后一轮画面验收。

验证脚本更正：前几轮 `Rotator` 使用位置参数，造成俯角/滚转变化，不能称为固定俯角 360° 水平旋转验证。最终改为具名 `pitch=-55,yaw=...,roll=0`，并在每个方向断言实际俯角与滚转；前几轮仅保留为遮挡和异常角度截图证据。试验材质开启 Two Sided 以检验裁开岩壳后背面漏空问题，不改作者源材质。此设置与断口效果也需要视觉验收。

### 最终本轮结果：基础验证通过，视觉部分通过

- UE 5.8.2 完整构建 `Saved/CutawaySample-Build4.log` 成功；材质作者 `CutawaySample-Refine3.log` 无错误；最终 PIE `CutawaySample-Validation4.log` 正常退出，报告 `Saved/CutawaySample/region.json` 的 error 为空。
- 421 个组件、511 个槽仅运行时使用测试材质。五个真实导航位置有对照图；已人工查看低顶、洞段过渡及旋转截图。
- 三档各 12 个实际水平朝向，共 36 次；俯角约 -55°、滚转约 0°，旧硬隐藏数量全部为 0。进入/退出存在渐变中间值，外扩边界滞回通过；不等同于主观运动画面完全无噪点。
- 碰撞启用状态前后完全一致；洞内两点完整导航路径有效，角色实际行走 981.9 cm。未重建或修改 NavMesh。
- `region_2.png` 显示原本遮住角色的低顶已打开；`region_3.png` / `region_4.png` 仍存在灰色外部背景和切口问题，Two Sided 只部分改善。不能将本轮称为视觉最终验收通过，不能直接全图推广。下一步应对这些实际洞壁做明确遮挡构件分组与剖口封边/背景遮蔽评估，而不是扩大自动裁切范围。
- 未验证完整战斗、敌人与地面预警覆盖、所有鼠标/拾取/服务交互、全图逐段、帧时间性能、多人或打包；未运行全套 Automation。首次新材质 PSO 创建出现卡顿，不能把本轮视为加载/性能优化完成。
- 地图与新材质 Git LFS 属性已核对；源材质、几何、灯光与原导航不改，无提交或推送。区域只作为当前初始地牢的可撤回测试样板保留。

## 技能 3 / 5 与冲刺、门槛修复准备（2026-12-05，等待其他任务完成）

用户接受上述遮挡样板，报告技能 3、5 在地牢施放失败、冲刺被微小障碍阻断、后续大厅/房间门槛无法跨过。随后用户明确要求先让技能 5 牵引时序与巨魔资产任务完成，本轮停止占用编辑器和构建；下列源码修复尚未编译或验证，不应视为已生效。

已完成的只读验证：`Saved/DungeonTraversal/audit.json`（运行日志 `DungeonTraversal-Audit.log`）在真实 PIE 五个起点/洞窟位置记录 25 组诊断，角色胶囊半径 34、半高 88、MaxStepHeight 45 cm。起点技能 3 的完整跳跃弧线被 `SM_TombWall_03_CeilingArc_05` 阻挡；洞内冲刺水平扫掠在约 35～39 cm 就碰到可行走的倾斜岩面 `SM_RockPile_06` / `SM_Rock_01`，起点也碰到小木板 `SM_ModularWood_01_06`。技能 5 仍要求原配置的完整上方高度；局部还存在渲染复杂地面与简单碰撞地面差异，预览沿用服务器 5 cm 严格一致性检查会误拒绝选点。

另发现部分洞段的岩石简单碰撞侵入可见空间（诊断第三/第四位置存在 initial overlap），这不能通过允许穿墙解决。`Saved/DungeonTraversal/doors.json` 只读记录全图门口构件位置和碰撞类型；门槛的具体故障尚未实机定位，不应声称修好。用户定位为“后续大厅或房间门口”，不是仅起点。

已准备、未构建的源码：
- 新 `Skills/UmbraTraversal.h/.cpp`：共享胶囊碰撞规划。技能 3 先尝试原弧线，再尝试垂直高度比例 0.75/0.5/0.25/0.1，所有候选仍需完整 48 段扫掠通过；最终施放创建该次专用曲线，不改 DA。需验证低顶、墙体、室外原高度和落地表现。
- 技能 5 源点和目的点分别计算实际净空（命中前留 4 cm，至少 24 cm），预览允许投射到物理地面，确认仍检查 5 cm 一致性；伤害、治疗、范围、资源、冷却和原 DA 高度未改。需验证真实输入、选点、取消、落地、低顶与室外高度。暂未完成实际技能战斗测试。
- 冲刺按 25 cm 样本连续探地，使用现有 MaxStepHeight 45 cm 检查抬升/前移/下降的完整胶囊净空，保留墙体和坑洞阻挡，不提高角色通用跨阶高度。需验证小台阶真实跨越、斜坡、墙体、坑洞及现有冲刺表现，不能仅凭规划终点判为通过。
- CameraPresentation / CutawayRegion 在技能 5 脱离角色的 SpringArm 阶段使用地面镜头锚点，避免剖切追随飞升角色而关闭；正常附着镜头不变。需与另一个任务的技能 5 牵引时序修改一起复核。
- `UUmbraDungeonTraversalTestLibrary` 诊断工具初版已构建并用于上述只读 PIE；后加的门洞剖面/冲刺终点接口尚未构建。`Scripts/audit_dungeon_traversal.py`、`audit_dungeon_door_collision.py` 为只读脚本。后者新门洞剖面输出依赖待构建接口。

恢复顺序：确认另外两项已结束并重新检查共享源码/Git状态 → 完整 UmbraEditor 构建 → 重新运行诊断与门洞剖面 → 针对确诊门口碰撞制作可撤回的项目自有碰撞版本或局部门槛过渡（尚未选定，不得直接批量改原资产）→ 真实技能 3/5、冲刺及普通行走回归 → 更新此状态。未修改地图碰撞、NavMesh、角色跨阶默认值或原作者网格资产；未提交或推送。

### 恢复后的实现与验证（2026-12-05）

用户要求继续后，确认编辑器已退出，保留其他任务的技能 5 牵引时序与巨魔工作。上述源码已通过完整构建；最终编译日志 `Saved/DungeonTraversal-ResumeBuild3.log`。这一节取代先前“待构建”的当前状态，先前段落仅为暂停时记录。

最终补充修复：
- 技能 5 原来要求胶囊接触点在目标 12 cm 内，洞内真实接触偏心约 16.6 cm，角色位置却准确到达目标，因而被取消。现在核对角色水平中心距目标不超过 5 cm、接触地面可行走、接触高度差不超过 12 cm；伤害/效果中心保留已确认的地面选点。保留动态错误落点拦截，未修改治疗/伤害计算或另一个任务的牵引时序。
- 冲刺跨阶规划使用完整胶囊。前沿碰到台阶时允许尝试原 MaxStepHeight 内的抬升、前移、下落扫掠，使用实际胶囊落地位置继续规划，避免中心探地线还没到台阶就提前拒绝。每个样本仍检查地面、坡度、完整扫掠和最终重叠，实际移动继续由 CharacterMovement 处理。
- 配置优先级不变：PS 槽位指向的技能 DA 提供 DashDistance（当前 500 cm）、DashDuration、原跳跃曲线和 RecoverySkyHeight（当前 4200 cm）；角色 CharacterMovement 提供 MaxStepHeight（45 cm）。净空适配比例、48 段弧线、25 cm 冲刺采样和安全间隙是 `UmbraTraversal.cpp` 内部规则，非新增资产覆盖项。没有为了测试改短/改长冲刺或提高跨阶高度。

最终 PIE：`Scripts/smoke_dungeon_traversal.py`，日志 `Saved/DungeonTraversal-Smoke5.log`，报告 `Saved/DungeonTraversal/smoke.json`，11 个用例全部通过，error 为空。
- 起点低顶技能 3 真实槽位输入、选点确认与落地；同图临时开阔平台回归也通过。
- 技能 5 起点飞升高度自动限至约 346.4 cm，落地治疗将测试生命 40 提升至约 247；取消返回原点且不治疗，网格可见性恢复。开阔平台飞升仍为原 DA 的 4200 cm，落地治疗通过。选点期间镜头高度保持在地面，误差小于 5 cm。
- 洞内真实冲刺约 500.1 cm；临时 20/35 cm 台阶各冲刺约 500 cm，35 cm 台阶普通行走通过；高墙和地面边缘前停在约 250 cm，无跌穿地面。
- 技能触发走 Enhanced Input；技能 3/5 自动化选点使用明确世界坐标和真实 ConfirmTargeting 请求，以排除桌面鼠标落在 UI 上的影响。冲刺测试则使用屏幕投射定位真实鼠标，因为冲刺优先读移动方向/鼠标，而非仅看 ActorRotation。较早 Smoke1～4 的失败保留为诊断，不能作为最终冲刺结果；初期把 150 cm 实际受阻位移误认为配置值，已用运行时 DA 确认并更正为 500 cm。

门口核实：`audit_dungeon_door_collision.py` 只读扫描构件，`audit_dungeon_door_walk.py` 实际行走，`Saved/DungeonTraversal/door_walk.json`、`door_crossings.json` 和 `DungeonTraversal-DoorWalk3.log` 为证据。10 个入口中 2 个没有找到适合该直线测试的接近落脚点，不视为故障；4 个开放入口跨越成功。原测试固定要求走满 650 cm，低角度截图轮的 BP_Gate_01 在两秒墙钟内走了 646.9 cm，已经完全穿过门洞；`door_crossings.json` 按构件薄轴半径 + 胶囊半径 + 10 cm 间隙重新计算通过门洞所需距离（558.9 cm），不伪造原始位移。脚本后续也采用这个几何判定。

4 个被阻挡的入口为 `BP_TombWall_02_12 / _6 / _7 / _2`，阻挡者均为 `SM_MetalFence_02`。低角度截图 `_12.png`、`_7.png` 显示完整关闭的铁栅门；`fence_blueprint.txt` 读取作者 `BP_MetalFence_01` 的图，Construction/BeginPlay/Overlap/Tick 均未接执行逻辑，没有交互开门功能。这是当前地图的封闭房间，不是应通过提高跨阶或关闭碰撞修复的低门槛；本轮保留。截图低角度与 400 cm 镜臂仅在临时 PIE 中用于检查，未保存或改玩家默认镜头。

既有自动化 `Umbra.Skills.Survival.Definitions`、`Umbra.Skills.GreystoneExpansion`、`Umbra.Skills.LeapRockSmash` 三项全部 Success：`Saved/DungeonTraversal/Automation/index.json` 与 `DungeonTraversal-Automation.log`。启动日志另有引擎初始化阶段 `LogAutomationTest: Condition failed` 通用输出及作者旧资源/Nanite 材质警告；不能称整个 Output Log 零错误，最终指定测试是 3 成功、0 失败。

范围与剩余限制：未保存任何地图/网格/材质/技能 DA，未重建导航，无提交推送；未把起点遮挡样板推广到后续房间。两个洞段导航抽样点仍处于岩石简单碰撞内部，不能保证全图任意落点可施法。未验证完整敌人伤害与 VFX/SFX 战斗链、所有房间、多人、打包或性能；本轮确认的是施放、落地治疗、取消、镜头锚点和移动碰撞。需要开放关闭栅门时，应另做明确开门/开放通道处理，不能把真实栅门当作隐形碰撞直接穿过。
