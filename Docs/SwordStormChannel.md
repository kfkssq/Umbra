当前版本已于2026-11-15改为开关式环绕剑。早期旋风/长按说明仅作历史记录；当前配置见文末。

# 技能2：原动画与可移动引导（2026-11-13修正）

按住2持续释放，松开停止，支持WASD和点地移动。人物维持原有朝移动方向转向规则，不额外旋转角色或根骨。资源消耗仍为0；眩晕、死亡、取消和清空输入结束引导。

## 当前动画配置

- 动画使用原生 `/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Ability_E`，不使用额外制作的旋转/跑步合成动画。
- `/Game/Skills/Greystone/AM_SwordStorm_Channel` 保留Loop段自连接，动画槽恢复UpperBody；现有动画蓝图负责移动时的腿部融合。
- 玩家Mesh恢复 `/Game/Blueprints/Player/Greystone_AnimBlueprint`。新增的ABP_GreystoneMobileStorm及A_SwordStorm_Spin保留为未使用资源，不删除用户文件。
- CharacterMovement的朝移动方向转向、转向速率均不改动。技能仅解除攻击期间的移动锁，不接管朝向。

## 规则和手工调整

`DA_SwordStorm.ChannelWhileHeld=true` 时忽略PulseCount，按住持续结算。起手延迟为StrikeTime/PlayRate，当前0.48/1.2=0.4秒；之后按动画同步周期结算当前角色周围300cm伤害（当前约1.05556秒，详见最新特效修正章节）。提前松开无伤害，松键停止计时器，动画淡出0.15秒。冷却维持启动时计算的原机制。

配置来源：C++默认→DA_SwordStorm保存值；PlayRate影响动画速度，同步开启时由动画周期、PlayRate与StormPulsesPerCycle决定伤害频率，PulseInterval仅作关闭同步的备用值。调整动画请打开Ability_E的项目副本/蒙太奇，不修改第三方源资源；不得移除蒙太奇Loop自连接，否则伤害持续但动画结束。

`Scripts/configure_mobile_sword_storm.py` 现在用于恢复原动画、UpperBody槽及原动画类，保留引导；已有AM_SwordStorm_Channel的Loop自连接为前置条件。通过匹配版本UE编辑器保存，备份位于Saved/SwordStorm/Backup，其他技能参数不修改。

## 验证

`Scripts/smoke_channel_sword_storm.py` 检查持续输入、释放、移动、控制、死亡；移动时采样Actor朝向与速度方向，稳定移动误差需小于15度，不再要求根骨整圈旋转。`-ClickStorm` 检查点地移动。历史旋转版本的10场景结果不作为本修正版验证结果。

本修正版：UE5.8.2 UmbraEditor Win64 Development构建成功（SwordStormRestoreBuild.log）；Umbra.Skills 6项通过（SwordStormRestoreAutomation.log）；9个PIE场景通过（SwordStormNativeChannelPIE.log、SwordStorm/channel-pie.json），含移动方向与角色朝向误差小于15度、移动腿部变化、8秒引导与松键/控制/死亡停止。未重跑点地场景，未测试多人网络与打包；旧点地结果属于旋转版。

## 2026-11-13 持续特效与命中火星修正

原 P_Greystone_SwordSpinning_01 的 Whirlwind/Spiral_Lines 等发射器设置EmitterLoops=1，Duration约4～5.8秒。组件存在不代表仍有粒子，因此旧的is_active检查漏掉了消失。原持续特效还含Sparks与SparksWideToNarrow，不能把整套原效果当成纯旋风长期挂在角色中心。

当前项目副本：

- `/Game/Skills/Greystone/FX/P_SwordStorm_Channel`：持续旋风，禁用所有名字含Sparks的发射器；其余发射器无限循环，基准周期与Ability_E的1.266667秒一致。
- `/Game/Skills/Greystone/FX/P_SwordStorm_HitSparks`：从原效果分离火星层，其余层禁用；每次短促发射0.08秒，粒子按自身Lifetime自然消退。技能配置缩放0.2，偏移0，出生在每个受击者位置。
- 伤害由服务器GAS原链结算，只有目标Health实际降低才广播命中火星；空转、伤害被拒绝或未扣血不播放。不会在角色中心播放原ClearAPath_Impact，挥舞音效仍每伤害节拍播放一次，不随敌人数倍增。
- ActiveEffect仍附着角色根组件，原偏移Z=-90cm、缩放1保持；CastSocket为空，人物继续由原移动规则转向。

### 同步规则

DA_SwordStorm开启SyncStormToAnimation，StormPulsesPerCycle=1。伤害间隔从蒙太奇首段循环长度 / PlayRate / StormPulsesPerCycle推导，PulseInterval成为关闭同步时的备用值。当前PlayRate=1.2，故一轮及伤害间隔约1.05556秒，约0.947次/秒；首次伤害仍在0.48/1.2=0.4秒。此前独立0.5秒伤害间隔不再生效，单次伤害未补偿，总DPS会随新频率变化。

循环伤害使用重复Timer，避免逐次重设计时器积累每帧误差。持续粒子CustomTimeDilation跟随PlayRate，原动画和粒子时间同时加速；命中粒子由伤害事件触发。这里同步的是循环和触发节拍，不代表材质内部所有自转曲线已经自动匹配剑刃角度，最终挥剑接触相位仍要人工微调StrikeTime。

### 手工调整观感（建议顺序）

1. 打开DA_SwordStorm，在PIE中站到单个敌人旁，按住2至少30秒，分别观察原地、移动、空转。每次改一个参数，结束PIE后保存，再重新测试。
2. 先调PlayRate（例如1.0～1.2）决定整套快慢；保持SyncStormToAnimation开启。StormPulsesPerCycle决定每动画周期几次伤害；改此值会影响DPS。StrikeTime是动画时间，控制首次接触相位。不要再用PulseInterval与动画各调各的。
3. 双击P_SwordStorm_Channel，使用Cascade编辑器逐列Solo发射器。Whirlwind/Spiral_Lines/Swipe影响旋风轮廓；RefracCylinder影响折射扭曲；Light影响亮光；EndSmoke/BlurryRocksB影响烟尘碎屑。过花先降低Spawn数量或关闭烟尘/折射层，再改Color/Alpha、Initial Size；不要用全局缩放同时修正亮度和密度。
4. 保持Required → Emitter Loops=0；循环Duration维持动画基准长度1.266667秒。Lifetime是单个粒子寿命，不是技能持续时间。不要只开启Cascade预览窗口的Loop按钮，那仅影响预览重播。
5. 火星打开P_SwordStorm_HitSparks，Solo Sparks系列。数量调Spawn，范围调Initial Location，飞散调Initial Velocity，拖尾长短调Lifetime，亮度调Color/Alpha或材质。DA的EffectScale只缩放命中火星，EffectOffset调受击点高度；ActiveEffectScale/Offset只调人物周围旋风，不要混用。
6. 旋风半径与判定Radius不是自动同一值。先用300cm判定边界作参照，再调ActiveEffectScale和粒子Initial Location；如果烟雾遮住腿部，优先减密度/透明度。

只编辑/Game/Skills/Greystone/FX下副本，不改Paragon源资源。重跑configure_storm_fx.py会覆盖循环/火星分层及这些基础配置，人工打磨后不要随意重跑。

参考：[Epic Required/Spawn模块](https://dev.epicgames.com/documentation/en-us/unreal-engine/default-required-and-spawn-modules?application_version=4.27)、[Cascade编辑器](https://dev.epicgames.com/documentation/unreal-engine/cascade-particle-editor-reference?application_version=4.27)。这里使用Paragon自带Cascade资源，因此对应Cascade文档而非Niagara文档。


### 本次最终验证

UE5.8.2 UmbraEditor Development构建通过；Umbra.Skills 6项回归通过。最终资源PIE 10场景通过：原地与移动分别长按30秒，各28次伤害，实测平均间隔约1.06秒；29～30秒仍有存活粒子。验证每秒时间窗持续有粒子，停止后无持续伤害/旋风；原地敌人位置有命中火星，角色位置无命中火星，空转0伤害且无命中火星。保存后核查持续副本Sparks层全部禁用、命中副本仅Sparks层启用，已查看PIE截图。

记录：Saved/SwordStorm/channel-pie.json、fx-configuration.json；Saved/SwordStormFXBuild.log、SwordStormFXAutomation.log、SwordStormFXPIE.log。未进行多人网络、打包、多人群怪压力和人工混音验收；PIE出现音频Buffer Underrun日志。粒子层持续存在/出生位置验证不等于最终观感验收。


## 2026-11-15 开关式环绕剑

按2播放一次Ability_E挥剑，在StrikeTime/PlayRate（约0.4秒）召唤剑。AM_SwordStorm_Summon只有一次循环且无下一段，约1.06秒后角色恢复原动画蓝图的站立/移动。松键不结束，再按2收回；起手中再次按2可取消。眩晕、死亡、能力取消与换角色会清理。无资源消耗，保留起手10秒冷却；收回不受冷却阻挡，再次召唤遵循剩余冷却。

SM_Greystone_OrbitSword由当前Greystone骨骼网格的sword_bottom/sword_top权重顶点提取，2540个三角形，保留原材质和UV。该资产是当前角色外观快照；项目尚无独立装备武器显示组件，未来更换外观应重新指定OrbitSwordMesh。

AUmbraOrbitSword是独立复制Actor：围绕Owner在水平面连续公转，转向不重置相位。服务器对运动弧分段球扫掠，接触目标后走原GAS伤害链，同一目标约每圈最多一次。保留遮挡、受击事件与实际扣血后的敌人火星。旧角色中心旋风粒子和全范围伤害脉冲停用。

### 调校入口

在/Game/Skills/Greystone/DA_SwordStorm调整：

| 参数 | 当前值与作用 |
|---|---|
| OrbitSwordMesh | SM_Greystone_OrbitSword，当前剑模型提取结果 |
| OrbitRadius | 180cm，剑中心到角色中心距离 |
| OrbitHeight | 0cm，相对角色胶囊中心高度 |
| OrbitPeriod | 1.05秒/圈，也控制同目标重复伤害间隔 |
| OrbitHitRadius | 55cm，剑中心运动轨迹扫掠半径，属于可调碰撞近似 |
| OrbitSwordRotation / Scale | 模型朝向与大小，当前按网格长轴摆成水平 |
| PlayRate / StrikeTime | 仅控制一次起手的速度与出剑时机 |

AM_SwordStorm_Summon负责一次起手；Greystone_AnimBlueprint负责之后正常动作。ChannelWhileHeld、SyncStormToAnimation关闭，PulseInterval/PulseCount不控制此模式。现有攻击占用和冷却规则保留，本次没有扩展成可与其他攻击同时施放的独立Buff系统。

Scripts/configure_orbit_sword.py通过UE提取、备份并保存，重复执行会覆盖基础调校。不要再运行早期configure_mobile_sword_storm/configure_storm_fx覆盖当前模式。

### 验证入口

Scripts/smoke_orbit_sword.py检查真实按键开关、松键持续、起手后蒙太奇停止、移动与轨道跟随、接触伤害、范围外不命中、起手取消和死亡清理。早期smoke_channel_sword_storm.py对应旧长按模式。

本轮最终验证：UE5.8.2 UmbraEditor Win64 Development构建成功；Umbra.Skills 6项通过。smoke_orbit_sword.py的5项PIE场景全部通过：原地、移动、范围外、起手取消、死亡；包含松键后持续、起手后无蒙太奇占用、环绕半径跟随、真实接触伤害及再次按键收回。已查看实际模型截图，新增uasset仍由Git LFS管理。日志Saved/OrbitBuild.log、OrbitAutomation.log、OrbitPIE.log，结果Saved/SwordStorm/orbit-pie.json，提取记录orbit-extraction.txt。未验证多人网络、打包与大量敌人压力；未扩展装备替换时动态同步外观。

### 2026-11-15 剑柄朝内校准

原配置仅按最长包围盒轴摆放，无法区分剑尖/剑柄正负方向。现在用原骨架参考姿势的sword_bottom→sword_top方向校准为径向向外，OrbitSwordRotation约为Pitch=-7.506296、Yaw=-82.646916、Roll=6.602031；沿用原公转旋转逻辑，使剑柄朝角色、剑尖朝外。轨道、伤害与模型几何不改。configure_orbit_sword.py也使用此有向轴规则；定向修正脚本为configure_orbit_facing.py。

此次朝向修正验证：最终保存资产的5项PIE回归通过，原地与移动整圈采样中，剑柄→剑尖世界方向与向外径向的点积均>0.999；查看移动截图。仅改DA朝向与配置/验证脚本，无C++改动，未重新编译；未测试多人网络和打包。记录Saved/OrbitFacingPIE.log、Saved/SwordStorm/orbit-pie.json及orbit-facing.json。

## 2026-11-16 宽面水平与拖尾素材核查

在保留剑柄朝内基础上，按导出当前剑网格的剑刃区域估算宽面法线，并与sword_bottom→sword_top有向轴组成完整坐标架。局部宽面法线约(-0.838845,0.036084,0.543172)，通过完整姿态逆旋转映射到世界Z轴，解决仅对齐剑尖轴时仍可绕剑身翻滚的问题。DA的校准值约Pitch=-57.018401/Yaw=-76.520976/Roll=-3.800731；轨道和伤害不变。模型有倒角，不要求每个三角面都水平，要求剑刃宽面的主平面水平。

资源由匹配UE编辑器导出检查，记录在Saved/SwordStorm/TrailAudit，不能仅凭名字认定类型：

| 资源 | 已确认内容 | 对环绕剑的适配判断 |
|---|---|---|
| /Game/ParagonGreystone/FX/Particles/Greystone/Abilities/Primary/FX/P_Greystone_Trail_OnlyWind | Cascade AnimTrail，M_Greystone_Trail_OnlyWind，粒子寿命0.15秒，EmitterLoops=1 | 优先复用的干净刀风；复制后改持续循环，由环绕剑自己启动/停止 |
| /Game/ParagonGreystone/FX/Particles/Greystone/Abilities/Primary/FX/P_Greystone_Primary_Trails_R | AnimTrail并带GPU粒子层 | 可提取刀光层，先Solo确认并移除不需要的附加层 |
| /Game/ParagonGreystone/FX/Particles/Greystone/Abilities/ClearAPath/FX/P_Greystone_ClearAPath_Trail | AnimTrail和额外Edge层，BoneSocket模块依赖FX_Sword_Top | 可复用核心拖尾，静态剑不应直接沿用依赖角色骨骼的Edge层 |
| /Game/ParagonGreystone/FX/Particles/Greystone/Abilities/ClearAPath/FX/P_Greystone_ClearAPath_Swipe | Mesh粒子 | 一次性弧形贴片，不是记录剑运动轨迹的连续拖尾 |

### 拖尾接法建议（历史方案，现已按下节接入）

1. 在SM_Greystone_OrbitSword上加TrailRoot、TrailTip两个Static Mesh Socket，分别落在刀刃根部和剑尖；不需要把整个护手/握柄包进刀光。
2. 复制P_Greystone_Trail_OnlyWind到/Game/Skills/Greystone/FX，修改Required的EmitterLoops为0，保留短Lifetime。不要只打开Cascade预览Loop。该资源原本是一次挥剑场景，必须适配持续生命周期。
3. 在AUmbraOrbitSword的Blade组件下附着ParticleSystemComponent，调用BeginTrails(TrailRoot,TrailTip,宽度模式,1)，让拖尾每帧从剑自身的Socket采样。无需角色继续播蒙太奇，也不应挂在角色Mesh上。当前UE5.8源码ParticleTrail2EmitterInstance.cpp通过UMeshComponent获取两个Socket，支持当前静态网格形式。
4. 收回时EndTrails后处理组件清理；若想保留约0.15秒淡出尾迹，应先停止采样、分离组件并等待粒子自然结束，再销毁剑。死亡/卸载仍须可靠清理。拖尾只表现，不参与伤害判定。

建议初始Lifetime=0.15秒，按1.05秒/圈约显示51度尾迹；先用低亮度银白刀风确认轨迹，再增加光晕/元素颜色。世界空间保留历史轨迹；不能把已产生的整条尾迹随剑一起刚性旋转。

不需要先购买资源。如以后需要Niagara版本，寻找continuous weapon trail / sword ribbon trail，要求支持静态网格或Actor驱动、两个Socket/两端点或中心+径向宽度、World Space、明确Start/Stop、短寿命淡出、可调颜色/宽度和Unlit材质。避免只含Slash Mesh贴片、一次性爆发或只能用角色AnimNotify的包。Niagara Ribbon使用自定义朝向/侧向量可保持刀光面稳定，不能无条件使用面向相机的Ribbon。

参考：[Epic动画拖尾两Socket](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-notifies-in-unreal-engine)、[Niagara Ribbon renderer](https://dev.epicgames.com/documentation/en-us/unreal-engine/render-module-reference-for-niagara-effects-in-unreal-engine)、[Ribbon教程](https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-create-a-ribbon-effect-in-niagara-for-unreal-engine)。

本轮验证：最终资产5项PIE通过；原地与移动整圈中宽面法线与世界Z点积绝对值>0.999，剑柄→剑尖与径向向外点积>0.999；查看实际截图。无C++改动，未重新编译；多人/打包未测。拖尾只完成资源核查与接入方案，本轮未添加拖尾组件或修改原厂粒子。记录Saved/OrbitFlatPIE.log、Saved/SwordStorm/orbit-pie.json、orbit-plane.json及TrailAudit导出。

## 2026-11-16 环绕剑 OnlyWind 拖尾接入

代码已接入独立剑的ParticleSystemComponent，配置脚本为Scripts/configure_orbit_trail.py。使用原厂P_Greystone_Trail_OnlyWind的项目副本/Game/Skills/Greystone/FX/P_OrbitSword_OnlyWind，保留原厂资产。脚本在SM_Greystone_OrbitSword创建TrailRoot/TrailTip两个Socket，仅包围刀刃；粒子Lifetime=0.15秒，EmitterLoops=0，World Space，KillOnDeactivate/Completed关闭。DA_SwordStorm.OrbitTrail指定该副本。

收回时Retire立即停止轨道伤害、隐藏剑模型并调用EndTrails；Actor保留在原地，子粒子组件继续更新已有世界空间尾迹，0.3秒后销毁。无需分离组件，避免独立组件遗留。死亡/能力取消同样走此清理。拖尾不参与伤害判定。

人工调校：打开P_OrbitSword_OnlyWind的Lifetime修改尾迹长度；在静态网格Socket Manager调整TrailRoot/TrailTip控制覆盖宽度；颜色/透明度由现有粒子及材质控制。DA的OrbitTrailCleanupDelay默认0.3秒，必须大于粒子最长寿命并保留余量；增加Lifetime时同步增加该值。脚本重跑会恢复0.15/0.3秒及自动计算的Socket位置。

本轮验证：UmbraEditor Win64 Development编译通过（Saved/OrbitTrailBuild.log），文件解除占用后通过UE成功保存Socket、粒子副本和DA引用（Saved/OrbitTrailConfigure.log）。Umbra.Skills六项通过（Saved/OrbitTrailAutomation.log）；五项带渲染PIE通过：原地、移动、范围外、起手取消、死亡（Saved/OrbitTrailPIE.log、Saved/SwordStorm/orbit-pie.json）。持续超过六圈仍有拖尾粒子；收回后剑不可见而已有粒子递减至0，且不继续伤害，Actor最终清理。已查看原地、移动及收回尾迹截图。新增粒子LFS属性正确。未测多人、Cook和性能；日志仍有既有启动Condition failed与渲染警告。

## 2026-11-16 环绕剑独立持续10秒

最新行为覆盖前述持续占用攻击状态的版本：剑出现后持续OrbitDuration（默认10秒），召唤蒙太奇完成即结束召唤能力并释放State_Attacking/State_SwordStorm，之后可以正常施放其他技能或普攻。已召唤剑独立运行，其他技能的结束不会清除它。起手未完成时取消仍收回剑。

输入2在召唤期间沿用原取消逻辑；召唤完成后由ASC的ServerToggleOrbitSword查找当前角色同定义的有效剑，找到则收回，不受冷却或其他技能攻击占用阻挡；未找到则走正常GAS激活检查。冷却仍从首次施放开始，提前收回不退还冷却。持续时间从剑出现时计，不从挥剑开始计。服务器在到期、死亡、眩晕或Avatar替换时停止伤害并Retire，0.15秒尾迹自然消退，0.3秒后销毁。

调校：DA_SwordStorm → Storm|Orbit → OrbitDuration，单位秒，C++默认10，DA覆盖；必须为有限数且>=0.1。Scripts/configure_orbit_duration.py只保存10秒参数，configure_orbit_sword.py完整重建也设置10秒。smoke_orbit_sword.py新增expiry和other_skill场景，分别检查出剑后10秒退休与环绕期间成功播放防御技能。本轮验证：UmbraEditor Win64 Development构建成功（Saved/OrbitDurationBuild.log），UE保存参数成功（Saved/OrbitDurationConfigure.log），Umbra.Skills六项通过（Saved/OrbitDurationAutomation.log）。七项带渲染PIE全部通过（Saved/OrbitDurationPIE.log、Saved/SwordStorm/orbit-pie.json）：原地、移动、范围外、起手取消、10秒到期、同时施放Guard、死亡。实测出剑至退休10.006秒；Guard成功施放且播放期间剑保持存在并继续扣血，收回后粒子自然消退。初次扩展测试将死亡放在中间，导致后续角色未复活；已将死亡移至末尾并重跑通过。日志仍有既有Condition failed、渲染及音频缓冲警告；多人、Cook、所有技能组合未测。

## 2026-11-16 拖尾不可见修复

此前粒子计数验收不足以证明渲染可见。原厂OnlyWind的Initial Color/Alpha使用发射器时间曲线，0.5秒降到零；改无限循环并没有消除这条一次挥剑的淡出曲线。原厂1000cm远距离LOD还禁用了拖尾，而旧验收强制850cm镜头，遗漏了默认/远镜头场景。

ConfigureOrbitTrail现在将项目副本每个LOD启用，Initial Color固定为原厂起始(2,1.733333,1.6)、Initial Alpha=1；保留ColorScaleOverLife按每个粒子相对寿命淡出，Lifetime=0.15秒。原材质为双面Additive，仍使用原OnlyWind材质与纹理，无新光圈或命中火星层。原厂资源不修改。

回读证据Saved/SwordStorm/VisibilityAudit；测试smoke_orbit_sword.py取消850cm强制镜头，并增加释放5秒后截图；smoke_orbit_visibility.py专门用1600cm镜头、范围外目标和关闭MotionBlur排除命中火星/模型运动模糊。手动调校应改Initial Color的常量亮度，保留ColorScaleOverLife的逐粒子淡出；不要恢复按EmitterTime归零的初始曲线。最终验证结果见Progress。

## 2026-11-16 SlashTrailElemental红色附魔环绕剑

按用户要求使用/Game/Asset/SlashTrailElemental的项目副本。原厂NS_Sword_Fire包含火焰和两层烟雾；NS_SlashTrail_Fire包含Empty Ribbon与三层附加粒子。原材质M_Weapon_Fire为Masked/Unlit。审计导出见Saved/OrbitElemental。

AUmbraOrbitSword增加SwordAura与ElementalTrail两个Niagara组件；原金属材质槽不变，Overlay使用项目复制的M_Weapon_Fire转Additive后创建的红色材质实例。SwordAura仅保留Fire，ElementalTrail仅保留Empty Ribbon，CPU/world-space轨迹，目标寿命0.15秒。位置来自TrailRoot/TrailTip中点，局部Z轴沿刀刃，宽度/剑长取两个Socket距离。生成前先定位，防止原点长线。

DA_SwordStorm新增OrbitTrailNiagara、OrbitSwordNiagara、OrbitSwordOverlay、OrbitEnchantColor。Niagara拖尾优先于旧Cascade引用，清空新引用可回退OnlyWind。颜色由DA覆盖组件的User.Color；User.Trail Width、User.SwordLength来自Socket长度，User.EndParticle_Position为零偏移。材质颜色在MI_OrbitSword_RedEnchant单独调整。粒子寿命在Niagara资产InitializeParticle中配置，清理延迟仍由DA.OrbitTrailCleanupDelay控制，必须覆盖尾迹寿命。

配置脚本Scripts/configure_orbit_elemental.py保存项目副本、禁用烟雾和冗余层，修改RapidIteration参数并重新编译Niagara后保存；重跑会覆盖相关调校。原厂资产保持不变。保留10秒、按2收回、自由移动、其他技能共存、GAS伤害与命中火星机制。收回时Overlay随剑隐藏，SwordAura立即停止，ElementalTrail停止发射并让已有样本自然结束。当前实际画面验证状态见Progress。

本轮最终验证：构建成功，7项Umbra.Skills自动化通过，默认900cm实际游戏镜头下关闭运动模糊/无命中专项与7项机制PIE全部通过。已查看原地、移动5秒后和收回尾迹截图，剑身红色发光、火焰Ribbon可见；回读确认寿命0.15秒，收回后粒子递减至0。相关日志均为Saved/OrbitElemental*.log，预览Saved/SwordStorm/orbit-visible-late-empty.png。未测多人、Cook、压力性能及全部画质；保留既有日志警告。

## 2026-11-16 DA统一人工调校入口

最新参数位于DA_SwordStorm → Storm|Orbit|Tuning，覆盖前述直接改材质实例/由Socket固定拖尾宽度的配置。

| DA参数 | 默认值 | 运行时作用 |
|---|---|---|
| OrbitSwordGlowColor | (1,0.005,0.002) | 剑身Overlay色调 |
| OrbitSwordGlowIntensity | 5 | 色调RGB乘此强度后写入独立MID.Color；不修改共享材质 |
| OrbitFlameSizeScale | 1 | 乘原火焰Sprite Size Min/Max，保持SwordLength与覆盖位置不变 |
| OrbitTrailColor | (8,0.04,0.015) | 拖尾独立HDR颜色，写入User.Color；独立MID的材质核心也跟随此DA颜色 |
| OrbitTrailWidth | 116 cm | 写入User.Trail Width，不再从剑长计算或覆盖 |
| OrbitTrailLifetime | 0.15 s | User.TrailLifetime直接绑定Empty.InitializeParticle.Lifetime |

原OrbitEnchantColor现在仅控制剑身附着火焰颜色。SwordLength仍由TrailRoot/TrailTip决定；刀光宽度已独立。收回时清理延迟取max(OrbitTrailCleanupDelay, OrbitTrailLifetime+0.1秒)，例如寿命0.6秒至少等待0.7秒，让尾迹自然消失。

参数在每次召唤时应用。人工修改保存后收回再召唤验证，不承诺已存在剑的实时热更新。Scripts/configure_orbit_tuning.py只绑定Niagara用户参数并保存，不覆盖DA手工调校数值；它使用项目材质M_OrbitSword_TunableTrail消除原材质固定红色核心。原厂资源不改。旧configure_orbit_elemental.py会重设部分基础配置，不应在手动打磨期间重跑。

配置源顺序：DA初值继承C++默认，保存的DA覆盖默认；运行时DA覆盖Niagara用户参数与MID颜色；Niagara内部图表必须保持本次用户参数绑定。临时非默认测试脚本smoke_orbit_tuning.py只改内存，不保存测试颜色和尺寸。

材质绑定：OrbitTrailMaterial 指向项目副本 M_OrbitSword_TunableTrail，通过 Niagara Ribbon 的 User.TrailMaterial 接收每把剑独立的 MID。保留原包的纹理透明度与粒子 Alpha 消散；发光输出改为统一色调，去除原固定红色核心计算。运行时 emissive color = OrbitTrailColor × 300，项目材质增益 0.01，最终发光 RGB = OrbitTrailColor × 3；人工调色只改 DA 即可。它仍使用 SlashTrailElemental 的纹理轮廓，未修改原包。

本轮验证：Development Editor构建、技能自动化7/7、默认机制PIE7/7及非默认调色/尺寸/寿命专项均通过；已查看实际红色与蓝色拖尾截图。未测多人、Cook和压力性能，日志与具体参数见Progress本轮条目。


## 2026-11-16 圆心局部空间拖尾

本节取代前述 Niagara world-space 轨迹配置。ElementalTrail 使用绝对位置/旋转/缩放，坐标原点跟随角色位置，世界朝向为零、缩放为1；组件不继承剑或角色旋转。每帧在剑更新后，将 TrailRoot/TrailTip 世界位置中点减去圆心，写入 User.OrbitBladePosition；刀刃轴写入 User.OrbitBladeFacing。Empty 发射器开启 Local Space，InitializeParticle 使用 Direct Set Position，位置和 Ribbon Facing Vector 绑定上述用户参数。出生后的样本留在圆心局部空间，不记录角色平移；整个圆弧随角色移动。

角色移动组件先于环绕剑更新，Niagara 在环绕剑之后更新。收回停止发射并隐藏剑，环绕剑在尾迹清理阶段继续更新圆心，已有粒子随角色平移并自然消散；不会随角色转向旋转。DA 颜色、宽度、寿命、火焰大小与亮度的调节入口和覆盖顺序不变，原伤害仍按世界空间剑轨迹计算。

Scripts/configure_orbit_local.py 只备份并保存项目拖尾系统，不保存或重设 DA、美术材质与剑身火焰。绑定函数 BindOrbitTuning 同时维护这些局部空间输入，避免后续重新绑定调节参数时退回世界空间。原厂资源不改。Scripts/smoke_orbit_local.py 临时使用0.6秒寿命，连续转向移动并从CPU Niagara读回粒子位置，检查圆弧半径、平面、圆心跟随与移动中收回消散；不保存测试值。


本轮验证：Development Editor构建通过，Umbra.Skills自动化7/7通过；连续移动/三次转向/移动中收回的渲染PIE专项通过，836次有效粒子采样最大半径差0.625cm、圆心偏差0cm，收回0.35秒后仍有尾迹，最终自然清空。另用 Scripts/preview_orbit_local.py 采集并检查5秒转向后的圆弧和移动收回画面，视觉PIE通过。两项专项均临时使用0.6秒寿命，不保存DA。

定量采样脚本不做同步截图，避免截图读回造成约0.4秒长帧而将出生位置插值成圆弧弦线；画面单独采集。已有线性插值在严重卡顿时仍可能产生短暂弦线，本轮解决的是角色平移/转向污染轨迹，没有新增低帧率解析圆弧重建。未测多人、Cook/打包和全画质。证据 Saved/OrbitLocalBuild.log、OrbitLocalConfigure.log、OrbitLocalAutomation.log、OrbitLocalPIE.log、OrbitLocalVisual.log 与 Saved/SwordStorm/orbit-local-pie.json、orbit-local-visual-pie.json。

2026-11-18 音效更新：飞剑每 OrbitPeriod 播放 Large sword swing；独立 FlameAudio 播放 Fire Burning Loop，退休时与 OrbitAudio 一并淡出；SkillHit/SwordStorm 使用 Fire Spell Impact 短爆燃。配置、授权与本次五组 PIE/三项自动化验证见 [OrbitSwordAudio](OrbitSwordAudio.md)。

2026-11-18 调音修正：盘旋/燃烧各提高2倍；SkillHit 使用三种原刀剑变体+火焰爆燃的双层 Mixer Cue，每次命中两层同时存在。五组 PIE 复测通过，详见 OrbitSwordAudio.md 最新条目。
