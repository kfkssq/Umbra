# Sparrow 起停与披风：复核及待验证候选

## 本轮状态

用户于2026-12-03明确要求：当前UE窗口有未保存工作，保留窗口，只继续准备候选修改。收到该指示后没有再启动、关闭或操作UE，也没有继续构建。正式BP_Sparrow文件SHA256与本轮读取前一致；**本轮候选尚未接入正式角色，不宣称修复完成**。

证据与运行入口：`Saved/RogueMotionRepair_2026-12-03/`。已准备的Source改动是只读动画播放时间接口及编辑器作者函数；它们在用户要求保留窗口之前已完整构建成功，Build.log为证。后续脚本只做了语法解析，不能视为UE运行通过。

## 确认：究竟使用了多少官方ABP

本轮通过关联UE5.8.2重新读取正式资产，当前仍是 `BP_Sparrow → ABP_SparrowLocomotion → UUmbraOfficialBowAnimInstance`。源是原包 `Sparrow_AnimBlueprint` 的副本，但不能称“原样使用官方行为”或只改几个参数。

| 部分 | 当前正式版本相对官方的实际变化 |
|---|---|
| 状态机、缓存姿态、UpperBody Slot、骨骼分层、全身选择、LegIK | 原图主体保留；实际有一个LayeredBoneBlend。LegIK并不是新增的贴地检测或脚锁 |
| EventGraph | 官方62个事件/逻辑/注释节点被全部移除；原角色绑定、数据更新与事件改由native/项目系统承担。不是仅替换一个Cast |
| 原生父类及输入 | 改为项目父类；速度/加速度/空中状态和蒙太奇状态由C++写入，Pitch/Yaw置0；官方倾斜公式已恢复。项目GAS与中央脚步声继续工作 |
| 地面动作 | Idle改Travel_Mode_Idle_BowDown；Jog起步/停止改Sprint_Fwd_Start/Stop；循环BlendSpace的Jog样本改Sprint样本 |
| 时序与速度 | 起步入口0秒、源.60秒开始向Run混合、混合.25秒；停止仍从1.10秒进入；Run使用实际速度/775的播放率，起停仍是1倍 |
| 披风 | 官方ABP未发现单独披风修正逻辑；正式Mesh仍引用原包Rogue皮肤，但组件此前被调成VelocityScale=.25、MaxDistanceScale=.35、60度传送重置阈值 |

`Official.txt/.t3d`、`Current.txt/.t3d`为本轮读取；`OfficialToCurrent.diff`列出姿态图引用/连线差异，`graph_counts.json`记录EventGraph节点数。该文本差异不能独自证明所有默认值相同，时序还要结合T3D和作者代码。按节点比例算“保留百分之多少”会误导：即使结构大多保留，换动作、驱动及时序仍会明显改变效果。

## 实证问题

1. **停止状态复用旧播放位置。** NoCloth对照的6.08秒进入JogStart，6.13秒再次进入JogStop时播放位置已是3.27秒，并非设定的1.10秒入口。新的短停步跳过了收势，继续上一段末尾。证据NoCloth/evidence.json的playback_time；这不是仅凭状态名称推断。
2. **位移与动画各走各的。** 当前MaxAcceleration=4096、GroundFriction=100、UseSeparateBrakingFriction=false；录制中停步状态首次被采到时速度已为0，随后动画还在收势。Run循环的775校准没有解决起停配合。
3. **披风有动画基姿态和物理两部分。** 临时关闭模拟后披风仍被Sprint姿态明显抬起，但少了模拟摆动；不能把所有问题叫“风太大”。原资产实际DampingCoefficient约.0111、LocalDamping=0、AngularVelocityScale约.2625、FictitiousAngularScale=1。此前只调组件幅度，没有处理这些因素。
4. **首次较强动画驱动试验过于贴近参考姿态。** 独立R1网格中的阻尼/角运动调整减少了部分摆动，但取样里仍显得贴着动画姿态，不能直接认定为自然披风。因此又准备R2，尚未运行。

物理配置首次以Python蛇形名称读取失败；改用引擎实际反射字段名后，在复制的R1资产中确认了数值。`audit.json`中的对应错误保留，实际数值以`candidate_configuration.json`为准，不把读取失败填成默认值。

## 候选修改及边界

### 动作与位移候选

已由UE保存独立 `Review/ABP_SparrowMotionRepair`：起步/停步AlwaysResetOnEntry=true，一次性片段退出Jog同步组；保留循环同步组。停步入口试调为原片段.65秒，播放.65秒后向Idle混合.25秒，不重采样、不加速，不修改原包动画。

准备仅对Rogue试用：MaxAcceleration=1800、GroundFriction=8、UseSeparateBrakingFriction=true、BrakingFriction=0、BrakingFrictionFactor=1；保持MaxWalkSpeed=500、BrakingDecelerationWalking=2000。理论上满速停止约.25秒、62.5cm，与当前地面点击60cm接受范围接近，**但这只是试调依据，不是实机已验证结果**。攻击开始仍沿原规则立即停下，不改GAS释放或取消契约。需要检查短点按、到点误差、过冲和操作响应，不能只看动作变慢。

首次Motion运行失败：UseSeparateBrakingFriction是EditDefaultsOnly，不能用Python在PIE实例编辑。失败证据MotionInstancePropertyFailure.json。脚本已改为PIE前只改内存中的角色默认组件，不保存正式BP；这一修正尚未在UE重跑。Motion验证未通过，不能引用成已修复证据。

### 披风候选

R1已创建并独立试录：`Meshes/SK_SparrowRogueMotion_R1`。它是相同兜帽模型的编辑器副本，材料/骨架/几何未替换风格；每个修改的ClothConfig都核对属于项目副本，未改原包或Studio。

- 阻尼.20、局部阻尼.10，LinearVelocityScale=.35，AngularVelocityScale=.10，FictitiousAngularScale=0。
- R1动画驱动Stiffness .20–.50、Damping .30–.60；组件VelocityScale=1、MaxDistanceScale仍.35。该组合仅是已观察的试验，不作为最终方案。
- **R2仅准备脚本，资产尚未创建**：保留上述阻尼/角运动，减轻动画驱动Stiffness为0–.15、Damping .20–.40；共享求解参数IterationCount=4、MaxIterationCount=8、SubdivisionCount=2；组件MaxDistanceScale恢复1。目的在于让披风能离开被动画抬起的参考姿态并自然回落，保留模拟；须检查穿身、摆幅、开销和低帧率，不能预先称更好。

原理参考：[Epic布料参数说明](https://dev.epicgames.com/documentation/en-us/unreal-engine/clothing-tool-in-unreal-engine---properties-reference)、[Epic ClothConfig_Legacy惯性/阻尼字段](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/ClothingSystemRuntimeCommon/FClothConfig_Legacy)。实际本地接口及字段以UE5.8.2的SkeletalMeshComponent.h、ChaosClothConfig.h为准；不将旧APEX字段当成当前Chaos参数。

## 已验证、未验证与后续入口

已完成：正式图/参数重读；Current、NoCloth、TunedCloth各一组真实地面点击路线；查看起跑/停步连续取样；捕获停步重入3.27秒证据；作者辅助及只读接口完整构建；R1/动画候选经UE保存。三组录制都完成证据写盘，但部分进程退出返回-1073741819，未定位，不能称运行无异常。全程nosound，未试听。

未完成：Motion修正后重跑、R2创建/实录、Combined、低帧率、按住/连续点按/闪避/控制/死亡、高低攻速、正式接线后的射击回归及视觉验收。正式角色、原包网格、头像、Studio本轮未应用候选。

用户允许继续UE操作且已保存工作后，按以下顺序执行；当前不要执行UE入口：

1. `Saved/RogueMotionRepair_2026-12-03/run.ps1 -Case Motion`，验证重新进入和独立制动；所有UE入口均拒绝与已运行编辑器重叠。
2. `run.ps1 -Script configure_rogue_cloth_free.py -Case ClothFree`，创建R2并单独观察布料；若较R1更差，保留失败证据并修正，不能盲目继续。
3. `run.ps1 -Case Combined`，比较动作/披风合并后的长距离、短距离和反向。离线 `Scripts/validate_rogue_motion_repair.py` 检查实际位移、播放时间重置、制动与停步重叠、导航到点和布料仍模拟。
4. 生成同时间轴连续前后对照，检查画面后记录visual_review.json（status=reviewed、suitable_for_application及具体发现）。数值通过不自动填写视觉认可；这不是额外用户审批要求，而是代理应完成的质量检查。
5. `apply_rogue_motion_repair.py` 只在上述证据就绪且正式BP基线SHA256仍匹配时应用对应字段；有其他保存则先检查/合并，不覆盖。随后运行正常装备/真实输入射击取消及至少30/15FPS回归。

应用后回退入口 `rollback_rogue_motion_repair.py` 仅恢复本批角色引用、布料组件及移动参数，先核对当前仍是本批资产，不删除候选、不reset/clean、不恢复整个旧二进制。尚未应用时无需回退正式角色。`candidate_manifest.json`记录准备状态与文件哈希；没有READY或“验收完成”的含义。
