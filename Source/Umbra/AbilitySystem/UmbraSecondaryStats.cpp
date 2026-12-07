#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/UmbraSecondaryRecoveryEffect.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "NativeGameplayTags.h"
#include "Engine/World.h"

UE_DEFINE_GAMEPLAY_TAG_STATIC(Event_LuckyHit, "Event.Combat.LuckyHit");

UUmbraSecondaryRecoveryEffect::UUmbraSecondaryRecoveryEffect()
{
    DurationPolicy = EGameplayEffectDurationType::Instant;
    const auto Add = [this](FGameplayAttribute Attribute, FName Name)
    {
        auto& Modifier = Modifiers.AddDefaulted_GetRef(); Modifier.Attribute = Attribute;
        Modifier.ModifierOp = EGameplayModOp::Additive;
        FSetByCallerFloat Magnitude; Magnitude.DataName = Name; Modifier.ModifierMagnitude = Magnitude;
    };
    Add(UUmbraAttributeSet::GetHealthAttribute(), TEXT("Recovery.Health"));
    Add(UUmbraAttributeSet::GetResourceAttribute(), TEXT("Recovery.Resource"));
}

float UUmbraAbilitySystemComponent::GetHastedCooldown(float BaseSeconds) const
{
    return FMath::Max(0.f, BaseSeconds) * (1.f - FMath::Clamp(GetNumericAttribute(UUmbraAttributeSet::GetCooldownReductionAttribute()), 0.f, .35f)) / (1.f + FMath::Max(0.f, GetNumericAttribute(UUmbraAttributeSet::GetAbilityHasteAttribute())) / 100.f);
}
float UUmbraAbilitySystemComponent::ScaleActiveHealing(float BaseAmount) const
{
    return float(FMath::Min(double(MAX_flt), FMath::Max(0., double(BaseAmount)) * (1. + GetNumericAttribute(UUmbraAttributeSet::GetHealingBonusAttribute()))));
}
void UUmbraAbilitySystemComponent::NotifyLuckyHit(AActor* Target, float SettledLoss)
{
    if (!IsOwnerActorAuthoritative() || !IsValid(Target) || SettledLoss <= 0.f) return;
    FGameplayEventData Event; Event.EventTag = Event_LuckyHit;
    Event.Instigator = GetAvatarActor(); Event.Target = Target; Event.EventMagnitude = SettledLoss;
    OnLuckyHit.Broadcast(Target, SettledLoss);
    HandleGameplayEvent(Event_LuckyHit, &Event);
}
void UUmbraAbilitySystemComponent::StartSecondaryRecovery()
{
    StopSecondaryRecovery();
    if (!IsOwnerActorAuthoritative() || !bAttributesInitialized || !IsActorInfoReady() || !GetWorld()) return;
    LastSecondaryRecoveryTime = GetWorld()->GetTimeSeconds();
    GetWorld()->GetTimerManager().SetTimer(SecondaryRecoveryTimer, this, &ThisClass::PulseSecondaryRecovery, .25f, true);
}
void UUmbraAbilitySystemComponent::StopSecondaryRecovery()
{
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(SecondaryRecoveryTimer);
}
void UUmbraAbilitySystemComponent::PulseSecondaryRecovery()
{
    const double Now = GetWorld()->GetTimeSeconds();
    const double Elapsed = FMath::Max(0., Now - LastSecondaryRecoveryTime); LastSecondaryRecoveryTime = Now;
    const auto* Attributes = GetSet<UUmbraAttributeSet>();
    if (!IsActorInfoReady() || !IsValid(GetAvatarActor()) || !Attributes || Attributes->GetHealth() <= 0.f
        || HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)) return;
    const float Health = float(FMath::Min(double(Attributes->GetMaxHealth() - Attributes->GetHealth()), Elapsed * Attributes->GetHealthRegen()));
    const float Resource = float(FMath::Min(double(Attributes->GetMaxResource() - Attributes->GetResource()), Elapsed * Attributes->GetResourceRegen()));
    if (Health <= 0.f && Resource <= 0.f) return;
    auto Spec = MakeOutgoingSpec(UUmbraSecondaryRecoveryEffect::StaticClass(), 1.f, MakeEffectContext());
    Spec.Data->SetSetByCallerMagnitude(TEXT("Recovery.Health"), FMath::Max(0.f, Health));
    Spec.Data->SetSetByCallerMagnitude(TEXT("Recovery.Resource"), FMath::Max(0.f, Resource));
    ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
}
