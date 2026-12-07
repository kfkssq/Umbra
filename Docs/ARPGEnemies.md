# 暗黑式敌人原型

2026-11-30 后续规定：正式敌人采用普通、精英、重甲、重甲精英四类；见 [分类与装备评审](EnemyClassificationReview.md)。下文 Soldier/Raider/Elite 为已有攻击行为原型，不代表最终分类。主地图三个新增样例 AI 已应用户要求关闭，历史追击验证仍保留。

目标：群怪追击、破韧反馈、技能分段控制和可配置模块化骑士。属于原型验证，不包含完整装备背包、掉落扩展、存档或 Boss 战系统。

## 测试入口

- `/Game/Enemies/DarkKnight/Maps/L_DarkKnightEncounter`：三个固定样例与一个六人随机生成器，有动态导航。
- `/Game/Enemies/DarkKnight/Maps/L_DarkKnightRecovery`：保留单人受控动作靶场。
- 新敌人父蓝图 `BP_Enemy_ARPGDarkKnight`，固定配置 `BP_DK_Soldier / Raider / Elite`。
- 2026-11-30：常用主测试地图 `/Game/Maps/L_Prototype` 增加三类各一个，位于出生点 `+Y` 方向空地；原有七个敌人、商人、铁砧及测试物品保留。Outliner 文件夹 `Testing/NewEnemies`，标签 `Prototype_ARPG_Soldier/Raider/Elite`。相对 PlayerStart 的位置依次为 `(-900,1600,8)`、`(0,2000,8)`、`(900,1600,8)` cm，外观种子 100/101/102。出生时不在新敌人 1100 cm 的默认发现范围内，靠近后正常追击。
- 主地图放置入口 `Scripts/place_prototype_enemies.py`：仅保存主地图，按固定标签复用实例，重跑会重设上述位置、朝向、种子和 AI 开关（当前为关闭），不覆盖 BP/Definition 调参。现有 Recast 使用 Dynamic 与 ForceRebuildOnLoad，导航 Bounds 保留。属性与行为仍按上述 BP → Definition 的既有规则提供。
- `Scripts/smoke_prototype_enemies.py` 会先执行放置并重新加载地图，再运行最小渲染 PIE；测试期间临时隔离敌人并提高玩家生命，结束后这些 PIE 改动丢弃。通过 ExecutePythonScript 启动时完成后退出，手工测试需正常打开主地图。证据写入 `Saved/PrototypeEnemies/`。
- 本轮 UE 5.8.2 验证通过：保存后重载，三种实际类/Definition、AI 控制器、启用状态、五个可见模型部件、GAS 最大生命及出生点到三处的导航路径；每类靠近玩家后移动约 392–401 cm，均进入 Attacking。已查看精英附近渲染截图。`pie.json` 为通过结果，`placement.json` 保存位置与原导航设置；原地图备份在 `Saved/PrototypeEnemies/L_Prototype.before.umap`。日志仍有启动期既有 Condition failed，不宣称全日志无错误。本次未改 C++、未重编译、未跑完整 Automation、未验收全部技能/伤害音效/多人/打包。

## 规则与配置来源

### 韧性与技能控制

`UmbraDamage::Apply` 在服务器实际扣除生命后处理命中反应；纯护盾吸收、闪避、零伤害、持续伤害和反伤不触发这条控制链。韧性继续使用已有 GAS `PhysicalResilience`，不是 UI 重算。普通命中先扣韧性，再决定反应；破韧的当次可以击退，正值（包括恢复中的小数）保护攻击不被受击蒙太奇打断。已有防御规则仍按伤害类型消耗物理/魔法条；新控制的默认门槛为物理韧性。

新敌人的 `CrowdControl.bUsePoiseReactions` 开启规则；旧敌人默认关闭。破韧默认击退速度来自组件 `BrokenPoiseKnockbackSpeed`（500 cm/s），间隔来自 `HitReactionCooldown`（0.65 s），位移上限/恢复动画来自 `DA_DarkKnightRecovery`。已有硬霸体、冻结和控制占用门槛仍有效。技能 5 的聚怪牵引保持原行为，不属于本轮韧性门控的击倒/击退。

技能数据 `HitReaction` 是默认，`HitReactionPhases[阶段]` 覆盖默认。施法时将配置与独立 CastId 捕获到 `FUmbraSkillDamageSnapshot`，后续阶段使用快照，不读取施放后变化的配置。每个描述可配置控制类型、扣韧性开关、空韧性要求、水平/垂直速度（cm/s）、方向和倒地停留（s；-1 使用恢复配置）。

| 技能 | 阶段 | 已配置控制 |
|---|---|---|
| 3 LeapSlam | RockImpact | 空韧性后击倒 |
| 3 | RockCrack | 无控制、不扣韧性 |
| 3 | RockBurst | 击飞，可接续本次施法的击倒 |
| 5 StoneRecovery | RecoveryLanding | 空韧性后击倒 |
| 5 | RecoveryEruption | 本次击倒接续垂直击飞，不额外扣韧性 |

接续必须同时满足施法者与 CastId 相同、目标仍处于 FallingDown/Downed；不会反复重置空中状态。技能 3 中心落点与外圈爆发伤害区域不同，中心目标的第二段仅续控制，不扩大原伤害区域或补一笔伤害。技能 5 后入场目标没有首段授权，不会被无条件击飞。倒地、落地、爬起沿用 [恢复动画契约](DarkKnightEnemyRecovery.md)。

### AI

`AUmbraARPGEnemyController` 为新角色独立使用，不覆盖旧控制器。服务器以 0.1 s 间隔决策：发现最近可见活玩家 → 追击与分散接近 → 朝向目标 → 按权重/距离/冷却选择攻击。允许多个敌人同时攻击；攻击过程中保持动作承诺，不持续跟随旋转。受控/冻结暂停，结束后继续追击。

`DA_AI_*` 控制发现距离、丢失距离、出生点活动半径、丢失视野宽限、攻击/寻路间隔、卡住超时、巡逻半径、转向速度及接近角度。距离 cm、时间 s、角度 deg。默认动态重寻路每 0.4 s；碰撞避让开启。卡住后调整接近角度，连续三次无进展返回出生点；失去目标或越界同样返回。返回成功恢复防御状态，等待 2 s 再搜索；不可达时退避重试，不瞬移。

`DA_Enemy_*` 选择 AIProfile，覆盖角色表现和出生属性；攻击选项各自配置 Ability、距离范围、冷却和权重。AI 总间隔与选项冷却均需满足。精英范围攻击选择独立能力，0.8 s 后开始命中窗口，普通剑士为 0.35 s；现有高亮接口应用到模块化部件。范围攻击逐个结算活玩家，并检查场景遮挡。

### 属性、装备与生成

| 配置 | 生命 | 攻击力 | 移速 cm/s | 物理韧性 | AI 攻击间隔 s |
|---|---:|---:|---:|---:|---:|
| Soldier 剑士 | 360 | 12 | 330 | 4 | 1.2 |
| Raider 突袭者 | 240 | 10 | 440 | 3 | 0.9 |
| Elite 处刑者 | 900 | 22 | 280 | 7 | 2.0 |

数值为原型起点。出生顺序：基础角色 GAS 初始化 → Definition 属性通过 Instant GE 覆盖 → 生命填满 → 授予配置攻击。Definition 不使用仅开发环境生效的 DebugInitialAttributes；该结构只公开实际支持的属性。防御容量在基础初始化前设置。

外观配置是一组完整装配：PoseMesh、五个 Parts、静态剑、WeaponBone/Transform、每部件材质覆盖。隐藏的主骨架仍计算姿态，五个部件使用 LeaderPose；只接受与主骨架一致的完整五部件组合，否则退回主模型。不要将有身体缺口的任意拆件独立随机组合。当前男骑士五部件为 Armor/Boots/Gauntlets/Helmet/Pants；女骑士需要另建匹配骨架的动画与恢复配置，当前未接入随机池。

材质副本位于项目 `DarkKnight/Materials`，仅修改已存在的 `Base Color - Part 01`，原包不修改。钢、暗红、铜色各有明暗两个完整外观。角色 `AppearanceSeed` 决定选择；外观不改变伤害或提供真实玩家装备物品。

`BP_DarkKnightEncounter`：Count、Seed、Radius、Definitions（当前等概率）、EnemyClass。服务器等待导航就绪后一次性生成；投影落点到导航，检查最小间距与生成碰撞。默认六人、Seed=1337、半径 380 cm。拥挤或无可用导航时可能少于请求数量，应查看 SpawnedCount/日志；重复调用不重复生成。Definition/Seed 复制给客户端，表现按相同种子构造。关卡 RecastNavMesh 必须同时配置 Dynamic 与 ForceRebuildOnLoad：命令行创建的关卡没有烘焙 tile，仅 Dynamic 不保证首轮启动生成可用导航。

## 维护与验证

- `Scripts/configure_enemy_control_phases.py`：技能 3/5 的阶段配置及原骑士韧性选择开关。
- `Scripts/configure_arpg_enemies.py`：三类敌人、材质、能力、生成器与独立关卡。重跑会恢复这些资产的脚本默认值；调参后不要无意覆盖。
- `Scripts/smoke_enemy_poise.py`：真实攻击中的前三击保护、第四击击退、恢复期保护。
- `Scripts/smoke_enemy_skill_phases.py`：实际输入施放 3/5，破韧链、非破韧与护盾门控。
- `Scripts/smoke_arpg_enemies.py`：生成、模块化部件、属性、群怪攻击、返回与视线。
- `Umbra.Combat.EnemyPoise`：结算门控、快照、不允许其他 CastId 抢接、无额外扣韧性。

2026-11-27 当前证据：UE 5.8.2 完整构建通过（`Saved/EnemyDevelopment/stage34-final-build.log`）；韧性 PIE 16 项检查通过；实际技能输入六场景 54 项检查通过；EnemyPoise、EnemyDefenses、ElementalStatuses 三项自动化通过（`Stage12FinalAutomation/index.json`）。群怪最终 63 项检查通过，观察到三名敌人同时攻击、14 次扣血事件，返回各自出生点的误差均小于 77 cm；跨两次 PIE 的种子复现、模块化敌人破韧及 AI 恢复通过。已查看 `modular-closeup.png`，三类完整装配、武器和配色可辨。证据位于 `Saved/EnemyDevelopment/stage1-pie.json`、`stage2-pie.json`、`stage34-pie.json` 与 `stage34-acceptance-pie.log`。五个脚本语法检查、变更空白检查、文档入口与新资产 LFS 规则检查通过。

未完成打包、多人实机、长时性能、大量怪物压力、所有不可达地形、精英范围攻击同时命中多个玩家及女骑士适配验证；不能把类中的复制声明视为联机验收。当前不包含远程兵、召唤兵、精英词缀或复杂 Boss 决策。既有原包输入映射与 Greystone 动画除零警告仍可出现。
