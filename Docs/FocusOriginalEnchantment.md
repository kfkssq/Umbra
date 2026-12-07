# 战意手持武器原包附魔

2026-11-27。本轮从火焰开始，按实际渲染验证后再推广。验证状态以文末为准。

## 配置与运行边界

`DA_BattleFocus.FocusSchoolVisuals` 保存逐学派 `SourceVisual / SourceTransform / Trail`，只控制表现。选择使用已复制的 `AudioSchool` 施放快照；同一快照同时选择已有 `EnchantmentAudio`，换装不改变本次实例。原 `bNeutralPresentation` 继续负责旧火焰回退门控，不再阻挡显式配置的原包组合。

SourceVisual 优先于旧 FocusLoopNiagara、FocusSwordMaterial、FocusTrailNiagara 及其染色/寿命覆盖。保留共有的中立开启/持续表现。整组预制件使用原组件模型、材质、粒子及实例参数，只在 FocusSwordBone 空间整体等比拟合现有手持剑；不修改第三方材质图或原地图。现角色剑是角色网格的一部分，与盾共用材质槽，因此不改原皮肤材质。

配置来源与覆盖顺序：原包地图组件 → 已保存的原包预制件 → `Scripts/configure_focus_original.py` 根据现有 FocusTrailRoot/Tip 和源剑网格端点计算整组 SourceTransform → DA 显式保存值 → 本次施放实例读取。手工更改 DA 后重跑脚本会重新拟合。FocusTrailRoot/Tip 的既有作者源为 `configure_battle_focus_trail.py`，单位厘米；它们不作为新拖尾运行时剑尖的替代品。

独立战意拖尾副本复用环绕剑已完成的空间适配：全部发射器 Local Space、Ribbon NoInterpolation、SpawnScript Usage 同步、正确输入名 SpawnRate 绑定 `User.OrbitRibbonSpawnRate`。保留源材质、颜色、装饰粒子密度和粒子寿命。战意不读取 OrbitPeriod，不计算圆形运动。

每帧在角色网格更新后，将原组合挂到实际 sword_bottom 动画变换；再从原模型实际网格端点计算剑尖。拖尾框架只随角色平移，不继承角色/剑旋转。刀光中心线为剑尖减去半个原宽度，前端每帧两个重合样本；装饰粒子从剑尖采样。SpawnPerUnit 速度取相邻帧剑尖相对角色位置之差除以帧时长，厘米/秒。传送超过300厘米、隐藏/恢复时重置采样历史。

Niagara 使用 `ForceTickLast` 消费 PostPhysics 的当前剑姿。仅 `AddTickPrerequisiteActor` 不足：UE5.8 的批处理 SystemInstance.CalculateTickGroup 根据挂接组件及 DI 决定组别，不读取此 Actor 前置依赖。第一轮参数断言通过，但 GPU 刀光截图前端明显落后；修正调度后相同快速挥剑阶段已衔接。没有通过预测位置掩盖延迟，也没有更改原材质。

## 已保存的来源组合

| 学派 | 完整预制件 | 独立拖尾 | 原地图来源 |
| --- | --- | --- | --- |
| Fire | BP_OrbitSword_OriginalFire | NS_BattleFocus_OriginalFireTrail | SkeletalMeshActor_11 / NiagaraActor_1，M_Weapon_Fire + NS_Sword_Fire + NS_SlashTrail_Fire |
| Cold | BP_OrbitSword_OriginalIce | NS_BattleFocus_OriginalIceTrail | SkeletalMeshActor_14 / NiagaraActor_7，M_Weapon_Ice + NS_Sword_Ice + NS_SlashTrail_Ice |
| Poison | BP_OrbitSword_PoisonWater | NS_BattleFocus_PoisonWaterTrail | 已完成的 Water 轻量通道重排副本，见 [OrbitPoisonWater](OrbitPoisonWater.md) |
| Lightning | BP_BattleFocus_OriginalElectric | NS_BattleFocus_OriginalElectricTrail | SkeletalMeshActor_13 / NiagaraActor_5，M_Weapon_Electric + NS_Sword_Electric + NS_SlashTrail_Electric，保留原橙金电光 |
| Shadow | BP_BattleFocus_OriginalDark | NS_BattleFocus_OriginalDarkTrail | SkeletalMeshActor_21 / NiagaraActor_6，M_Weapon_Dark_ + NS_Sword_Dark + NS_SlashTrail_Dark，保留原红黑紫配色 |

以上项目资产均在 `/Game/Skills/Greystone/FX/`。原地图两组新增组合经 `audit_focus_element_map.py` 真实加载核对，不根据文件名推定。整组统一缩放0.802646，剑尖拟合到已有骨骼局部Z=130.345cm；源组件之间的变换不改。刀光宽度仍分别来自源素材80/135/100/18.6292/100cm，而非旧 FocusTrailLifetime/Color 覆盖。

Radiant 暂无新原包组合。原先旧环绕配置把 Mystic 用作辉光候选，但本轮原地图读到 SkeletalMeshActor_27 / NiagaraActor_8 是 M_Weapon_Cosmo + NS_Sword_Mystic，系统为红/蓝双颜色，不直接认定其为辉光。此学派保留已有中立底层，未擅自重染或替换素材。

## 生命周期与声音

ASC 仍以实际战意 GE 句柄拥有表现 Actor，刷新先清理旧实例，到期/死亡/切 Avatar/销毁清理整个子预制件及拖尾。没有增加伤害、定时伤害、技能规则或独立表现计时器。新声音仍走既有 EnchantmentAudio 组件，不重复建立播放入口；显式声音映射优先，旧循环与命中声音只允许 Fire。寒冰与毒素配置和来源沿用 [EnchantmentAudio](EnchantmentAudio.md)，毒素间隔保持0.15–0.5秒。

## 本轮验证状态

`Saved/FocusOriginal/audit.json` 是本轮匹配编辑器的资源审计；`audio_library.t3d` 是中央库只读导出。库内已有 Burn 命中音不作为附魔循环，未找到 Lightning/Radiant/Shadow 的显式附魔持续音映射，故不新增或重复播放候选。

已完成 UE5.8.2 UmbraEditor Win64 Development 构建及最终时序修复构建（Build.log / FinalBuild.log / TimingBuild.log）；五种原包组合和独立拖尾经匹配编辑器保存，配置脚本核对第三方包前后 SHA-256 不变。火焰修复后真实渲染 PIE 通过（fire_pie.json / FireTimingPIE.log）；其余六种学派选择含无学派、辉光隔离通过（other_pie.json / FinalElementsPIE.log）。已实际查看火焰/冰霜/毒液/闪电/暗影挥剑截图及移动截图，检查剑身衔接和剑尖外缘。冰霜可读取 CPU Ribbon；火焰、毒液等 GPU 前端以渲染核查，不宣称 GPU 历史数值读回通过。

真实混音器与GAS生命周期回归8案例通过（lifecycle.json / LifecyclePIE.log）：Fire/Cold/Poison/Lightning/Radiant/Shadow/无学派的循环数量、五种子预制件数量、换装快照、刷新和到期，以及额外Poison死亡清理。毒素短音没有重叠，测得静默间隔0.175–0.375秒；死亡后继续观察至14秒仍无音频/预制件残留。没有把 IsPlaying 当作用户听感验收。

新进程资产读回通过（readback.json / ReadbackVerified.log），核对五种组合、全部拖尾Local Space、Ribbon参数，以及两技能寒冰/毒素音源、循环标记、音量和0.15–0.5秒间隔。`Umbra.Skills.SchoolBuffGrowth` 自动化1/1 Success（Automation.log / Automation/index.json）。新增七个二进制资产的LFS规则、定向diff空白检查、六个Python脚本语法及文档链接检查通过。未提交、推送或清理其他任务改动。

尚未验证多人/中途加入、Cook/打包、低帧卡顿和压力性能、全部普攻动画组合；最终游戏混音没有用户听感验收。截图使用实际现有技能1 Montage 的快速挥剑作为手持轨迹测试，不声称覆盖全部真实战斗情形。本轮未运行完整Umbra.*；渲染烟测帧率上限30FPS，生命周期测试使用真实混音器。日志仍有既有启动 Condition failed 和第三方警告。最初两次配置脚本错误为 Transform Python构造接口，读回错误为要求只有Ribbon的暗影具备装饰粒子参数及SoundWave属性读取接口，均修正检查/接口后重跑，不作为通过证据。
