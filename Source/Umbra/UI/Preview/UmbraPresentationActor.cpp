#include "UI/Preview/UmbraPresentationActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/PointLightComponent.h"

AUmbraPresentationActor::AUmbraPresentationActor()
{
    PrimaryActorTick.bCanEverTick = false;
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    PortraitMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("PortraitMesh"));
    PortraitMesh->SetupAttachment(RootComponent);
    PortraitMesh->SetRelativeRotation(FRotator(0,-90,0));
    PortraitMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    PortraitCapture = CreateDefaultSubobject<USceneCaptureComponent2D>(TEXT("PortraitCapture"));
    PortraitCapture->SetupAttachment(RootComponent);
    PortraitCapture->SetRelativeLocation(FVector(430,0,95));
    PortraitCapture->SetRelativeRotation(FRotator(0,180,0));
    PortraitCapture->FOVAngle = 30;
    PortraitCapture->CaptureSource = SCS_SceneColorHDR;
    PortraitCapture->bCaptureEveryFrame = false;
    PortraitCapture->bCaptureOnMovement = false;
    PortraitCapture->ShowFlags.SetAtmosphere(false);
    PortraitCapture->ShowFlags.SetFog(false);
    PortraitCapture->ShowFlags.SetVolumetricFog(false);
    KeyLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("KeyLight"));
    KeyLight->SetupAttachment(RootComponent);
    KeyLight->SetRelativeLocation(FVector(180,-140,220));
    KeyLight->SetIntensity(18000);
    KeyLight->SetLightColor(FLinearColor(1,.88,.76));
    KeyLight->SetAttenuationRadius(700);
    FillLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("FillLight"));
    FillLight->SetupAttachment(RootComponent);
    FillLight->SetRelativeLocation(FVector(120,170,180));
    FillLight->SetIntensity(10000);
    FillLight->SetLightColor(FLinearColor(.75,.85,1));
    FillLight->SetAttenuationRadius(700);
}
