#include "Equipment/UmbraEquipmentEffect.h"
#include "Items/UmbraUpgradeRules.h"
#include "Equipment/UmbraEquipmentEffectContext.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "NativeGameplayTags.h"
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_AttackPowerBonus, "Equipment.Magnitude.AttackPowerBonus");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_AbilityPowerBonus, "Equipment.Magnitude.AbilityPowerBonus");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_MoveSpeedBonus, "Equipment.Magnitude.MoveSpeedBonus");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_CooldownReduction, "Equipment.Magnitude.CooldownReduction");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_ResourceCostReduction, "Equipment.Magnitude.ResourceCostReduction");
#include "Items/UmbraItemDefinition.h"
#include "Items/UmbraItemGeneration.h"

UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_Strength, "Equipment.Magnitude.Strength");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_Dexterity, "Equipment.Magnitude.Dexterity");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_Intelligence, "Equipment.Magnitude.Intelligence");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_Faith, "Equipment.Magnitude.Faith");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_Armor, "Equipment.Magnitude.Armor");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_MagicResistance, "Equipment.Magnitude.MagicResistance");

UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_MaxHealth, "Equipment.Magnitude.MaxHealth");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_MaxResource, "Equipment.Magnitude.MaxResource");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_AttackSpeed, "Equipment.Magnitude.AttackSpeed");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_CriticalChance, "Equipment.Magnitude.CriticalChance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_MoveSpeed, "Equipment.Magnitude.MoveSpeed");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_SlashingResistance, "Equipment.Magnitude.SlashingResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_BluntResistance, "Equipment.Magnitude.BluntResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_PiercingResistance, "Equipment.Magnitude.PiercingResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_FireResistance, "Equipment.Magnitude.FireResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_LightningResistance, "Equipment.Magnitude.LightningResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_ColdResistance, "Equipment.Magnitude.ColdResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_RadiantResistance, "Equipment.Magnitude.RadiantResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_PoisonResistance, "Equipment.Magnitude.PoisonResistance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_ShadowResistance, "Equipment.Magnitude.ShadowResistance");

UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_HealthRegen, "Equipment.Magnitude.HealthRegen");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_ResourceRegen, "Equipment.Magnitude.ResourceRegen");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_AbilityHaste, "Equipment.Magnitude.AbilityHaste");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_Thorn, "Equipment.Magnitude.Thorn");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_DodgeChance, "Equipment.Magnitude.DodgeChance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_BlockChance, "Equipment.Magnitude.BlockChance");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_BlockReduction, "Equipment.Magnitude.BlockReduction");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_ShieldStrength, "Equipment.Magnitude.ShieldStrength");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_HealingBonus, "Equipment.Magnitude.HealingBonus");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_ShieldGeneration, "Equipment.Magnitude.ShieldGeneration");
UE_DEFINE_GAMEPLAY_TAG_STATIC(Equipment_LuckyHitChance, "Equipment.Magnitude.LuckyHitChance");

TArray<FGameplayAttribute> UUmbraEquipmentEffect::Attributes()
{
	return {UUmbraAttributeSet::GetStrengthAttribute(), UUmbraAttributeSet::GetDexterityAttribute(),
		UUmbraAttributeSet::GetIntelligenceAttribute(), UUmbraAttributeSet::GetFaithAttribute(),
		UUmbraAttributeSet::GetArmorAttribute(), UUmbraAttributeSet::GetMagicResistanceAttribute(),
		UUmbraAttributeSet::GetMaxHealthAttribute(),
		UUmbraAttributeSet::GetMaxResourceAttribute(),
		UUmbraAttributeSet::GetAttackSpeedAttribute(),
		UUmbraAttributeSet::GetCriticalChanceAttribute(),
		UUmbraAttributeSet::GetMoveSpeedAttribute(),
		UUmbraAttributeSet::GetSlashingResistanceAttribute(),
		UUmbraAttributeSet::GetBluntResistanceAttribute(),
		UUmbraAttributeSet::GetPiercingResistanceAttribute(),
		UUmbraAttributeSet::GetFireResistanceAttribute(),
		UUmbraAttributeSet::GetLightningResistanceAttribute(),
		UUmbraAttributeSet::GetColdResistanceAttribute(),
		UUmbraAttributeSet::GetRadiantResistanceAttribute(),
		UUmbraAttributeSet::GetPoisonResistanceAttribute(),
		UUmbraAttributeSet::GetShadowResistanceAttribute(),
		UUmbraAttributeSet::GetHealthRegenAttribute(), UUmbraAttributeSet::GetResourceRegenAttribute(), UUmbraAttributeSet::GetAbilityHasteAttribute(), UUmbraAttributeSet::GetThornAttribute(), UUmbraAttributeSet::GetDodgeChanceAttribute(), UUmbraAttributeSet::GetBlockChanceAttribute(), UUmbraAttributeSet::GetBlockReductionAttribute(), UUmbraAttributeSet::GetShieldStrengthAttribute(), UUmbraAttributeSet::GetHealingBonusAttribute(), UUmbraAttributeSet::GetShieldGenerationAttribute(), UUmbraAttributeSet::GetLuckyHitChanceAttribute(), UUmbraAttributeSet::GetAttackPowerBonusAttribute(), UUmbraAttributeSet::GetAbilityPowerBonusAttribute(), UUmbraAttributeSet::GetMoveSpeedBonusAttribute(), UUmbraAttributeSet::GetCooldownReductionAttribute(), UUmbraAttributeSet::GetResourceCostReductionAttribute()};
}
TArray<FGameplayTag> UUmbraEquipmentEffect::MagnitudeTags()
{
	return {Equipment_Strength, Equipment_Dexterity, Equipment_Intelligence, Equipment_Faith, Equipment_Armor, Equipment_MagicResistance,
		Equipment_MaxHealth, Equipment_MaxResource, Equipment_AttackSpeed, Equipment_CriticalChance, Equipment_MoveSpeed, Equipment_SlashingResistance, Equipment_BluntResistance, Equipment_PiercingResistance, Equipment_FireResistance, Equipment_LightningResistance, Equipment_ColdResistance, Equipment_RadiantResistance, Equipment_PoisonResistance, Equipment_ShadowResistance,
		Equipment_HealthRegen, Equipment_ResourceRegen, Equipment_AbilityHaste, Equipment_Thorn, Equipment_DodgeChance, Equipment_BlockChance, Equipment_BlockReduction, Equipment_ShieldStrength, Equipment_HealingBonus, Equipment_ShieldGeneration, Equipment_LuckyHitChance, Equipment_AttackPowerBonus, Equipment_AbilityPowerBonus, Equipment_MoveSpeedBonus, Equipment_CooldownReduction, Equipment_ResourceCostReduction};
}
UUmbraEquipmentEffect::UUmbraEquipmentEffect()
{
	DurationPolicy = EGameplayEffectDurationType::Infinite;
	// AddComponent uses NewObject and cannot be used while constructing the GE CDO.
	GEComponents.Add(CreateDefaultSubobject<UUmbraEquipmentDamageBonusComponent>(TEXT("EquipmentDamageBonuses")));
	const auto Attrs = Attributes();
	const auto Tags = MagnitudeTags();
	for (int32 Index = 0; Index < Attrs.Num(); ++Index)
	{
		FGameplayModifierInfo& Modifier = Modifiers.AddDefaulted_GetRef();
		Modifier.Attribute = Attrs[Index];
		Modifier.ModifierOp = EGameplayModOp::Additive;
		FSetByCallerFloat Magnitude;
		Magnitude.DataTag = Tags[Index];
		Modifier.ModifierMagnitude = Magnitude;
	}
}

int32 UUmbraEquipmentEffect::AffixIndex(EUmbraEquipmentAffixStat Stat)
{
	switch (Stat)
	{
	case EUmbraEquipmentAffixStat::Armor: return 4;
	case EUmbraEquipmentAffixStat::MagicResistance: return 5;
	case EUmbraEquipmentAffixStat::MaxHealth: return 6;
	case EUmbraEquipmentAffixStat::MaxResource: return 7;
	case EUmbraEquipmentAffixStat::AttackSpeed: return 8;
	case EUmbraEquipmentAffixStat::CriticalChance: return 9;
	case EUmbraEquipmentAffixStat::MoveSpeed: return 10;
	case EUmbraEquipmentAffixStat::SlashingResistance: return 11;
	case EUmbraEquipmentAffixStat::BluntResistance: return 12;
	case EUmbraEquipmentAffixStat::PiercingResistance: return 13;
	case EUmbraEquipmentAffixStat::FireResistance: return 14;
	case EUmbraEquipmentAffixStat::LightningResistance: return 15;
	case EUmbraEquipmentAffixStat::ColdResistance: return 16;
	case EUmbraEquipmentAffixStat::RadiantResistance: return 17;
	case EUmbraEquipmentAffixStat::PoisonResistance: return 18;
	case EUmbraEquipmentAffixStat::ShadowResistance: return 19;
	case EUmbraEquipmentAffixStat::HealthRegen: return 20;
	case EUmbraEquipmentAffixStat::ResourceRegen: return 21;
	case EUmbraEquipmentAffixStat::AbilityHaste: return 22;
	case EUmbraEquipmentAffixStat::Thorn: return 23;
	case EUmbraEquipmentAffixStat::DodgeChance: return 24;
	case EUmbraEquipmentAffixStat::BlockChance: return 25;
	case EUmbraEquipmentAffixStat::BlockReduction: return 26;
	case EUmbraEquipmentAffixStat::ShieldStrength: return 27;
	case EUmbraEquipmentAffixStat::HealingBonus: return 28;
	case EUmbraEquipmentAffixStat::ShieldGeneration: return 29;
	case EUmbraEquipmentAffixStat::LuckyHitChance: return 30;

	case EUmbraEquipmentAffixStat::AttackPowerBonus: return 31;
	case EUmbraEquipmentAffixStat::AbilityPowerBonus: return 32;
	case EUmbraEquipmentAffixStat::MoveSpeedBonus: return 33;
	case EUmbraEquipmentAffixStat::CooldownReduction: return 34;
	case EUmbraEquipmentAffixStat::ResourceCostReduction: return 35;
	default: return INDEX_NONE;
	}
}

TArray<FUmbraDamageBonus> UUmbraEquipmentDamageBonusComponent::GetBonuses(const FGameplayEffectSpec& Spec) const
{
	if (const auto* Snapshot = FUmbraEquipmentEffectContext::Get(Spec.GetContext())) return Snapshot->DamageBonuses;
	const auto* Item = Cast<UUmbraItemDefinition>(Spec.GetContext().GetSourceObject());
	return Item ? Item->DamageBonuses : TArray<FUmbraDamageBonus>();
}
bool UUmbraEquipmentEffect::ApplyRolledAffixes(FGameplayEffectSpec& Spec, const TArray<FUmbraRolledAffix>& Rolls, float UpgradeFactor)
{
	const auto Tags = MagnitudeTags();
	const auto* Item = Cast<UUmbraItemDefinition>(Spec.GetContext().GetSourceObject());
	if (!Item) return false;
	auto* Snapshot = new FUmbraEquipmentEffectContext();
	static_cast<FGameplayEffectContext&>(*Snapshot) = *Spec.GetContext().Get();
	Snapshot->DamageBonuses = Item->DamageBonuses;
	for (auto& Bonus : Snapshot->DamageBonuses) Bonus.Magnitude = FScalableFloat(UUmbraUpgradeRules::ScaleDamage(Bonus, Bonus.Magnitude.GetValueAtLevel(Spec.GetLevel()), UpgradeFactor));
	Spec.SetContext(FGameplayEffectContextHandle(Snapshot));
	for (const auto& Roll : Rolls)
	{
		if (Roll.Kind == EUmbraAffixKind::Damage)
		{
			// Rolls entered through a trusted server inventory boundary, not client-supplied data.
			auto Bonus = Roll.DamageBonus;
			Bonus.Magnitude = FScalableFloat(Roll.Value);
			Snapshot->DamageBonuses.Add(MoveTemp(Bonus));
			continue;
		}
		const int32 Index = Roll.Kind == EUmbraAffixKind::Primary ? int32(Roll.Primary) : AffixIndex(Roll.Attribute);
		if (!Tags.IsValidIndex(Index)) return false;
		// Old prototype resistance rolls were authored as points. Keep their saved payload,
		// adapting only the grant when their definition opts into the percentage balance.
		const bool bOldResistance = Item->GenerationProfile && Item->GenerationProfile->Balance
			&& Roll.Kind == EUmbraAffixKind::Attribute && Roll.Attribute >= EUmbraEquipmentAffixStat::SlashingResistance
			&& Roll.Attribute <= EUmbraEquipmentAffixStat::ShadowResistance
			&& !Roll.SchoolBudgetGroup.ToString().StartsWith(TEXT("BalanceV1.Resistance"));
		const double Value = double(Spec.GetSetByCallerMagnitude(Tags[Index], false, 0.f)) + Roll.Value * (bOldResistance ? .01 : 1.);
		if (!FMath::IsFinite(Value) || Value > MAX_flt) return false;
		Spec.SetSetByCallerMagnitude(Tags[Index], float(Value));
	}
	// Intrinsic defense is added later by Refresh; reject overflow before committing a handle.
	if (Snapshot->DamageBonuses.Num() > 64) return false;
	if (double(Item->Armor) + Spec.GetSetByCallerMagnitude(Tags[4], false, 0.f) > MAX_flt
		|| double(Item->MagicResistance) + Spec.GetSetByCallerMagnitude(Tags[5], false, 0.f) > MAX_flt) return false;
	return true;
}

bool UUmbraEquipmentDamageBonusComponent::Validate(const FGameplayEffectSpec& Spec) const
{
	return IsValid(Cast<UUmbraItemDefinition>(Spec.GetContext().GetSourceObject())) && Super::Validate(Spec);
}

bool UUmbraEquipmentEffect::ValidateBonuses(const UUmbraItemDefinition* Item)
{
	if (!IsValid(Item)) return false;
	TSet<EUmbraEquipmentAffixStat> Seen;
	for (const auto& Affix : Item->AttributeBonuses)
	{
		if (AffixIndex(Affix.Stat) == INDEX_NONE || Seen.Contains(Affix.Stat)
			|| !FMath::IsFinite(Affix.Magnitude) || Affix.Magnitude < 0.f) return false;
		if (Affix.Stat == EUmbraEquipmentAffixStat::Armor && double(Item->Armor) + Affix.Magnitude > MAX_flt) return false;
		if (Affix.Stat == EUmbraEquipmentAffixStat::MagicResistance && double(Item->MagicResistance) + Affix.Magnitude > MAX_flt) return false;
		Seen.Add(Affix.Stat);
	}
	FGameplayEffectContextHandle Context(new FGameplayEffectContext());
	Context.AddSourceObject(Item);
	const FGameplayEffectSpec Spec(GetDefault<UUmbraEquipmentEffect>(), Context, 1.f);
	return GetDefault<UUmbraEquipmentDamageBonusComponent>()->Validate(Spec);
}
