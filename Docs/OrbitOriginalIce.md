# 冰霜环绕剑：原素材组合与完整拖尾

2026-11-26，按火焰已采用的原素材复用原则，逐学派接入，本轮只处理冰霜。

## 来源与配置

原地图 `/Game/Asset/SlashTrailElemental/Map/Overview` 的独立展示剑：

- `SkeletalMeshActor_14`：`SK_Dual_Blade_Talon`，直接使用 `M_Weapon_Ice`。
- `NiagaraActor_7`：完整 `NS_Sword_Ice`，保留实例参数及相对模型的位置、旋转和缩放。
- 拖尾源：`NS_SlashTrail_Ice`，完整保留 Empty001 刀光、Ice_Mesh_fragments 冰块、ember_Black001 雾气。剑身原系统禁用的碎片层也保持其原状态，不擅自启用。

`Scripts/configure_original_ice_orbit.py` 在 UE Editor 内创建并保存 `/Game/Skills/Greystone/FX/BP_OrbitSword_OriginalIce` 与 `NS_OrbitSword_OriginalIceTrail`。第三方原件不修改。

入口为 `DA_SwordStorm → OrbitSchoolVisuals → Cold`：SourceVisual 指向该预制件，SourceRotation 为 Pitch=-90，Trail 指向原拖尾副本，SourceTrailCleanupDelay=3.2秒（覆盖源碎片最长3秒寿命并留余量）。SourceVisual 存在时优先使用整组外观，跳过该项旧 Aura、Overlay、颜色、宽度及寿命覆盖。火焰继续优先使用已有 OrbitFireVisual/OrbitFireTrail 字段。

## 运动与采样边界

原有环绕Actor的位置、半径、高度、周期和旋转规律不变，模型轴向适配只发生在子视觉。保持施放学派快照；后续卸装不切换已经召唤的剑。

火焰与冰霜现共用角色圆心 Local Space，实际剑尖定位刀光外缘；历史粒子随角色平移，移动时保持圆形。SpawnPerUnit 读取局部环绕速度，ShapeLocation 由剑尖采样替代，地面 Collision 关闭。全部发射器、材质和单粒子寿命保留。原短挥击的持续发射适配仍保留。完整接口、宽度来源、空间边界与验证见 [OrbitTrailFrame](OrbitTrailFrame.md)。

到期或收回停止拖尾发射并销毁剑身子Actor；保留时间取 SourceTrailCleanupDelay 与 OrbitTrailCleanupDelay 较大值。无学派不创建冰霜层。伤害、燃烧门控及火焰声音门控不变，冰霜不借用火焰循环声。

## 验证

`Scripts/audit_original_ice_orbit.py` 只读核对独立展示剑，排除旁边角色演示；`Scripts/smoke_original_ice_orbit.py` 检查无学派、冰霜静止/移动/主动收回、原模型与材质、运动框架、实际粒子及仅刀光的历史采样（排除残留碎片误判）、卸装快照及到期清理，并保存近景与移动截图。最终四案例通过，静止/移动采得33/32个连续Ribbon样本；新进程读盘确认预制件、拖尾、4处Infinite节点和3.2秒清理配置。结果位于 `Saved/OrbitIceOriginal`。本轮构建、实测和未验证范围记录于 Progress.md；历史结果不代表当前验证。

2026-11-26 拖尾衔接修正：Ribbon使用当前帧位置且按帧生成几何采样点，解决刀光前端落后剑身的问题；装饰粒子生成率、寿命、材质保持既有值。最新覆盖规则与验证见 [OrbitTrailFrame](OrbitTrailFrame.md)。
