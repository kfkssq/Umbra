# 技能6：战意持续表现

2026-11-27：火焰、冰霜、毒液、闪电、暗影已改用完整原包组合及独立拖尾，显式配置优先于下文旧染色剑光/肩部气焰路径。当前参数入口、同帧手持采样、辉光缺少明确素材及本轮验证见 [FocusOriginalEnchantment](FocusOriginalEnchantment.md)。下文保留早期实现记录。

技能规则仍为 `DA_BattleFocus` 中的 FocusDuration / FocusCriticalChance，经原 GAS 链结算。表现不计算伤害、不修改暴击率。

## 生命周期

施法成功应用 `UUmbraSkillFocusEffect` 后，ASC 保存该次 ActiveGameplayEffectHandle，创建复制的 `AUmbraFocusVisual` 并订阅该效果的移除通知。到期、主动移除和死亡均销毁表现；刷新先移除旧效果及其表现，再创建一份新表现。施法结束不关闭增益表现，施法成功前中断不创建表现。ASC 切换 Avatar、ClearActorInfo、OnUnregister 也清理旧表现。

表现 Actor 复制 Definition 和开始时间，使用拥有者的网络相关性；重新进入相关性时只恢复循环，不重播过期的开启爆发。服务器决定生命周期，专用服务器不创建粒子。多人行为仍需实际联网验证。

## 素材与配置来源

唯一保存入口：`Scripts/configure_battle_focus.py`，通过 UE 5.8 编辑器生成和保存项目副本，并保留原包。现有资产写入前备份至 `Saved/BattleFocus/Backup`。脚本只更新 Focus|Visual 字段，不覆盖持续时间、暴击加成、费用、冷却和动画。

- `FX/NS_BattleFocus_Start`：来自 `Asset/Barbar/Particles/Buff/PS_BarBar_Buff`（实际为 Niagara），仅启用 Shockwave_hard 发射器，缩放 0.35；开启后 0.8 游戏秒回收。
- `FX/NS_BattleFocus_Loop`：复制项目 `NS_OrbitSword_RedAura`，原素材来自 SlashTrailElemental 的 NS_Sword_Fire。使用已有 User.Color、User.SwordLength、User.FlameSizeMin/Max 参数。
- `FX/MI_BattleFocus_Sword`：复制现有 `MI_OrbitSword_RedEnchant`，原材质来自 SlashTrailElemental 的 M_Weapon_Fire，通过叠加发光几何保留角色原皮肤。
- `FX/SM_BattleFocus_SwordGlow`：编辑器从当前角色骨骼网格抽取剑几何，转换到 sword_bottom 的参考骨骼坐标。运行时跟随该骨骼，无碰撞、不投射阴影。剑盾共用原材质槽，因此不修改角色材质槽，避免盾牌和毛皮一起染红。

所有入口位于 `DA_BattleFocus → Focus|Visual`，DA 保存值覆盖 C++ 默认值，无额外装备覆盖层。FocusAuraBones 默认 shoulder_l、shoulder_r、spine_03；已通过编辑器读取角色骨骼确认。气焰位置跟随骨骼，朝向维持世界向上。FocusFlameLength=18 厘米，FocusFlameSize=1.5 为尺寸倍率，FocusColor=(5,0.025,0.01,1) 为 HDR 线性颜色。爆发缩放无单位。角色在技能5隐藏时，同步隐藏战意表现。

资源 provenance 沿用 [SlashElementalImport](SlashElementalImport.md) 和 [AoeBarbarianImport](AoeBarbarianImport.md)。不修改供应商原资产。

## 验证

`Scripts/smoke_battle_focus.py` 在渲染 PIE 中通过真实 Enhanced Input 槽6验证：成功前中断、成功后循环和剑光、移动、刷新不叠加且延长、自然到期、死亡清理、角色原材质不变。输出在 `Saved/BattleFocus/pie.json` 和同目录截图。最终本轮结果见 [Progress](Progress.md)。

## 战意剑身刀光拖尾

战意表现 Actor 新增 Niagara 刀光，复制现有 `NS_OrbitSword_RedTrail` 和 `M_OrbitSword_TunableTrail` 到 `NS_BattleFocus_SwordTrail` / `M_BattleFocus_SwordTrail`，源素材仍为 SlashTrailElemental。脚本 `Scripts/configure_battle_focus_trail.py` 只更新 Focus|Trail 配置并保存项目副本，不重置已有气焰、剑光与玩法调参。

`DA_BattleFocus → Focus|Trail` 为唯一运行时配置源，覆盖 C++ 默认值：FocusTrailLifetime=0.08 游戏秒（DA 覆盖 C++ 的0.14秒回退值），FocusTrailColor=(1,0.015,0.005,1)，HDR 发光倍率沿用已有拖尾材质。FocusTrailRoot/Tip 为 sword_bottom 骨骼空间厘米坐标；编辑器脚本将实际提取剑网格投影到刀刃方向，去掉握柄并计算两端。sword_top 只用于参考方向，不作为实际剑尖，因为它位于剑身中段。

每帧在角色网格更新后采样刀刃位置和方向，粒子随后更新；局部采样坐标框架只跟随角色平移、不继承旋转，保留短时间挥剑轨迹。激活前先设置当前刀刃位置，避免原点连线。角色隐藏时立即停发；显形或单帧超过300厘米的跳变重新初始化拖尾。与增益表现 Actor 共用生命周期，刷新不叠加，失效/死亡时销毁。

验证入口 `Scripts/smoke_battle_focus_trail.py`：取消、激活、移动、刷新、直接播放现有技能1 Montage 的挥剑截图、到期、死亡清理与原材质保留；本机证据在 Saved/BattleFocusTrail。最终本轮状态见 Progress。

## 战意可移动施放

技能6从起手到收招均可移动：SweepAbility 不再停止角色或取消自动寻路，移动事件不再中断战意；施法期临时授予 State.Skill.FocusCasting，使控制器允许移动。此标签通过原施法效果句柄在 EndAbility 清理，与持续6秒的暴击增益独立。死亡、眩晕、显式取消仍按原规则中断，成功前不授予增益，成功后移动不撤销增益。

编辑器脚本 `Scripts/configure_battle_focus_mobile.py` 将原 Cast 复制为 A_BattleFocus_Mobile，关闭根运动并锁根，再配置现有 AM_BattleFocus 为 UpperBody 单段。保持原 DA 的 PlayRate、StrikeTime、FocusDuration、FocusCriticalChance 和全部特效参数。动画配置以 Montage 保存引用为准，供应商动画不改；写入前备份至 Saved/BattleFocusMobile/Backup。

验证入口 `Scripts/smoke_battle_focus_mobile.py`：显式取消无增益；施法起手0.35–0.5秒实际移动超过20厘米且增益尚未提前生效；随后增益和表现成功出现；刷新、自然到期、死亡与材质保留。既有战意烟测的取消场景改用显式能力取消，移动不再是技能6的取消条件。

2026-11-18：技能6剑身刀光尾迹由0.14秒缩短至0.08秒，约缩短43%。专用增量脚本 Scripts/configure_battle_focus_trail_lifetime.py 只保存 DA_BattleFocus.FocusTrailLifetime；完整拖尾配置脚本同步0.08秒，避免重跑恢复旧值。现有C++回退值保留0.14秒，实际以DA为准。战意增益时长和其他视觉配置不变。

## 技能6新增火焰音效（2026-11-18）

通过 `Scripts/configure_battle_focus_audio.py` 仅保存 DA_BattleFocus 的 Focus|Audio 新字段。复用技能2的 SW_OrbitSword_FireLoop / SW_OrbitSword_FireImpact，不修改声音素材、全局音效库或既有技能声音字段。循环最终增益对齐技能2（0.195），FocusLoopVolume × SkillSoundVolume；命中 FocusHitVolume=0.42 为独立线性增益。DA 覆盖 C++ 默认值，无额外覆盖层，来源署名沿用 [OrbitSwordAudio](OrbitSwordAudio.md)。

循环跟随 sword_bottom，由 FocusVisual 随实际 GAS 增益创建/刷新/到期/死亡销毁。战意期间单手剑/双手剑普攻的有效伤害在原受击音之外叠加点燃声；空挥、非剑武器及其他技能/DOT 不触发，不增加点燃伤害。命中通过复制的表现 Actor 发往客户端。验证入口 `Scripts/smoke_battle_focus_audio.py`，结果见 Progress。

## 2026-12-02 持续时间15秒与攻速核查

DA_BattleFocus.FocusDuration 已通过 UE 保存为15秒；运行时 Focus GE 时长由此字段覆盖，技能描述仍使用现有带下划线的数字格式。同步 configure_greystone_native_kit.py 的战意持续时间，避免重跑初始化脚本恢复为6秒。没有改变 Focus.Speed 曲线（1–5级独立攻速增益10%/15%/20%/25%/30%）。C++新建定义的旧默认6秒不参与已配置DA的当前数值。

实测当前资产 use_school_buff_growth=true，FocusAttackSpeedGrowth 引用 CT_SchoolAPGrowth.Focus.Speed。一级真实施放 GAS AttackSpeed 从1.0升至1.1；普攻日志逻辑周期1.0000→0.9091秒、前摇0.3500→0.3182秒、同一蒙太奇播放倍率1.084→1.192，未触及播放倍率上限。未复现“加成未进入普攻”。增益生效后约15秒恢复1.0，持续表现同步清理。证据 Saved/FocusAttackSpeed/pie.json 和 FocusAttackSpeed.log；测试无截图。

重要区分：开启技能1的剑气攻击模式后，左键经 TryWavePrimaryAttack 发动技能1，采用技能自身 PlayRate/释放/冷却规则，不经过普通攻击的 AttackSpeed 周期公式。这能解释在剑气模式下观察不到战意加速，但尚未确认用户当时使用该模式；本轮不擅自改变技能1施放节奏。普通攻击每一击快照当前攻速，增益变化从下一击生效，不追溯改动已出手的一击。

连续普攻复核：无图形渲染PIE（NullRHI，非视觉验收）重复真实攻击输入，Saved/FocusAttackSpeedCadence.log记录普通攻速5个相邻间隔均值约1.02s，战意攻速15个相邻间隔均值约0.93s；实际发动频率确实提升。逐击动画倍率随A/B/C段不同而不同，同段按1.1倍缩放。15秒到期后后续攻击恢复1.0，表现清理，编辑器正常退出。统计见 Saved/FocusAttackSpeed/cadence.json。没有修改攻速运算代码或倍率，仅调整技能6数据时长及对应初始化脚本。未验证所有武器/技能等级、联网、打包；没有新C++编译要求。

## 2026-12-02 CombatHUD同步复核（用户反馈后）

直接读取实际视口 WBP_CombatHUD → WBP_PlayerHUDGroup → WBP_StatsPanel → WBP_AttackSpeed.statValue，以及 WBP_CriticalHitChance.statValue。全新 PIE 中战意前为1.00/0%，增益中1.10/10%，到期1.00/0%；所有采样攻速文本与该徒手夹具的GAS攻速值一致。证据 Saved/FocusHUD/pie.json、assets.json、各WBP图表导出与 Saved/FocusHUD.log。未复现用户报告，不能声称已修复；已询问是增益生效、结束还是技能图标持续时间不同步。未修改生产UI或战斗代码。

WBP攻速格子继承UmbraStatEntry，通过BP_ApplyValue将格式化文本写入旧名statValue；父面板UmbraCharacterStatsPanel监听GAS属性变化，显示口径来自UmbraCombatStats。字体、颜色、布局仍由Designer持有，数值运行时覆盖，不能靠Designer默认文字修改战斗值。测试脚本初次遇到UE Python不暴露的类型/属性，已改用现有WidgetLibrary和FindPresentationWidget接口；最终无截图测试正常结束。未验证用户当时的旧编辑器实例、角色切换和装备组合，未运行构建（无C++变更）。
