#include "Skills/UmbraSkillDamage.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"

namespace
{
	bool ResolveSkillFormula(const FUmbraSkillDamageFormula& Formula, float Level, FUmbraResolvedSkillDamage& Out)
	{
		Out.Minimum = Formula.Minimum.GetValueAtLevel(Level);
		Out.Maximum = Formula.Maximum.GetValueAtLevel(Level);
		Out.Coefficient = Formula.PowerCoefficient.GetValueAtLevel(Level);
		return FMath::IsFinite(Out.Minimum) && FMath::IsFinite(Out.Maximum) && FMath::IsFinite(Out.Coefficient)
			&& Out.Minimum >= 0.f && Out.Maximum >= Out.Minimum && Out.Coefficient >= 0.f;
	}
}

FUmbraSchoolResult UmbraSkillDamage::ResolveSchool(const UUmbraSweepDefinition* Definition, const FUmbraSchoolResult& EquipmentSchool)
{
    auto Result = EquipmentSchool;
    if (!Result.bHasSchool && Definition && Definition->Execution == EUmbraSkillExecution::StoneRecovery)
    {
        Result.bHasSchool = true;
        Result.Element = EUmbraWeaponDamageType::Fire;
    }
    return Result;
}

bool UmbraSkillDamage::Capture(const UUmbraSweepDefinition* Definition, UAbilitySystemComponent* Source,
	FGameplayTag Input, float Level, FUmbraSkillDamageSnapshot& Out)
{
	Out = {};
	if (!Definition) return false;
    if (Source)
    {
        Out.ReactionAP = Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute());
        if (!FMath::IsFinite(Out.ReactionAP) || Out.ReactionAP < 0.f || !UmbraDamageBonuses::Capture(Source, Out.ReactionBonuses)) return false;
        Source->GetOwnedGameplayTags(Out.ReactionSourceTags);
        if (const auto* Owner = Source->GetOwnerActor())
            if (const auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>()) Out.ReactionAttackerLevel = Equipment->CharacterLevel;
        Out.bReactionOffenseCaptured = true;
    }
    Out.Branches = UmbraSkillBranches::Capture(Definition, Source);
    Out.StatusDamageBase = Definition->StatusDamageBase.GetValueAtLevel(Level);
    if (!FMath::IsFinite(Out.StatusDamageBase) || Out.StatusDamageBase < 0.f) return false;
    Out.bControlCaptured=true; Out.ControlCastId=FGuid::NewGuid(); Out.Reaction=Definition->HitReaction; Out.ReactionPhases=Definition->HitReactionPhases;
	Out.bDefenseCaptured = true; Out.DefenseHit = Definition->DefenseHit;
	Out.bAudioCaptured = true; Out.Audio = Definition->DamageAudio; Out.AudioPhases = Definition->DamageAudioPhases;
    if(Definition->bUseSchoolBuffGrowth && Source && (Definition->Execution==EUmbraSkillExecution::Guard || Definition->Execution==EUmbraSkillExecution::BattleFocus))
    {
        FUmbraSkillSlot Slot;Slot.InputTag=Input;EUmbraEquipmentSlot EquipSlot;
        if(!Slot.ResolveEquipmentSlot(EquipSlot))return false;
        if(const auto* Equip=Source->GetOwnerActor()?Source->GetOwnerActor()->FindComponentByClass<UUmbraEquipmentComponent>():nullptr)
        { const auto School=Equip->ReadSchool(EquipSlot);Out.bHasEnchantment=School.bHasSchool;Out.Element=School.Element; }
        Out.Level=Level;return true;
    }
	if (!Definition->bUseLevelDamage) return true;
	if (!Source || !FMath::IsFinite(Level) || Level < 1.f
		|| Definition->Execution == EUmbraSkillExecution::Guard || Definition->Execution == EUmbraSkillExecution::BattleFocus) return false;
	FUmbraSkillDamageSnapshot Next = Out;
	Next.Level = Level;
	Next.PhysicalType = Definition->Execution == EUmbraSkillExecution::LeapSlam || Definition->Execution == EUmbraSkillExecution::StoneRecovery
		? EUmbraWeaponDamageType::Blunt : EUmbraWeaponDamageType::Slashing;
    if (Definition->IsBowSkill()) Next.PhysicalType=EUmbraWeaponDamageType::Piercing;
	if (!ResolveSkillFormula(Definition->BaseHitDamage, Level, Next.Physical)) return false;
	if (Definition->bBaseDamageIsCastTotal && !Definition->bOrbitSword && Definition->Execution == EUmbraSkillExecution::SwordStorm)
	{
		const int32 Hits = Definition->bOrbitSword ? FMath::Max(1, FMath::CeilToInt(Definition->OrbitDuration / Definition->OrbitPeriod)) : FMath::Max(1, Definition->PulseCount);
		Next.Physical.Minimum /= Hits; Next.Physical.Maximum /= Hits; Next.Physical.Coefficient /= Hits;
	}
	if (Definition->BaseHitDamage.Delivery != EUmbraEnchantmentDelivery::Direct) return false;
	FUmbraSkillSlot Slot; Slot.InputTag = Input;
	EUmbraEquipmentSlot EquipmentSlot;
	if (!Slot.ResolveEquipmentSlot(EquipmentSlot)) return false;
	{
        const auto* Equipment = Source->GetOwnerActor() ? Source->GetOwnerActor()->FindComponentByClass<UUmbraEquipmentComponent>() : nullptr;
		const auto School = ResolveSchool(Definition, Equipment ? Equipment->ReadSchool(EquipmentSlot) : FUmbraSchoolResult{});
		if (School.bHasSchool)
		{
			// Missing enchantment configuration is not a zero-damage substitute.
			const auto* Formula = Definition->EnchantmentDamage.Find(School.Element);
			if (!Formula || !ResolveSkillFormula(*Formula, Level, Next.Enchantment)) return false;
			Next.bHasEnchantment = true; Next.Element = School.Element;
			const float Share = FMath::Clamp(Definition->EnchantmentConversionShare, 0.f, 1.f);
			if (Share > 0.f && Formula->Delivery == EUmbraEnchantmentDelivery::Direct)
			{
				Next.Enchantment.Minimum += Next.Physical.Minimum * Share;
				Next.Enchantment.Maximum += Next.Physical.Maximum * Share;
				Next.Enchantment.AdditionalAD = Next.Physical.Coefficient * Share;
				Next.Enchantment.Coefficient += Definition->EnchantmentExtraAP.GetValueAtLevel(Level);
				Next.Physical.Minimum *= 1.f - Share; Next.Physical.Maximum *= 1.f - Share; Next.Physical.Coefficient *= 1.f - Share;
			}
			Next.EnchantmentHitEffect = Formula->HitEffect;
			Next.EnchantmentDelivery = Formula->Delivery;
			Next.PeriodicAudio = Formula->PeriodicAudio;
			if (Formula->Delivery == EUmbraEnchantmentDelivery::Periodic)
			{
				Next.PeriodicDuration = Formula->Duration.GetValueAtLevel(Level);
				Next.PeriodicInterval = Formula->Interval.GetValueAtLevel(Level);
				if (!FMath::IsFinite(Next.PeriodicDuration) || !FMath::IsFinite(Next.PeriodicInterval)
					|| Next.PeriodicDuration <= 0.f || Next.PeriodicInterval <= 0.f
					|| double(Next.PeriodicDuration) / Next.PeriodicInterval > 10000.) return false;
			}
			else if (Formula->Delivery != EUmbraEnchantmentDelivery::Direct) return false;
		}
	}
	Next.bEnabled = true; Next.ScaleSource(Next.Branches.Damage); Out = Next;
	return true;
}

void FUmbraSkillDamageSnapshot::ScaleSource(float Multiplier)
{
    StatusDamageBase *= Multiplier;
    for(auto* Formula : {&Physical,&Enchantment})
    { Formula->Minimum*=Multiplier; Formula->Maximum*=Multiplier; Formula->Coefficient*=Multiplier; Formula->AdditionalAD*=Multiplier; }
}

bool FUmbraSkillDamageSnapshot::Sample(FUmbraTypedDamageConfig& Out, FRandomStream* Random) const
{
	if (!bEnabled || uint8(PhysicalType) > uint8(EUmbraWeaponDamageType::Piercing)
		|| (EnchantmentDelivery != EUmbraEnchantmentDelivery::Direct && EnchantmentDelivery != EUmbraEnchantmentDelivery::Periodic)
		|| (bHasEnchantment && (Element < EUmbraWeaponDamageType::Fire || Element > EUmbraWeaponDamageType::Shadow))) return false;
	const auto Valid = [](const FUmbraResolvedSkillDamage& Value)
	{
		return FMath::IsFinite(Value.Minimum) && FMath::IsFinite(Value.Maximum) && FMath::IsFinite(Value.Coefficient)
			&& Value.Minimum >= 0.f && Value.Maximum >= Value.Minimum && Value.Coefficient >= 0.f;
	};
	if (!Valid(Physical) || (bHasEnchantment && !Valid(Enchantment))) return false;
	Out.Model = EUmbraDamageModel::ExplicitChannels; Out.Channels.Reset();
	Out.WeaponMultiplier = 1.f; Out.bUseDamageBuckets = true;
	const auto Add = [&](const FUmbraResolvedSkillDamage& Formula, EUmbraWeaponDamageType Type, bool Magical)
	{
		auto& Channel = Out.Channels.AddDefaulted_GetRef(); Channel.Type = Type;
		Channel.BaseDamage = Formula.Minimum == Formula.Maximum ? Formula.Minimum
			: FMath::Lerp(Formula.Minimum, Formula.Maximum, Random ? Random->FRand() : FMath::FRand());
		if (Magical) { Channel.AbilityPowerCoefficient = Formula.Coefficient; Channel.AttackPowerCoefficient = Formula.AdditionalAD; }
		else Channel.AttackPowerCoefficient = Formula.Coefficient;
	};
	Add(Physical, PhysicalType, false);
	if (bHasEnchantment && EnchantmentDelivery == EUmbraEnchantmentDelivery::Direct) Add(Enchantment, Element, true);
	return true;
}

bool FUmbraSkillDamageSnapshot::SamplePeriodic(float AP, float& Total, FRandomStream* Random) const
{
	Total = 0.f;
	if (!bEnabled || !bHasEnchantment || EnchantmentDelivery != EUmbraEnchantmentDelivery::Periodic
		|| Element < EUmbraWeaponDamageType::Fire || Element > EUmbraWeaponDamageType::Shadow
		|| !FMath::IsFinite(AP) || AP < 0.f || !FMath::IsFinite(PeriodicDuration) || !FMath::IsFinite(PeriodicInterval)
		|| PeriodicDuration <= 0.f || PeriodicInterval <= 0.f || double(PeriodicDuration) / PeriodicInterval > 10000.
		|| !FMath::IsFinite(Enchantment.Minimum) || !FMath::IsFinite(Enchantment.Maximum)
		|| !FMath::IsFinite(Enchantment.Coefficient) || Enchantment.Minimum < 0.f
		|| Enchantment.Maximum < Enchantment.Minimum || Enchantment.Coefficient < 0.f) return false;
	const double Base = Enchantment.Minimum == Enchantment.Maximum ? Enchantment.Minimum
		: FMath::Lerp(double(Enchantment.Minimum), double(Enchantment.Maximum), double(Random ? Random->FRand() : FMath::FRand()));
	const double Value = Base + double(AP) * Enchantment.Coefficient;
	if (!FMath::IsFinite(Value) || Value > MAX_flt) return false;
	Total = float(Value); return true;
}

FUmbraAttackDamageChannel UmbraSkillDamage::ResolveLava(const UUmbraSweepDefinition* D, float Level, float Seconds)
{
    FUmbraAttackDamageChannel Fire; Fire.Type=EUmbraWeaponDamageType::Fire;
    Fire.BaseDamage=D->RecoveryBurnBaseDPS*Seconds;
    Fire.AbilityPowerCoefficient=D->RecoveryBurnAPCoefficient*Seconds;
    if(D->bUseLavaTotalGrowth)
    {
        const float Share=Seconds/D->RecoveryLavaDuration;
        Fire.BaseDamage=D->LavaTotalBase.GetValueAtLevel(Level)*Share;
        Fire.AbilityPowerCoefficient=D->LavaTotalAPCoefficient.GetValueAtLevel(Level)*Share;
    }
    return Fire;
}
