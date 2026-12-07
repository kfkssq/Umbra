#include "Characters/UmbraEnemyStatusComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "Math/RotationMatrix.h"

void UUmbraEnemyStatusComponent::RefreshBakedPoison(bool bActive)
{
    if (!bActive || !PoisonedBakedMesh || !PoisonedBakedMaterial || GetNetMode()==NM_DedicatedServer)
    {
        if (IsValid(PoisonedBakedVisual)) PoisonedBakedVisual->DestroyComponent();
        PoisonedBakedVisual=nullptr; PoisonedBakedMID=nullptr;
        return;
    }
    if (IsValid(PoisonedBakedVisual)) return;
    auto* Owner=GetOwner();
    if (!IsValid(Owner) || !Owner->GetRootComponent()) return;
    PoisonedBakedVisual=NewObject<UStaticMeshComponent>(Owner);
    PoisonedBakedVisual->ComponentTags.Add(TEXT("Umbra.PoisonBaked"));
    PoisonedBakedVisual->SetMobility(EComponentMobility::Movable);
    PoisonedBakedVisual->SetupAttachment(Owner->GetRootComponent());
    // Fixed world size and camera-facing rotation match the approved preview;
    // actor movement is inherited without inheriting enemy yaw or elite scale.
    PoisonedBakedVisual->SetAbsolute(false,true,true);
    PoisonedBakedVisual->SetRelativeLocation(FVector::ZeroVector);
    PoisonedBakedVisual->SetRelativeScale3D(FVector(FMath::Max(1.f,PoisonedBakedSize)/100.f));
    PoisonedBakedVisual->SetStaticMesh(PoisonedBakedMesh);
    PoisonedBakedVisual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    PoisonedBakedVisual->SetGenerateOverlapEvents(false);
    PoisonedBakedVisual->SetCastShadow(false);
    PoisonedBakedVisual->SetReceivesDecals(false);
    PoisonedBakedVisual->SetVisibleInRayTracing(false);
    PoisonedBakedVisual->RegisterComponent();
    PoisonedBakedMID=PoisonedBakedVisual->CreateDynamicMaterialInstance(0,PoisonedBakedMaterial);
    PoisonedPresentationAge=0.f;
    if (PoisonedBakedMID) PoisonedBakedMID->SetScalarParameterValue(TEXT("Phase"),FMath::FRandRange(0.f,56.f));
    TickBakedPoison(0.f);
    SetComponentTickEnabled(true);
}

void UUmbraEnemyStatusComponent::TickBakedPoison(float DeltaTime)
{
    if (!IsValid(PoisonedBakedVisual)) return;
    PoisonedPresentationAge+=DeltaTime;
    const float T=PoisonedFadeIn>0.f ? FMath::Clamp(PoisonedPresentationAge/PoisonedFadeIn,0.f,1.f) : 1.f;
    if (PoisonedBakedMID) PoisonedBakedMID->SetScalarParameterValue(TEXT("Fade"),T*T*(3.f-2.f*T));
    if (const auto* PC=GetWorld()->GetFirstPlayerController())
    {
        FVector Location; FRotator Rotation;
        PC->GetPlayerViewPoint(Location,Rotation);
        PoisonedBakedVisual->SetWorldRotation(FRotationMatrix::MakeFromZ(-Rotation.Vector()).Rotator());
    }
}
