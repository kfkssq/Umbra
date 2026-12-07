#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Audio/UmbraDamageAudioPayload.h"
#include "Audio/UmbraAudioComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraPeriodicEnchantmentComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "Characters/UmbraTrollBoss.h"
#include "Items/UmbraItemDefinition.h"

#include "AbilitySystem/Damage/UmbraPhysicalDamageExecution.h"
#include "AbilitySystem/Damage/UmbraTypedDamageExecution.h"
#include "AbilitySystemComponent.h"
#include "GameplayEffect.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Umbra.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"

namespace
{
    // GAS execution is synchronous. A scoped linked stack preserves the correct cast
    // during nested damage callbacks without storing transient requests on actors.
    struct FReactionScope
    {
        uint32 Token = 0;
        FUmbraDamageRequest Seed{EUmbraDamageSource::Reaction};
        float Fire = 0.f, Poison = 0.f;
        const FReactionScope* Previous = nullptr;
    };
    thread_local const FReactionScope* ActiveReactionScope = nullptr;
    thread_local uint32 NextReactionToken = 0;
}

bool UmbraDamage::BuildReaction(const FGameplayEffectSpec& Trigger, EUmbraWeaponDamageType Element, float Multiplier, FUmbraDamageRequest& Out)
{
    if (!FMath::IsFinite(Multiplier) || Multiplier <= 0.f) return false;
    for (auto* Scope = ActiveReactionScope; Scope; Scope = Scope->Previous)
    {
        if (float(Scope->Token) != Trigger.GetSetByCallerMagnitude(TEXT("Umbra.Reaction.Scope"), false, 0.f)) continue;
        const float Base = (Element == EUmbraWeaponDamageType::Fire ? Scope->Fire : Scope->Poison) * Multiplier;
        if (!FMath::IsFinite(Base) || Base <= 0.f) return false;
        Out = Scope->Seed;
        auto& Channel = Out.Config.Typed.Channels.AddDefaulted_GetRef();
        Channel.Type = EUmbraWeaponDamageType::Fire; Channel.BaseDamage = Base;
        return true;
    }
    return false;
}

bool UmbraDamage::CaptureOffense(UAbilitySystemComponent* Source,FUmbraDamageRequest& Request)
{
    if (Request.bOffenseCaptured) return true;
    if (!Source || !Source->IsOwnerActorAuthoritative() || (Request.Config.Typed.Model!=EUmbraDamageModel::ExplicitChannels && !Request.SkillDamage.bEnabled)) return false;
    Request.CapturedAD=Source->GetNumericAttribute(UUmbraAttributeSet::GetAttackPowerAttribute());
    Request.CapturedAP=Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute());
    Request.CapturedCriticalChance=Source->GetNumericAttribute(UUmbraAttributeSet::GetCriticalChanceAttribute());
    Request.CapturedCriticalMultiplier=Source->GetNumericAttribute(UUmbraAttributeSet::GetCriticalDamageMultiplierAttribute());
    Request.CapturedLuckyChance=Source->GetNumericAttribute(UUmbraAttributeSet::GetLuckyHitChanceAttribute());
    if (!FMath::IsFinite(Request.CapturedAD+Request.CapturedAP+Request.CapturedCriticalChance+Request.CapturedCriticalMultiplier+Request.CapturedLuckyChance)) return false;
    if (const auto* Owner=Source->GetOwnerActor())
        if (const auto* Equipment=Owner->FindComponentByClass<UUmbraEquipmentComponent>())
        { if (Equipment->bEnableEquipment && !Equipment->IsReadyForCombat()) return false; Request.CapturedLevel=Equipment->CharacterLevel; }
    Source->GetOwnedGameplayTags(Request.CapturedSourceTags);
    if (!UmbraDamageBonuses::Capture(Source,Request.CapturedBonuses)) return false;
    EUmbraWeaponDamageType Element; float Coefficient=0.f, Base=0.f;
    if (Request.Source==EUmbraDamageSource::BasicAttack)
        if (const auto* ASC=Cast<UUmbraAbilitySystemComponent>(Source); ASC && ASC->ReadFocusEnchantment(Element,Coefficient,&Base))
        {
            auto* Channel=Request.Config.Typed.Channels.FindByPredicate([&](const auto& C){return C.Type==Element;});
            if (!Channel) { Channel=&Request.Config.Typed.Channels.AddDefaulted_GetRef(); Channel->Type=Element; }
            Channel->AbilityPowerCoefficient+=Coefficient; Channel->BaseDamage+=Base;
            Request.bCapturedFocus=ASC->ReadFocusStatusPayload(Request.CapturedFocusPayload,Request.CapturedFocusDefinition);
        }
    Request.bOffenseCaptured=true; return true;
}

bool UmbraDamage::Apply(UAbilitySystemComponent* Source, UAbilitySystemComponent* Target,
	const FUmbraDamageRequest& Request)
{
	if (!IsValid(Source) || !IsValid(Target) || !Source->IsOwnerActorAuthoritative() || !Target->IsOwnerActorAuthoritative())
	{
		return false;
	}
	if ((Request.Source != EUmbraDamageSource::BasicAttack && Request.Source != EUmbraDamageSource::Skill
		&& Request.Source != EUmbraDamageSource::LegacyUnspecified && Request.Source != EUmbraDamageSource::Reaction)
		|| (Request.bRecordPrimaryAttackDamage && Request.Source != EUmbraDamageSource::BasicAttack))
	{
		UE_LOG(LogUmbra, Error, TEXT("Damage: invalid source classification or primary measurement marker; hit rejected."));
		return false;
	}
    // The boss behavior-review mode rejects the complete hit before damage, statuses or reflection.
    for (const auto* ASC : {Source, Target})
        if (const auto* Boss = Cast<AUmbraTrollBoss>(ASC->GetAvatarActor()); Boss && Boss->bBehaviorTestOnly) return false;
	FUmbraPhysicalDamageConfig Config = Request.Config;
    if (Request.Source == EUmbraDamageSource::Reaction)
    {
        if (Config.Typed.Model != EUmbraDamageModel::ExplicitChannels || Config.Typed.bCanCritical
            || Request.SkillDamage.bEnabled || Request.bIndependentPeriodicDamage
            || Request.bReflectedDamage) return false;
        for (const auto& Channel : Config.Typed.Channels)
            if (Channel.AttackPowerCoefficient != 0.f || Channel.AbilityPowerCoefficient != 0.f) return false;
    }
	if (Request.bEnchantmentPeriodicDamage && (!Request.bIndependentPeriodicDamage
		|| Request.Source != EUmbraDamageSource::Skill || !Request.SkillDefinition)) return false;
    if (Request.bStatusPeriodicDamage && !Request.bEnchantmentPeriodicDamage) return false;
	if (Request.bEnchantmentPeriodicDamage)
		for (const auto& Channel : Config.Typed.Channels)
			if (Channel.AttackPowerCoefficient != 0.f || Channel.AbilityPowerCoefficient != 0.f) return false;
	const bool bAttachPeriodic = Request.SkillDamage.bEnabled && Request.SkillDamage.bHasEnchantment
		&& Request.SkillDamage.EnchantmentDelivery == EUmbraEnchantmentDelivery::Periodic;
	float PeriodicTotal = 0.f;
	if (Request.Source == EUmbraDamageSource::Skill && Request.SkillDefinition && Request.SkillDefinition->bUseLevelDamage
		&& !Request.SkillDamage.bEnabled && !Request.bIndependentPeriodicDamage) return false;
	if (Request.bIndependentPeriodicDamage && (Request.Source != EUmbraDamageSource::Skill || Request.SkillDamage.bEnabled
		|| Config.Typed.Model != EUmbraDamageModel::ExplicitChannels || Config.Typed.bCanCritical)) return false;
	if (Request.SkillDamage.bEnabled)
	{
		if (Request.Source != EUmbraDamageSource::Skill || !Request.SkillDamage.Sample(Config.Typed)) return false;
		if (bAttachPeriodic && (!Request.SkillDefinition || !Request.SkillDamage.SamplePeriodic(
			Request.bOffenseCaptured ? Request.CapturedAP : Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute()), PeriodicTotal))) return false;
	}
	// Both offensive and defensive attributes can be transient during an equipment transaction.
	for (const UAbilitySystemComponent* Participant : {Source, Target})
	{
		if ((Request.bEnchantmentPeriodicDamage || Request.bOffenseCaptured || Request.Source == EUmbraDamageSource::Reaction) && Participant == Source) continue;
		if (const AActor* Owner = Participant->GetOwnerActor())
			if (const auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>();
				Equipment && Equipment->bEnableEquipment && !Equipment->IsReadyForCombat()) return false;
	}
	if (const AActor* Owner = Source->GetOwnerActor(); Owner && !Request.bEnchantmentPeriodicDamage && !Request.bOffenseCaptured && Request.Source != EUmbraDamageSource::Reaction)
	{
		if (const auto* Derived = Owner->FindComponentByClass<UUmbraDerivedStatsComponent>();
			Derived && Derived->bUseWeaponDerivedPower
			&& (!Derived->IsDerivedPowerActive() || Derived->IsPublishing() || !Derived->GetSnapshot().bValid))
			return false;
	}
    EUmbraWeaponDamageType FocusElement=EUmbraWeaponDamageType::Fire;float FocusCoefficient=0.f, FocusBase=0.f;
    const auto* FocusASC=Cast<UUmbraAbilitySystemComponent>(Source);
    const bool bLiveFocus=Request.Source==EUmbraDamageSource::BasicAttack && !Request.bReflectedDamage && !Request.bOffenseCaptured && FocusASC && FocusASC->ReadFocusEnchantment(FocusElement,FocusCoefficient,&FocusBase);
    const bool bFocusElement=bLiveFocus || (Request.Source==EUmbraDamageSource::BasicAttack && Request.bOffenseCaptured && Request.bCapturedFocus);
    if (Request.bOffenseCaptured && Request.bCapturedFocus) FocusElement=Request.CapturedFocusPayload.Element;
    if(bLiveFocus && Config.Typed.Model==EUmbraDamageModel::ExplicitChannels)
    {
        auto* Channel=Config.Typed.Channels.FindByPredicate([&](const auto& C){return C.Type==FocusElement;});
        if(!Channel){Channel=&Config.Typed.Channels.AddDefaulted_GetRef();Channel->Type=FocusElement;}
        Channel->AbilityPowerCoefficient+=FocusCoefficient; Channel->BaseDamage+=FocusBase;
    }
	const bool bTyped = Config.Typed.Model != EUmbraDamageModel::Legacy;
	if (!bTyped && Config.DamageType != EUmbraDamageType::Physical && Config.DamageType != EUmbraDamageType::Magical)
	{
		UE_LOG(LogUmbra, Error, TEXT("Damage: invalid configured damage type %d; hit rejected."), int32(Config.DamageType));
		return false;
	}
	const TSubclassOf<UGameplayEffect> EffectClass = bTyped ? TSubclassOf<UGameplayEffect>(UUmbraTypedDamageEffect::StaticClass()) : Request.EffectClass;
	const UGameplayEffect* Effect = EffectClass ? EffectClass.GetDefaultObject() : nullptr;
	if (!Effect || Effect->DurationPolicy != EGameplayEffectDurationType::Instant
		|| !Effect->Modifiers.IsEmpty() || Effect->Executions.Num() != 1
		|| Effect->Executions[0].CalculationClass != (bTyped ? UUmbraTypedDamageExecution::StaticClass() : UUmbraPhysicalDamageExecution::StaticClass()))
	{
		UE_LOG(LogUmbra, Error, TEXT("Physical damage GE %s must be Instant, have no Modifiers, and exactly one UmbraPhysicalDamageExecution. Remove legacy Health/IncomingDamage modifiers."),
			*GetNameSafe(Request.EffectClass));
		return false;
	}
	FGameplayEffectContextHandle Context = Source->MakeEffectContext();
	Context.AddSourceObject(Request.Source == EUmbraDamageSource::Skill && Request.SkillDefinition
        ? static_cast<const UObject*>(Request.SkillDefinition) : Source->GetAvatarActor());
	const FGameplayEffectSpecHandle Spec = Source->MakeOutgoingSpec(EffectClass, Request.SkillDamage.bEnabled ? Request.SkillDamage.Level : Request.Level, Context);
	if (!Spec.IsValid()) return false;
	if (bTyped)
	{
		if (Request.Source == EUmbraDamageSource::LegacyUnspecified
			|| !UmbraTypedDamage::Prepare(Source, Target, Config.Typed, *Spec.Data.Get()))
		{
			UE_LOG(LogUmbra, Error, TEXT("Typed damage: invalid configuration, source classification or derived inputs; hit rejected."));
			return false;
		}
	}
	else
	{
		Spec.Data->SetSetByCallerMagnitude(UmbraGameplayTags::Damage_Type, float(Config.DamageType));
		Spec.Data->SetSetByCallerMagnitude(UmbraGameplayTags::Damage_AbilityPowerCoefficient, Config.AbilityPowerCoefficient);
		Spec.Data->SetSetByCallerMagnitude(UmbraGameplayTags::Damage_AttackPowerCoefficient, Config.AttackPowerCoefficient);
	}
	if (bLiveFocus && Config.Typed.Model==EUmbraDamageModel::WeaponChannels)
    {
        const auto BaseKey=UmbraTypedDamage::BaseName(int32(FocusElement));
        const auto APKey=UmbraTypedDamage::APName(int32(FocusElement));
        Spec.Data->SetSetByCallerMagnitude(BaseKey,Spec.Data->GetSetByCallerMagnitude(BaseKey,false,0.f)+FocusBase);
        Spec.Data->SetSetByCallerMagnitude(APKey,Spec.Data->GetSetByCallerMagnitude(APKey,false,0.f)+FocusCoefficient);
    }
	if (Request.Source == EUmbraDamageSource::BasicAttack)
		Spec.Data->AddDynamicAssetTag(UmbraGameplayTags::Damage_Source_BasicAttack);
	else if (Request.Source == EUmbraDamageSource::Skill || Request.Source == EUmbraDamageSource::Reaction)
		Spec.Data->AddDynamicAssetTag(UmbraGameplayTags::Damage_Source_Skill);
    if (Request.bOffenseCaptured)
    {
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Offense.Captured"),1.f);
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Offense.AD"),Request.CapturedAD);
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Offense.AP"),Request.CapturedAP);
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Offense.Chance"),Request.CapturedCriticalChance);
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Offense.Crit"),Request.CapturedCriticalMultiplier);
        const auto* Rules=Config.Typed.Rules ? Config.Typed.Rules.Get() : GetDefault<UUmbraDamageRules>();
        if (Rules->bUsePercentageResistance)
            Spec.Data->SetSetByCallerMagnitude(UmbraTypedDamage::DefenseKName,Rules->DefenseK+Rules->DefenseKPerAttackerLevel*FMath::Max(1,Request.CapturedLevel));
        for (int32 Variant=0;Variant<4;++Variant)
        {
            FUmbraDamageBuckets Buckets;
            if (!UmbraDamageBonuses::EvaluateCaptured(Request.CapturedBonuses,Request.CapturedSourceTags,Target,*Spec.Data.Get(),(Variant&1)!=0,(Variant&2)!=0,Buckets)) return false;
            for (int32 Index=0;Index<9;++Index)
            {
                Spec.Data->SetSetByCallerMagnitude(FName(*FString::Printf(TEXT("Umbra.Offense.A.%d.%d"),Variant,Index)),float(Buckets.Additive[Index]));
                Spec.Data->SetSetByCallerMagnitude(FName(*FString::Printf(TEXT("Umbra.Offense.X.%d.%d"),Variant,Index)),float(Buckets.Multiplicative[Index]));
            }
        }
    }
	const bool bDirect = !Request.bIndependentPeriodicDamage && !Request.bReflectedDamage && Request.Source != EUmbraDamageSource::Reaction;
    if (Request.Source == EUmbraDamageSource::Reaction)
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Damage.SourceReaction"), 1.f);
    FUmbraHitReactionConfig Reaction;
    if (Request.Source==EUmbraDamageSource::Skill && Request.SkillDefinition)
    {
        Reaction=Request.SkillDamage.bControlCaptured ? Request.SkillDamage.Reaction : Request.SkillDefinition->HitReaction;
        const auto& Phases=Request.SkillDamage.bControlCaptured ? Request.SkillDamage.ReactionPhases : Request.SkillDefinition->HitReactionPhases;
        if (const auto* Override=Phases.Find(Request.ReactionPhase)) Reaction=*Override;
    }
    FUmbraDefenseHitConfig DefenseHit = Request.Config.DefenseHit;
    if (Request.Source == EUmbraDamageSource::Skill && Request.SkillDefinition)
        DefenseHit = Request.SkillDamage.bDefenseCaptured ? Request.SkillDamage.DefenseHit : Request.SkillDefinition->DefenseHit;
    if (!Reaction.bConsumesPoise) DefenseHit.Type=EUmbraDefenseHit::None;
    if (bDirect)
    {
        // Distinct from Status.Direct: ordinary physical basic attacks also build boss stance.
        Spec.Data->SetSetByCallerMagnitude(FName(TEXT("Umbra.Damage.Direct")), 1.f);
        Spec.Data->SetSetByCallerMagnitude(FName(TEXT("Umbra.Defense.Hit")), float(DefenseHit.Type));
        Spec.Data->SetSetByCallerMagnitude(FName(TEXT("Umbra.Defense.Interval")), DefenseHit.MinimumInterval);
    }
	const auto RollChance = [](float Chance) { return Chance >= 1.f || (Chance > 0.f && FMath::FRand() < Chance); };
	if (Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f) return false;
	if (bDirect && RollChance(Target->GetNumericAttribute(UUmbraAttributeSet::GetDodgeChanceAttribute()))) return true;
	float BlockRetention = 1.f;
	if (bDirect && RollChance(Target->GetNumericAttribute(UUmbraAttributeSet::GetBlockChanceAttribute())))
		BlockRetention -= FMath::Clamp(Target->GetNumericAttribute(UUmbraAttributeSet::GetBlockReductionAttribute()), 0.f, 1.f);
	Spec.Data->SetSetByCallerMagnitude(FName(TEXT("Umbra.Damage.BlockRetention")), BlockRetention);
	const float Thorn = bDirect ? Target->GetNumericAttribute(UUmbraAttributeSet::GetThornAttribute()) : 0.f;
	const float LuckyChance = bDirect ? (Request.bOffenseCaptured ? Request.CapturedLuckyChance : Source->GetNumericAttribute(UUmbraAttributeSet::GetLuckyHitChanceAttribute())) : 0.f;
	FUmbraDamageAudioDescriptor Audio;
	if (Request.Source == EUmbraDamageSource::Skill && Request.SkillDefinition)
	{
		Audio = Request.SkillDamage.bAudioCaptured ? Request.SkillDamage.Audio : Request.SkillDefinition->DamageAudio;
		const auto& Phases = Request.SkillDamage.bAudioCaptured ? Request.SkillDamage.AudioPhases : Request.SkillDefinition->DamageAudioPhases;
		if (const auto* Override = Phases.Find(Request.AudioPhase)) Audio = *Override;
	}
	else if (Request.Source == EUmbraDamageSource::BasicAttack)
	{
		if (const auto* Component = UUmbraAudioComponent::Find(Source->GetAvatarActor()))
		{
			const auto Weapon = Component->GetContext().Weapon;
			if (Weapon == EUmbraWeaponType::OneHandedSword || Weapon == EUmbraWeaponType::TwoHandedSword || Weapon == EUmbraWeaponType::Rapier)
			{ Audio.Form = EUmbraDamageAudioForm::Slash; Audio.Style = EUmbraDamageAudioStyle::Sword; }
		}
	}
	if (Request.bOverrideDamageAudio) Audio = Request.DamageAudioOverride;
	if (Request.bReflectedDamage) { Audio.Form = EUmbraDamageAudioForm::Blunt; Audio.bFireLayer = false; }
	UmbraDamageAudioPayload::Write(*Spec.Data.Get(), Audio, Request.AudioPhase);
    if (Request.bSuppressImpactAudio) Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Audio.SuppressImpact"), 1.f);
	if (Request.bRecordPrimaryAttackDamage)
		Spec.Data->SetSetByCallerMagnitude(UmbraGameplayTags::Damage_SourcePrimaryAttack, 1.f);
    // Periodic ticks and reflection must not apply or refresh statuses.
    const bool bStatusEligible=bDirect && (Request.Source==EUmbraDamageSource::Skill || bFocusElement);
    if (bStatusEligible) Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Status.Direct"), 1.f);
    if (bFocusElement) Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Status.AllowedElement"),float(FocusElement)+1.f);
    // Periodic enchantments travel on the initial hit, whose typed result is physical only.
    // Preserve the sampled cast payload without re-rolling or reading current equipment.
    if (bDirect && bAttachPeriodic && FMath::IsFinite(PeriodicTotal) && PeriodicTotal > 0.f)
    {
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Status.PeriodicElement"), float(Request.SkillDamage.Element) + 1.f);
        Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Status.PeriodicDuration"), Request.SkillDamage.PeriodicDuration);
    }
    if (Request.bStatusPeriodicDamage) Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Damage.StatusPeriodic"), 1.f);

	const float ToughnessBefore=Target->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute());
	const float HealthBeforeControl=Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
	const float Before = Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())
		+ Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute());
	auto* TargetStatuses = Target->GetAvatarActor() ? Target->GetAvatarActor()->FindComponentByClass<UUmbraEnemyStatusComponent>() : nullptr;
    const uint32 ReactionsBefore = TargetStatuses ? TargetStatuses->GetPoisonFireCount() : 0;
    const uint32 ThermalBefore = TargetStatuses ? TargetStatuses->GetThermalRemovalCount() : 0;
    FReactionScope ReactionScope;
    // GAS may deep-copy effect contexts. An exactly representable local token
    // survives the spec copy and is valid only while this synchronous scope lives.
    NextReactionToken = NextReactionToken % 0xFFFFFFu + 1u;
    ReactionScope.Token = NextReactionToken;
    Spec.Data->SetSetByCallerMagnitude(TEXT("Umbra.Reaction.Scope"), float(ReactionScope.Token));
    ReactionScope.Previous = ActiveReactionScope;
    if (bStatusEligible)
    {
        auto& Seed = ReactionScope.Seed;
        Seed = Request;
        Seed.Source = EUmbraDamageSource::Reaction;
        Seed.Config = Config;
        Seed.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
        Seed.Config.Typed.Channels.Reset();
        Seed.Config.Typed.bCanCritical = false;
        Seed.Config.Typed.bUseDamageBuckets = true;
        Seed.Config.Typed.WeaponMultiplier = 1.f;
        Seed.SkillDamage = {};
        Seed.bRecordPrimaryAttackDamage = false;
        Seed.bCapturedFocus = false;
        if (!Seed.bOffenseCaptured && Request.Source == EUmbraDamageSource::Skill && Request.SkillDamage.bReactionOffenseCaptured)
        {
            Seed.bOffenseCaptured = true;
            Seed.CapturedAP = Request.SkillDamage.ReactionAP;
            Seed.CapturedLevel = Request.SkillDamage.ReactionAttackerLevel;
            Seed.CapturedSourceTags = Request.SkillDamage.ReactionSourceTags;
            Seed.CapturedBonuses = Request.SkillDamage.ReactionBonuses;
        }
        if (!Seed.bOffenseCaptured && !CaptureOffense(Source, Seed)) return false;
        for (const auto& Channel : Config.Typed.Channels)
        {
            const float Total = Channel.BaseDamage + Seed.CapturedAP * Channel.AbilityPowerCoefficient;
            if (Channel.Type == EUmbraWeaponDamageType::Fire) ReactionScope.Fire += Total;
            if (Channel.Type == EUmbraWeaponDamageType::Poison) ReactionScope.Poison += Total;
        }
        if (bAttachPeriodic)
        {
            const float SampledAP = Request.bOffenseCaptured ? Request.CapturedAP : Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute());
            const float CastTotal = PeriodicTotal + (Seed.CapturedAP - SampledAP) * Request.SkillDamage.Enchantment.Coefficient;
            if (Request.SkillDamage.Element == EUmbraWeaponDamageType::Fire) ReactionScope.Fire = CastTotal;
            if (Request.SkillDamage.Element == EUmbraWeaponDamageType::Poison) ReactionScope.Poison = CastTotal;
        }
        if (bFocusElement)
        {
            FUmbraSkillDamageSnapshot Focus = Request.CapturedFocusPayload;
            const UUmbraSweepDefinition* Definition = Request.CapturedFocusDefinition;
            if (!Request.bOffenseCaptured && !FocusASC->ReadFocusStatusPayload(Focus, Definition)) return false;
            // Focus base is resolved by the providing skill, never the weapon channel.
            const float Total = Focus.Enchantment.Minimum + Seed.CapturedAP * Focus.Enchantment.Coefficient;
            ReactionScope.Fire = Focus.Element == EUmbraWeaponDamageType::Fire ? Total : 0.f;
            ReactionScope.Poison = Focus.Element == EUmbraWeaponDamageType::Poison ? Total : 0.f;
        }
    }
    TGuardValue<const FReactionScope*> ReactionGuard(ActiveReactionScope, &ReactionScope);
    Source->ApplyGameplayEffectSpecToTarget(*Spec.Data.Get(), Target);
    const bool bReactionConsumed = TargetStatuses && TargetStatuses->GetPoisonFireCount() != ReactionsBefore;
    const bool bThermalRemoved = TargetStatuses && TargetStatuses->GetThermalRemovalCount() != ThermalBefore;
	const float SettledLoss = FMath::Max(0.f, Before - Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())
		- Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()));
	if (bDirect && !bThermalRemoved
		&& Target->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute())<=0.f
        && (Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<HealthBeforeControl || ToughnessBefore>0.f))
		if (auto* Avatar=Target->GetAvatarActor())
			if (auto* Control=Avatar->FindComponentByClass<UUmbraEnemyControlComponent>())
                Control->ApplyHitReaction(Reaction,Source->GetAvatarActor(),Request.bHasReactionOrigin ? Request.ReactionOrigin
                    : Source->GetAvatarActor() ? Source->GetAvatarActor()->GetActorLocation() : Avatar->GetActorLocation(),
                    Request.ReactionFacing.IsNearlyZero() && Source->GetAvatarActor() ? Source->GetAvatarActor()->GetActorForwardVector() : Request.ReactionFacing,
                    Request.SkillDamage.ControlCastId);
    const bool bStatusElement = Request.SkillDamage.Element == EUmbraWeaponDamageType::Fire || Request.SkillDamage.Element == EUmbraWeaponDamageType::Poison;
    const FGameplayTag PayloadTag = Request.SkillDamage.Element == EUmbraWeaponDamageType::Fire
        ? UmbraGameplayTags::State_Burning : UmbraGameplayTags::State_Poisoned;
	if (bAttachPeriodic && !bThermalRemoved && !bReactionConsumed
        && Target->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute())<=0.f
        && (Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())
		+ Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()) < Before || ToughnessBefore>0.f))
		UUmbraPeriodicEnchantmentComponent::Attach(Source, Target, Request.SkillDefinition, Request.SkillDamage, Config.Typed.Rules, PeriodicTotal,
            TargetStatuses && bStatusElement && Target->HasMatchingGameplayTag(PayloadTag));
    // Direct elemental skill damage previously only granted a visual tag. Its
    // status DOT uses the already level-resolved AP coefficient, never the direct
    // hit's base damage or its post-defense result. Periodic skills use one payload.
    if (bStatusEligible && !bAttachPeriodic && !bThermalRemoved && TargetStatuses && bStatusElement
        && Request.SkillDamage.bEnabled && Request.SkillDamage.bHasEnchantment && Request.SkillDefinition
        && !bReactionConsumed
        && Target->HasMatchingGameplayTag(PayloadTag)
        && Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) > 0.f
        && Target->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute()) <= 0.f
        && (Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) < HealthBeforeControl || ToughnessBefore > 0.f))
    {
        auto Payload = Request.SkillDamage;
        Payload.EnchantmentDelivery = EUmbraEnchantmentDelivery::Periodic;
        Payload.Enchantment.Minimum = Payload.Enchantment.Maximum = Payload.StatusDamageBase;
        Payload.PeriodicDuration = Payload.Element == EUmbraWeaponDamageType::Fire ? TargetStatuses->BurningDuration : TargetStatuses->PoisonedDuration;
        Payload.PeriodicInterval = TargetStatuses->StatusDamageInterval;
        const float AP = Request.bOffenseCaptured ? Request.CapturedAP : Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute());
        float StatusTotal = 0.f;
        if (Payload.SamplePeriodic(AP, StatusTotal))
            UUmbraPeriodicEnchantmentComponent::Attach(Source, Target, Request.SkillDefinition, Payload, Config.Typed.Rules, StatusTotal, true);
    }
    // Older explicit skill channels and Focus-enhanced basic attacks still have
    // an authored skill AP coefficient; preserve that source instead of inventing
    // a universal coefficient for plain elemental weapons.
    if (bStatusEligible && !bAttachPeriodic && !bThermalRemoved && !bReactionConsumed && TargetStatuses && !Request.SkillDamage.bEnabled
        && Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())>0.f
        && Target->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute())<=0.f
        && (Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<HealthBeforeControl || ToughnessBefore>0.f))
    {
        const auto AttachAuthoredStatus = [&](FUmbraSkillDamageSnapshot Payload, const UUmbraSweepDefinition* Definition)
        {
            const bool bFire=Payload.Element==EUmbraWeaponDamageType::Fire;
            if (!Definition || (!bFire && Payload.Element!=EUmbraWeaponDamageType::Poison) || (!bFire && bReactionConsumed)) return;
            if (!Target->HasMatchingGameplayTag(bFire ? UmbraGameplayTags::State_Burning : UmbraGameplayTags::State_Poisoned)) return;
            Payload.EnchantmentDelivery=EUmbraEnchantmentDelivery::Periodic;
            Payload.PeriodicDuration=bFire ? TargetStatuses->BurningDuration : TargetStatuses->PoisonedDuration;
            Payload.PeriodicInterval=TargetStatuses->StatusDamageInterval;
            const float AP=Request.bOffenseCaptured ? Request.CapturedAP : Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute());
            float Total=0.f;
            if (Payload.SamplePeriodic(AP,Total)) UUmbraPeriodicEnchantmentComponent::Attach(Source,Target,Definition,Payload,Config.Typed.Rules,Total,true);
        };
        if (bFocusElement)
        {
            FUmbraSkillDamageSnapshot Payload; const UUmbraSweepDefinition* Definition=nullptr;
            if (Request.bOffenseCaptured) AttachAuthoredStatus(Request.CapturedFocusPayload,Request.CapturedFocusDefinition);
            else if (FocusASC->ReadFocusStatusPayload(Payload,Definition)) AttachAuthoredStatus(Payload,Definition);
        }
        else if (Request.Source==EUmbraDamageSource::Skill && Request.SkillDefinition && Config.Typed.Model==EUmbraDamageModel::ExplicitChannels)
        {
            for (const auto& Channel : Config.Typed.Channels)
            {
                if (Channel.Type!=EUmbraWeaponDamageType::Fire && Channel.Type!=EUmbraWeaponDamageType::Poison) continue;
                FUmbraSkillDamageSnapshot Payload; Payload.bEnabled=Payload.bHasEnchantment=true;
                Payload.Enchantment.Minimum=Payload.Enchantment.Maximum=Request.SkillDefinition->StatusDamageBase.GetValueAtLevel(Request.Level);
                Payload.Level=Request.Level;Payload.Element=Channel.Type;Payload.Enchantment.Coefficient=Channel.AbilityPowerCoefficient;
                AttachAuthoredStatus(Payload,Request.SkillDefinition);
            }
        }
    }
    if (Request.SkillDamage.bEnabled && Request.SkillDamage.bHasEnchantment && Request.SkillDamage.EnchantmentHitEffect
		&& IsValid(Target->GetAvatarActor()) && Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())
		+ Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()) < Before)
		if (auto* UmbraASC = Cast<UUmbraAbilitySystemComponent>(Source))
			UmbraASC->MulticastEnchantmentImpact(Request.SkillDamage.EnchantmentHitEffect, Target->GetAvatarActor()->GetActorLocation());
	if (bDirect && SettledLoss > 0.f)
	{
		if (RollChance(LuckyChance))
			if (auto* UmbraASC = Cast<UUmbraAbilitySystemComponent>(Source)) UmbraASC->NotifyLuckyHit(Target->GetAvatarActor(), SettledLoss);
		if (Thorn > 0.f && IsValid(Source) && IsValid(Target) && Source != Target
			&& Source->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) > 0.f)
		{
			FUmbraDamageRequest Reflection(EUmbraDamageSource::Skill); Reflection.bReflectedDamage = true;
			Reflection.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
			Reflection.Config.Typed.bCanCritical = false; Reflection.Config.Typed.bUseDamageBuckets = false;
			Reflection.Config.Typed.Rules = Config.Typed.Rules;
			auto& Channel = Reflection.Config.Typed.Channels.AddDefaulted_GetRef();
			Channel.Type = EUmbraWeaponDamageType::Blunt; Channel.BaseDamage = Thorn;
			UmbraDamage::Apply(Target, Source, Reflection);
		}
	}
	return true;
}
