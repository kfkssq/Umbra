# HallowedDepths 地牢玩法测试

> 2026-12-02：本文自建地牢样本已按用户要求退役并清理，以下入口与验证结果仅为历史记录；请勿按旧脚本重建。来源素材包保留，清理清单见 [ProjectCleanup](ProjectCleanup.md)。

日期：2026-11-29。范围为复制主场景，接入正式角色与镜头，验证一段走廊、门洞和长室里的导航与少量敌人战斗。

## 入口与配置

- 测试地图：`/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab`。在内容浏览器打开后 PIE；项目启动地图不变。
- 来源：`/Game/Asset/HallowedDepths/Levels/LVL_HallowedDepths_Main`，通过 LevelEditorSubsystem 复制。包来源及原有问题见 [HallowedDepthsImport](HallowedDepthsImport.md)。源地图和网格不在本轮保存范围。
- 地图 WorldSettings 显式使用 `BP_UmbraGameMode`，由它生成正式 `BP_UmbraPlayerCharacter`；镜头沿用角色默认 SpringArm 900 cm、俯角 55 度、FOV 90。没有 Level Blueprint 战斗计算。
- PlayerStart 初设 `(1700,0,110)` cm，朝向负 X；向负 X 经过墓穴走廊、门洞进入带牢房的长室。
- 四个固定敌人复用 `BP_DK_Soldier` / `BP_DK_Raider`，各两名；属性、技能、AI、装备和音频继承现有 Blueprint → EnemyDefinition → AIProfile 配置。地图仅覆盖坐标与外观种子 410–413，不覆盖伤害或生命计算。
- 导航体积中心 `(-550,0,200)`、半尺寸 `(3100,1500,600)` cm，使用项目支持的导航 Agent 和 Dynamic Recast，加载时强制重建。

## 剖顶策略与工具

本轮使用测试地图固定剖顶：屋顶、悬空高位网格及入口门扇在副本中隐藏，关闭这些实例的碰撞；原资源不变。顶层植被单独关闭实例渲染及碰撞，避免无碰撞植被逃过射线检查但仍盖住整个角色。此策略不是运行时动态墙体淡出系统。具体实例清单写入 `Saved/HallowedGameplay/authoring.json` 和 `tuning.json`。

门洞实测曾出现导航断开、前景门框遮住角色。副本将三个对应门框实例隐藏并关闭原碰撞，在 X=-480/-740、Y=±260 cm 设置四个不可见边界盒，每个 60×200×100 cm，中间通道宽 320 cm；其余原墙体与地面道具保留。最后一轮还隐藏了门口 `StaticMeshActor_52` 藤蔓、四组 BP_Chain 和七个 SM_Chain_Chamber 悬挂装饰。该局部测试处理需要后续美术整理，不能视为源网格碰撞已修复。

剖顶后原包日光导致过曝，测试图将日光强度从 30 调至 1，关闭原三个后期体积与高度雾；新增最高优先级全局后期体积，手动曝光补偿 9.5、Bloom 0.2、色差 0。烛火等局部照明保留。该地图覆盖优先于原后期体积，角色镜头参数不变。

- `Scripts/audit_hallowed_layout.py`：只读读取原场景 Actor、位置、边界与网格。
- `Scripts/configure_hallowed_gameplay.py`：编辑器创建与保存独立测试地图，成功后拒绝重复覆盖。
- `Scripts/tune_hallowed_gameplay.py`：根据实机反馈调整副本遮挡、门洞和曝光，不编辑共享网格/材质。
- `Source/UmbraEditorTools/UmbraNativeSkillLab.cpp`：现有导航生成辅助函数仅新增这张地图的精确路径白名单，原包路径仍不允许调用。
- `Scripts/smoke_hallowed_gameplay.py`：带渲染 PIE，地面点击移动、技能 1 剑气、连续寻路、敌人追击/伤害与技能 2 范围伤害。导航阶段暂时关闭敌人 AI/碰撞并冻结移动，战斗阶段恢复；测试修改不保存。角色回血属于测试夹具，不是地图规则。
- `Scripts/verify_hallowed_gameplay_scope.py`：离线比对 658 个供应商文件哈希并检查新地图 LFS。

## 验证记录

最终证据位于 `Saved/HallowedGameplay/`：

- `Build.log`：编辑器关闭后 UmbraEditor Win64 Development 构建成功，20.84 秒。仅调整编辑器导航辅助函数白名单，没有改动运行时技能/AI规则。
- `PIEFinal.log`、`pie.json`：新进程带渲染测试 66.015 秒通过。正式玩家、900 cm 镜头/FOV90、四名骑士与半径35/高度144 cm导航 Agent 均从运行时读取。
- 地面点击实际到达目标；11 段完整导航路径均由 CharacterMovement 连续走完，包含走廊、门洞、长室与两侧位置，未用传送冒充通行。12 个停留位置的头部/躯干射线共24条无阻挡，并人工查看实际截图，避免将无碰撞植被误判为可见。
- 技能1使用当前的模式切换与左键攻击流程：第一名骑士 Health+Toughness 从720到676。房间两名骑士同时攻击，记录11次玩家生命下降；技能2将房间敌人组合池720→711、480→471。所有伤害来自原有GAS链。走廊第二名骑士未在该隔离测试中专项验证追击；不宣称四只敌人同时通过全图寻路或完整平衡验收。
- `Automation/index.json`、`Automation.log`：`Umbra.Skills` 13/13 成功，0失败/0警告测试。
- `scope-final.json`：658个供应商文件SHA-256不变，新地图命中LFS。5份本轮脚本语法检查通过；相关已跟踪文本diff空白检查通过。无提交/推送。
- 已查看最终 `01_spawn.png`、`route_04.png`、`route_06.png` 和 `03_room_skill.png`。截图来自实际游戏Viewport像素，不含Slate HUD，不作为HUD隐藏的证据。

失败轮次保留：初版导航复制方式不可用，其中临时子关卡尝试触发编辑器崩溃，最终改用已有C++导航辅助工具；首轮敌人冻结但仍碰撞导致路线堵塞；第二轮识别门洞断路；第三轮测试脚本误按旧版技能1瞄准流程，已按当前模式切换流程修正；第四轮玩法通过但门口藤蔓仍挡镜头，最终轮修复后通过。对应 `Authoring*.log`、`pie-first/second/third/fourth.json` 不算最终验收成功。

材质/渲染剩余问题：本轮 `PIEFinal.log` 记录 `MI_Ornament`、`MI_WallCrypt_01/02`、`MI_TrimSheetDoorCrypt_01`、`MI_WA_Moss/Moss1`、`MI_AssetsBook` 的 ORM 纹理 requires non-virtual texture 错误，以及 VSM 单次投影局部光源数量溢出警告。未修改共享材质或纹理以扩大本次范围，画面已检查但不能声明所有材质/阴影无误。源包未使用材质和演示动画的既有问题仍见导入文档。

本轮不包含完整地牢布局、Boss、奖励、生成器、动态遮挡系统、多人、打包或性能验收。未专项覆盖技能3–6、冲刺跨门槛、所有牢房/墙角以及完整路线的自由镜头变化。当前长室仍偏窄，适合少量近战验证；大规模群怪和Boss需要另选更宽场地。
