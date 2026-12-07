#include "UmbraSkillEditorLibrary.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "GameplayEffect.h"
#include "Engine/World.h"
bool UUmbraSkillEditorLibrary::ApplySkillAudioTestDamage(AActor* Target,float Damage)
{
    if (!Target || !Target->HasAuthority() || Target->GetWorld()->WorldType!=EWorldType::PIE || !FMath::IsFinite(Damage) || Damage<=0.f) return false;
    auto* ASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target);
    if (!ASC) return false;
    auto* GE=NewObject<UGameplayEffect>();
    GE->DurationPolicy=EGameplayEffectDurationType::Instant;
    auto& Modifier=GE->Modifiers.AddDefaulted_GetRef();
    Modifier.Attribute=UUmbraAttributeSet::GetIncomingDamageAttribute();
    Modifier.ModifierOp=EGameplayModOp::Additive;
    Modifier.ModifierMagnitude=FScalableFloat(Damage);
    ASC->ApplyGameplayEffectToSelf(GE,1.f,ASC->MakeEffectContext());
    return true;
}

#include "Characters/UmbraPlayerCharacter.h"
bool UUmbraSkillEditorLibrary::StartAudioTestAttack(AActor* Player,AActor* Target)
{
    auto* Character=Cast<AUmbraPlayerCharacter>(Player);
    return Character && Target && Character->HasAuthority() && Character->GetWorld()->WorldType==EWorldType::PIE
        && Character->TryActivatePrimaryAttack(Target,false);
}
