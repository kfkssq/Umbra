#include "UI/Combat/UmbraCombatStatData.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Abilities/UmbraBasicAttackAbility.h"
#include "AbilitySystem/Damage/UmbraDamageBonusComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Player/UmbraProgressionComponent.h"

FText UmbraCombatStats::FormatNumber(double Value, bool bPercent, int32 MinDigits, int32 MaxDigits)
{
	FNumberFormattingOptions Options;
	Options.SetMinimumFractionalDigits(MinDigits);
	Options.SetMaximumFractionalDigits(MaxDigits);
	return bPercent ? FText::Format(NSLOCTEXT("UmbraCombat", "Percent", "{0}%"), FText::AsNumber(Value * 100., &Options))
		: FText::AsNumber(Value, &Options);
}

FGameplayAttribute UmbraCombatStats::AttributeFor(EUmbraCombatStat Stat)
{
	switch (Stat)
	{
	case EUmbraCombatStat::Thorn: return UUmbraAttributeSet::GetThornAttribute();
	case EUmbraCombatStat::DodgeChance: return UUmbraAttributeSet::GetDodgeChanceAttribute();
	case EUmbraCombatStat::BlockChance: return UUmbraAttributeSet::GetBlockChanceAttribute();
	case EUmbraCombatStat::BlockReduction: return UUmbraAttributeSet::GetBlockReductionAttribute();
	case EUmbraCombatStat::ShieldStrength: return UUmbraAttributeSet::GetShieldStrengthAttribute();
	case EUmbraCombatStat::HealingBonus: return UUmbraAttributeSet::GetHealingBonusAttribute();
	case EUmbraCombatStat::ShieldGeneration: return UUmbraAttributeSet::GetShieldGenerationAttribute();
	case EUmbraCombatStat::LuckyHitChance: return UUmbraAttributeSet::GetLuckyHitChanceAttribute();
	case EUmbraCombatStat::AttackPower: return UUmbraAttributeSet::GetAttackPowerAttribute();
	case EUmbraCombatStat::AbilityPower: return UUmbraAttributeSet::GetAbilityPowerAttribute();
	case EUmbraCombatStat::AttackSpeed: return UUmbraAttributeSet::GetAttackSpeedAttribute();
	case EUmbraCombatStat::CriticalChance: return UUmbraAttributeSet::GetCriticalChanceAttribute();
	case EUmbraCombatStat::CriticalDamage: return UUmbraAttributeSet::GetCriticalDamageMultiplierAttribute();
	case EUmbraCombatStat::MaxHealth: return UUmbraAttributeSet::GetMaxHealthAttribute();
	case EUmbraCombatStat::Armor: return UUmbraAttributeSet::GetArmorAttribute();
	case EUmbraCombatStat::SlashingResistance: return UUmbraAttributeSet::GetSlashingResistanceAttribute();
	case EUmbraCombatStat::BluntResistance: return UUmbraAttributeSet::GetBluntResistanceAttribute();
	case EUmbraCombatStat::PiercingResistance: return UUmbraAttributeSet::GetPiercingResistanceAttribute();
	case EUmbraCombatStat::FireResistance: return UUmbraAttributeSet::GetFireResistanceAttribute();
	case EUmbraCombatStat::LightningResistance: return UUmbraAttributeSet::GetLightningResistanceAttribute();
	case EUmbraCombatStat::ColdResistance: return UUmbraAttributeSet::GetColdResistanceAttribute();
	case EUmbraCombatStat::RadiantResistance: return UUmbraAttributeSet::GetRadiantResistanceAttribute();
	case EUmbraCombatStat::PoisonResistance: return UUmbraAttributeSet::GetPoisonResistanceAttribute();
	case EUmbraCombatStat::ShadowResistance: return UUmbraAttributeSet::GetShadowResistanceAttribute();
	case EUmbraCombatStat::MaxResource: return UUmbraAttributeSet::GetMaxResourceAttribute();
	case EUmbraCombatStat::MoveSpeed: return UUmbraAttributeSet::GetMoveSpeedAttribute();
	case EUmbraCombatStat::AbilityHaste: return UUmbraAttributeSet::GetAbilityHasteAttribute();
	case EUmbraCombatStat::MagicResist: return UUmbraAttributeSet::GetMagicResistanceAttribute();
	case EUmbraCombatStat::ResourceRegeneration: return UUmbraAttributeSet::GetResourceRegenAttribute();
	case EUmbraCombatStat::HealthRegeneration: return UUmbraAttributeSet::GetHealthRegenAttribute();
	default: return FGameplayAttribute();
	}
}

FUmbraCombatStatValue UmbraCombatStats::Read(const AUmbraPlayerState* PlayerState, EUmbraCombatStat Stat)
{
	FUmbraCombatStatValue Out;
	Out.Text = FText::FromString(TEXT("—"));
	Out.Explanation = NSLOCTEXT("UmbraCombat", "Unavailable", "数据未就绪或尚未绑定。");
	if (Stat == EUmbraCombatStat::None) return Out;
	const auto* ASC = PlayerState ? PlayerState->GetUmbraAbilitySystemComponent() : nullptr;
	if (!ASC || !ASC->IsActorInfoReady() || !ASC->GetSet<UUmbraAttributeSet>()) return Out;
	const auto* Derived = PlayerState->FindComponentByClass<UUmbraDerivedStatsComponent>();
	const auto* Equipment = PlayerState->FindComponentByClass<UUmbraEquipmentComponent>();
	bool bPercent = Stat == EUmbraCombatStat::CriticalChance
		|| Stat == EUmbraCombatStat::DodgeChance || Stat == EUmbraCombatStat::BlockChance || Stat == EUmbraCombatStat::BlockReduction || Stat == EUmbraCombatStat::ShieldStrength || Stat == EUmbraCombatStat::HealingBonus || Stat == EUmbraCombatStat::ShieldGeneration || Stat == EUmbraCombatStat::LuckyHitChance;
	int32 Digits = 0;
	Out.Explanation = NSLOCTEXT("UmbraCombat", "GAS", "读取GAS当前属性值。");
	if (Stat == EUmbraCombatStat::BaseWeaponDamage ||
		((Stat == EUmbraCombatStat::AttackPower || Stat == EUmbraCombatStat::AbilityPower) && Derived && Derived->bUseWeaponDerivedPower))
	{
		if (!Derived) return Out;
		const auto Snapshot = Derived->GetSnapshot();
		if (!Snapshot.bValid) return Out;
		if (Stat == EUmbraCombatStat::AttackPower) Out.Value = Snapshot.AttackPower;
		else if (Stat == EUmbraCombatStat::AbilityPower) Out.Value = Snapshot.AbilityPower;
		else for (const auto& Channel : Snapshot.Channels) Out.Value += Channel.BaseDamage;
		Out.Explanation = Stat == EUmbraCombatStat::BaseWeaponDamage
			? NSLOCTEXT("UmbraCombat", "BaseWeapon", "武器或徒手各类型有效基础伤害之和，包含装备需求惩罚，不含主属性补正；不是单次攻击伤害。")
			: NSLOCTEXT("UmbraCombat", "DerivedPower", "武器派生快照：包含主属性补正与装备需求惩罚，不含A/X或防御结算。");
	}
	else if (Stat == EUmbraCombatStat::EquipLoad || Stat == EUmbraCombatStat::MaxEquipLoad)
	{
		if (!Equipment) return Out;
		const auto Snapshot = Equipment->GetSnapshot();
		if (!Snapshot.bValid) return Out;
		Out.Value = Stat == EUmbraCombatStat::EquipLoad ? Snapshot.EquipLoad : Snapshot.MaxEquipLoad;
		Digits = 1;
		Out.Explanation = NSLOCTEXT("UmbraCombat", "Load", "读取装备快照；仅统计已穿戴装备，容量由装备组件规则提供，当前没有负重移动惩罚。");
	}
	else if (Stat == EUmbraCombatStat::CriticalDamage)
	{
		const auto* Attack=PlayerState->GetPrimaryAttackAbilityDefaults();
		if(!Attack)return Out;
		const auto& Config=Attack->GetConfiguredDamage().Typed;
		const bool Buckets=Config.Model!=EUmbraDamageModel::Legacy&&Config.bUseDamageBuckets;
		UmbraDamageBonuses::FPanelSummary Summary;
		if(!UmbraDamageBonuses::ReadPanelSummary(ASC,Summary))return Out;
		const auto* Rules=Config.Rules?Config.Rules.Get():GetDefault<UUmbraDamageRules>();
		Out.Value=Buckets?Rules->BaseCriticalMultiplier*(1.+Summary.Critical):ASC->GetNumericAttribute(UUmbraAttributeSet::GetCriticalDamageMultiplierAttribute());
		Digits=2;bPercent=false;
		Out.bHasAdditionalConditionalBonuses=Buckets&&(Summary.bHasConditional||Summary.bHasMultiplicative);
		Out.Explanation=FText::Format(NSLOCTEXT("UmbraCombat","CriticalReference","按普攻规则显示暴击参考倍率。基础倍率 {0}×，暴击专属加成 {1}；参考值仅组合这两项。其他A区、X区、伤害类型和目标条件仍按每次命中结算，不能将此值再乘到已经包含这些加成的伤害上。"),
			FormatNumber(Buckets?Rules->BaseCriticalMultiplier:Out.Value,false,2,2),FormatNumber(Buckets?Summary.Critical:0.,true));
	}
	else if (Stat >= EUmbraCombatStat::VulnerableDamage && Stat <= EUmbraCombatStat::ShadowDamage)
	{
		UmbraDamageBonuses::FPanelSummary Summary;
		if (!UmbraDamageBonuses::ReadPanelSummary(ASC, Summary)) return Out;
		Out.bHasAdditionalConditionalBonuses = Summary.bHasConditional;
		Out.bHasMultiplicativeBonuses = Summary.bHasMultiplicative;
		if (Stat == EUmbraCombatStat::CriticalDamage) Out.Value = Summary.Critical;
		else if (Stat == EUmbraCombatStat::VulnerableDamage) Out.Value = Summary.Vulnerable;
		else if (Stat == EUmbraCombatStat::AllDamage) Out.Value = Summary.All;
		else Out.Value = Summary.Types[uint8(Stat) - uint8(EUmbraCombatStat::SlashingDamage)];
		bPercent = true;
		Out.Explanation = NSLOCTEXT("UmbraCombat", "Additive", "A区分类加成，仅新伤害规则使用。类型行不包含全伤；暴击/易伤行仅在相应状态下生效，不含基础倍率或旧总暴击倍率。额外条件项及X不计入此值，不代表本次命中的最终增伤。");
	}
	else
	{
		const auto Attribute = AttributeFor(Stat);
		if (!Attribute.IsValid()) return Out;
		Out.Value = ASC->GetNumericAttribute(Attribute);
		if (Stat == EUmbraCombatStat::AttackSpeed)
		{
			const auto* Attack = PlayerState->GetPrimaryAttackAbilityDefaults();
			const float Period = Attack ? Attack->GetConfiguredBaseAttackInterval() : 0.f;
			if (!FMath::IsFinite(Period) || Period <= 0.f) return Out;
			Out.Value = FMath::Clamp(Out.Value, double(UUmbraAttributeSet::MinAttackSpeedMultiplier),
				double(UUmbraAttributeSet::MaxAttackSpeedMultiplier)) / Period;
			if (Derived && Derived->IsDerivedPowerActive())
			{
				const auto Power = Derived->GetSnapshot();
				if (!Power.bValid) return Out;
				Out.Value *= Power.BaseAttackRate;
			}
			Digits = 2;
			Out.Explanation = NSLOCTEXT("UmbraCombat", "AttackSpeed", "理论攻击次数/秒，读取主手武器基础攻速、普攻基础周期与GAS攻速倍率；不是百分比或实测DPS。");
		}
		if (Stat >= EUmbraCombatStat::SlashingResistance && Stat <= EUmbraCombatStat::ShadowResistance)
		{
			Out.Explanation = NSLOCTEXT("UmbraCombat", "Resistance", "类型抗性数值，不是减伤百分比；实际减伤由本次攻击的规则资产结算。");
			if (PlayerState->GetProgressionComponent()->CharacterGrowth)
			{
				bPercent = true;
				Out.Explanation = NSLOCTEXT("UmbraCombat", "PercentageResistance", "当前单类型抗性百分比，在护甲或魔抗减伤之后计算；初始平衡规则的有效上限为70%。");
			}
		}
		if (Stat == EUmbraCombatStat::MoveSpeed)
			Out.Explanation = NSLOCTEXT("UmbraCombat", "MoveSpeed", "移动速度，单位cm/s。");
	}
	if (!FMath::IsFinite(Out.Value)) return FUmbraCombatStatValue();
	Out.Status = EUmbraCombatStatStatus::Live;
	const bool bRecovery = Stat == EUmbraCombatStat::HealthRegeneration || Stat == EUmbraCombatStat::ResourceRegeneration;
	Out.Text = FormatNumber(Out.Value, bPercent, Digits, bRecovery ? 2 : (bPercent ? 1 : Digits));
	if(Stat==EUmbraCombatStat::CriticalDamage)Out.Text=FText::Format(NSLOCTEXT("UmbraCombat","Multiplier","{0}×"),Out.Text);
	if (Out.bHasAdditionalConditionalBonuses || Out.bHasMultiplicativeBonuses)
		Out.Text = FText::Format(NSLOCTEXT("UmbraCombat", "Conditional", "{0}*"), Out.Text);
	if (Stat == EUmbraCombatStat::AbilityHaste)
        Out.Explanation = NSLOCTEXT("UmbraCombat", "HasteLive", "技能冷却=基础冷却/(1+急速/100)，施放时确定；不修改已开始的冷却。");
    if (Stat == EUmbraCombatStat::HealthRegeneration || Stat == EUmbraCombatStat::ResourceRegeneration)
        Out.Explanation = NSLOCTEXT("UmbraCombat", "RecoveryLive", "每秒固定恢复点数；死亡停止，不受主动治疗加成影响。");
    if (Stat == EUmbraCombatStat::LuckyHitChance)
        Out.Explanation = NSLOCTEXT("UmbraCombat", "LuckyLive", "直伤实际扣除生命或护盾后，每目标每次命中独立判定一次幸运事件；不额外增伤，DOT和反伤不触发。");
	return Out;
}

