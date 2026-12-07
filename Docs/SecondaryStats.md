# 次要属性与幸运一击

2026-11-23：实现原有10项未完成次要属性，并新增幸运一击几率；普通属性与增伤词缀既有规则保持不变。

## 运行规则

| 属性 | 单位/行为 |
|---|---|
| HealthRegen / ResourceRegen | 每秒固定点数；服务器ASC每0.25秒按实际游戏时间差通过Instant GE恢复，封顶最大值；死亡不恢复，不受治疗加成影响。ASC切换Avatar/清理时重置计时。 |
| AbilityHaste | 评分；施放时冷却=基础冷却/(1+急速/100)，之后换装不会改已开始的冷却；仍尊重既有umbra.Skills.IgnoreCooldowns调试开关。 |
| HealingBonus | 小数百分比；现有复苏两处主动治疗乘(1+加成)，自然恢复不乘。未来新主动治疗入口须使用ScaleActiveHealing。 |
| ShieldGeneration | 小数百分比；护盾技能新生成量乘(1+加成)，不修改已经生成的盾量。 |
| ShieldStrength | 小数百分比；实时消耗=吸收伤害/(1+强度)，生命只承受未吸收部分；对直伤和DOT均有效。 |
| DodgeChance | [0,1]；每目标每次直伤先判定一次，成功取消整次混合伤害。 |
| BlockChance / BlockReduction | [0,1]；未闪避后每次直伤判定一次，成功则全部分量乘(1-格挡减伤)。不要求盾牌或朝向。 |
| Thorn | 固定钝击点数；直伤实际损失生命或盾后返还一次；不暴击、不受A/X加成，经过对应护甲+钝击抗性；不闪避、不格挡、不触发幸运或再次荆棘。原命中致死而对象仍有效时仍可反击。反馈形态为Blunt。 |
| LuckyHitChance | [0,1]；直伤实际损失生命或盾后独立于暴击判定，每目标每次混合命中一次；DOT/荆棘不触发，无默认伤害奖励。 |

幸运成功在攻击者ASC上广播BlueprintAssignable `OnLuckyHit(Target, SettledLoss)`，同时发送`Event.Combat.LuckyHit` GAS事件；仅权威端触发，后续特殊词条订阅事件。SettledLoss为生命与护盾数值实际减少量，不是防御前伤害。概率同类加成经GAS汇总后限于0..1；其他次要属性非负。新属性默认0，不修改原有角色基础数值。

伤害边界在UmbraDamage::Apply：一份Request表示一个目标的一次命中。反伤标记与独立周期标记排除命中触发；分类型/旧执行器共用BlockRetention；护盾强度在AttributeSet唯一结算点应用。直接向IncomingDamage写值的开发调试入口不产生幸运/荆棘/闪避/格挡，不作为战斗入口。

## 配置与优先级

- GAS基础值/初始GE → 装备无限GE加算 → 概率等属性夹取 → 各玩法入口读取；UI观察GAS，不复制运算。
- 新EUmbraEquipmentAffixStat枚举追加，原序号不变；装备GE统一增加11个映射。物品Tooltip提供中文名与百分比/评分单位。
- `Content/Items/Affixes/SecondaryPrototype/DA_Affix_*`：HealthRegen、ResourceRegen、AbilityHaste、Thorn暂为1..6；其余7项为0.01..0.06；每档6个候选。仅原型，数值由各AffixDefinition.Tiers配置覆盖；没有硬编码正式平衡值。
- 五个GeneratedEquipment/V2装备池（Armor/Weapon/Ranged/Shield/Catalyst）与NativeAccessoriesV1遗物池均加入11项，新增项权重各1；既有词缀权重不变。生成Profile规则版本递增；旧实例保留原词缀快照、不重掷。历史V1与测试专用池不改。
- `WBP_CombatInfo.UtilityRows`新增LuckyHitChance，复制现有通用行外观，姓名为“幸运一击几率”；原占位行读取真实属性。恢复单位为每秒点数；急速是评分，其他几率/倍率显示百分比。
- 资产操作入口`Scripts/configure_secondary_stats.py`；重复执行不会重复添加池条目或重复升版本（无新增条目时不升级）。

## 验证入口

- `Umbra.Attributes.SecondaryGameplay`：真实混合伤害、闪避/格挡、盾强度溢出、幸运事件计数、荆棘防递归、DOT排除、技能ApplyCooldown实际GAS持续时间、护盾技能生成、恢复计时/死亡停止、UI Live状态。
- `Umbra.Items.SecondaryAffixes`：加载六个真实池并随机生成，逐池获得全部11种新词缀；逐条用真实AffixDefinition生成装备、装备加值及卸装恢复，Tooltip有效。
- `Scripts/smoke_secondary_stats.py`：实际PIE角色菜单通用栏、幸运6%→12%即时刷新及截图；测试属性仅内存更改，不保存角色或资产。

最短手动检查：PIE打开角色菜单第二页→通用，检查幸运一击/恢复/急速；穿脱带新词缀装备核对数值。验证急速时控制台设umbra.Skills.IgnoreCooldowns 0，再释放技能；恢复调试绕过时设回1。实际幸运奖励尚未配置，这是本轮确认的边界。

本轮最终验证：完整构建通过；选定自动化9/9通过，0测试警告/失败；真实角色菜单渲染PIE通过并人工查看ScreenShot00104。详情和未验证项见 [Progress](Progress.md) 2026-11-23次要属性验收。未配置幸运奖励；未执行多人或打包验证。

## 2026-11-25 正式池恢复

V1 正式池 `DA_AffixPool` 已接回 11 项，合计 45 项。正式副本位于 `/Game/Balance/V1/DA_Affix_*`，保留原型 AffixId、互斥身份和资格，不改旧实例。点数类仍为 1～6（恢复按每秒、急速按评分、荆棘按点伤）；其余七项为 1%～6%。不应用物品等级平值缩放。共享六档抽取概率保留，六个内容档暂时都采用同一原型区间，后续正式梯度再单独设计。

分类：荆棘归伤害；闪避、格挡几率、格挡减伤、护盾强度、护盾生成归防御；生命恢复、资源恢复、急速、治疗加成、幸运一击归通用。每项独立家族，家族／具体权重均 1，无新增部位限制，仍受各部位类别权重控制（例如主手防御类权重为零）。幸运仍只触发事件，无新增奖励。

`Scripts/secondary_balance_authoring.py` 为共享配置函数，完整 V1 再生成和局部修复都调用它，避免下次全量生成再覆盖掉这 11 项。局部入口 `Scripts/configure_secondary_balance.py` 保存正式池、版本至少 1002，并更新开局样品。旧六个原型池不改。

新增 11 件 `[验证] 属性名·样品` 头部装备，各自只带对应一条属性，等级 1、无属性门槛，沿用正常生成／保存／装备链。开局合计 35 件（原剑锤 2、原学派验证 22、新样品 11）。它们不参与学派选择，方便单独穿脱观察属性。

词缀数值文字不再附带 T1～T6；保留内部 AffixTierId、SelectedTier、色彩及范围信息，不改变抽取概率或存档载荷。

本轮验证：UE5.8.2 完整构建成功；SecondaryGameplay、SecondaryAffixes、InitialTestItems 自动化 3/3 Success。现役正式池及六个旧池均可生成全部11项；正式副本逐项穿戴／卸装验证 GAS 数值只加一次并恢复。真实 PIE passed：33 件验证包（含11件新增样品）、39 次穿脱、同实例载荷不变，所有词缀 ValueText 无 T1～T6，六技能栏可用，斩切波生命差值仍为82.080078。证据 Saved/SecondaryBalance/Automation、Saved/StarterPreview/pie.json、Saved/SecondaryBalancePIE.log；新增资产确认LFS。未验证联机、打包、人工鼠标操作；无新增幸运奖励。启动仍有既有资源警告，不宣称全日志零错误。

2026-11-25 后续规则：力量／敏捷／智力／信仰已从随机词缀池移除，正式池现为41项；旧词缀定义保留供旧实例解析，不重写已掷值。主属性加点、武器补正、固定装备属性不变。完整V1生成、次要属性修复及随机装备导入脚本已同步排除主属性。
