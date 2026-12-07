# 六技能配置入口与来源解析

最新战斗规则及人工调参以 [学派附伤、护盾与战意修订](SchoolBuffRevision.md) 为准；下文数值与审计为本次机制修改前的基线。

2026-11-26：通过 UE 5.8.2 实际加载 BP_UmbraPlayerState 的 InitialSkillSlots，核对六个定义；原始结果见 SkillAssetAudit.json。没有修改技能或成长曲线资产。

## 人工编辑入口

在 Content Browser 搜索以下资产（均在 /Game/Skills/Greystone）：

| 技能 | 资产 | 调参字段 |
|---|---|---|
| 斩切波 | DA_BreachSlash | Damage > Level：BaseHitDamage、EnchantmentDamage |
| 环绕剑 | DA_SwordStorm | 同上；BaseDamageIsCastTotal 为整次施放口径 |
| 跃击震地 | DA_LeapSlam | 同上；EnchantmentConversionShare 当前 0.2，EnchantmentExtraAP |
| 坚盾防御 | DA_Guard | Guard：GuardBase、GuardAPCoefficient、GuardMaxHealthCoefficient、护甲/物抗/持续时间 |
| 石化复苏 | DA_StoneRecovery | Damage > Level；Recovery > Lava：LavaTotalBase、LavaTotalAPCoefficient、时长/间隔；治疗比例 |
| 战意 | DA_BattleFocus | Focus：暴击概率增益与持续时间 |

等级曲线：/Game/Balance/V1/CT_SkillGrowth。基础伤害行分别为 BreachSlash.Base/AD、SwordStorm.Base/AD、LeapSlam.Base/AD、StoneRecovery.Base/AD；护盾 Guard.Base/AP；熔岩 StoneRecovery.LavaBase/LavaAP。ScalableFloat 的 Value 是曲线倍率，设置了 Curve 时不要把 Value 当成最终伤害。保持 1–5 级覆盖。

配置顺序：技能资产选择公式/曲线 → GAS 实际技能等级采样 → 当前角色属性贡献。装备学派选择 EnchantmentDamage 对应元素；缺失配置不能当作零，显式零表示未增加伤害。斩切波实际六学派公式均为零；本次不擅自添加伤害。防御与战意目前没有独立学派防御公式，不能声称已提供该增益；未来需要明确数值后扩展。学派是技能变化入口，并非永久限制为元素附加；当前不添加新的投射物/范围/控制行为。

日常以资产和曲线为权威。Scripts/configure_balance_v1.py 是会覆盖现有配置的显式初始化工具，修改后不要重跑它；若需要重生成须先同步 Scripts/balance_v1_data.py。Scripts/audit_skill_assets.py 只读导出，不保存资产。

## 运行时和描述

普通命中/学派附魔复用 UmbraSkillDamage::Capture。独立熔岩复用 ResolveLava，保持每跳浮点计算顺序、等级和属性读取时机。预览按 Hit/Enchantment/Weapon/Lava 区分来源，相同元素可来自多个阶段；来源基础、武器补正、攻击力/法强贡献分列。熔岩显示完整持续期来源值，实际伤害仍由 GAS 逐跳结算。来源预览不是最终扣血，未包含增伤/暴击/目标减伤。等级变化会刷新描述。

雷电 UI 颜色直接读取 /Game/UI/Skills/DA_SchoolBannerStyles → Schools → Lightning → EmblemColor（当前紫色 #CDB7F0）；旗布 ClothTint 是较深的 #514077。技能栏、技能树、描述、装备学派标识和伤害数字共用 SchoolStyle。这里不修改独立 VFX 材质颜色。

## 验证

实际资产读取已完成。构建、自动化和 PIE 结果见 Progress.md 最新记录。
