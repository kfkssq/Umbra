# 环绕剑：剑尖外缘与统一局部拖尾

2026-11-26：火焰和冰霜共用角色圆心局部采样，替代冰霜此前的世界空间轨迹。

## 空间与配置

`AUmbraOrbitSword::UpdateTrailFrame` 把拖尾组件置于角色圆心，旋转固定为零，缩放为1。所有拖尾发射器使用 Local Space；已有历史粒子随角色平移，不随剑旋转，也不留在地面。收回期间继续更新圆心直到粒子清理。

从子预制件实际 SkeletalMesh 的 ImportedBounds 取本地 Z 两端，通过该网格组件的完整变换得到世界端点，离圆心较远的一端为剑尖。它不使用旧 Greystone 剑插槽，也不使用写死的剑长。

- `User.OrbitBladePosition`：刀光中心线 = 剑尖 − 向外刃方向 × 宽度/2 − 角色圆心。刀光外缘因而对齐剑尖。
- `User.OrbitBladeFacing`：从剑根指向剑尖的单位方向。
- `User.OrbitBladeTipPosition`：剑尖 − 角色圆心，作为火焰、冰片与雾气的生成位置。
- `User.OrbitBladeVelocity`：剑尖局部环绕速度（厘米/秒），供冰霜 SpawnPerUnit 使用；不把角色平移算入发射距离。
- `User.OrbitParticleOffset`：零，替代原相对端点偏移，避免已经从剑尖采样后再向外偏移。

刀光宽度仍来自项目副本的原包参数：火焰 `User.Trail Width=80cm`，冰霜实际刀光绑定 `User.Slash Width=135cm`。编辑器适配工具将其绑定到统一的 `User.OrbitTrailWidth`，同一个值同时用于几何宽度和中心线定位。改宽度后重新运行配置脚本；原字段是配置来源，Orbit 字段为派生接口，旧 DA OrbitTrailWidth 不覆盖这两种原包拖尾。

## 资源适配

`Scripts/configure_orbit_tip_frame.py` 通过 UE Editor 保存两个现有项目拖尾副本，内部复用历史 API 名 `BindOriginalFireTrail`，现在该实现对火焰与冰霜使用相同契约。`configure_original_ice_orbit.py` 也调用此入口，避免重配冰霜时恢复世界空间行为。

保留全部发射器、原渲染材质、颜色、装饰粒子发射密度、粒子寿命及已完成的持续发射生命周期。只替换空间采样：InitializeParticle 的位置/外偏移和刀光方向/宽度；SpawnPerUnit 读取局部环绕速度。冰霜 ShapeLocation 由统一剑尖采样替代，Collision 模块关闭，防止世界空间发射体积覆盖局部采样、或碎片碰地后固定在世界位置。不是关闭冰片或雾气发射器；它们仍有原重力、噪声与消散，因此会在圆形刀光附近自然散开。

剑身预制件、角色运动、环绕半径/高度/周期、伤害与音效保持既有逻辑。第三方原件不修改。

## 验证入口

`Scripts/smoke_orbit_tip_frame.py` 在重启后的真实 PIE 中检查两学派静止、快速斜向移动、主动收回及无学派隔离。按实际网格端点核对外缘误差，检查组件跟随圆心且不旋转，并对可读取的 CPU Ribbon 样本检查圆形半径。2026-11-26衔接修正：刀光改为NoInterpolation，并同步SpawnScript Usage，GPU仍启用生成帧粒子更新。此前RunUpdateScript仍按spawn remainder插值uniform位置，30FPS下最新刀光点落后剑身最多13.9cm。现在使用当前帧位置，并将刀光SpawnRate绑定到User.OrbitRibbonSpawnRate=2/帧时长（时长下限1ms），保证每帧有前端点；双样本容忍生成计数的小数舍入，重合点不增加刀光宽度。只调整Ribbon几何采样，装饰粒子的生成率和全部材质不改。截图放在数值采样结束后：早期同步截图停顿后仍出现2.49cm瞬时半径误差，卡帧稳定性不在本轮通过范围内。正常采样时冰霜最大半径误差0.088cm。火焰 GPU 历史无法由现有 CPU 读取器返回，使用参数几何核对与截图检查，不宣称已读取其 GPU 轨迹。

证据位于 `Saved/OrbitTipFrame`；最终结果与未验证范围见 Progress.md。

衔接验证入口：Scripts/configure_orbit_trail_join.py统一保存火焰、冰霜、毒液副本；Scripts/smoke_orbit_trail_join.py覆盖三学派静止30FPS、移动60FPS、收回120FPS及无学派，补充真实CPU刀光前端距离断言。Scripts/diagnose_orbit_join.py记录30FPS基线与修复后对比。GPU前端仍以渲染截图验收，不宣称CPU读取器覆盖GPU。
