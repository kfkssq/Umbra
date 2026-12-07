## 2026-11-29 箭矢交付

Form 末尾追加 Arrow，旧值不变；AUmbraArrow 在发射时为请求指定显式交付描述，优先于普通攻击从装备推导的兼容描述。连射、穿透和箭雨不因换装变为挥剑声音。中央库追加 Arrow 的默认/Flesh/Metal/Wood 行，使用已导入 BattleSoundLibrary/Battle/Bow___Arrow；命中仍由权威已结算伤害触发，保留护盾/零伤害/火焰层与音族节流。Sparrow 语音和弓弦发射声属于独立表现。配置脚本 `Scripts/configure_sparrow_presentation.py`；听感尚未验收。

## 2026-11-22 阶段与素材调整

技能3 `DA_LeapSlam.DamageAudioPhases[RockCrack]` 改为 Burn/Any；中心RockImpact和外环RockBurst保持Blunt/Rock。燃烧**主音色**由该阶段有效伤害触发，不要求数值类型为Fire；可选附加Fire层仍严格要求正Fire分量。统一库Blunt/Metal改用 `/Game/Asset/BattleSoundLibrary/Battle/Breaks/Metal_Armour/Metal_Armour_Break_1..5`，该金属行音量为0.88（原1.1降低20%）；其他材质与挥砍声保持原映射。保存脚本 `Scripts/configure_rock_crack_audio.py`，全量配置脚本同步此规则。

# 按伤害造成方式配置受击音效

2026-11-22：已按批准方案接入第一版运行时与现有技能。下文保留设计约束；实际字段、实现边界和当前验证以本节为准。

## 第一版已落地

- `Audio/UmbraDamageAudioDescriptor.h` 定义 Form（None/Slash/Blunt/MagicBurst/Burn）、Style（Any/Sword/Rock）和六个 Phase。`UUmbraSweepDefinition.DamageAudio` 与 `DamageAudioPhases` 是技能配置入口；`FUmbraSkillDamageSnapshot.Audio/AudioPhases` 在施放时复制，即使旧数值配置未启用 `bUseLevelDamage` 也捕获。飞剑、投射物、岩石和岩浆保留这份音效快照。
- `FUmbraDamageRequest.AudioPhase` 选择阶段覆盖；普通剑攻击在提交时读取攻击者武器身份，技能不以当前装备决定 Form。优先级：施放快照中的阶段覆盖→快照默认；无快照的兼容请求才读取 Definition。
- `Audio/UmbraDamageAudioPayload.h` 使用有限枚举的 **FName SetByCaller** 协议传递 Form/Style/Phase/FireLayer，复用既有 Spec，不新增 EffectContext 或 GE。相较原建议的动态 Tags，这避免新增全局标签而保持相同的有限值验证。
- 执行器仅暴露已有结果：Slash/Blunt 主层绑定最终物理分量，MagicBurst 绑定总有效分量，Burn 主层绑定本次最终有效伤害（音色语义不要求数值通道为Fire）；附加 Fire 层也绑定最终 Fire。旧单通道主层使用其结算值且 Fire=0，不能从 BurningDuration 推断火伤。没有改动伤害公式、随机暴击或扣血次数。
- Capture 在护盾扣除之后门控；有效层合并为一次 `MulticastDamageAudio`。新配置只派发 DamageImpact，无配置继续 Hit/SkillHit；已配置却缺库条目静默并警告。新路线禁用 FocusVisual 的旧重复火焰命中声，技能挥动/飞行/砸地/岩浆表现仍由原入口负责。
- DA_Audio_Default 新增10行：Slash/Sword及Blunt/Rock各4个材质行（默认、血肉、金属、木材），MagicBurst和Burn各1行。近战每行5变体，燃烧3变体，魔法爆发沿用完整 SW_EpicSpellImpact 及其原混音参数。现有机器人默认 Metal 保持。
- DamageImpact 匹配顺序：Form+Style+Surface→Form+AnyStyle+Surface→Form+Style+AnySurface→Form+AnyStyle+AnySurface；旧SkillId/Weapon/Character不参与新事件评分。库资产校验拒绝重复键和混用旧选择字段。
- 冷却/防重复键为事件+Form+Style，受击者独立计时，跨目标预算按同族；附加 Burn 使用 Any Style，独立于主层。初始近战 .04秒/全局 .015秒，Burn .16秒/全局 .03秒、音量 .55，均可在库中调节。MagicBurst保留原参数。周期补跳仍正常扣血，声音独立限频。
- 第一版不启用目标持续燃烧状态循环，不将 State.Burning 当作 DOT；岩浆实际 Burn 结算已有燃烧脉冲。ProfileOverride、自定义元素→音色映射、额外施放GUID暂不加入：现有技能使用统一族、布尔 FireLayer 和原有命中去重即可满足本次接入；未来扩展按下面契约执行。
- 配置脚本：`Scripts/configure_damage_delivery_audio.py`，只写新增两项技能字段和库新行；保存前备份至 `Saved/DamageAudio/backup_*`。原 Hit/SkillHit 行保留给未迁移调用，不删除历史来源。

### 当前验证

UE 5.8.2 UmbraEditor Win64 Development完整构建通过。`Umbra.Audio+Umbra.Damage+Umbra.Skills` 22项 Automation全部通过（`Saved/DamageAudio/Automation/index.json`），含新增 DamageRouting、DamageSettlement：四种形式×四种材质、原始资产族、快照独立、实际GAS双层/零火伤/零伤害/护盾全吸收与部分吸收、同族补跳限频、新旧入口互斥。测试首轮夹具重复初始化ASC已修复，最终22项无失败。启动阶段另有引擎自身Condition failed日志，不能把整个日志称为零错误。

初版带渲染/音频PIE的21例（Metal/Flesh/Wood × 普通剑、技能1、技能2、技能3中心/裂缝/外环、技能5）全部通过。`Scripts/smoke_damage_delivery_audio.py` 与 `Scripts/verify_damage_delivery_audio.py` 按目标/时间窗核对实际素材、六种Phase与旧入口互斥；技能5下砸和周期分别记录Blunt/Burn，旧岩石表现声音仍在日志中。本次调整后的全21例重跑在普通攻击未命中时中止；当前以独立9例技能3三阶段×三材质通过为准，证据 `Saved/RockCrackAudio/pie.json`、`verification.json`、`Saved/RockCrackAudioPIE.log`。7项相关Automation和完整编译通过，详见Progress。未完成的人工听感、网络多客户端及打包验证不可由自动化结果替代。

## 核心规则

伤害音效回答“这次伤害怎样作用于这个目标”：主键为 **伤害作用形式 × 受击材质**，可加“剑、岩石”等音色限定。技能编号、装备外观、伤害数值类型都不能单独决定受击声音。

三类声音分别拥有触发和生命周期：

| 类别 | 例子 | 触发依据 |
| --- | --- | --- |
| 技能表现音 | 挥剑、剑气飞行、砸地、岩石开裂、岩浆喷涌、场地火焰循环 | 动作/投射物/VFX实际阶段，可以没有受害者 |
| 伤害命中音 | 挥砍金属、钝击金属、魔法爆发命中、燃烧伤害脉冲 | GAS权威有效伤害结算，位于受击者位置 |
| 状态音 | 目标持续燃烧的声音 | 状态实际生效、刷新、移除、死亡；不能用技能动画代替 |

例如一次砸空地可以有砸地表现音，但没有“钝击机器人”受击音。一次挥砍附加火焰可以有挥砍与燃烧两个声音层，但仍是原有一次伤害结算、一次暴击判定，不为播放声音新增GE或重复扣血。

## 设计时源码基线与要解决的缺口（历史）

| 文件 | 已有行为 | 对新方案的影响 |
| --- | --- | --- |
| [UmbraDamage.h](../Source/Umbra/AbilitySystem/Damage/UmbraDamage.h)、[UmbraDamage.cpp](../Source/Umbra/AbilitySystem/Damage/UmbraDamage.cpp) | FUmbraDamageRequest统一提交；含Source、SkillDefinition、SkillDamage、bIndependentPeriodicDamage | 在这里携带每次伤害的表现描述，不另建伤害入口 |
| [UmbraSkillDamage.h](../Source/Umbra/Skills/UmbraSkillDamage.h)、[UmbraSkillDamage.cpp](../Source/Umbra/Skills/UmbraSkillDamage.cpp) | 正在重构的施放快照包含本体、附魔元素及命中特效；当前按Execution选择挥砍/钝击数值通道 | 音效描述随同一施放快照捕获；不能照搬PhysicalType决定声音。剑气即便数值通道为Slashing，仍可用MagicBurst音色 |
| [UmbraAttributeSet.cpp](../Source/Umbra/AbilitySystem/UmbraAttributeSet.cpp) | 先吸收Shield，正的生命溢出伤害才派发DamageAudio；随后处理Burning状态 | 第一版保持护盾规则；护盾全吸收仅播放既有护盾反馈，不额外播血肉/金属伤害音 |
| [UmbraDamageAudio.cpp](../Source/Umbra/Audio/UmbraDamageAudio.cpp) | 按BasicAttack/Skill分成Hit/SkillHit；技能清空Weapon并附SkillId；FocusVisual另追加火焰命中 | 缺少伤害形式和同一技能的阶段身份；未来要收敛重复的火焰命中入口 |
| [UmbraAudioLibrary.cpp](../Source/Umbra/Audio/UmbraAudioLibrary.cpp) | 武器/表面/角色匹配；SkillId匹配额外加8分 | 旧技能专用行会遮蔽材质规则；新入口不能继续让SkillId成为主选择器 |
| [UmbraAudioSubsystem.cpp](../Source/Umbra/Audio/UmbraAudioSubsystem.cpp) | 当前冷却和防连续重复主要按Event索引 | 两层都用同一事件时可能互相抑制，需改为按已解析音效族分组 |
| [UmbraBurningEffect.cpp](../Source/Umbra/AbilitySystem/UmbraBurningEffect.cpp) | 持续状态、单目标聚合与刷新，本身无周期伤害执行器 | State.Burning不等于已经产生DOT，不得凭状态标记虚构伤害命中 |
| [UmbraRecoveryLava.cpp](../Source/Umbra/Skills/UmbraRecoveryLava.cpp) | Burn提交独立Fire周期伤害；Erupt目前只击飞，不提交额外伤害 | 燃烧受击音接Burn结算；当前喷涌瞬间的声音仍属VFX表现，不能凭Erupt额外播伤害音 |

当前普通剑的Flesh/Metal/Wood分流可复用。现有机器人BP_Enemy_Melee_01已配置HitSurface=Metal。已有非空物理材质HitResult优先，其次目标AudioComponent.HitSurface；不会从视觉材质名字猜测材质。

## 技能分段映射

表中为已接入的伤害形式映射。带火焰的附魔必须以本次施放的实际配置/结算为条件，而非永久写死“技能2一定燃烧”。

| 技能/阶段 | 主伤害形式 | 额外层/状态 | 面对当前机器人 |
| --- | --- | --- | --- |
| 普通剑攻击 | Slash，Style=Sword | 有真实附魔分量时再追加对应层 | 挥砍金属 |
| 技能1 BreachSlash，剑气命中 | MagicBurst | 按实际附魔配置选择；不再自动追加剑砍声 | 魔法爆发命中，第一版不要求金属变体 |
| 技能2 SwordStorm，每次有效剑刃命中 | Slash，Style=Sword | 有效火焰伤害→Burn命中层；Burning状态→独立受控状态循环 | 挥砍金属＋符合条件的燃烧层 |
| 技能3 LeapSlam，砸地/裂缝/外圈岩石各实际伤害阶段 | 中心/外圈：Blunt，Style=Rock；裂隙：Burn，Style=Any | 各阶段独立携带描述；不开辟新的扣血段 | 中心/外圈钝击金属；裂隙燃烧命中；岩石开裂声仍在技能表现层 |
| 技能5 StoneRecovery，下砸直接伤害 | Blunt，Style=Rock | 附魔遵循实际分量 | 钝击金属 |
| 技能5，熔岩Burn周期伤害 | Burn | 可按目标合并脉冲；不重放下砸声音 | 燃烧受击音，不播钝击 |
| 技能5，Erupt视觉/击飞 | 无新增伤害形式 | 当前代码不扣血；未来若设计喷涌伤害，须在其真实Request配置Burn | 保留喷涌表现音，不伪造额外受击 |

Slash和Blunt按Flesh/Metal/Wood切换；MagicBurst与Burn首先使用材质无关族，只有明确需要特殊交互音色时才增加材质变体。“魔法爆发”是声音语义，不改变现有物理/魔法伤害计算、抗性或学派。

## 建议实现契约

以下为批准的扩展契约；第一版实际字段与取舍见文首。

1. 在Audio类型中定义 `EUmbraDamageAudioForm`：None、Slash、Blunt、MagicBurst、Burn；定义阶段身份DirectHit、RockImpact、RockCrack、RockBurst、Landing、LavaPeriodic等。阶段只识别事件，不自行决定伤害或音色。
2. `FUmbraDamageAudioDescriptor` 描述主层与可选附加层。每层有Form、可选Style（Sword/Rock等）、绑定的本体/附魔分量、可选ProfileOverride。记录阶段、施放/命中身份；不包含音频计算版伤害公式。
3. `UUmbraSweepDefinition` 配置基础命中、明确阶段覆盖、附魔形式映射；与现有BaseHitDamage/EnchantmentDamage分工。捕获至 `FUmbraSkillDamageSnapshot`，再复制到延迟投射物、飞剑、岩石阶段Actor。`FUmbraDamageRequest`携带最终描述；LavaPeriodic明确提供Burn描述，不能继承Landing的Blunt。
4. 普攻从本次攻击的武器/攻击配置解析描述。技能不得从施放者此刻装备的剑推断命中形式；施放后换装不改变已发射技能的音色身份。目标材质在结算时读取。
5. 第一版复用EffectSpec的动态GameplayTags携带有限的Form/Phase/Style标签，执行器输出按表现层归组的有效分量标记/数值（SetByCaller结果），与现有ResultCritical传递方式一致。不要引入另一个装备EffectContext子类或另写伤害计算。多个通道归属同一表现层只激活一次；多层仍合成原来一次IncomingDamage。
6. TypedDamageExecution仅暴露已有结算结果供反馈判断：层绑定的分量减伤后为零，则不播该层。只看总伤害大于零不足以证明火焰层有效。旧单通道路径输出单层结果；新配置缺少结果映射时报警，不猜测附魔生效。护盾处理仍以AttributeSet现有最终门控为准；部分吸收时按有效参与分量反馈，不另推导护盾分摊公式。
7. `FUmbraDamageAudio::Capture/Dispatch`消费描述与结算结果，一次有效结算构造去重后的反馈层；一次多播携带轻量Form/Style/Surface/Phase与事件身份，客户端使用统一库解析并播放。死亡结算的最后一击正常反馈；零伤害、无效目标、失败GE不播放。专用服务器不创建声音组件。

## 统一音效库与匹配规则

复用 `UUmbraAudioLibrary` / `DA_Audio_Default`，不在每个技能复制一套文件路径。建议在EUmbraAudioEvent末尾追加DamageImpact（不重排已有序号），其条目增加Form、Style与既有Surface。统一条目示例：Slash/Sword/Metal、Slash/Sword/Flesh、Blunt/Rock/Metal、Blunt/Any/Flesh、MagicBurst/Any/Any、Burn/Any/Any。

匹配遵循显式优先级，而非依靠旧SkillId加分碰巧选中：

1. 当前层显式ProfileOverride（经过配置校验，默认无）。
2. Form＋Style＋Surface。
3. Form＋AnyStyle＋Surface。
4. Form＋Style＋AnySurface。
5. Form＋AnyStyle＋AnySurface。
6. 找不到则静默并记录缺配；绝不跨Form退回剑击或按技能编号猜测。显式空Sounds为禁用，不继续回退。

材质未配置时先使用该Form的AnySurface配置。为兼容目前行为，Slash的AnySurface可指向血肉族；Blunt必须有自己的回退，不能复用挥砍。Burn和MagicBurst默认就使用AnySurface。组件Override库有匹配时优先，否则回退默认库；同优先级重复键在资产校验时报错，避免列表顺序决定结果。

第一阶段可沿用已有素材：Sword_On_Metal/Metal、Sword_On_Flesh/Flesh、Sword_On_Wood/Wood；Blunt金属使用同包Breaks/Metal_Armour，血肉和木材使用Club_On_Flesh及Club_On_Wood；Burn候选来自Magic__Mono/Fire/Hit，状态循环候选来自Fire/Loop。上述资产已通过UE加载并保存引用；人工音色验收仍待试听。MagicBurst可继续使用DownloadedAudio中的SW_EpicSpellImpact原版。不得为迁移而擅自裁剪原音。

## 多层、周期伤害及状态声音

- 主命中层和附加燃烧层各最多一次，不将每个数值通道机械转换成一条声音。Critical、Hurt、Death仍为独立反馈，不按层重复派发。
- 冷却、防重复与随机记录键改为“受击者＋解析Profile/音效族”，不能只按DamageImpact事件，否则挥砍会吞掉同次燃烧。AoE预算单独按音效族设置；不能让一个敌人的命中冷却屏蔽所有敌人。
- 周期Burn伤害每次仍完整结算；声音可独立限频/合并，不改变DOT跳数。当前计时补跳不能在同帧堆出多声。具体间隔、并发上限、各层音量进入库参数并经试听确定，本方案不写死未经验证的数值。
- 若启用持续燃烧状态音，由目标AudioComponent观察权威状态的复制结果：0→有播放/启动，有→有只刷新，有→0停止；死亡/销毁/清除状态清理。相同状态多来源合并为一条目标循环。持续循环活跃时可抑制同族周期脉冲，避免两种方式重复表现同一燃烧。
- 状态音不证明DOT已实现；只有Burn伤害请求的有效结算才能产生燃烧伤害脉冲。岩浆场地循环属于技能表现，不能代替或自动生成每个受击者的燃烧状态。
- 范围爆发可以同时有一次世界爆炸表现和各目标受击反馈，但不得把同一完整爆炸样本在两个入口重复播放。若当前完整爆炸样本作为命中主声保留，技能表现入口不得再播同一样本。

## 代码落地顺序与验证

1. 新增描述类型、配置验证、快照字段及Spec传递；默认None保持旧路径。新字段涉及反射/布局，按AGENTS关闭编辑器完整构建，不能把Live Coding当最终验证。
2. 实现DamageImpact库解析、分层去重、结果门控与独立冷却；新增描述启用后只走新路径。None才允许临时旧Hit/SkillHit兼容，缺配不能同时补播旧声。
3. 先迁移普通剑和技能1，再迁移技能2、技能3各阶段、技能5Landing/Burn；与正在进行的DamageDesignMigration分开提交，禁止覆盖该重构或改变其数值公式。
4. 通过UE迁移资产配置；逐步停用旧SkillId专用命中行。核对SwordStorm的组合命中Cue、FocusVisual.MulticastFireHit等额外入口，避免同时保留旧伤害音。SustainPulseSound、OrbitLoopSound、RockCrackSound、RecoveryLavaAudio等表现声保持独立所有权。
5. 单元测试：匹配优先级、缺配/显式静音、零附魔层、同层多通道去重、同次Slash＋Burn不相互限流、旧新路径互斥、快照换装稳定。
6. 集成/PIE：同一技能打Metal/Flesh/Wood；技能1只MagicBurst；技能2本体与火焰分量/状态分别验证；技能3各有效阶段只Blunt；技能5Landing为Blunt、Burn为Burn、当前Erupt无额外伤害事件。再测空挥、死亡、护盾全吸收/部分吸收、零伤害、状态刷新/移除、多人每客户端一次、DOT补跳与AoE预算。
7. 日志至少包含技能/阶段、施放/命中身份、Form、Style、目标Surface、有效层、解析Profile、播放或抑制原因。断言不得仅统计SoundWave是否存在，需关联真实GAS结算与对应目标。

本轮只进行了源码、脚本、现有文档及候选资源文件路径核对；未读回新候选uasset内容、未实现以上类型、未修改任何音频配置、未构建或执行PIE/Automation。

### 2026-12-02 毒火中心爆炸事件
PoisonFireExplosion由已提交反应的表现Multicast在中心派发一次，使用中央库独立事件族。选定①均衡混音保留1倍音调，无全局节流；源冷却0.05秒并沿用默认并发预算。Reaction请求的bSuppressImpactAudio经Spec进入DamageAudio快照，仅跳过该次逐目标Impact及旧Hit/SkillHit，仍保留受击/死亡/击杀反馈。触发技能的正常命中音不受影响。测试通过中心派发计数与多受击目标无额外MagicBurst断言；多人网络/听感混音尚待验证。


### 2026-12-02 燃烧／中毒持续伤害音效修正

异常状态的每跳由 `UmbraPeriodicEnchantmentComponent::Pulse` 提交，但此前无条件复制 `Snapshot.PeriodicAudio`；未配置的 None 会落回旧 SkillHit，错误配置还可把纯魔法 DOT 分给物理音色而无有效主层。状态标签和技能附魔循环声并不能证明每跳伤害音效正确。

现在仅对 `bStatusOwned` 的火／毒 payload 明确指定 Burn／Poison、Any Style，禁用额外 Fire 层。普通技能周期阶段仍保留施放时音效描述。Poison 枚举追加在末尾以保留旧资产序号；执行器与 Capture 的有限枚举解码同步，Poison 主层读取既有有效结算值。正生命扣血、护盾、死亡和旧入口互斥逻辑沿用原链，不改变伤害数值或跳数。

配置来源为中央 `DA_Audio_Default` 的 DamageImpact 行：燃烧保留 `BattleSoundLibrary/Magic__Mono/Fire/Hit/Fire_Hit_1..3_M` 和既有混音；中毒复用 `Skills/Greystone/Audio/SW_Enchantment_Sizzle14`、`SW_Enchantment_Sizzle12`（非循环腐蚀声）。中毒音量0.5，单目标冷却1秒，全局同族0.15秒，沿用 Burn 的空间衰减／并发配置。无需下载新资源，来源及署名仍见 `EnchantmentAudioSources.json`。毒火爆炸和附魔自身循环声不改动。

运行 `Scripts/configure_status_damage_audio.py` 只添加／更新 Poison 行并保存实际资产审计到 `Saved/StatusDamageAudio/binding.json`；全量音效配置脚本同步保留该行。临时 PIE 脚本 `Scripts/smoke_status_damage_audio.py` 使用具备技能基础值／AP系数的 transient 请求验证真实 DOT，旧 `ApplyElementalStatusTestHit` 只适合状态视觉测试，不能充当持续扣血验证。当前验证结果见 Progress 最新记录。

验证（2026-12-02 本轮）：编辑器资产读回确认 BreachSlash、SwordStorm、LeapSlam、StoneRecovery 及三个弓箭技能的火／毒 PeriodicAudio 均为 None，旧中央库有 Burn 而无 Poison。最终完整构建通过；DamageRouting、DamageSettlement、StatusDamageAndThermalRemoval、PoisonFireReaction、PoisonFireLifecycle 五项通过。新增测试实际推进周期定时器，验证火／毒状态覆盖错误 Slash 描述、只有正生命扣血时播放、全护盾吸收静音、无旧 SkillHit 重复。实机 PIE 骑士燃烧扣血约10、8次 Burn 派发；骷髅中毒扣血10、7次受限频 Poison 派发，两段 Sizzle 都实际使用。持续阶段没有 Hit／SkillHit 回退。证据：Saved/StatusDamageAudio/{binding,pie,verification}.json、Saved/StatusDamageAudioTests.log、Saved/StatusDamageAudioPIE.log。限频可能抑制部分边界相近的音效跳，实际伤害不变。人工听感、多人／打包和九人音频混音压力未在本轮验证；无截图。引擎启动既有警告不等于上述测试失败。
