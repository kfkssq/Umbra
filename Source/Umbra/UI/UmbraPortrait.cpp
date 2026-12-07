#include "UI/UmbraPortrait.h"
#include "Player/UmbraPlayerState.h"
#include "Components/Image.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "UI/Preview/UmbraCharacterPreviewComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/TextureRenderTarget2D.h"

void UUmbraPortrait::ApplyTexture(UImage* Image,UTexture2D* Texture,const AUmbraPlayerState* Identity)
{
    if (!Image || !Texture) return;
    Image->SetBrushFromTexture(Texture);
    auto Brush=Image->GetBrush();
    // Designer portraits may carry atlas crop UVs from the previous character image.
    const FVector4 UV = Identity ? Identity->CharacterPortraitUV : FVector4(0,0,1,1);
    Brush.SetUVRegion(FBox2f(FVector2f(UV.X,UV.Y),FVector2f(UV.Z,UV.W)));
    Image->SetBrush(Brush);
}

void UUmbraPortrait::NativeConstruct()
{
    Super::NativeConstruct();
    if (!bCachedPortraitBrush) if (auto* Image=Cast<UImage>(GetWidgetFromName(PortraitImageName)))
    { AuthoredPortraitBrush=Image->GetBrush(); bCachedPortraitBrush=true; }
    GetWorld()->GetTimerManager().SetTimer(RefreshTimer,this,&ThisClass::RefreshPortrait,.2f,true);
    RefreshPortrait();
}
void UUmbraPortrait::NativeDestruct()
{
    ReleasePreview();
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(RefreshTimer);
    Super::NativeDestruct();
}
void UUmbraPortrait::RefreshPortrait()
{
    const auto* PS=GetOwningPlayerState<AUmbraPlayerState>();
    auto* Image=Cast<UImage>(GetWidgetFromName(PortraitImageName));
    auto* Character=Cast<ACharacter>(GetOwningPlayerPawn());
    if (!PS || !Image || !Character) { ReleasePreview(); return; }
    if (PreviewSource.Get()!=Character ||
        (IsValid(PreviewActor) && PreviewActor->GetClass()!=PS->PortraitCaptureClass.Get()) ||
        (PreviewMaterial && PreviewMaterial->Parent!=PS->DynamicPortraitMaterial)) ReleasePreview();
    if (!PS->PortraitCaptureClass || !PS->DynamicPortraitMaterial)
    {
        ReleasePreview();
        if (PS->CharacterPortrait) ApplyTexture(Image,PS->CharacterPortrait,PS);
        else if (bCachedPortraitBrush) Image->SetBrush(AuthoredPortraitBrush);
        return;
    }
    if (IsValid(PreviewActor)) return;
    // Keep a valid character image visible while the rig is created, including failed retries.
    if (PS->CharacterPortrait) ApplyTexture(Image,PS->CharacterPortrait,PS);
    FActorSpawnParameters Params;
    Params.ObjectFlags |= RF_Transient;
    Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    PreviewActor=GetWorld()->SpawnActor<AActor>(PS->PortraitCaptureClass,FVector(0,0,-110000),FRotator::ZeroRotator,Params);
    if (!PreviewActor) return;
    auto* Mesh=PreviewActor->FindComponentByClass<USkeletalMeshComponent>();
    auto* Capture=PreviewActor->FindComponentByClass<USceneCaptureComponent2D>();
    Preview=NewObject<UUmbraCharacterPreviewComponent>(PreviewActor);
    PreviewActor->AddInstanceComponent(Preview); Preview->RegisterComponent();
    if (!Preview->InitializePreview(Character,Mesh,Capture,FUmbraCharacterPreviewSettings())) { ReleasePreview(); return; }
    PreviewMaterial=UMaterialInstanceDynamic::Create(PS->DynamicPortraitMaterial,this);
    PreviewMaterial->SetTextureParameterValue(TEXT("PortraitTexture"),Preview->GetRenderTarget());
    Image->SetBrushFromMaterial(PreviewMaterial);
    auto Brush=Image->GetBrush(); Brush.SetUVRegion(FBox2f(FVector2f(0,0),FVector2f(1,1))); Image->SetBrush(Brush);
    PreviewSource=Character;
    Preview->SetPreviewActive(true);
}

void UUmbraPortrait::ReleasePreview()
{
    if (IsValid(Preview)) Preview->SetPreviewActive(false);
    if (IsValid(PreviewActor)) PreviewActor->Destroy();
    Preview=nullptr; PreviewActor=nullptr; PreviewMaterial=nullptr; PreviewSource.Reset();
}
