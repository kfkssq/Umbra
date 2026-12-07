# 火焰环绕剑：素材地图原样复用

2026-11-26 用户明确：素材地图就是视觉标准，无需再次确认目标外观；按学派逐个完成，先火焰。

## 配置与来源

`/Game/Skills/Greystone/DA_SwordStorm` → `Storm / Orbit / Source Visual`：

- `OrbitFireVisual`：`/Game/Skills/Greystone/FX/BP_OrbitSword_OriginalFire`。
- `OrbitFireRotation`：将原地图竖直展示方向转为水平环绕，当前 Pitch=-90。只作子视觉的模型轴向适配。环绕Actor始终沿用原 OrbitSwordRotation，子视觉相对旋转为其逆旋转乘以该适配值。

该 Blueprint 从原包 `/Game/Asset/SlashTrailElemental/Map/Overview` 的真实场景组件复制：`SkeletalMeshActor_11` 的 `SK_Dual_Blade_Talon` 模型及 `M_Weapon_Fire` 直接材质，`NiagaraActor_1` 的完整 `NS_Sword_Fire` 及实例参数。以素材剑世界包围盒中心为共同原点，保留两个组件的相对位置、旋转和缩放。不提取或重制模型、不替换加法覆盖材质、不关闭发射器、不改颜色/尺寸/寿命/生成率。第三方源资产不修改。

只将组件改为 Movable 并关闭物理碰撞（实际伤害由现有环绕Sweep结算）。运行时以 ChildActor 承载整组外观；火焰施放快照选择该预制件，隐藏旧实体剑，不激活旧 Aura/宽亮Ribbon。无学派保持原物理外观，其余五学派仍是待逐项重做的旧版本。剑身基准为原地图中央独立素材剑；连续挥动拖尾另由原包 NS_SlashTrail_Fire 的项目副本提供。

运动、伤害、AP系数、间隔、持续时间和原有音效参数未改。到期/中断清理子Actor，避免残留粒子。原包材质处于不同场景光照、曝光下，截图亮度可能变化，未为匹配截图修改原材质或全局曝光。

## 工具与验证

`Scripts/configure_original_fire_orbit.py` 读取原地图创建项目预制件，只保存新预制件和技能引用；已有同名预制件不覆盖。`Scripts/smoke_original_fire_orbit.py` 验证无学派、火焰静止、火焰移动，检查实际模型/材质/系统引用、粒子生成、旧效果关闭、卸装后快照及到期清理。结果与截图位于 `Saved/OrbitFireOriginal`。最终构建与实测结果以 Progress.md 为准。

## 保持旧运动机制（2026-11-26）

Actor 始终使用原 OrbitSwordRotation 与环绕Yaw，模型轴向在子组件补偿。配置采用命名参数 pitch=-90,yaw=0,roll=0，修正位置式Rotator被当成横滚的错误；剑身恢复径向朝外。半径、高度、周期、跟随和命中逻辑不改。完整构建成功；PIE三案例通过原朝向、半径、高度断言和清理检查（Saved/OrbitFireOriginal/result.json、OrbitOriginalMotion.log）。最新近景已检查；未实测多人及死亡/眩晕专例。

## 连续火焰拖尾（2026-11-26）

此前 SourceVisual 分支提前返回，且 UpdateTrailFrame 排除了火焰预制件，导致只显示剑身燃烧。本次增加独立 OrbitFireTrail 配置，指向 `/Game/Skills/Greystone/FX/NS_OrbitSword_OriginalFireTrail`，源为 `/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Fire`。火焰快照且存在 OrbitFireVisual 时使用它，优先于旧学派 map 与旧 OrbitTrailNiagara；不读取旧颜色、材质、宽度和寿命覆盖值。

`Scripts/configure_original_fire_trail.py` 通过 UE Editor 复制系统、绑定采样并保存技能引用。四个发射器、原材质、颜色、生成率与寿命保留；与冰霜共用角色圆心 Local Space，按实际网格剑尖和宽度计算刀光中心线，使外缘对齐剑尖；附加粒子直接从剑尖采样，不再重复加入原端点偏移。采样接口、宽度来源及验证见 [OrbitTrailFrame](OrbitTrailFrame.md)。运动及伤害扫掠不变。

退场停止发射，已有粒子继续随圆心平移；OrbitFireTrailCleanupDelay（DA，秒，默认3）控制保留时间，并与旧 OrbitTrailCleanupDelay 取最大值。原静态剑预制件仍立即清理。无学派不启动拖尾。

本次验证证据写入 `Saved/OrbitFireTrail`；脚本检查原运动框架、无学派隔离、实际拖尾粒子及截图（现有 CPU Position 诊断未读到原系统历史样本，连续轨迹由画面检查）、换装快照及到期清理。具体实测结果见 Progress.md。

2026-11-26 拖尾衔接修正：Ribbon使用当前帧位置且按帧生成几何采样点，解决刀光前端落后剑身的问题；装饰粒子生成率、寿命、材质保持既有值。最新覆盖规则与验证见 [OrbitTrailFrame](OrbitTrailFrame.md)。
