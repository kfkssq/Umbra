# 毒火反应（夜间原型）

原批次基于2026-11-30当前磁盘，非HEAD；C交付后由A串行应用、构建和配置。关联引擎为UE5.8.2。PoisonFireReaction、PoisonFireLifecycle自动化通过，真实Cold→解冻→Poison剑气/Fire环绕剑流程已经执行；最终证据和限制见[NightAcceptance_2026-11-30](NightAcceptance_2026-11-30.md)。

正常操作可用初始MainHandPoison与OffHandFire：技能1开启剑气，命中破耐受并上毒后，待攻击恢复允许输入时按2发动火环绕剑。不要把同一技能换装后的4秒冷却等待当成保证能赶上中毒窗口的连招；不同技能仍各自遵守真实冷却。致死直接火击不爆炸是明确规则，实际失败尝试也按此记录。

## 规则
活着且命中前已存在 GAS 中毒的敌人，被直接火伤击中并真实溢出到生命、结算后魔法耐受为零，才消费毒并爆炸。火分量读取原 TypedDamageExecution 的 ResultKey，不从 UI/VFX 或伤害总量猜测。原命中施放快照不改；反应本身是固定基础 Fire 原型，没有二次随机、当前武器/AP/暴击缩放。

消费先锁定 frame/时间，再移除中毒 GE 和现有 Poison 周期附魔载荷，之后才发送表现和遍历伤害。每帧每个中心最多一次；其他元素周期载荷不动。刚附加的混合火毒不自触发；有旧毒的混合火毒触发后不重新附加本次毒状态/周期。先火后毒不触发。

Reaction 独立来源，必须显式固定通道、无暴击/伤害桶/技能快照/周期标识；不写 Direct 标记、不触发新的状态、幸运、反伤或再次反应。既有执行器继续处理每个受害者魔抗、Fire 抗性、护盾和耐受。原型范围是 220cm 三维 actor-center 球，包含中心，每个活着的 AUmbraEnemyCharacter 一次，排除攻击者；不依赖碰撞体数量、不默认连锁、不做视线遮挡或地表模拟。敌方攻击者也只会伤到这个敌人集合：当前是玩家对敌人的原型，不能当成阵营系统。

致死直接命中不反应；中心可以被自己的爆炸杀死（之后不再加状态）；范围受害者可以死亡。来源 ASC 必须有效，但已死亡的来源仍可归因于其先前施放。全盾、零伤、仍有耐受、周期、反射均不引爆。部分盾后有生命伤害允许。打空耐受但无生命溢出的命中可按既有规则附状态，本反应明确不触发。

## 参数与声音
Enemy Statuses 的 PoisonFireDamage=35（目标防御前 Fire）、PoisonFireRadius=220cm、PoisonFireMinimumInterval=.15s，均为原型值；PoisonFireDamageRules 空时走现有规则 CDO，敌人 BP 默认覆盖。伤害/范围在消费前复制到本次请求；当前没有额外等级倍率。伤害音使用 MagicBurst/Any 且不叠加 FireLayer，沿用中央库目标/跨目标音族节流；世界表现入口只播视觉，避免完整爆炸采样重复。尚未试听。

PoisonFireEffect 为可空 Niagara 引用，中心胶囊原点生成，Scale=Radius/100；现由BP_PoisonFirePresentation提供明确半径的程序化表现。客户端通过 replicated status component 的 multicast 接收瞬时表现；状态继续由 GAS 标签复制。网络未验收。

## 参考与来源
[Larian DOS2 release fact sheet](https://cdn.uc.assets.prezly.com/ed1500da-fb58-471d-8321-c3f223dacdfb/-/inline/no/DOS2-Release-Fact-Sheet.pdf) 明确环境可覆盖水、火、毒、油；[环境组合说明](https://www.gamepressure.com/originalsinii/environmental-effects-and-combinations/zea274) 与 [环境效果资料](https://divinity.fandom.com/wiki/Environmental_Effects_%28Original_Sin_2%29) 描述火与毒/油的爆炸交互。这里借鉴毒被点燃→范围爆发→结果的读图顺序，不宣称复刻 DOS2 的角色状态规则。未下载或提取其资源。此批全为项目原创代码；没有新增第三方文件。

## 验证与回退
A 先核对 READY hashes，应用 files；新增反射属性、RPC 与构造函数变化必须保存并关闭 UE，完整构建 UmbraEditor Win64 Development，再重新打开。跑 Umbra.Combat.PoisonFireReaction、Umbra.Combat.ElementalStatuses、既有 Damage/Audio 测试。测试源码涵盖先火后毒、混合初始命中、同帧再上毒、防盾/零/反射/周期/耐受、范围、中心死亡与无连锁；未声称测试已运行。还需不同来源同帧、已有周期 Poison 消费后不再跳、来源换装/销毁、范围边缘/遮挡、客户端与冷却等待的 PIE。

真实操作验收：在现有正常技能配置中先用毒附魔打空耐受并上毒，待正常冷却再使用直接火分量攻击；持续录像包含命中前毒雾、火触发、毒图标消失、范围内外血量。反向次序、纯周期火、全护盾重复一次。不得用加标签的视觉脚本替代这项，不得为验收关冷却或无敌。画面与人工听感未验证。

回退用本批 baseline 逐文件恢复（先检查期间是否有 A/B 后续编辑，禁止盲覆盖），删除本批新增测试/文档仅由 A 显式执行；状态/资源默认回退须 UE 保存。不要用 git reset/clean。

