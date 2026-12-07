#include "Player/UmbraSurvivalVisual.h"
#include "Components/SceneComponent.h"
#include "Components/MaterialBillboardComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

AUmbraSurvivalVisual::AUmbraSurvivalVisual()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    SetActorEnableCollision(false);
}
void AUmbraSurvivalVisual::BeginPlay()
{
    Super::BeginPlay();SetLifeSpan(FMath::Clamp(Duration,.1f,2.f));
    if(!Material || GetNetMode()==NM_DedicatedServer){Destroy();return;}
    for(int32 I=0;I<FMath::Clamp(Count,1,12);++I)
    {
        auto* Puff=NewObject<UMaterialBillboardComponent>(this);Puff->SetupAttachment(RootComponent);
        auto* MID=UMaterialInstanceDynamic::Create(Material,this);
        MID->SetVectorParameterValue(TEXT("Tint"),Tint);MID->SetScalarParameterValue(TEXT("Opacity"),0.f);
        Puff->AddElement(MID,nullptr,false,Size,Size,nullptr);Puff->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Puff->SetCastShadow(false);Puff->RegisterComponent();Puffs.Add(Puff);Materials.Add(MID);
        const float A=I*2.39996f;Offsets.Add(FVector(FMath::Cos(A),FMath::Sin(A),0)*Spread*FMath::FRandRange(.35f,1.f));
    }
}
void AUmbraSurvivalVisual::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);Age+=DeltaSeconds;const float T=FMath::Clamp(Age/FMath::Max(.1f,Duration),0.f,1.f);
    for(int32 I=0;I<Puffs.Num();++I)
    {
        Puffs[I]->SetRelativeLocation(Offsets[I]*(bExpand?.5f+T:1.f-.45f*T)+FVector(0,0,Rise*T));
        Puffs[I]->SetRelativeScale3D(FVector(bExpand?.6f+T:1.f-.65f*T));
        Materials[I]->SetScalarParameterValue(TEXT("Opacity"),Opacity*FMath::Min(T*8.f,1.f)*FMath::Square(1.f-T));
    }
}
