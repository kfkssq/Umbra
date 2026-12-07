# 技能1逐学派剑气表现

## 入口与边界

技能定义为 `/Game/Skills/Greystone/DA_BreachSlash`，SkillId 仍为 BreachSlash，Execution=Projectile。按1切换斩切波普攻模式；真正施放由现有目标攻击/方向施放入口进入 SweepAbility，不能把按1本身当作发射。测试通过技能定义定位实际 InitialSkillSlots 项，不把 SkillId 当数组索引。

`SweepAbility.ActivateAbility → AbilitySpec 输入标签 → SkillSlot.ResolveEquipmentSlot → UmbraSkillDamage.Capture → LaunchProjectile → AUmbraSkillProjectile.Initialize`。新增的复制字段 VisualSchool 仅从这份快照的 bHasEnchantment/Element 取得，不读取飞行时装备。无学派用 Slashing 哨兵，忽略对应 map 项。

配置入口：`DA_BreachSlash → Projectile / Visual → ProjectileSchoolVisuals`。每行是完整表现 Blueprint、相对 Rotation、ReferenceWidth（源缩放1时的全宽，cm）。非空行优先于旧 ProjectileVisualClass/Niagara/Cascade/Mesh，避免两层叠加；无学派、未配置学派或空 VisualClass 回退原字段。原 EzrealSlash02 中立表现保留，不清空旧引用。

原生投射物仍拥有独立世界轨迹、碰撞和生命周期。表现挂到投射物，绝不挂到角色或使用环绕剑圆心框架。均匀缩放为 `2 × TargetLineHalfWidth / ReferenceWidth`；当前270/500=0.54。原包自主移动关闭；命中与 EndPlay 销毁完整子表现。此次不改变原生位移、射程、速度、冷却、伤害、GAS、起手/飞行/命中声音。

真实PIE读回：技能在当前 InitialSkillSlots 的第0项，输入为 `Input.Skill.One`。此结果来自定义匹配后的槽配置，不作为以后硬编码数组下标的依据。

## 素材审查与派生配置

先通过匹配UE加载 StylizedSlashesVol1 的 Ezreal 展示地图及 SlashTrailElemental Overview，记录真实组件与完整系统参数；在 L_Prototype 的不保存 PIE 中渲染13组原包候选。静态候选截图不等于实际飞行验收：Ezreal 原系统自带移动，后段已出镜；Barbar 的烟雾在静止发射点堆积，必须再看原生飞行结果。

已接入火焰和暗影，配置如下：

| 学派 | 素材来源 | 项目资产（均在 /Game/Skills/Greystone/FX） | 调整 |
| --- | --- | --- | --- |
| 火焰 | Barbar/Particles/Projectiles/PS_Projectile_Ground；原包 BP_BarBar_Projectile 及 Showcase | NS_SlashWave_OriginalFire、BP_SlashWave_OriginalFire | 完整复制系统，保留原启用状态、材质、纹理、火星/烟雾/熔岩层；仅 Projectile 网格 Pitch=-11.5、Pivot.Z=-4.26cm 轴心补偿；整体 Roll=90、参考宽500cm。 |
| 暗影 | StylizedSlashesVol1/Particles/NiagaraSystems/NS_EzrealSlash03；EzrealSlashes 展示地图 | NS_SlashWave_OriginalShadow、BP_SlashWave_OriginalShadow | 保留12个发射器、原紫黑材质及颜色；User.SlashVelocity=0，使用投射物局部空间，整体Yaw=90，参考宽500cm。 |

Blueprint 使用原 BP_BarBar_Projectile 父类承载系统，Speed=0、LifeTime=10秒，实际最多1500/1800秒的飞行与提前命中清理由原生Actor决定。没有将原包10秒延迟改为战斗寿命。原件不保存、不移动。

来源与许可沿用 [Barbar导入记录](AoeBarbarianImport.md) 和 [Stylized Slashes导入记录](StylizedSlashesImport.md)，本轮没有新增第三方导入。

冰霜与毒素暂不接入：IceCrystal/Iceicle3D 是窄冰弹，PoisonSkullFish 是骷髅喷流，VenomDart 是窄镖；没有把它们非均匀拉伸成270cm剑气。Ezreal07/08虽有蓝/绿弧形，其元素形态不足以作为冰块/毒液依据。SlashTrailElemental 的剑身与挥动拖尾需要对应武器/轨迹采样，不能直接充当飞行波。闪电与光耀本轮亦无通过适配的配置，连同冰霜、毒素和无学派均回退现有 EzrealSlash02。

## 作者工具与证据

- `Scripts/audit_skill1_school_candidates.py`：只读原包展示地图、组件变换、Niagara发射器/材质/参数及当前DA。
- `Scripts/preview_skill1_school_candidates.py`：不保存的渲染PIE候选对比，早/晚截图；不作为在途技能验证。
- `Scripts/configure_skill1_school_visuals.py`：UE内创建/保存派生系统、Blueprint和DA学派行；比较战斗、时序、中立表现与音频字段，校验源系统/父BP哈希。重跑会恢复本次派生配置，请勿用于覆盖之后的人工打磨。
- `Scripts/smoke_skill1_school_visuals.py`：从实际技能槽施放，覆盖全学派/无学派、已支持学派静止命中、移动到期、反向到期、发射后卸装、独立直线轨迹及子Actor清理；保存真实截图。

本轮文件和日志集中于 `Saved/Skill1Schools/`。

## 2026-11-27 实际验证与边界

- 匹配UE5.8.2的 UmbraEditor Win64 Development 完整构建成功，见 Build.log。反射字段变更前后的编辑器均按正常流程退出，没有绕过Live Coding锁。
- 相关 `Umbra.Skills` 自动化12/12 Success，无测试失败或测试警告，含学派伤害快照；见 Automation/index.json 与 Automation.log。没有运行全部Umbra.*。
- UE内保存4份新派生资产及DA学派行；新进程读盘核对34项原战斗、动画、时序、中立表现和音频字段一致；源系统与父Blueprint哈希未变。火焰保留9个发射器中的原8个启用项，暗影保留12个启用项。verification.json/configuration.json记录详情；4份新uasset均为Git LFS。
- 渲染PIE：0.25时间倍率的11例视觉检查与原速11例行为回归分别通过。七种学派状态（无学派+六元素）逐一施放，火焰和暗影额外覆盖移动中施放到期及反向施放到期。每例发射后实际卸装，已经发出的类/系统不切换；检查单一子表现、投射物挂接、世界直线轨迹、命中清理和到期清理。时间倍率仅存在于临时PIE世界，DA仍为1800cm/s、1500cm射程、4秒冷却。
- 最终原速脚本补充并通过正确Niagara在飞行期实际激活、原包自主移动组件关闭及三轴均匀宽度适配检查：11例、194项检查，`pie.json` / `PIE-normal-complete.log`。慢放截图轮为11例、161项检查，`pie-visual.json` / `PIE-visual-checked.log`。Niagara首次创建帧可能尚未激活，检查在飞行窗口中确认激活，不把第一帧异步初始化判为永久缺失。
- 已人工查看两派静止、移动、反向的飞行和清理截图；火焰是原包浓烟、熔岩和火星组合，未为“更干净”删掉烟雾。实际截图见 `0-hit-late.png`、`0-moving_expiry-late.png`、`0-expiry-late.png`、`5-hit-late.png`、`5-moving_expiry-late.png`、`5-expiry-late.png` 及对应clean截图。中立/未支持学派继续为原EzrealSlash02，没有叠加元素层。
- 发现并记录一个既有画面问题：无学派首例（在两种新元素施放之前）的 `-1-hit-clean.png` 已有角色附近扇形阴影残影；本轮未定位、修复其来源。不能把场景描述为完全无残影。新飞行表现的Actor清理及飞行路径无粒子残留已检查。
- 测试移动为脚本在前摇与飞行期间平移真实角色，验证空间解耦，不冒充实际鼠标寻路/键盘移动手感验收。临时学派装备使用既有装备组件和SchoolRules夹具，部分卸装攻击无生命扣减；本轮依据实际命中表现状态/日志检查命中，不以这些夹具宣称完成伤害数值平衡验证。
- 初次测试被出生点前方铁砧截断；之后移到临时空地。截图停顿导致后段漏采后分开慢放截图/原速行为；另修正了伤害夹具假设和Python不可读取私有Impact字段的问题。失败报告保留，不计为通过。

未验证：多人复制/延迟/中途加入、打包、全套Umbra.*、全部镜头/光照/帧率、实际移动输入手感及人工听感。未改音频配置或伤害反馈链，没有新下载声音。日志仍有既有启动Condition failed、第三方输入轴、Python命名及引擎/资源警告，不宣称全日志零错误。

## 2026-12-02 火系恢复初始剑气（覆盖上文历史绑定）

通过匹配 UE 编辑器运行 Scripts/restore_skill1_fire_original.py，移除 DA_BreachSlash.ProjectileSchoolVisuals 的 Fire 行并保存。火系回退 BP_SlashWave_Ezreal 初始剑气；暗影保留，原火焰资产仅留作未绑定候选。作者脚本同步取消 Fire 绑定。伤害、附魔、音频、动画、速度、范围和原始表现字段比较一致。

Saved/Skill1FireOriginal/pie.json 两例通过：无学派和火系真实技能槽施放都使用 BP_SlashWave_Ezreal_C，检查单投射物、Niagara 激活、世界轨迹、命中表现和清理。全程不截图。夹具生命值未减少，不能作为伤害数值、燃烧或爆炸反应回归证明。本轮无 C++ 改动，未构建；未运行全部学派、多人及打包测试。
