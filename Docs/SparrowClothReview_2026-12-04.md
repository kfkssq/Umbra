# Sparrow 披风专项复核

范围仅为已接入游侠的披风。保留兜帽几何、材质、官方 ABP EventGraph、移动/转身/射击逻辑、静态头像和两套 Studio。所有资产修改通过 UE 5.8.2 保存；原 Paragon 资产不改。

## 实读结果

证据根目录 `Saved/SparrowClothReview_2026-12-04/`。`audit.json` 记录当前正式角色和官方示例角色的组件配置；当前仍为 ClothVelocityScale=.25、ClothMaxDistanceScale=.35、模拟开启、ClothBlendWeight=1、TeleportRotationThreshold=60、距离阈值300、ResetAfterTeleport=true。官方示例对应速度/距离比例1、旋转阈值0。官方 EventGraph 导出中未发现披风专用修正节点，不能声称原包提供了当前 topdown 转向问题的完整解法。

后续 `base_and_candidate.json` 实读确认：当前导入的官方示例所绑定的基础 Sparrow 网格没有 ClothingAsset；带兜帽的 Rogue 皮肤才有 `Sparrow_Rogue_APEX`。因此不能用基础皮肤的官方 ABP/角色表现证明 Rogue 披风已经正确配置。

Rogue 皮肤的 ClothingAsset `Sparrow_Rogue_APEX` 实际使用 ChaosClothConfig，PhysicsAsset=None，DampingCoefficient=.011095、LocalDamping=0、AngularVelocityScale=.2625、FictitiousAngularScale=1，GravityScale=1，未启用重力覆盖；不能把导出的 Gravity=(0,0,0) 误读为没有重力。SharedSimConfig 原为2次迭代、最大10、1个子步。

UE 5.8.2 本地 ChaosClothingSimulation.cpp 使用 ClothingAsset 自己的 PhysicsAsset 构造布料碰撞器；不能仅凭角色 Mesh 有物理资产就假定布料已经使用它。原包物理资产的实际文本导出见 `OfficialPhysics.t3d`：七个刚体对应 bow_base、head、spine_02、左右前臂、左右小腿。弓体胶囊半径约16.56 cm、圆柱长度约126.96 cm，不能把这套粗弓碰撞直接当成精细披风碰撞。

官方参数说明：[ChaosClothConfig 5.8](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/ChaosCloth/UChaosClothConfig?application_version=5.8)、[Chaos Cloth 5.8 更新](https://dev.epicgames.com/community/learning/tutorials/Wb2V/unreal-engine-chaos-cloth-updates-5-8)。动画驱动约束与惯性参数含义按实际安装版本头文件复核，不将旧 APEX 字段直接套到 Chaos。

## 单项对照

同一正式原型地图、同一真实 Enhanced Input 路线、相同摄像机距离，包含转身起步、移动中点击敌人、举弓射击、恢复移动与反向停步。仅在独立 PIE 临时选择候选网格；使用上一阶段的物理输入隔离，避免录制混入桌面操作。未直接播放测试 Montage、取消冷却或调整移速。

- `Step6_ClothBaseline`：当前正式原网格和参数，新的基线录像。
- `Step6_NoCloth`：只临时关闭模拟，诊断动画基姿态。跑动时披风仍随身体抬起；不能把全部抬起都叫物理风摆。此状态不是交付方案。
- `Step6_Collision`：仅将角色原物理资产接入独立披风网格；仍有明显甩动，单补碰撞不足。
- `Step6_Damped`：在上述基础上把阻尼调为 .08、局部阻尼 .03，连续取样中的多余摆动减轻，模拟未关闭。
- `Step6_BodyOnly`：披风改用独立 `PA_SparrowClothBody`，只清空 bow_base 的胶囊，保留身体形状与索引。这个物理副本只供布料碰撞，角色自身仍用原来的 PhysicsAsset，不替换战斗/布娃娃碰撞。
- `Step6_Inertia`：在 BodyOnly 基础上只将 FictitiousAngularScale 从1调到.2，用于单独评估急转惯性。

各次 `evidence.json` 保留原始状态，`continuous.gif` 与连续帧 contact.jpg 可对照。GIF 使用累计时间边界量化到厘秒，避免把每帧时间分别截短导致整体加速。只凭运行断言通过不代表布料美术验收通过。

候选均是同一 Rogue 网格的 UE 副本，位于 `/Game/Characters/Rogue/Meshes/SK_SparrowRogueCloth_*`，没有替换外观或导入第三方素材。本轮无 C++ 修改，不需要用旧构建结果冒充本轮构建。nosound 未试听；网络、其他皮肤及长时复杂环境接触不在当前验证内。

## 采用配置与正式接入

采用 `SK_SparrowRogueCloth_Inertia`：披风专用 `PA_SparrowClothBody`（原七个身体索引保留，仅清空弓体胶囊）；阻尼 .08、局部阻尼 .03、FictitiousAngularScale .2。身体物理资产、原布料权重/最大距离、重力、动画驱动、线速度/角速度比例及求解迭代均未另外调整。没有关闭布料、使用动画替代模拟或重新烘焙动作。

常规连续取样中急转时的横甩和随后的摆动减轻；`Step6_Inertia15` 在15 FPS上限完成同路线，两次实际射击/移动流程通过。录像可见自然运动和余摆仍存在；跑动时的动画基姿态抬起保留。视觉判断来自连续帧/录像，不是自动网格穿插检测，不能扩展成所有姿态绝无自穿插。

通过 UE 的 `integrate.py` 接入正式 BP_Sparrow，只切换 Mesh 引用；Skeleton、材质引用、角色原 PhysicsAsset、组件变换和全部原有布料组件参数逐项检查一致。旧正式 BP 由 UE 保存到 `/Game/Characters/Rogue/Review/RollbackCloth20261204/BP_Sparrow`。接入记录 `integration.json`。正式入口仍是 `/Game/Characters/Rogue/Maps/L_SparrowPrototype`。

对比录像 `Cloth_Before_After.gif`：左基线、右最终候选，约9.2秒，使用各自真实记录按游戏时间最近帧并排显示，没有加速；两次真实输入的具体时点存在少量差异。各自完整连续录像保留在相应 case 目录。

正式新进程 `Step6_ClothFormal` 回归完成：121帧、约9.28秒游戏采样，实际加载 SK_SparrowRogueCloth_Inertia，disable_cloth_simulation=False、blend_weight=1，两个权威发箭记录，输入隔离已恢复，进程正常退出。没有临时替换玩家类或该轮网格引用。完整录像 `Step6_ClothFormal/continuous.gif`；全部八组结果汇总 `final-results.json`。ABP、普攻能力、PlayerState、原包 Rogue 网格/PhysicsAsset 和静态头像的接入前后哈希相同，只有正式 BP 的 Mesh 引用有意改变。新资产 LFS filter 已核实。

回退只需在 UE 将正式 BP_Sparrow 的 Mesh 引用恢复为 `integration.json` 中的原 `Sparrow_Rogue` 并 Compile/Save；其他组件参数本轮未改，不必重置。完整旧 BP 备份可用于核对。不要直接覆盖或删除 uasset；不要把披风专用 PA 换成角色的布娃娃/战斗 PhysicsAsset。
