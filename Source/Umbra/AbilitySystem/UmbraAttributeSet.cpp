#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraTrollBoss.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "Audio/UmbraDamageAudio.h"
#include "GameplayEffectExtension.h"
#include "Net/UnrealNetwork.h"
#include "AbilitySystem/Damage/UmbraPhysicalDamage.h"
#include "Umbra.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "AbilitySystem/Damage/UmbraDamageNotification.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "GameplayTags/UmbraGameplayTags.h"

UUmbraAttributeSet::UUmbraAttributeSet()
{
	InitMaxHealth(100.f);
	InitHealth(100.f);
	InitMaxResource(100.f);
	InitResource(100.f);
	InitStrength(0.f);
	InitDexterity(0.f);
	InitIntelligence(0.f);
	InitFaith(0.f);
	InitAttackPower(10.f);
	InitAttackSpeed(1.f);
	InitCriticalDamageMultiplier(2.f);
	InitMoveSpeed(500.f);
}

void UUmbraAttributeSet::OnRep_SlashingResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, SlashingResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_BluntResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, BluntResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_PiercingResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, PiercingResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_FireResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, FireResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_LightningResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, LightningResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_ColdResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, ColdResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_RadiantResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, RadiantResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_PoisonResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, PoisonResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_ShadowResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, ShadowResistance, OldValue);
}

void UUmbraAttributeSet::OnRep_Shield(const FGameplayAttributeData& OldValue)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Shield, OldValue);
}

void UUmbraAttributeSet::OnRep_AttackPowerBonus(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, AttackPowerBonus, OldValue);
}
void UUmbraAttributeSet::OnRep_AbilityPowerBonus(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, AbilityPowerBonus, OldValue);
}
void UUmbraAttributeSet::OnRep_MoveSpeedBonus(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MoveSpeedBonus, OldValue);
}
void UUmbraAttributeSet::OnRep_CooldownReduction(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, CooldownReduction, OldValue);
}
void UUmbraAttributeSet::OnRep_ResourceCostReduction(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, ResourceCostReduction, OldValue);
}

void UUmbraAttributeSet::ClampAttribute(const FGameplayAttribute& Attribute, float& Value) const
{
	if (Attribute == GetIncomingDamageAttribute()) return;
    if (Attribute == GetToughnessAttribute())
    { Value = FMath::IsFinite(Value) ? FMath::Clamp(Value, 0.f, GetMaxToughness()) : 0.f; return; }
    if (Attribute == GetMaxPhysicalResilienceAttribute() || Attribute == GetMaxMagicalToleranceAttribute())
    { Value = FMath::IsFinite(Value) ? FMath::Max(1.f, Value) : 1.f; return; }
    if (Attribute == GetPhysicalResilienceAttribute() || Attribute == GetMagicalToleranceAttribute())
    {
        const float Maximum = Attribute == GetPhysicalResilienceAttribute() ? GetMaxPhysicalResilience() : GetMaxMagicalTolerance();
        Value = FMath::IsFinite(Value) ? FMath::Clamp(Value, 0.f, FMath::Max(0.f, Maximum)) : 0.f; return;
    }
	if (!FMath::IsFinite(Value)) Value = Attribute == GetAttackSpeedAttribute() ? 1.f : 0.f;
	if (Attribute == GetMaxHealthAttribute() || Attribute == GetCriticalDamageMultiplierAttribute())
		Value = FMath::Max(Value, 1.f);
	else if (Attribute == GetHealthAttribute())
		Value = FMath::Clamp(Value, 0.f, FMath::Max(1.f, GetMaxHealth()));
	else if (Attribute == GetResourceAttribute())
		Value = FMath::Clamp(Value, 0.f, FMath::Max(0.f, GetMaxResource()));
	else if (Attribute == GetCriticalChanceAttribute() || Attribute == GetDodgeChanceAttribute()
		|| Attribute == GetBlockChanceAttribute() || Attribute == GetBlockReductionAttribute() || Attribute == GetLuckyHitChanceAttribute())
		Value = FMath::Clamp(Value, 0.f, 1.f);
	else if (Attribute == GetAttackSpeedAttribute())
		Value = FMath::Clamp(Value, MinAttackSpeedMultiplier, MaxAttackSpeedMultiplier);
	else
		Value = FMath::Max(Value, 0.f);
}
void UUmbraAttributeSet::PreAttributeBaseChange(const FGameplayAttribute& Attribute, float& NewValue) const
{
	Super::PreAttributeBaseChange(Attribute, NewValue);
	ClampAttribute(Attribute, NewValue);
}
void UUmbraAttributeSet::PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue)
{
	Super::PreAttributeChange(Attribute, NewValue);
	// Also runs when duration/infinite modifiers are added, removed or recalculated.
	ClampAttribute(Attribute, NewValue);
}
void UUmbraAttributeSet::PostAttributeChange(const FGameplayAttribute& Attribute, float OldValue, float NewValue)
{
	Super::PostAttributeChange(Attribute, OldValue, NewValue);
	// Only clip on cap reduction. Never bake all evaluated buffs into BaseValue.
	if (Attribute == GetMaxHealthAttribute() && NewValue < OldValue && GetHealth() > NewValue)
		SetHealth(FMath::Min(Health.GetBaseValue(), NewValue));
    else if (Attribute == GetMaxToughnessAttribute() && NewValue < OldValue && GetToughness() > NewValue)
        SetToughness(FMath::Min(Toughness.GetBaseValue(), NewValue));
	else if (Attribute == GetMaxResourceAttribute() && NewValue < OldValue && GetResource() > NewValue)
		SetResource(FMath::Min(Resource.GetBaseValue(), NewValue));
}
void UUmbraAttributeSet::PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data)
{
	Super::PostGameplayEffectExecute(Data);
	if (Data.EvaluatedData.Attribute == GetIncomingDamageAttribute())
	{
		const float Incoming = GetIncomingDamage();
        // Snapshot before shield/health delegates and before this hit can grant poison.
        const bool bPoisonedBeforeHit = GetOwningAbilitySystemComponent()->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned);
        const bool bFrozenBeforeHit = GetOwningAbilitySystemComponent()->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen);
        const bool bBurningBeforeHit = GetOwningAbilitySystemComponent()->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning);
        // Clear before Shield/Health delegates can synchronously execute another hit.
        SetIncomingDamage(0.f);
        // Also protect behavior-review bosses from legacy effects that bypass UmbraDamage::Apply.
        if (const auto* Boss = Cast<AUmbraTrollBoss>(GetOwningAbilitySystemComponent()->GetAvatarActor()); Boss && Boss->bBehaviorTestOnly) return;
        const double ShieldFactor = 1. + GetShieldStrength();
        const float Absorbed = FMath::IsFinite(Incoming) ? float(FMath::Min(FMath::Max(0., double(Incoming)), double(GetShield()) * ShieldFactor)) : 0.f;
        auto* DefenseAvatar = GetOwningAbilitySystemComponent()->GetAvatarActor();
        auto* Defense = DefenseAvatar ? DefenseAvatar->FindComponentByClass<UUmbraEnemyDefenseComponent>() : nullptr;
        const TOptional<EPhysicalSurface> HitSurface = Defense
            ? TOptional<EPhysicalSurface>(GetToughness() > 0.f ? SurfaceType2 : SurfaceType1)
            : TOptional<EPhysicalSurface>();
        // Existing skill shield is consumed first. Enemy toughness absorbs the remaining
        // already-mitigated hit once, regardless of its channels or legacy poise flags.
        const float ToughnessAbsorbed = Defense ? Defense->AbsorbDamage(Incoming - Absorbed) : 0.f;
        const float Damage = Incoming - Absorbed - ToughnessAbsorbed;
        // Only overflow reaches health/measurement; confirmed toughness hits also produce impact audio.
        if (Absorbed > 0.f)
        {
            SetShield(float(FMath::Max(0., double(GetShield()) - double(Absorbed) / ShieldFactor)));
            if (auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetOwningAbilitySystemComponent())) ASC->NotifyGuardAbsorbed(GetShield() <= 0.f);
        }
		const float HealthBefore = GetHealth();
		const float HealthBaseBefore = Health.GetBaseValue();
		const FUmbraDamageAudio Audio = FUmbraDamageAudio::Capture(GetOwningAbilitySystemComponent(), Data.EffectSpec,
            Damage + ToughnessAbsorbed, HealthBefore, HitSurface);
		const FUmbraDamageNotification Notification = FUmbraDamageNotification::Capture(
			GetOwningAbilitySystemComponent(), Data.EffectSpec, Damage + ToughnessAbsorbed);

		if (FMath::IsFinite(Damage) && Damage > 0.f)
        {
            // Capture before synchronous Health/death delegates; blocked hits never claim credit.
            if (auto* Enemy = Cast<AUmbraEnemyCharacter>(GetOwningAbilitySystemComponent()->GetAvatarActor()))
            {
                auto* SourceASC = Data.EffectSpec.GetContext().GetOriginalInstigatorAbilitySystemComponent();
                Enemy->SetRewardSource(SourceASC ? SourceASC->GetOwnerActor() : nullptr);
            }
            SetHealth(Health.GetBaseValue() - Damage);
            if (auto* Enemy = Cast<AUmbraEnemyCharacter>(GetOwningAbilitySystemComponent()->GetAvatarActor())) Enemy->SetRewardSource(nullptr);
        }
		// Start the impact at health settlement, before measurement/UI callbacks.
		UE_LOG(LogUmbra, Verbose, TEXT("DamageAudioSettlement target=%s damage=%.3f health=%.3f time=%.3f"),
			*GetNameSafe(GetOwningAbilitySystemComponent()->GetAvatarActor()), Damage, GetHealth(), GetWorld()->GetTimeSeconds());
		Audio.Dispatch(GetHealth());
		if (Data.EffectSpec.GetSetByCallerMagnitude(UmbraGameplayTags::Damage_SourcePrimaryAttack, false, 0.f) == 1.f)
		{
			if (UUmbraAbilitySystemComponent* SourceASC = Cast<UUmbraAbilitySystemComponent>(
				Data.EffectSpec.GetContext().GetOriginalInstigatorAbilitySystemComponent()))
			{
				// At very large Health values, a small hit can be below float precision. Count the
				// authoritative GE damage that reached settlement, capped by pre-hit Health.
				const float SettledDamage = FMath::IsFinite(Damage) && FMath::IsFinite(HealthBefore)
					? FMath::Min(FMath::Max(0.f, Damage), FMath::Max(0.f, HealthBefore)) : 0.f;
				SourceASC->RecordPrimaryAttackSettledDamage(SettledDamage,
					GetOwningAbilitySystemComponent()->GetAvatarActor());
			}
			else
			{
				UE_LOG(LogUmbra, Warning, TEXT("Basic attack damage settled without an Umbra source ASC; measurement skipped."));
			}
		}
        // Defense settlement above may have emptied the bar on this same hit.
        if (auto* TargetASC = GetOwningAbilitySystemComponent(); TargetASC && TargetASC->IsOwnerActorAuthoritative())
            if (auto* Avatar = TargetASC->GetAvatarActor())
                if (auto* Statuses = Avatar->FindComponentByClass<UUmbraEnemyStatusComponent>())
                {
                    if (GetHealth() <= 0.f) Statuses->ClearStatuses();
                    else if (FMath::IsFinite(Damage) && Damage + ToughnessAbsorbed > 0.f && HealthBefore > 0.f)
                        Statuses->ReceiveSettledHit(Data.EffectSpec, bPoisonedBeforeHit, Damage, bFrozenBeforeHit, bBurningBeforeHit);
                }

        if (FMath::IsFinite(Damage) && Damage > 0.f && HealthBefore > 0.f)
            if (auto* Enemy = Cast<AUmbraEnemyCharacter>(GetOwningAbilitySystemComponent()->GetAvatarActor()))
                Enemy->ReceiveSettledDamage(Data.EffectSpec, FMath::Min(Damage, HealthBefore));
		Notification.Dispatch();
		if (UmbraPhysicalDamage::IsLoggingEnabled())
		{
			UE_LOG(LogUmbra, Log, TEXT("[DamageHealth] Target=%s GE=%s Incoming=%.3f Health=%.3f->%.3f Base=%.3f->%.3f ObservedLost=%.3f"),
				*GetNameSafe(GetOwningAbilitySystemComponent()->GetAvatarActor()), *GetNameSafe(Data.EffectSpec.Def),
				Damage, HealthBefore, GetHealth(), HealthBaseBefore, Health.GetBaseValue(), HealthBefore - GetHealth());
		}
	}
}
void UUmbraAttributeSet::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Toughness, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MaxToughness, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, ToughnessLayerSize, COND_None, REPNOTIFY_Always);

	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, PhysicalResilience, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MaxPhysicalResilience, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MagicalTolerance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MaxMagicalTolerance, COND_None, REPNOTIFY_Always);

	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Thorn, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, DodgeChance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, BlockChance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, BlockReduction, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, ShieldStrength, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, HealingBonus, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, ShieldGeneration, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, LuckyHitChance, COND_None, REPNOTIFY_Always);

    DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Shield, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, AttackPowerBonus, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, AbilityPowerBonus, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MoveSpeedBonus, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, CooldownReduction, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, ResourceCostReduction, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, SlashingResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, BluntResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, PiercingResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, FireResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, LightningResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, ColdResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, RadiantResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, PoisonResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, ShadowResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Health, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MaxHealth, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, HealthRegen, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Resource, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MaxResource, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, ResourceRegen, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Strength, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Dexterity, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Intelligence, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Faith, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, AttackPower, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, AbilityPower, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, AttackSpeed, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, CriticalChance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, CriticalDamageMultiplier, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, Armor, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MagicResistance, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, AbilityHaste, COND_None, REPNOTIFY_Always);
	DOREPLIFETIME_CONDITION_NOTIFY(UUmbraAttributeSet, MoveSpeed, COND_None, REPNOTIFY_Always);
}
void UUmbraAttributeSet::OnRep_Health(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Health, OldValue);
}
void UUmbraAttributeSet::OnRep_MaxHealth(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MaxHealth, OldValue);
}
void UUmbraAttributeSet::OnRep_HealthRegen(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, HealthRegen, OldValue);
}
void UUmbraAttributeSet::OnRep_Resource(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Resource, OldValue);
}
void UUmbraAttributeSet::OnRep_MaxResource(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MaxResource, OldValue);
}
void UUmbraAttributeSet::OnRep_ResourceRegen(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, ResourceRegen, OldValue);
}
void UUmbraAttributeSet::OnRep_Strength(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Strength, OldValue);
}
void UUmbraAttributeSet::OnRep_Dexterity(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Dexterity, OldValue);
}
void UUmbraAttributeSet::OnRep_Intelligence(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Intelligence, OldValue);
}
void UUmbraAttributeSet::OnRep_Faith(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Faith, OldValue);
}
void UUmbraAttributeSet::OnRep_AttackPower(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, AttackPower, OldValue);
}
void UUmbraAttributeSet::OnRep_AbilityPower(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, AbilityPower, OldValue);
}
void UUmbraAttributeSet::OnRep_AttackSpeed(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, AttackSpeed, OldValue);
}
void UUmbraAttributeSet::OnRep_CriticalChance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, CriticalChance, OldValue);
}
void UUmbraAttributeSet::OnRep_CriticalDamageMultiplier(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, CriticalDamageMultiplier, OldValue);
}
void UUmbraAttributeSet::OnRep_Armor(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Armor, OldValue);
}
void UUmbraAttributeSet::OnRep_MagicResistance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MagicResistance, OldValue);
}
void UUmbraAttributeSet::OnRep_AbilityHaste(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, AbilityHaste, OldValue);
}
void UUmbraAttributeSet::OnRep_MoveSpeed(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MoveSpeed, OldValue);
}

void UUmbraAttributeSet::OnRep_Thorn(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Thorn, OldValue);
}
void UUmbraAttributeSet::OnRep_DodgeChance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, DodgeChance, OldValue);
}
void UUmbraAttributeSet::OnRep_BlockChance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, BlockChance, OldValue);
}
void UUmbraAttributeSet::OnRep_BlockReduction(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, BlockReduction, OldValue);
}
void UUmbraAttributeSet::OnRep_ShieldStrength(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, ShieldStrength, OldValue);
}
void UUmbraAttributeSet::OnRep_HealingBonus(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, HealingBonus, OldValue);
}
void UUmbraAttributeSet::OnRep_ShieldGeneration(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, ShieldGeneration, OldValue);
}
void UUmbraAttributeSet::OnRep_LuckyHitChance(const FGameplayAttributeData& OldValue)
{
	GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, LuckyHitChance, OldValue);
}

void UUmbraAttributeSet::OnRep_PhysicalResilience(const FGameplayAttributeData& OldValue)
{ GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, PhysicalResilience, OldValue); }
void UUmbraAttributeSet::OnRep_MaxPhysicalResilience(const FGameplayAttributeData& OldValue)
{ GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MaxPhysicalResilience, OldValue); }
void UUmbraAttributeSet::OnRep_MagicalTolerance(const FGameplayAttributeData& OldValue)
{ GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MagicalTolerance, OldValue); }
void UUmbraAttributeSet::OnRep_MaxMagicalTolerance(const FGameplayAttributeData& OldValue)
{ GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MaxMagicalTolerance, OldValue); }

void UUmbraAttributeSet::OnRep_Toughness(const FGameplayAttributeData& OldValue)
{ GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, Toughness, OldValue); }

void UUmbraAttributeSet::OnRep_MaxToughness(const FGameplayAttributeData& OldValue)
{ GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, MaxToughness, OldValue); }

void UUmbraAttributeSet::OnRep_ToughnessLayerSize(const FGameplayAttributeData& OldValue)
{ GAMEPLAYATTRIBUTE_REPNOTIFY(UUmbraAttributeSet, ToughnessLayerSize, OldValue); }
