#include "Loot/UmbraPotionPickup.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraSurvivalComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Components/PointLightComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "Net/UnrealNetwork.h"

AUmbraPotionPickup::AUmbraPotionPickup()
{
    bReplicates=true;PrimaryActorTick.bCanEverTick=true;PrimaryActorTick.TickInterval=.05f;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    Mesh=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));Mesh->SetupAttachment(RootComponent);
    Mesh->SetRelativeScale3D(FVector(.28f));
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);Mesh->SetCanEverAffectNavigation(false);
    Neck=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Neck"));Neck->SetupAttachment(Mesh);
    Neck->SetRelativeLocation(FVector(0,0,48));Neck->SetRelativeScale3D(FVector(.3f,.3f,.25f));
    Neck->SetCollisionEnabled(ECollisionEnabled::NoCollision);Neck->SetCanEverAffectNavigation(false);
    Glow=CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));Glow->SetupAttachment(RootComponent);
    Glow->SetLightColor(FLinearColor(1.f,.015f,.025f));Glow->SetIntensity(100.f);Glow->SetAttenuationRadius(100.f);Glow->SetCastShadows(false);
}
void AUmbraPotionPickup::BeginPlay(){Super::BeginPlay();InitialScale=Mesh->GetRelativeScale3D();if(HasAuthority())SetLifeSpan(FMath::Max(5.f,GroundLifetime));}
void AUmbraPotionPickup::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{Super::GetLifetimeReplicatedProps(OutLifetimeProps);DOREPLIFETIME(AUmbraPotionPickup,bCollected);}
void AUmbraPotionPickup::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);Age+=DeltaSeconds;
    if(bCollected)
    {
        CollectedAge+=DeltaSeconds;const float T=FMath::Clamp(CollectedAge/.14f,0.f,1.f);
        Mesh->SetRelativeScale3D(InitialScale*(1.f-T));Glow->SetIntensity(0);
        if(HasAuthority() && T>=1.f)Destroy();
        return;
    }
    // Settle into the ground silhouette; only the render component follows the landing arc.
    const float Land=FMath::Clamp(Age/.4f,0.f,1.f);
    Mesh->SetRelativeLocation(FVector(22.f*(1.f-Land),0,-8.f+(Age<.4f?32.f*FMath::Sin(PI*Land):.8f*FMath::Sin(Age*2.f))));
    if(!HasAuthority() || Age<.4f)return;
    for(auto It=GetWorld()->GetPlayerControllerIterator();It;++It)
    {
        auto* PC=It->Get();APawn* Pawn=PC?PC->GetPawn():nullptr;auto* PS=PC?PC->GetPlayerState<AUmbraPlayerState>():nullptr;
        if(!Pawn || !PS || !PS->SurvivalComponent || FVector::DistSquared(Pawn->GetActorLocation(),GetActorLocation())>FMath::Square(PickupRadius))continue;
        FHitResult Hit;FCollisionQueryParams Query(SCENE_QUERY_STAT(PotionPickup),false,this);Query.AddIgnoredActor(Pawn);
        if(GetWorld()->LineTraceSingleByObjectType(Hit,GetActorLocation(),Pawn->GetActorLocation(),FCollisionObjectQueryParams(ECC_WorldStatic),Query))continue;
        bCollected=true;
        if(PS->SurvivalComponent->CollectPotion()){ForceNetUpdate();return;}
        bCollected=false;
    }
}
