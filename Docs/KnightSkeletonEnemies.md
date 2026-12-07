# 骑士与骷髅敌人（2026-11-30）

> 受击震退已单独重新设计：完整四方向动作、短冲量、保留退出姿态，替换下文初版 Heavy 片段。最新配置与验证见 [敌人受击震退](EnemyRecoil.md)。

## 当前授权与配置

用户在原包核实后明确选择“骑士加骷髅，各制作普通和精英版本”，随后授权正式制作并放置四个单类型方阵。当前范围为 DarkKnightMaleFemale 骑士与 Undead_Knight 骷髅，不再适用此前只允许骑士的临时范围；此前未经授权的亡灵评审仍作为纠错历史保留。本次没有将重甲四分类完整装备系统纳入范围。

| 类型 | Blueprint | 生命 | 攻击 | 移速 cm/s | 额外坚韧生命层 | 缩放 | 方阵中心 XY |
|---|---|---:|---:|---:|---:|---:|---|
| 普通骑士 | `/Game/Enemies/DarkKnight/BP_KnightNormal` | 360 | 12 | 330 | 0 | 1 | 1250,-825 |
| 精英骑士 | `/Game/Enemies/DarkKnight/BP_KnightElite` | 900 | 22 | 280 | 1 | 1.2 | 1250,-275 |
| 普通骷髅 | `/Game/Enemies/Skeleton/BP_SkeletonNormal` | 260 | 10 | 360 | 0 | 1 | 1250,275 |
| 精英骷髅 | `/Game/Enemies/Skeleton/BP_SkeletonElite` | 650 | 18 | 310 | 1 | 1.2 | 1250,825 |

测试地图 `/Game/Maps/L_Prototype`。每类 3×3、9只，共36只，阵内间距160cm。2026-12-01按用户要求移至出生点前方一排，阵中心距前方1250cm、横向中心间距550cm，最近一排前距1090cm。World Outliner 文件夹 `Testing/EnemyFormations/<类型>`；标签 `Formation_<类型>_R<行>C<列>`。原地图设施与旧敌人保留。四个新 BP 与地图实例默认 `AIBehaviorEnabled=false`，允许被攻击、受控和死亡；需要主动战斗时可以在实例 Details 启用 AI。自动验证仅在临时 PIE 世界启用 AI，不保存该状态。

数值源为各自 `Definitions/DA_<类型>`，由 `AUmbraARPGEnemyCharacter::ApplySpawnAttributes` 经 GAS 应用，覆盖角色初始属性；精英当前1层，每层等于最大生命，继续使用现有坚韧扣除与破条规则。体型在 BP 根胶囊默认缩放配置，方阵实例显式设为同值。1.2倍、属性数值均为可调的本次原型默认值，不代表最终平衡。

## 动作与资源边界

- 骑士沿用项目已有模块化完整装备、材质、攻击与六段恢复资源。普通使用 Soldier 配置，精英使用 Elite 配置派生，各自独立 Definition。
- 骷髅使用包内完整非布料 `SK_Undead_Knight`。该模型的 Armor 材质槽包含身体表面，不能靠隐藏该槽假装脱甲；本次保留完整身体。普通/精英由体型和额外生命层区分，不声称拥有包内不存在的替换头盔。
- 骷髅 Idle、Run、Death 使用同包动画；原包没有剑攻击序列，本次把已授权骑士 Attack_01 重定向到骷髅骨架。剑使用 Undead_Knight 自带 SM_Sword，并回读原包 Blueprint 的 Sword 插槽与相对变换。
- 骷髅恢复沿用项目已有 UltimateHitReactionSystem 来源，生成独立重定向与烘焙副本：击退、倒下、空中、落地、倒地保持、起身。采用连续来源的倒下/起身片段以保持姿态衔接；包内 Prone_To_Stand 保留原状。
- 动画蓝图复用 `UUmbraEnemyRecoveryAnimInstance`：移动/待机、攻击蒙太奇和控制姿态；攻击窗口通知结算现有 GAS 伤害，死亡与状态系统沿用原生敌人实现。
- 供应商文件不修改。派生资源在 `/Game/Enemies/Skeleton/`；源包来源/许可沿用原导入记录。恢复编辑器辅助函数的允许目录扩展为项目 DarkKnight 与 Skeleton 派生目录，不开放供应商目录。

## 重现与验证入口

依次在关联 UE 5.8 编辑器执行 `Scripts/retarget_skeleton_enemies.py`、`Scripts/configure_knight_skeleton.py`；前者生成目标骨架动画，后者保存配置和主地图。已有动画资源不覆盖，地图按标签复用实例，避免重复生成方阵。`Scripts/smoke_knight_skeleton.py` 在渲染 PIE 中检查实际属性、缩放、AI关闭、恢复状态、攻击伤害与死亡，并输出截图。

证据目录 `Saved/KnightSkeleton/`：`retarget.json`、`authoring.json`、`pie.json` 与对应日志/截图；该目录为生成文件，不提交。

本次验证（UE 5.8.2）：

- 完整 UmbraEditor Win64 Development 构建通过。资产作者报告通过；保存后由新的编辑器进程重载主地图，36个实例的数量、AI关闭、体型、GAS生命和坚韧容量逐个核对通过。
- 渲染 PIE 对四种代表分别验证击倒→倒地→起身、击飞→真实碰撞落地→倒地→起身；观察到所有中间状态，头部实际由地面升起。精英完整坚韧层拒绝直接击倒，清空后允许控制。
- 各代表从距离600cm发起追击并经过攻击通知造成真实 GAS 伤害：8秒测试窗口内分别造成36、44、30、54生命损失；均有实际寻路请求。四种倒地死亡均终止恢复、保持倒地姿态。
- 第二次独立 PIE 通过真实结算命中验证普通敌人扣生命、精英先扣额外层且不扣生命、精英破条触发受控；六段恢复逐个确认非叠加且匹配当前骨架。骷髅倒地冻结暂停、解冻后起身、真实致死伤害检查通过。
- 已查看两种敌人待机/倒地、精英攻击、完整方阵与全图截图。剑使用有效插槽，模型完整，阵列未重叠。LFS 属性确认新 .uasset 与主地图 .umap 使用 lfs；供应商目录无本次变更。
- `Umbra.Combat.EnemyDefenses`、`Umbra.Combat.EnemyPoise` 两项自动化回归均 Success（0失败）。Poise 测试环境有一条 `Missing DamageImpact form=2 style=0 surface=2` 音频映射警告，报告保留在 `Saved/KnightSkeleton/Automation/`。

限制：未进行多人、打包版本、全部技能组合、长时间群战性能测试；36只同时开启AI的压力场景未验证。日志仍有项目已有的旧Paragon输入绑定/Rig兼容警告，以及骑士分件在控制切换期间的一次布料回写警告；当前截图未观察到模型缺失，本次未改供应商布料。动画重定向完成原型接入，不代表逐帧美术精修验收。

## 2026-12-01 方阵靠近出生点

仅移动现有36只 Formation 实例的位置，保持每阵3×3、类型、旋转、体型、数值和AI关闭；其余场景Actor变换逐项核对未变。入口 Scripts/compact_enemy_formations.py；原生成脚本同步新建实例坐标。UE 5.8保存后重载并PIE核对四类各9只、前后/横向范围正确、观察3秒保持原位。证据 Saved/CompactEnemyFormations/result.json。未改C++，未重新构建或重跑战斗、多人测试。
