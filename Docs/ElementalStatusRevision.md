# 元素状态修订与视觉审核

用户确认（2026-11-30）：冰冻使用既有易伤公式；玩家通过冰火互相解除状态后眩晕 1 秒，这一击仍吃易伤、不会立刻进入相反状态；火毒持续伤害由施加状态技能的等级/AP 系数决定。异常跳伤漂字保留字体与字号规则，运动改为弹出后下坠。眩晕与漂字先临时预览、审核后绑定。毒火双向爆炸的伤害细则另待用户确定，本阶段不自行扩展爆炸规则。

## 原因与公式来源

旧 `UUmbraBurningEffect` / `UUmbraPoisonedEffect` 只有标签、层数和时长，没有周期执行器；只有 `EnchantmentDelivery=Periodic` 的技能创建 `UUmbraPeriodicEnchantmentComponent` 条目。于是直伤技能可附上火毒特效，却没有后续扣血。

[伤害迁移文档](DamageDesignMigration.md) 的“持续附魔框架”规定：固定施加时 AP；整份载荷按各跳覆盖时间分摊；尾跳补齐；不暴击；每跳通过现有 A/X、易伤和 KR/(KR+魔抗+类型抗性) 结算。用户本次将状态 DOT 明确为 AP 百分比，因此直伤附带状态的整份底数为 `AP × CastDamage.Enchantment.Coefficient`，不再追加技能基础点伤。系数已经按实际 AbilitySpec.Level 和施放快照解析，不从敌人等级或当前装备重算。AP/系数为 0 时本来就没有百分比伤害。

## 接线和配置

- 冰冻 GE 同时授予 `State.Vulnerable`，仅拥有自身的易伤贡献，沿用 `UUmbraDamageRules` 的倍率/增伤桶。伤害执行在状态解除之前，因此融冰一击保留易伤。
- `ReceiveSettledHit` 使用结算前状态快照识别玩家直接命中的冰火解除。先消费旧状态，停止燃烧载荷，随后控制组件 `Stun(ThermalStunDuration)`；本次不添加新状态或新周期载荷。自然到期不触发眩晕。
- `ThermalStunDuration` 默认 1 秒；`StatusDamageInterval` 默认 1 秒（只定义分摊频率，不改变整段总量），敌人 BP 可覆盖。直伤状态时长沿用 `BurningDuration/PoisonedDuration`。
- 直伤技能创建状态拥有的单元素载荷，同来源、同技能、同目标刷新覆盖旧载荷，不补旧剩余量；不同来源/技能沿用既有独立载荷规则。已有 Periodic 技能只提交原本的一份载荷，不额外追加 AP DOT，并让对应状态持续时间采用技能的 PeriodicDuration。此兼容分支保留原已配置基础值+AP公式。
- 状态提前解除取消未来跳伤，死亡/销毁清理；自然到期与 TimerManager 同帧时补结已到期尾跳，避免第三秒少一跳。周期伤害不递归施加状态。
- 没有技能快照/AP系数的武器纯类型命中不会捏造一个技能系数；此类来源的状态 DOT 规则未授权。独立熔岩保持原链路。
- 战意普攻附魔也接入状态 DOT：读取活动战意保存的技能定义、施放等级与已解析 `FocusEnchantmentAP`，不会错误套用普攻等级。旧式 ExplicitChannels 技能读取自身通道 `AbilityPowerCoefficient`。这些来源同样只按技能 AP 部分创建载荷，没有技能来源/系数的普通元素武器仍不捏造参数。
- 保留现有控制优先级：空中/倒地恢复和霸体不会被强行切换成站立眩晕。这些边界未被本次规则请求明确定义，需后续明确是否改成落地后接眩晕。

## 临时视觉方案

- 眩晕：候选 `/Game/Asset/BuffLoop/NS/Vfx_DizzyBlind`；现有 Greystone `Stun_Idle` 重定向为骑士/骷髅的独立审核副本，原包不改。`StunAnimation` 默认空，只有预览实例赋值，不保存敌人 BP。特效在预览脚本中临时附到 head，审核前无正式绑定。
- 漂字：权威结算携带 `Umbra.Damage.StatusPeriodic` 来源标记，通过原通知/RPC传递。与伤害类型无关，普通火毒直伤不会误用。继续复用现有 WBP 的字体、字号档位、元素颜色、缩写和缩放/淡出；只改为抛物线式屏幕位移。
- `bPreviewStatusDamageMotion` 默认 false，审核前不启用正式表现。候选参数在 WBP C++ 默认中为 PopHeight=18、FallDistance=60 UMG 单位；原 Appear/Hold/Fade 总时长保持。
- `configure_status_stun_review.py` 仅生成审核资产；`preview_status_revision.py` 仅在临时 PIE 中赋资源、创建数字，骑士/骷髅各一次截图。三列数字为同一动画 0.08/0.35/0.65 秒的真实 UMG 定格，避免连续截图。

## 验证状态

完整 UmbraEditor Win64 Development 构建通过（`Saved/EnemyFreeFireReview/BuildStatusFinal.log`）。本轮 10 个相关自动化测试最终均通过：Combat 8 项、Skills.PeriodicEnchantment、UI.DamageNumberLogic。初次 9/10 的新用例失败在无地板世界的落地前提：fixture 明确设为 Walking 后通过。最后进一步保留不同技能独立载荷并加入断言，重跑 StatusDamageAndThermalRemoval 与 PeriodicEnchantment 均通过（`StatusPayloadTestsFinal.log`）；其余结果见 `StatusRevisionTests.log`。

新用例验证 AP 快照、火/毒两元素总量与尾跳、到期停止、解除后停止、1 秒控制、融冰倍率及无隐藏新状态、Periodic 单份载荷、同技能覆盖和不同技能独立。未完成多人/打包/群怪性能验收。

审核资产由 UE 创建成功（`ConfigureStunReview.log`、`Saved/ElementalStatusRevision/stun_assets.json`）；原 Stun_Idle 是非 additive，两个输出骨架均已编辑器确认匹配。初次预览启动参数引号错误未运行脚本；第二次因 EditDefaultsOnly 属性不能在 PIE 实例赋值而提前退出，均无截图。改为临时 CDO 设置并恢复，最终结果如下。

最终临时预览通过（`StatusPreviewUI.log`、`Saved/ElementalStatusRevision/preview.json`），骑士和骷髅均已目视检查：低头晃动的同骨架姿态、头顶黄色星形标记，三列 120 显示真实 UMG 动画的不同时间点，字体/字号/颜色沿用 WBP。三列是审核排版，不是三次伤害；实际漂字仍在权威通知给出的受击位置。预览修正了 UE Python 旋转和组件销毁必填参数；第一张场景读回不包含 UMG，因此最后使用 `Shot SHOWUI` 各生成一张审核图。总计三次分隔的定点截图，无连续录屏/截图。两个正常敌人预览已检查，精英姿态、完整动画循环、多人和性能未验收。新眩晕资源没有保存到正式敌人 BP，漂字正式默认仍关闭。

无截图真实输入 PIE 通过（`Scripts/smoke_direct_status_damage.py`、`DirectStatusPIEClearPath.log`、`direct_skill_pie.json`）：真实装备夹具内部确认 AP=100，实际技能直伤附魔基础40/AP系数0.6、本体1，生命差值恰为 **101、20、20、20**，持续伤害结束后停止。临时测试早期先后碰到辅助接口不支持 MaxHealth/AP 访问，以及原点铁砧挡弹道，最终使用现有夹具的验证值并移至空旷区域，不修改场景资产。中毒覆盖由 C++ GAS 自动化验证，本轮未单独执行中毒实机输入。所有运行均已退出。

最后补齐战意和旧式显式技能来源后，完整构建再次通过（`BuildStatusSources.log`），统一回归 **11/11 通过**（`StatusAllSourcesFinal.log`）：Combat 8 项、PeriodicEnchantment、SchoolBuffGrowth、DamageNumberLogic。新增断言覆盖战意技能定义/等级保留、战意毒附魔普攻的一份 AP DOT、旧式显式火技能 AP 系数。此前直接火技能实机与两张视觉预览未因这两个新增来源重复运行；两来源新增行为由真实 GAS 自动化验证，未单独 PIE。新视觉仍待用户审核。
