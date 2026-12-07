# 元素反应实现检查 — 2026-11-30

后续用户已明确冰冻易伤、冰火解除后眩晕 1 秒和技能系数驱动的状态 DOT；当前实现与审核进度见 [元素状态修订](ElementalStatusRevision.md)。下文保留此次修订前的审查基线，不再代表最新的冰火共存与直伤状态无 DOT 行为。毒火双向爆炸的细则仍待定。

本次检查以当前工作区源码与四种敌人 BP 的编辑器读回为准，不把历史文档测试结论当作当前验证。正式燃烧接入独立实施；以下规则优化建议尚未改变战斗规则。

## 当前实现

1. `UmbraDamage::Apply` 生成权威 GAS 伤害请求，标记直接命中、周期元素和 Reaction 来源。`UUmbraAttributeSet::PostGameplayEffectExecute` 在结算前记录目标是否已中毒，再依次结算护盾、统一 Toughness 层和生命。旧文档的“魔法耐受”已不准确：当前状态门控检查统一 Toughness。
2. `ReceiveSettledHit` 只处理存活、耐受为空的直接命中。读取已结算 Fire/Cold/Poison 通道，或首次命中携带的周期附魔元素快照。冰冻、燃烧和中毒是三个独立 GAS GE：按目标聚合、最多一层、刷新各自时间，可共存；四种敌人当前默认均为 3 秒。
3. 燃烧/中毒 GE 本身不额外造成 DOT。周期伤害由既有 `UmbraPeriodicEnchantmentComponent` 按施法快照执行，避免第二套重复伤害。因此看到燃烧状态不等于该次命中一定携带持续火伤。
4. 目前唯一显式组合反应是先毒后直接火。要求命中前有可消费的中毒 GE、火通道正值、实际生命溢出大于零、结算后耐受为零且目标仍活着。消费中毒 GE 和全部现有 Poison 周期载荷后产生爆炸。先火后毒、首次混合火毒、周期火、反伤、全盾、零伤、致死触发命中不引爆。
5. 爆炸是独立 Reaction 请求：35 基础 Fire、220 cm 三维 actor-center 范围、中心也受伤、每个活敌人一次；受目标魔抗/火抗/护盾/耐受影响。无武器/AP/暴击/伤害桶缩放，不重新附状态、不幸运、不反伤、不再次引爆。中心每帧最多一次，最小间隔 0.15 秒。四种敌人 BP 读回均为这组数值，未修改。
6. 同帧锁在移除中毒前设置，受害者集合在伤害回调前快照，避免重入二次消费。已有自动化覆盖两来源重入、半径边界、周期毒消费、无连锁。冰火融化、雷电传导、油/水/毒地表反应未实现。

## 优化优先级

### 优先修正结算归属风险（工程，不改变设计）

`UmbraDamage::Apply` 在调用 GAS 前后用目标 Health+Shield 差值计算 `SettledLoss`；毒火反应是在这个同步调用内部发生的，中心爆炸伤害也可能落入外层差值。外层幸运命中的 EventMagnitude 因而可能混入二次反应伤害。Reaction 自身禁止幸运命中并不能消除外层计量混入。

这是静态代码检查发现的风险，尚未增加专门的幸运事件幅度回归来运行证明。本次没有仓促修改共享伤害结算路径。建议先补“5 点直接火 + 35 点反应”的明确用例（零防御、保证幸运触发），要求生命总损失 40，而原直接命中事件幅度仍为 5；之后让每次请求拿到自身权威结算结果，而非用前后总生命差倒推。保留重入安全、护盾、浮点精度和施法快照约束。

### 明确状态与 DOT 的时间关系（需规则决定）

状态使用敌人 BP 的 3 秒，周期载荷使用技能快照的独立 Duration/Interval；两者可能不一致，出现图标消失而周期仍在跳，或有图标但没有周期伤害。当前符合“不增加第二套 DOT”的初始约定。建议区分“元素附着/可反应状态”和“持续伤害载荷”，在配置审计中同时显示两个时长；若希望视觉严格覆盖 DOT 时段，应明确多来源刷新与到期策略后统一时钟，不能直接增加新 DOT。

### 先明确读图和触发顺序，再增加反应（需规则决定）

- 保留原有先毒后火顺序、防递归和一次消费，优先验证玩家能理解“毒消失→爆发”的因果。
- 致死火击不引爆是当前明确约定，不是漏判；若希望清小怪也可连招，应单独审核“致死允许爆炸”及击杀归属。
- 冰冻与燃烧可同时存在，当前不是融化系统。是否互相消耗需先决定，不应悄悄加入倍率。
- 35 点固定伤害适合原型，但随装备成长可能变弱。未来若增加等级/技能缩放，使用施法快照；不要读取触发时当前装备，也不要顺带开启暴击或所有伤害桶。

### 扩展前的性能与目标选择

- 当前每次爆炸遍历全世界 `AUmbraEnemyCharacter`，复杂度随敌人数增加。先测群怪反应耗时，再改为维护敌人注册表/空间候选；精确距离过滤仍保留 actor-center 220 cm 语义，去重一次。不能直接用胶囊重叠替换，改变边界规则。
- 当前只按敌人类收集，没有阵营过滤和视线遮挡。这是玩家对敌人的原型，不宜直接复用于敌方技能。扩展前加入显式目标过滤策略；遮挡与否是设计决定。
- 目前只有一种反应，暂不引入大型通用反应框架。新增第二种时再集中配置触发元素、前置状态、消费、半径和伤害规则，C++ 保留结算顺序与重入保护。

## 本次验证与边界

现有 Combat 自动化首次运行 7 项：6 项通过，其中 ElementalStatuses、PoisonFireReaction、PoisonFireLifecycle 均通过；Maintenance 的普攻扣血/计数断言失败。检查发现它使用当前带 Toughness 层的真实敌人 BP，却未清空层值，其测试目标是生命命中排程而非防御。仅修正测试 fixture 将 Toughness 设零，保持实际玩法不变。完整构建通过（`Saved/EnemyFreeFireReview/BuildBindingTests.log`），随后重跑 `Umbra.Combat` **7/7 通过**（`CombatTestsFinal.log`）：ElementalStatuses、EnemyDefenses、EnemyPoise、Maintenance、PlayerDeath、PoisonFireLifecycle、PoisonFireReaction。

正式燃烧的无截图 PIE 回归入口为 `Scripts/smoke_burning_bindings.py`，四种敌人均通过，结果见 `Saved/EnemyFreeFireReview/binding_smoke.json`。覆盖护盾门控、五个骨骼附件、刷新不重复、延长时长、到期、重新施加、毒火反应、死亡和销毁清理。网络延迟、多敌人 GPU 性能、完整移动/倒地观感尚未验证，不能由静态配置或单机组件计数证明。上述幸运事件幅度风险没有专门运行验证。


## 2026-12-01 爆炸音效叠加试听（已选①，待接入）

用户选定 Medium Explosion（JuveriSetila / freesound_community，Pixabay 40472）叠加 Big Fire Blast Whoosh Sound Effect（biww，Pixabay 561961）。已通过网页正常下载保留原MP3；来源、许可、SHA256和混音参数见 [PoisonFireAudioPreview.json](PoisonFireAudioPreview.json)。

`Scripts/mix_poison_fire_audio_preview.py` 生成两版完整长度试听：01_Balanced 的气浪相对校准后的爆炸峰值为-4dB，02_ExplosionForward为-8dB；均同步文件起点，不裁剪、不变调、不EQ、不压缩。24kHz爆炸原音经窗化sinc重采样到44.1kHz，保持双声道；最终统一常数增益至-3dBFS采样峰值，输出PCM16 WAV，约2.403秒。

验证：原音解码、有限数值、输出回读/采样率/通道/量化误差检查通过，无采样峰值削波；用户已选择01_Balanced。尚未Unreal导入或音画同步PIE。文件位于Saved/PoisonFireAudioPreview。当前仅音效预览，不修改正式音效库、特效和爆炸战斗规则。

### 原始爆炸特效候选预览

`Scripts/preview_poison_fire_candidates.py` 在临时PIE中逐个预热20秒、重启、约0.333秒截图，每候选一次，无资产或地图保存。首轮存在编译干扰和错误视口截图，已由第二轮HighResShot结果覆盖。证据在 `Saved/PoisonFireCandidates`。

- A：ProjectileHitVFX/NS/NS_HIt_Explosion，原始尺度下当前帧紧凑；8秒时组件已不活动。
- B：__AoeVFX/NS/NS_AOE_BlazeBlast，当前帧为大范围卷曲火焰；原始配置含延迟爆发和余焰，8秒时仍活动。
- C：Fire_EXP_Vol01_Free/Niagara/EXP/NS_Sub_EXP_Mid_002_02，当前帧为紧凑亮焰与碎屑；8秒时仍活动。

这三帧不是峰值或完整动态验证；组件活动也不能直接证明仍有可见粒子或无限循环。A/B暴露AudioON/AudioOn且启用，虽未发现AudioRenderer，也不能据此判断没有音频模块。预览以-nosound运行，接入时需关闭源音效并核实只播放所选混音。原始三个uasset前后SHA256一致。尚未进行正式绑定、爆炸伤害/双向反应或音画同步验证。用户审核后再确定尺度、持续时间及生命周期处理。

### Large 原始资源补充审核

用户要求查看同包大型爆炸。`Scripts/preview_large_explosion.py` 复用上述预览，使用 `NS_Sub_EXP_Large_001_01` 原始参数（EXP_Size=400，组件缩放1），预热后约0.667秒截取一帧，证据 `Saved/LargeExplosionReview/Large_Original.png`。实际画面火焰仍主要围绕敌人下半身，不能仅因Large命名就认定满足用户的大爆炸要求。8秒组件仍活动；未验证完整动态、音效同步或战斗绑定。测试已结束退出，不保存地图或资产；后续放大方案仍待用户审核。

### 敌人中心两倍爆炸预览
用户要求移至敌人中心并放大。Scripts/preview_large_explosion_center.py 以胶囊体中心（本次0,0,110）生成Large，临时覆盖User.EXP_Size为800（原400），保持材质、颜色、碎屑和火星参数。Saved/LargeExplosionCenterReview记录约0.667秒的一张PIE截图与参数，测试已退出。8秒组件仍活动，尚未完成生命周期收尾验证；未正式绑定、未改伤害或音频。此版待视觉审核。


### 已审核大型爆炸正式绑定（2026-12-01）
用户通过中心两倍预览。四个正式骑士/骷髅Normal/Elite BP已通过编辑器保存：清空PoisonFirePresentationClass以取消旧卡片特效，PoisonFireEffect使用原始NS_Sub_EXP_Large_001_01；PoisonFireEffectParameters中User.EXP_Size=800，PoisonFireEffectScale=(1,1,1)，PoisonFireEffectLifetime=2秒。运行时使用反应发生瞬间的敌人Actor/胶囊体中心。参数在Activate前应用，独立于伤害半径；世界计时器用弱引用清理组件，不依赖敌人生存。原材质和源Niagara资产未修改。系统默认参数→BP浮点参数覆盖→激活；旧PresentationClass仍优先，必须保持为空才能使用Niagara路径。
完整UmbraEditor Win64 Development构建通过。Scripts/configure_poison_fire_large.py保存配置并执行无截图PIE，四种敌人全部通过技能毒→火命中、单个中心Niagara、2秒后销毁验证。首次失败由旧测试工具以未附魔普攻发送命中导致，修正ApplyElementalStatusTestHit为Skill后重跑通过，未修改正式普攻门控。证据Saved/PoisonFireBinding/result.json及PoisonFireBinding.log。
此轮只接入已审核外观并验证生成/清理；音效①尚未导入绑定，火→毒反向触发尚未实现，伤害35/半径220/间隔0.15保持原状。未验证多人复制、密集引爆性能、完整动态尾焰或音画同步。


## 2026-12-02 双向反应与已选音效
用户确认：技能（或合格战意附魔普攻）火伤打中毒、毒伤打燃烧均引爆；中心同时移除燃烧/中毒GE及Fire/Poison周期载荷；触发这一击不再施加任何新状态或追加周期载荷。ReceiveSettledHit成功反应即返回，UmbraDamage使用反应序号变化阻止三个周期附加入口。只消费命中前存在的真实GE，不接受调试松散标签或同一混合命中新加的状态。保留正生命伤害、Toughness门控、防递归、同帧锁、0.15秒间隔及现有冰火解除优先级。致死触发击仍不引爆；不增加眩晕、击退或连锁。35点固定Fire/220厘米actor-center范围保持原配置。
中心Multicast同时向UmbraAudioSubsystem派发PoisonFireExplosion（枚举追加，不重排已有值）。DA_Audio_Default新增独立Combat空间音效行：SW_PoisonFireBalanced，音量1、音调1、概率1、发声源冷却0.05秒、全局冷却0，复用ATT_DamageImpact与默认并发限制。范围内每个受击目标的爆炸Impact通过请求/Spec显式抑制；Hurt/Death/Kill不受影响，触发技能本身仍保留其命中音。来源、原始哈希、解码方式和资产路径见PoisonFireAudioPreview.json，导入脚本configure_poison_fire_audio.py。
构建通过。PoisonFireReaction、PoisonFireLifecycle、ElementalStatuses通过；新增覆盖反向引爆、双DOT取消、触发击不重建状态，以及多目标仅一个中心音效派发且无逐目标MagicBurst。StatusDamageAndThermalRemoval最初因测试目标重叠导致生成失败而崩溃；修正为独立间距后，与Audio.DamageRouting、Audio.DamageSettlement一起重跑3/3通过（Saved/PoisonFireRegressionFinal.log）。广泛Combat回归中的EnemyDefenses仍失败：旧用例把未附魔普攻当成可附加冰冻；本轮保留该不相关用例并记录限制。不要将整组Combat报告为全通过。


最终无截图PIE：骑士/骷髅Normal/Elite各双方向，共8/8通过；每次生成一个中心Niagara、同时清空两种状态、2秒组件销毁。PoisonFireBidirectionalPIE.log记录8次提交反应和8次PoisonFireExplosion音效派发。证据Saved/PoisonFireBinding/result.json。测试已退出；未做多人网络、主观游戏内音量/音画同步验收或密集战斗性能测试。


## 2026-12-02 爆炸公式升级（取代固定35点）
已批准规则：爆炸基础值=0.5×（触发技能当前等级已解析的元素基础值+该次施法AP×元素AP系数），最终为Fire范围伤害，不暴击，不再乘技能等级。直接元素伤害复用该击已采样的基础值，剔除AD项；周期技能使用整段总量而非单跳；战意普攻只取提供附魔的技能载荷，不混入武器通道基础值。零AP仍保留技能基础值。
配置：敌人Statuses.PoisonFireDamageMultiplier默认0.5，四种正式敌人由configure_poison_fire_large.py保存为0.5；旧PoisonFireDamage仅保留序列化兼容，不再显示为可调参数且不参与运行时。范围仍220厘米，间隔0.15秒。PoisonFireDamageRules非空时覆盖触发技能Rules，否则继承技能配置，最终由现有TypedDamage默认规则兜底。
UmbraDamage在同步GAS提交期间用作用域栈保存反应载荷，以Spec中的临时数值标识匹配（不能依赖可能被复制的Context地址）；重入命中有各自作用域。爆炸使用已捕获攻击方AP、等级、标签和增伤条目，对每个范围目标重新结算当前目标条件。Reaction使用Skill增伤分类，不继承BasicAttack专属增伤；开启既有A/X、易伤、魔抗/火抗、护盾结算，不取已结算伤害作为基础，不二次采样，不暴击/幸运/反伤/状态连锁。
箭矢沿用FUmbraDamageRequest攻击方快照；FUmbraSkillDamageSnapshot新增仅服务器使用的反应攻击方快照，由技能Capture填充并随延迟技能Actor按值复制，未更改原技能直接伤害公式。旧方向波入口也单独保存反应快照。未携带技能快照的即时显式技能请求，在提交时捕获；战意延迟普攻沿用其攻击请求快照。


公式验证：UmbraEditor Win64 Development完整构建成功，最终Saved/ReactionScalingAcceptance.log六项全部通过：ReactionScaling、PoisonFireReaction、PoisonFireLifecycle、StatusDamageAndThermalRemoval、Audio.DamageRouting、Audio.DamageSettlement。覆盖两个触发方向、40+AP100×0.8→60、零AP→20、等级解析值80+AP100×1.2→100、AP改为1000仍使用施法快照、周期整段120→60、战意武器额外500不混入爆炸、0.5倍技能增伤+2倍X+1.2易伤+100魔抗/50%火抗→54（含护盾结算）、范围外目标不受伤及状态/DOT/音效回归。新用例曾缺少DispatchBeginPlay，已修正；共享组件布局变更后旧用例编译产物存在计数读取异常，重新编译用例后原断言通过，未放宽断言。临时诊断日志已移除。


最终实机：Saved/ReactionScalingPIE.log与Saved/PoisonFireBinding/result.json记录四种骑士/骷髅配置各双向，共8/8通过；八次10点测试技能命中均计算出5点爆炸基础伤害，音效派发8次，中心状态清空且2秒组件清理通过。四种BP的倍率0.5已通过编辑器保存。无截图，测试已退出；未验证多人网络、所有技能在不同装备下的平衡或密集爆炸性能。此前广泛EnemyDefenses旧普攻附冰断言问题不在本轮六项验证内。


### 2026-12-02 连锁爆炸与水平击退：开发中，尚未验收
- 新增 `UmbraEnemyStatusChain.cpp`，生产默认 `bEnablePoisonFireChain=false`。每条链只预约每个带毒载体一次；每个爆点各自执行完整 Reaction 范围伤害，同一敌人可受多个爆点伤害。连锁延迟候选 0.12s。
- 使用现有击退控制/动画接口，候选水平速度 150cm/s、垂直速度 0；保留韧性、控制状态、冷却限制，不累加冲量。范围内实际扣血且存活的敌人才尝试击退。
- 已只读导出原版主体贴图与材质到 Saved/ExplosionChainReview。8x8贴图前24帧，RGB最大通道大于64的横向边缘距中心最大约0.38倍贴图宽；800尺寸对应304cm仅是候选，尚未核对Niagara实际SpriteSize和场景投影。当前代码比值默认0.5尚未校准，禁止直接启用生产绑定。
- 新增 `Umbra.Combat.PoisonFireChain` 测试，检查多跳、重叠独立伤害、一次引爆及半径随尺寸变化；尚未执行。该测试使用240cm的隔离拓扑，不代表最终视觉范围。
- 验证限制：本轮初次编译暴露缺少ASC定义和冗余ToSharedRef；另一项共享工作区任务修复并构建成功。加入新测试后的本轮构建未完成，UBA报 VirtualAlloc失败／分页文件太小。无本轮测试通过或PIE预览结论，未保存生产BP开启连锁。待系统内存可用后继续构建、测试及骑士/骷髅稀疏截图审核。

## 2026-12-02 爆炸短距击飞倒地临时审核
用户要求复用现有敌人动作系统。Scripts/preview_explosion_knockdown.py在未保存PIE中使用正式KnightNormal/SkeletonNormal及各自DA_*Recovery，通过现有CrowdControl.Launch预览水平150/垂直300 cm/s，左右两目标以爆炸中心向外运动，配已有Large爆炸800尺寸。未修改正式伤害、连锁、配置或控制门控。此预览直接调用控制接口，尚不是实际爆炸结算接入验证。
两者均经历Airborne→Landing→Downed→GettingUp→None，采样最大升高45.56厘米、水平位移93.32厘米，沿用倒地停留0.8秒。仅两张关键图Air.png/Down.png（Saved/ExplosionKnockdownReview），已检查；脚本首轮枚举名错误，修正后PIE通过并退出。尚待用户审核后正式绑定，未验证精英、墙边、护盾/韧性门控和连锁多次命中。


### 2026-12-02 已审核击倒动作正式接入

爆炸在真实 Reaction 伤害结算后，对实际损失生命且存活的敌人调用 ReceiveExplosionLaunch；普通爆炸与连锁节点共用同一控制入口。沿用现有 RecoveryProfile 的 Airborne → Landing → Downed → GettingUp → None，保持原动画资产。中心外目标按平面径向飞出；中心重合目标沿攻击者至爆点方向（再退回攻击者朝向）。不累加冲量，不重启已有腾空/倒地/起身。

参数来源：敌人 Status 组件 PoisonFirePushSpeed（现有水平速度150cm/s）、新增 PoisonFireLaunchSpeed（向上速度300cm/s）；BP覆盖C++默认，连锁创建时快照，随后由 RecoveryProfile.MaxLaunchSpeed 限幅。倒地时长沿用 RecoveryProfile.DownedDuration（审核版0.8s）。水平速度0仍作为关闭爆炸位移的兼容入口。没有改变伤害、范围、爆炸素材或音效配置。

普通受击的轻击退可被爆炸升级，爆炸不受该轻反应冷却阻挡；仍要求启用韧性反应且韧性归零，霸体/冰冻受保护。重复爆炸可造成原定伤害，但不刷新恢复动画。该接入不自动开启尚未验收的连锁功能开关。

本轮验证：UmbraEditor Win64 Development 完整构建成功。Scripts/smoke_explosion_knockdown.py 在真实 PIE/GAS 中完成普通爆炸与临时连锁分支各两种触发方向（毒→火、火→毒），共4例通过；骑士普通、骷髅普通、骑士精英作为中心/侧面受击者均完成完整恢复，骷髅精英作为范围外对照未受伤或控制。普通爆炸实测径向距离约92–108cm、最高离地约35–44cm；地形、帧率及触发前轻击退会影响测量。证据 Saved/ExplosionKnockdownBinding/pie.json、chain.json。临时连锁开关未保存；没有新截图或动画/VFX资产变更。

测试夹具首轮尝试修改仅默认值属性失败，已改为连锁测试启动前临时编辑BP默认值；第二轮生产用例通过后立即退出编辑器引发关闭异常，已改为等待PIE结束再退出，后续连锁用例正常退出。未验证多人复制、打包与密集连锁性能。

自动化结果：Saved/ExplosionKnockdownBinding/Automation/index.json 中 EnemyPoise、PoisonFireChain、PoisonFireLifecycle、PoisonFireReaction、ReactionScaling 均为 Success，5/5，无测试错误。EnemyPoise 有1条未配置 GameplayCueNotifyPaths 的既有警告，汇总为4个无警告成功+1个带警告成功。新增断言覆盖正韧性保护、轻击退升级腾空、已有倒地不被重复爆炸重置。日志含既有启动 Condition failed 等记录，不宣称全日志零警告。变更范围 diff 空白检查通过。
