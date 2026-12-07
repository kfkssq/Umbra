#include "Characters/UmbraEnemyDefenseComponent.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystemComponent.h"
#include "Net/UnrealNetwork.h"

UUmbraEnemyDefenseComponent::UUmbraEnemyDefenseComponent()
{
    SetIsReplicatedByDefault(true);
    PrimaryComponentTick.bCanEverTick = false;
}
void UUmbraEnemyDefenseComponent::Initialize(UAbilitySystemComponent* InASC)
{
    ASC = InASC;
    ResetDefenses();
}
void UUmbraEnemyDefenseComponent::ResetDefenses()
{
    if (!GetOwner()->HasAuthority() || !ASC.IsValid()) return;
    if (auto* Statuses = GetOwner()->FindComponentByClass<UUmbraEnemyStatusComponent>()) Statuses->ClearStatuses();
    const float Health = ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute());
    const double Ratio = FMath::IsFinite(ToughnessLifePerLayer) ? FMath::Clamp(ToughnessLifePerLayer,.01f,100.f) : 1.f;
    const float Layer = FMath::IsFinite(Health) ? float(FMath::Clamp(double(Health)*Ratio,0.,double(MAX_flt)/16.)) : 0.f;
    const float Maximum = Layer * FMath::Clamp(ToughnessLayers,0,16);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessLayerSizeAttribute(),Layer);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxToughnessAttribute(),Maximum);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),Maximum);
    // Legacy values stay empty: two independent defenses must never remain active underneath one bar.
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetPhysicalResilienceAttribute(),0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicalToleranceAttribute(),0.f);
    PhysicalPhase = MagicalPhase = EUmbraDefensePhase::Broken;
    OnRep_Phase();
}
float UUmbraEnemyDefenseComponent::AbsorbDamage(float Damage)
{
    if (!GetOwner()->HasAuthority() || !ASC.IsValid() || !FMath::IsFinite(Damage) || Damage <= 0.f
        || ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f) return 0.f;
    const float Current = ASC->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute());
    const float Absorbed = FMath::Min(Damage,Current);
    if (Absorbed > 0.f) ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),Current-Absorbed);
    return Absorbed;
}
// No combat regeneration: layers are restored only by explicit spawn/leash reset.
void UUmbraEnemyDefenseComponent::Stop() { SetComponentTickEnabled(false); }
void UUmbraEnemyDefenseComponent::OnRep_Phase() { OnChanged.Broadcast(); }
void UUmbraEnemyDefenseComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UUmbraEnemyDefenseComponent,PhysicalPhase);
    DOREPLIFETIME(UUmbraEnemyDefenseComponent,MagicalPhase);
}
