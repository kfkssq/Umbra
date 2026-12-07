# 学派附伤、护盾与战意修订（2026-11-26）

本次按用户确认修改战斗规则，替代 SkillConfiguration.md 中旧版数值说明。所有资产通过 UE Editor 修改。

## 人工配置入口

Content Browser：/Game/Balance/V1/CT_SchoolAPGrowth。横轴为技能等级1–5。

| 曲线行 | 1 / 2 / 3 / 4 / 5级 | 单位 |
|---|---|---|
| DirectHit.AP | .20 / .25 / .30 / .35 / .40 | 每次直接命中的AP系数；战意普通攻击附伤共用 |
| OrbitPerHit.Base | 6 / 7.2 / 8.4 / 9.6 / 10.8 | 环绕剑每次命中物理基础 |
| OrbitPerHit.AD | .30 / .31 / .32 / .33 / .34 | 环绕剑每次命中AD系数 |
| Guard.Base | 50 / 60 / 70 / 80 / 90 | 护盾基础值 |
| Guard.Health | .08 / .10 / .12 / .14 / .16 | 最大生命值比例 |
| Guard.Armor | .02 / .025 / .03 / .035 / .04 | 最大生命值转为护甲值的比例 |
| Guard.ElementResistance | .05 / .075 / .10 / .125 / .15 | 对应元素抗性百分点的比例表示，.05=5个百分点 |
| Focus.Critical | .10 / .125 / .15 / .175 / .20 | 暴击率增加百分点 |
| Focus.Speed | .10 / .15 / .20 / .25 / .30 | 独立攻速提升；最终乘以1+此值 |

六技能定义仍在 /Game/Skills/Greystone/DA_*。School > SchoolGatedFire 开启本次火焰门控。Guard/Focus 中 UseSchoolBuffGrowth 选择新机制。GuardHealthFraction/GuardArmorHealthFraction/GuardElementResistance、FocusCriticalGrowth/FocusAttackSpeedGrowth/FocusEnchantmentAP 引用以上曲线。修改曲线立即影响下次施放；已施放效果保留原快照。

四伤害技能 EnchantmentDamage 六元素配置均为0基础+逐级AP系数；不再做跃击20%物理转元素，物理本体保留完整伤害。环绕剑彻底按每次命中结算，不再按整次预算分摊，也没有预算命中次数上限；仍有每目标命中间隔、10秒持续时间。配置与描述仅列每次命中。

石化复苏的独立熔岩仅火焰学派开启；无固定元素基础，完整4.5秒总量为20/25/30/35/40% AP，每0.5秒分配；与落地直接附伤是两个来源。无火焰学派仍保留落地物理伤害、治疗与控制。

## 机制与边界

护盾池 = x + y * MaxHealth，生成加成按原系统应用；不修改生命上限，吸收减伤后的伤害，溢出扣生命。原护盾强度机制继续生效。重放刷新不叠加。护盾破裂、清除或到期，同时移除本次护甲/元素抗性增益。护甲 = z * 施放时MaxHealth；学派抗性为独立百分点加值，仍受现有最终70%上限。非火焰不播放现有红盾特效/火焰声。

战意增加暴击率、独立 MultiplyCompound 攻速；重放替换，驱散/死亡/到期清理。学派与附伤系数在施放时保存；战意期间真实 BasicAttack 分类的普通近战命中获得对应元素AP附伤，与原攻击一次结算，遵循暴击、增伤、抗性、格挡。剑气模式仍分类为技能，不额外叠加战意普通攻击附伤。火焰学派才生成既有火焰光剑/循环与命中音效。当前AP按命中时读取，与现有伤害链一致。

学派来源保持：技能1主手、2副手、3头部、4胸甲、5手部、6腿甲；无装备学派即无学派。环绕剑保留实体剑与旋转挥剑音效；火焰轨迹/附着/循环声、技能燃烧状态使用施放快照门控，不因飞行中换装备而改变。技能4/6的学派已接入HUD与技能树。

Scripts/configure_school_ap_growth.py 是显式初始化/迁移，会覆盖表中数值；日常调参以编辑器资产/曲线为准，不要重跑覆盖人工修改。旧 configure_balance_v1.py 跳过 SchoolGatedFire 修订技能，避免恢复整次预算。

## 验证

验证结果记录在 Progress.md 最新条目及 Saved/SchoolBuffTests、Saved/SchoolBuffPIE。不要把未运行的检查当成通过。

## 战意无元素视觉接入（2026-11-26）

无学派战意使用独立的开启冲击波与白色勇气环；火焰学派继续使用原开启爆发、肩背火焰、武器发光、拖尾与火焰音效。其他元素表现不在本次范围。数值、附伤规则不变。

配置入口：`/Game/Skills/Greystone/DA_BattleFocus` 的 **Focus → Neutral**：

- `FocusNeutralStartNiagara`：`/Game/Skills/Greystone/FX/NS_BattleFocus_NeutralStart`，从原战意开启冲击波派生。
- `FocusNeutralLoopNiagara`：`/Game/Skills/Greystone/FX/NS_BattleFocus_NeutralRing`，从 BuffLoop 的 Vfx_BraveryRing 派生。
- `FocusNeutralLoopOffset`：相对角色胶囊中心的厘米偏移，默认(0,0,-90)。
- `FocusNeutralLoopScale`：勇气环尺寸，默认(1,1,1)。开启冲击波沿用 FocusStartScale。

表现类型在施放时按学派保存并复制。无元素版不生成火焰武器、火焰拖尾与火焰循环/命中声音。表现Actor由真实战意GE驱动，刷新销毁旧表现，移除/到期/死亡沿用统一清理；晚加入只显示持续环，不补播开启爆发。

编辑器初始化脚本 `Scripts/configure_neutral_focus.py` 只操作战意派生素材与上述引用，不覆盖供应商素材、火焰分支或战斗数值。白色处理保留参数原亮度与透明度，将RGB统一；最终显示以PIE截图检查为准。

## 勇气环原色与共用底层修正（2026-11-26）

按用户更正，勇气环直接引用 `/Game/Asset/BuffLoop/NS/Vfx_BraveryRing`，保留原本金色；旧白色副本保留但不再引用。开启冲击波与勇气环是所有学派共用的基础表现，火焰学派额外叠加原肩背火焰、剑身和拖尾。其他学派暂显示共用基础效果，专属素材尚未选择接入，不借用火焰效果。

为兼容已保存资产，配置字段仍沿用 FocusNeutral 命名，但含义是共用基础层。`FocusNeutralLoopOffset` 现在是相对动画pelvis腰部位置的世界轴厘米偏移，实际资产设为(0,0,0)；环随腰部移动但保持水平，不随骨骼倾斜。无pelvis挂点时回退胶囊中心。火焰版不重复生成共用开启冲击波。战斗数值不变。
