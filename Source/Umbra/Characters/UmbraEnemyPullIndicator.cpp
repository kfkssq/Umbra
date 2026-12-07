#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Components/CapsuleComponent.h"
#include "Components/DecalComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

void UUmbraEnemyControlComponent::DestroyPullIndicator()
{
    if (IsValid(PullIndicator)) PullIndicator->DestroyComponent();
    PullIndicator=nullptr; PullIndicatorMID=nullptr; PullIndicatorStrength=0.f;
}

void UUmbraEnemyControlComponent::UpdatePullIndicator(float Delta)
{
    auto* Enemy=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!Enemy || Enemy->IsDead() || GetNetMode()==NM_DedicatedServer || !PullIndicatorMaterial)
    { DestroyPullIndicator(); return; }
    const bool bPulling=State==EUmbraEnemyControlState::Pulled;
    if (bPulling && !IsValid(PullIndicator))
    {
        PullIndicator=NewObject<UDecalComponent>(Enemy);
        PullIndicator->ComponentTags.Add(TEXT("Umbra.PullIndicator"));
        PullIndicator->SetDecalMaterial(PullIndicatorMaterial);
        PullIndicator->SetFadeScreenSize(0.f);
        PullIndicator->RegisterComponent();
        PullIndicatorMID=PullIndicator->CreateDynamicMaterialInstance();
    }
    if (!IsValid(PullIndicator)) return;
    // Reuse the same decal if a new pull starts while its old one is fading.
    PullIndicatorStrength=bPulling ? 1.f : (PullIndicatorFadeDuration>0.f
        ? FMath::Max(0.f,PullIndicatorStrength-FMath::Max(0.f,Delta)/PullIndicatorFadeDuration) : 0.f);
    if (PullIndicatorStrength<=0.f) { DestroyPullIndicator(); return; }
    const float Radius=FMath::Max(1.f,PullIndicatorRadius);
    PullIndicator->DecalSize=FVector(12.f,Radius,Radius);
    // World-space size preserves the reviewed 45 cm ring on normal and elite enemies.
    const FVector Feet=Enemy->GetActorLocation()-FVector(0,0,Enemy->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    PullIndicator->SetWorldLocationAndRotation(Feet+FVector(0,0,5.f),FRotator(-90.f,0,0));
    if (PullIndicatorMID) PullIndicatorMID->SetScalarParameterValue(TEXT("Strength"),PullIndicatorStrength);
}
