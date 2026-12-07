# 新伤害设计实施记录

本文按阶段保留历史记录。早期“尚未实现/待定”描述仅对应当时状态；当前进度与有效规则见以下摘要和末尾验收记录。


## 当前状态（2026-11-23）

- 已接入可配置武器侧别倍率/H/副手/空手、单件学派与六槽、四伤害技能等级分量/施放快照、一次分类型防御、覆盖式持续附魔。护盾/战意仍保留辅助定位；复苏熔岩独立。
- 当前防御规则为Q=max(0,护甲或魔抗+类型抗性)，R=KR/(KR+Q)，不再采用早期抗性乘防御的设计。
- 最初固定输入现已由Umbra.Damage.DesignAcceptance串联实际装备、GAS面板、学派词条、技能分量与生命差值。最新相关自动化26/26通过；历史PIE结果按各阶段记录，不视为本轮重跑。
- 正式补正/收益/技能曲线、学派同档参考值、副手系数、各元素直伤或DOT选择/时长/间隔、视觉资源、基础抗性与KR平衡值仍需逐项配置。此阶段未写入正式资产。现役资产逐项启用状态仍需专门编辑器审计。
- 未完成或未设计：百分比AD/AP词条（当前无此类词条，不自行新增）、S特殊倍率来源、辅助技能附魔、整套六元素飞行/轨迹/DOT状态表现、驱散/免疫、Legacy非分类型入口迁移、多人/打包验收。
## 已确定的边界

- C++ 负责规则，资产配置数值；UI 观察 GAS 和派生明细。
- 武器分别计算物理/魔法补正，双手贡献汇总 AD/AP；技能不得再次添加武器点伤或重复补正。
- 技能本体与附魔独立基础值和系数；无附魔保留基础技能。
- 学派按单件装备判定：单元素增伤优先，单元素抗性兜底；同档归一化、同元素取最强、稳定平分。选中词条仍按原规则生效一次。
- 同一目标同一次直伤共用暴击、一次命中结算；DOT 与多段需明确各自总量单位。

## 需要用户定案

| 事项 | 现状/缺口 | 待定内容 |
| --- | --- | --- |
| 武器等级系数 | 当前等级为显示，战斗系数为加算点伤 | None/D/C/B/A/S 的新系数；旧资产如何迁移 |
| 主属性收益 | 现有通道可配置曲线，但不是新侧别倍率 | 四属性共用或分别配置、软上限、分段节点、K物/K魔 |
| 武器门槛 | 当前基础与补正分别惩罚 | 统一 H 的未达标算法、多个门槛缺口如何合并 |
| 双手 | 当前仅主手提供面板 | 副手贡献值、双手武器占槽、空手规则 |
| 技能成长 | 当前显式通道只有固定基础值与系数 | 等级范围/来源、六技能各自基础上下限曲线、系数是否成长 |
| 技能定位 | 护盾/战意当前无直接伤害 | 保留辅助定位还是新增元素效果；四个伤害技能先行与否 |
| 六槽映射 | 技能格无装备槽字段，装备有十个有效槽 | 建议主手/副手/头/胸/手/腿；顺序待定，遗物是否参与 |
| 学派参考值 | 有词条实例，尚无判定器 | 同档参考值来源、固定词条档位、多条件/X词条资格、元素平分顺序 |
| 附魔机制 | 当前火焰表现、Burning状态与熔岩跳伤分开 | 各元素直伤/DOT/其他机制；基础与附魔等级关系 |
| 时间与随机 | 武器区间有采样，技能无区间 | AoE按施放还是按目标采样；换装对在途投射物/DOT的影响 |
| 多段/DOT | 当前脉冲重复完整Damage；熔岩字段按秒 | 每段或整招系数、总量分摊、尾跳、刷新/叠加规则 |
| 防御与特殊倍率 | 当前两段减伤，类型减伤封顶30% | 新KD/KR数值/曲线、基础抗性来源、S的具体来源 |

## 实施顺序与复用

1. 武器规则配置与纯计算：复用 WeaponProfile、DerivedStats 明细和发布事务；先确定参数契约，再接入双手与门槛。
2. 单件学派解析与六栏映射：复用装备实例词条；不再次应用词条 GE。
3. 技能等级分量：复用 ExplicitChannels；构造基础与附魔分量，保持统一 Apply 入口。
4. 新防御：复用属性捕获、A/X、统一暴击和 IncomingDamage；移除新模式中的旧两段公式。
5. DOT/多段及表现：同一解析结果驱动伤害与特效，明确时间快照与量纲。
6. 迁移现役资产、Automation、PIE；每一步独立记录实际验证。

## 固定验收向量

- 190钝击/30光耀，P物2/P魔3，H1，无副手：AD380/AP90。
- 挥砍固定基础90、AD系数0.8：394。
- 火焰固定基础35、AP系数0.6：89；火伤A+30%后115.7。
- 最终减伤倍率挥砍0.5、火焰0.75：197+86.775=283.775。
- AD+100只令挥砍+80；AP0保留火焰35；移除附魔只移除火焰。
- 额外防御反例：KD=KR=100、防御100、抗性100，新R=1/3，旧R=0.35，防止只验证结果百分比而遗漏公式迁移。

## 本轮状态

已重新读取 AGENTS.md、检查工作区状态并复核武器派生与技能字段。以上为实施记录和设计问题清单；未实现新运行时逻辑，未修改资产，未构建或运行Automation/PIE。

## 2026-11-22 第一阶段：可配置规则与槽位契约

用户确认先实现框架，正式曲线/数值后定；1主手、2副手、3头、4胸、5手、6腿，遗物只提供词条。护盾/战意保留原功能，四个伤害技能先接入。门槛H采用最不足属性比例：min(1, 各非零门槛的当前属性/要求属性)。

新增 UUmbraWeaponScalingRules DataAsset：显式等级系数表、四属性收益曲线、PhysicalK/MagicalK。None固定零贡献；缺失正在使用的等级/曲线、非正K、非法输入返回失败并清空输出。默认K=0表示尚未设计，不能用于战斗。测试中使用的系数和线性曲线仅为验收夹具，不是正式配置。

FUmbraSkillSlot::ResolveEquipmentSlot按InputTag解析六槽，不跟随技能Definition身份；第七等原型输入没有映射。该接口尚未被伤害入口消费，不能标记学派已接入。

本步仅新增规则计算框架，尚未替换DerivedStats、汇总副手或迁移任何资产；未实现技能等级曲线/学派/DOT。新增Umbra.Attributes.MultiplicativeWeaponRules测试覆盖缺失配置拒绝、P物2/P魔3、380/90投影、最弱门槛比例与槽位解析。

验证：文本diff检查通过。通过LauncherInstalled.dat确认UE5.8.2安装位置；完整Build.bat启动后被Live Coding锁拒绝，尚未执行编译成功验证、Automation或PIE。新增反射类型须保存关闭编辑器后完整构建；不绕过锁。

## 2026-11-22 装备面板接入

确认：空手继续使用可配置UnarmedProfile，作为主手贡献；学派第一版只允许无条件单元素普通A增伤参与，条件/X仅按原词条生效。

新武器Damage.bUseMultiplicativeScaling显式启用；ScalingRules为唯一倍率规则来源，CombatGrades按力/敏/智/信排列。旧Tooltip等级覆盖不自动迁移为战斗等级；新模式拒绝非空旧通道Scaling，防止混合两套公式。旧资产默认false，仍使用旧规则。

装备Refresh读取既有排除本件装备GE的门槛属性，计算统一H；补正读取最终GAS主属性。主手按基础区间×对应侧P×H计算，副手再乘Equipment.OffhandWeaponContribution。该全局配置默认-1表示未定，需显式设置非负值后才能装备允许副手的新模式武器。AllowedSlots仍决定可装备位置，未定义双手武器占槽新规则。无Weapon的盾牌不贡献点伤；卸下/替换副手清除旧贡献。

DerivedStats保留MainHandChannels/OffhandChannels，并将同类型合并为Channels，AD/AP沿用一次GAS发布与HUD读取链。WeaponChannels兼容路径读取合并后的区间；本步没有设计双手独立随机采样，不能将其当作最终多手普攻设计。

尚未启用现役资产、实现学派解析或技能等级曲线。此阶段不修改已有技能本体、护盾或战意。

## 学派查询第一版（2026-11-22）

用户确认：固定词条暂不参与；随机词条按同档参考值比较；平分按火焰/雷电/寒冷/光耀/毒素/暗影；本体与附魔之后共用AbilitySpec.Level，当前授予保持1。

新增SchoolRules.References；匹配实例持久化的AffixTierId和SelectedTier，并区分元素、增伤/抗性。ReferenceValue使用原生单位（A为比例，抗性为点数），没有自动默认值或按装备稀有度推断。重复键/缺失/非法参考计入UnresolvedCandidates。存在合格增伤但无法评分时不会错误降级为抗性学派；该件可能暂时无学派。

只读取实例RolledAffixes，无需Weapon基础点伤。无条件单元素A为第一优先，同元素取最大归一化分数；没有合格增伤时再考虑元素抗性。条件增伤、X、物理类型、全类型和固定词条不参与。此查询不创建GE，因此不会重复应用原词条。

Equipment.ReadSchool(Slot)每次查询当前快照；空槽、未配置规则、无有效快照或遗物槽返回无学派。尚未将查询结果接入技能分量和特效，不能称六技附魔已经生效。技能施放时取值时机与基础类型另待用户确定。

面板扣血集成新增断言已运行通过：AD380/AP90 → 显式挥砍394，增加显式火焰89后合计483，实际GAS生命1000→606/517；报告Saved/DamageMigration/Settlement/index.json。此测试主动构造显式分量，不证明现役资产已配置附魔。

旧资产入口PIE：初次NullRHI因缺少投影视口失败（cursor positioned）；离屏渲染重跑通过17项检查，包括斩切波真实命中、自动连发、切回近战及Shift定向攻击，报告Saved/DamageMigration/PIE/pie.json，日志PIERendered.log。未验证新模式资产视觉、学派特效、听感、多人及打包。

### 本阶段最终验证与下阶段确认

最终UE5.8.2 UmbraEditor Win64 Development构建通过；包含SchoolSelection的Attributes/Equipment/Damage自动化13/13 Success，0测试警告、0失败，Saved/DamageMigration/School/index.json。文本diff检查通过。构建仍有既有弃用/非首选MSVC警告；不能称全部日志无警告。

用户确认下一步四种基础类型：斩切波挥砍、剑刃风暴挥砍、跃击钝击、复苏落地钝击，现有熔岩DOT独立保留；技能与附魔共用AbilitySpec.Level（当前1级）。学派在每次施放时确定，途中换装不改变本次技能。以上为已确认待实施的技能接线契约，不代表当前技能已消费SchoolRules。每目标/每命中随机采样粒度和多段系数量纲待确认。

## 2026-11-22 技能分量接入（本轮验证中）

用户确认：每目标每次命中独立采样，本体/附魔分别掷值；同次命中共享一次暴击；全部曲线与系数按每段命中配置。第一版只做元素直伤，DOT后续设计，既有复苏熔岩独立保留。

Definition.bUseLevelDamage默认false；开启时BaseHitDamage及EnchantmentDamage[元素]以FScalableFloat配置Minimum/Maximum/PowerCoefficient。默认基础值-1表示未定，不能自动当零伤害启用。FScalableFloat的CurveTable行按AbilitySpec.Level求值，未绑定表时使用明确填写的Value；不提供正式曲线或数值。基础项只读AD，附魔只读AP。基础类型由执行机制决定：Projectile/SwordStorm等斩切为挥砍，LeapSlam/StoneRecovery为钝击；Guard/BattleFocus禁止开启。

服务端ActivateAbility在扣费前读取AbilitySpec输入标签→六槽→当前单件学派；将等级、上下限、系数、元素及可选命中Niagara复制到CastDamage。若已选择学派却缺少该元素公式，拒绝本次激活，不静默吞掉附魔。空槽/无学派仍捕获基础分量。所有旧定义保持原Damage路径。

DamagePulse/投射物/环绕剑/岩石分阶段命中携带该值快照；后续换装备不改变本次学派、等级和基础参数，下一次施放重新解析。AD/AP与普通增伤仍按原GAS命中时捕获，不在本步骤改成面板快照。

UmbraDamage.Apply每次请求独立采样两个基础项，替换为ExplicitChannels并启用A/X桶，不追加武器通道。Rules及bCanCritical沿用Definition.Damage.Typed；全分量仍在同一Spec中共享暴击并汇总一次扣血。新模式缺失CastDamage的技能请求拒绝；熔岩使用显式bIndependentPeriodicDamage标记、ExplicitChannels且禁止暴击，不被新直伤公式覆盖。

新增EnchantmentDamage[元素].HitEffect为可选命中Niagara，通过与伤害相同的施放快照选取，在产生生命/护盾损失后由ASC多播。未配置资源不阻止伤害。现有飞行、环绕剑火焰、轨迹等旧表现不自动改色/替换，不能称已完成整套元素视觉迁移；正式资产尚未启用新模式。

### 本轮最终验证

UE5.8.2 UmbraEditor Win64 Development最终构建通过；Skills/Attributes/Equipment/Damage共23/23 Success、0测试警告、0失败，Saved/DamageMigration/Skills/index.json。构建保留非首选MSVC和既有弃用警告。

四个新模式入口的最小离屏渲染PIE均通过：斩切波（SkillWavePIE，17项输入/模式检查）、环绕剑（SkillOrbitPIE，stationary一例）、跃击（SkillLeapPIE，crater_center一例）、复苏（SkillRecoveryPIE，full一例）。复用现有smoke脚本生成Saved副本，临时开启bUseLevelDamage并设置固定Base90/AD系数.8；不调用资产保存。正式数值未改变。日志确认玩家AD10/AP0下，斩切波/环绕剑为挥砍98、跃击/复苏落地为钝击98；复苏独立熔岩仍为火焰每跳6。验证副本、JSON和日志均位于Saved/DamageMigration。

附魔组合、独立随机序列、换装旧/新快照、技能等级2曲线、AP0、AD+100、一次暴击/扣血通过C++集成测试验证。PIE仅验证四个技能基础直伤的最小命中入口和复苏独立DOT，未验证六元素真实装备配置/特效资源、所有多段几何、网络、多端或打包。HitEffect在BaseHitDamage中不使用，基础技能视觉仍沿用Definition已有表现字段；仅EnchantmentDamage条目中的HitEffect被新逻辑消费。

## 2026-11-22 通用防御与类型抗性合并（替代此前防御设计）

用户最新确认：Q=max(0,护甲或魔抗+该类型当前抗性评分)，R=KR/(KR+Q)。物理前三类读取护甲，其余六类读取魔抗；当前类型抗性直接来自现有GAS属性，包含基础值与装备加成。抗性为0时通用防御仍减伤。此规则取代最初的抗性乘防御放大公式，也取代运行时代码中的两段乘算和30%类型上限。

UmbraTypedDamageExecution对WeaponChannels及ExplicitChannels统一只乘一次R，不再提供旧两段模式开关；A/X/C/V与一次命中汇总保持原链路。未分类型的Legacy GE入口尚未迁移，仍使用其原有通用防御公式，不能称全项目所有入口均已迁移。

配置沿用UUmbraDamageRules.DefenseK（编辑器显示KR，序列化名称保留），可选DefenseKByLevel按防守方Equipment.CharacterLevel求值并覆盖标量；攻击配置Typed.Rules优先，空指针使用Rules CDO。KR必须有限且>0，非法值在提交GE前拒绝。现有默认100仅作过渡/测试值，不代表正式平衡。移除旧TypeResistanceK/MaxTypeReduction字段及Spec负载；历史资产中的这些旧设置不再生效，不修改二进制资产。角色基础抗性值未调整；已有GAS属性非负约束保持不变，执行器仍在求和后执行max(0,Q)。

新增Umbra.Damage.CombinedDefense集成用例通过UmbraDamage.Apply真实扣血，目标无盾，关闭暴击且无其他增伤/易伤：KR100，护甲100，挥砍抗性20基础+30活动GE加成，穿刺0，魔抗/火抗0。预期100挥砍扣40、100穿刺扣50、100火焰扣100；混合命中合计190且一次生命事件。另验卸除加成、魔抗独立减伤、高抗性无旧上限、非法KR拒绝。Umbra.Damage.TypedChannels既有断言更新为新公式。

验证状态：正在进行完整构建与自动化，以下最终验证记录为准。

### 合并防御最终验证
UE5.8.2 UmbraEditor Win64 Development完整构建通过。Skills/Attributes/Equipment/Damage自动化24/24 Success、0测试警告、0失败，报告Saved/DamageMigration/CombinedDefense/index.json。CombinedDefense日志实际生命差值：挥砍40、穿刺50、火焰100，混合190且一次事件；移除抗性GE后45.454529（理论45.454545，float生命相减误差），魔抗单独减伤50，高抗性无旧上限20。执行器以double计算后汇总为float IncomingDamage，生命保持float，无整数化扣血；飘字沿用UI格式化，与真实扣血分开。
构建保留非首选MSVC与既有弃用警告；无声音模式不验证听感。未测试多人或打包，未保存任何正式曲线/数值资产。

最小离屏渲染PIE通过17项斩切波/近战切换/自动连发/Shift定向检查，Saved/DamageMigration/CombinedDefensePIE/pie.json；日志确认临时新技能90+.8AD=98，Q0/R1，真实生命10000→9902；近战WeaponChannels钝击10也走新R。PIE使用Saved脚本副本，只改内存中的技能配置，未保存资产。40/50/100专用验收来自上述C++ GAS自动化，不冒充PIE三类型用例。完整四技能PIE、六元素视觉、多人和打包本轮未重跑。文本diff检查通过。

## 2026-11-22 持续附魔框架（本阶段验证中）

用户确认：同一施法者、同一技能定义、同一目标的新DOT覆盖旧DOT，不补发旧剩余伤害；附加时独立掷一次整份基础值并固定AP；首次在一个间隔后跳伤，结束不足一个间隔按比例补齐尾跳。命中实际扣生命或护盾即可附加，零损失不附加；目标死亡/离场停止，施法者死亡但对象与原Avatar仍存在则继续。

配置：EnchantmentDamage[元素].Delivery选择Direct或Periodic；默认为Direct。Periodic沿用Minimum/Maximum/PowerCoefficient作为整份DOT的基础与AP系数，新增Duration/Interval（秒）使用同一AbilitySpec.Level解析；时长/间隔默认0表示未定，Periodic未配置时施放失败，不自动补正式数值。物理本体不允许Periodic。技术保护：单份Duration/Interval不得超过10000，避免无界补跳，不是平衡参数。时长小于间隔时在结束时结算整份尾跳。

施放快照保存元素、公式、时长、间隔及PeriodicAudio；每目标命中时采样整份底数Roll+AP系数×当前AP。物理本体即时进入统一Apply，只有造成生命/护盾损失且目标存活才创建/覆盖DOT。Periodic分量不再加入该次直伤。目标ASC所属Actor上的UmbraPeriodicEnchantmentComponent仅服务端调度Timer，不复制计时Actor；按(来源ASC,技能Definition,目标ASC)匹配覆盖，即使同技能换栏/换元素也覆盖。不同技能/来源独立存在。

每跳底数=整份固定底数×本跳覆盖时间/总时长，使用ExplicitChannels及A/X桶，AD/AP系数置0，禁止暴击；A/X/易伤/防御读取跳伤时当前值。仍经过统一IncomingDamage/护盾/生命结算，不因跳伤递归附加新DOT，不刷新旧Burning状态。现有State.Burning及复苏熔岩保留独立语义；本框架不自动提供六元素持续状态特效/驱散/抗性免疫等未设计系统。

跳伤音效通过EnchantmentDamage[元素].PeriodicAudio配置实际表现，独立于技能本体声音；同份DOT使用施放快照。HitEffect仍为本次附加命中的可选特效，不当作整段持续特效。正式元素资源未迁移。目标死亡有即时生命委托清理，目标/来源销毁或Avatar替换在下一次调度时停止，避免旧DOT伤害复活后新角色；施法者生命0本身不停止。结算回调发生覆盖时旧计时ID不会继续调度。迟帧按已有时间边界补跳，尾跳只结算一次。

自动化入口Umbra.Skills.PeriodicEnchantment：验证1点本体+100整份DOT在2.5秒/1秒下为40/40/20；AP变化、覆盖新AP、护盾命中、零损失、来源死亡、目标死亡、不同来源/技能、动态魔抗、延迟补跳、短时长、无效配置。LevelDamageSnapshot增加学校→Periodic捕获与未配置时拒绝断言。EditorTools新增ConfigurePeriodicEnchantmentTest为PIE专用临时夹具，无保存调用，不是正式配装入口。

### 持续附魔自动化验证
UE5.8.2完整构建通过；Skills/Attributes/Equipment/Damage及Audio.DamageRouting共26/26 Success、0测试警告、0失败，Saved/DamageMigration/Periodic/index.json。自动化验证上述40/40/20、覆盖总量、固定AP、当前防御、护盾/零损失、来源死亡、目标立即死亡再复活、技能/来源隔离、短时长尾跳及迟帧补跳。最初测试夹具重复InitializeComponent触发断言，已改为检查HasBeenInitialized；迟帧测试先激活UE待处理Timer，并临时提高测试WorldSettings.MaxUndilatedFrameTime以实际推进3秒游戏时间，恢复后全部通过。正式世界配置未修改。初次构建受Live Coding锁阻止，用户保存关闭后完成构建；仍有既有MSVC非首选/弃用警告。
复现：关闭编辑器完整构建后，在Automation执行Umbra.Skills.PeriodicEnchantment与Umbra.Skills.LevelDamageSnapshot；PIE脚本Scripts/smoke_periodic_enchantment.py通过EditorTools临时配置装备学派、AP100与直伤1/DOT100。命令行使用UnrealEditor-Cmd.exe项目路径 /Game/Maps/L_Prototype -unattended -RenderOffscreen -nosound -ExecutePythonScript=<脚本绝对路径>。结果在Saved/DamageMigration/PeriodicPIE。不要调用保存资产。多人、六元素持续视觉/听感、驱散和打包不属于本次已验证范围。

持续附魔最小PIE最终通过：Scripts/smoke_periodic_enchantment.py从真实主手随机火抗词条→学派→斩切波施放快照→命中附加→Timer火焰跳伤→GAS生命结算，共19项检查。Saved/DamageMigration/PeriodicPIE/pie.json记录首组实际生命差值[1,40,40,20]，日志PeriodicPIE.log确认每跳AP系数为0、无暴击、Q0/R1；后续自动连发、近战切换、Shift定向也通过。整个测试不调用保存资产。覆盖与固定AP等边界由C++自动化验证，PIE仅覆盖斩切波一个元素实例，未冒充四技能/六元素/多人完整验收。Timer按游戏时间运行，受暂停、时间缩放及世界最大单帧时间限制；到期结算精度为游戏帧级，迟帧补跳只针对实际已推进的游戏时间。

## 2026-11-23 端到端固定输入与六槽验收

新增Umbra.Damage.DesignAcceptance，仅增加测试，不改变运行时规则或正式资产。测试武器原始190钝击/30光耀，经临时P物2/P魔3/H1实际装备发布AD380/AP90；配置基础90+0.8AD、附魔35+0.6AP，保留原武器类型明细但输出仅挥砍/火焰。先用随机火抗词条确定学派，再替换为随机火伤A+30%的学派词条，确认选择器没有重复应用词条GE。

| 验收项 | 设计预期 | 实际GAS生命差值 |
| --- | ---: | ---: |
| 无附魔 | 394 | 394.000000 |
| 附魔基础89 | 483 | 483.000000 |
| 火伤A+30% | 509.7 | 509.700012 |
| 挥砍单独、防御保留0.5 | 197 | 197.000000 |
| 火焰单独、防御保留0.75 | 86.775 | 86.775024 |
| 两分量合并 | 283.775 | 283.775024 |
| AD增加100 | 563 | 563.000000 |
| AP归零 | 429（挥砍394+火焰35） | 429.000000 |
| 移除附魔后的新施放 | 394 | 394.000000 |

目标无盾、无暴击/易伤，防御用新合并公式：KR100，护甲100、挥砍抗性0；魔抗0、火抗100/3。每次混合命中仅一次Health变化。百分位误差来自float属性与生命相减，无整数化扣血；不以飘字显示代替结算。HUD数据源（GAS及DerivedSnapshot）一致，本轮没有人工HUD视觉验收。AP/AD变体去除火伤词条与目标防御，只改变相应面板输入。

另构造六槽分别为火/雷/冷/光/毒/暗，四个伤害Execution分别放到六个Input下调用实际Capture，共24组确认学派跟随输入栏、命中特效指针与伤害元素共用同一选择。此测试覆盖Capture边界，不能等同于24次实际Ability激活/网络换栏或Niagara视觉验收。代码复核：SweepAbility.ActivateAbility从AbilitySpec动态输入标签取槽；Projectile/OrbitSword/RockSmashImpact及DamagePulse均传递同一CastDamage到统一Apply，现有复苏熔岩另行传递音效快照。

本轮UE5.8.2 UmbraEditor Win64 Development构建通过；Skills/Damage/Attributes/Equipment自动化26/26 Success、0测试警告、0失败，Saved/DamageMigration/Acceptance/index.json，构建日志AcceptanceBuild.log。构建保留既有非首选MSVC与弃用警告。与上一阶段总数相同是因为本轮新增DesignAcceptance但未再选择Audio.DamageRouting。仅测试/文档改动，本轮不重复PIE；此前PIE、多人、打包与资产启用状态不能冒充本轮结果。

## 2026-11-23 学派来源修订与 UI

本节替代上文学派来源的旧约定：武器由基础元素点伤选择，比较范围均值（单值视为同上下限），不比较物理类型；最高者胜，平分仍按火/雷/冷/光/毒/暗。纯物理武器不回退读取随机词条。非武器从实例随机四词条先普通无条件单元素 A、后元素抗性判断，按同档参考值归一化，固定词条和遗物保持排除。当前 FireA 从 BasicAttack 改为 Any，符合用户“元素增伤服务全部伤害来源 A 区”的确认；已生成实例保留原快照，不进行隐式重掷或迁移。

玩家 Blueprint 绑定 DA_SchoolRules_Prototype，当前从真实 FireA 候选最大值 0.3 生成 6 条 T1/候选索引参考；没有凭空生成其他元素数值。武器学派不依赖这些参考行。UI 和技能均读取同一 Resolve/ReadSchool：技能图标染色、职业边框不变；物品顶部显示同色学派名称。展示细节和配置源见 [SkillHUDLayout](SkillHUDLayout.md)。本轮不添加技能 VFX 资源或改变各元素的直伤/DOT机制。
