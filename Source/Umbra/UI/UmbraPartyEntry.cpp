#include "UI/UmbraPartyEntry.h"
#include "UI/UmbraPortrait.h"
#include "UmbraPlayerController.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "UI/Preview/UmbraCharacterPreviewComponent.h"
#include "Components/Button.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/PanelWidget.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "UObject/StructOnScope.h"
#include "UObject/UnrealType.h"

namespace UmbraPartyEntry
{
    bool IsShown(const UWidget* Widget)
    {
        for (const UWidget* W = Widget; W;)
        {
            if (!W->IsVisible()) return false;
            if (W->GetParent()) W = W->GetParent();
            else W = W->GetTypedOuter<UUserWidget>();
        }
        return true;
    }
    void SetProgress(UUserWidget* Bar, float Value)
    {
        if (!Bar) return;
        // The vendor setter restarts the edge-glow pulse even when Value is unchanged.
        // Read the instance's current target so timer refreshes do not retrigger it;
        // a reconstructed material naturally receives its own initial value.
        if (auto* MaterialProperty = FindFProperty<FObjectPropertyBase>(Bar->GetClass(), TEXT("DynamicMaterial")))
        {
            if (auto* Material = Cast<UMaterialInstanceDynamic>(MaterialProperty->GetObjectPropertyValue_InContainer(Bar)))
            {
                float CurrentValue = 0.f;
                if (Material->GetScalarParameterValue(FMaterialParameterInfo(TEXT("Value")), CurrentValue)
                    && FMath::IsNearlyEqual(CurrentValue, Value, UE_SMALL_NUMBER)) return;
            }
        }
        // Preserve the vendor's animated material/retainer implementation and parameter type.
        if (UFunction* Function = Bar->FindFunction(TEXT("SetProgressValue")))
        {
            FStructOnScope Params(Function);
            if (auto* Property = FindFProperty<FNumericProperty>(Function, TEXT("Value")))
            {
                Property->SetFloatingPointPropertyValue(Property->ContainerPtrToValuePtr<void>(Params.GetStructMemory()), Value);
                Bar->ProcessEvent(Function, Params.GetStructMemory());
            }
        }
    }
}

void UUmbraPartyEntry::NativeConstruct()
{
    Super::NativeConstruct();
    if (auto* Button = Cast<UButton>(GetWidgetFromName(TEXT("SelectCharacterButton"))))
        Button->OnClicked.AddUniqueDynamic(this, &ThisClass::Clicked);
    GetWorld()->GetTimerManager().SetTimer(RefreshTimer, this, &ThisClass::Refresh, .2f, true);
    Refresh();
}

void UUmbraPartyEntry::NativeDestruct()
{
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(RefreshTimer);
    if (auto* Button = Cast<UButton>(GetWidgetFromName(TEXT("SelectCharacterButton")))) Button->OnClicked.RemoveAll(this);
    ReleasePreview();
    Super::NativeDestruct();
}

void UUmbraPartyEntry::Clicked() { SelectCharacter(); }

bool UUmbraPartyEntry::SelectCharacter()
{
    auto* PC = Cast<AUmbraPlayerController>(GetOwningPlayer());
    return PC && PC->SwitchToCharacter(CharacterIndex);
}

void UUmbraPartyEntry::Refresh()
{
    auto* PC = Cast<AUmbraPlayerController>(GetOwningPlayer());
    if (!PC || !PC->PlayableCharacters.IsValidIndex(CharacterIndex)) { ReleasePreview(); return; }
    const bool bShown = UmbraPartyEntry::IsShown(this);
    bSelected = PC->GetActiveCharacterIndex() == CharacterIndex;
    SetRenderOpacity(bSelected ? 1.f : .68f);
    if (auto* Frame = Cast<UImage>(GetWidgetFromName(TEXT("PortraitFrame"))))
        Frame->SetColorAndOpacity(bSelected ? FLinearColor(1.f,.76f,.32f) : FLinearColor::White);
    const auto* State = PC->GetCharacterState(CharacterIndex);
    const AUmbraPlayerState* Identity = State;
    if (!Identity)
        if (UClass* StateClass = PC->PlayableCharacters[CharacterIndex].PlayerStateClass.LoadSynchronous())
            Identity = StateClass->GetDefaultObject<AUmbraPlayerState>();
    if (!Identity) return;
    if (auto* Name = Cast<UTextBlock>(GetWidgetFromName(TEXT("TextBlock_0"))))
    {
        Name->SetText(bSelected ? FText::Format(NSLOCTEXT("Party", "Selected", "{0} · 当前"), CharacterLabel) : CharacterLabel);
        Name->SetColorAndOpacity(FSlateColor(bSelected ? FLinearColor(1.f,.76f,.32f) : FLinearColor(.92f,.85f,.69f)));
    }
    auto* Icon = Cast<UUserWidget>(GetWidgetFromName(TEXT("W_EnemyIcon_2")));
    auto* Image = Icon ? Cast<UImage>(Icon->GetWidgetFromName(TEXT("item_icon")))
        : Cast<UImage>(GetWidgetFromName(TEXT("PortraitImage")));
    if (Image && !PreviewActor && bUseDynamicPortrait) Image->SetVisibility(ESlateVisibility::Hidden);
    if (Icon && !PreviewActor)
        if (auto* Placeholder = Cast<UImage>(Icon->GetWidgetFromName(TEXT("item_icon")))) Placeholder->SetVisibility(ESlateVisibility::Hidden);
    if (Icon)
        if (auto* Level = Cast<UTextBlock>(Icon->GetWidgetFromName(TEXT("TextBlock_0"))))
            Level->SetText(State ? FText::AsNumber(State->GetProgressionComponent()->Level) : FText::FromString(TEXT("—")));
    auto* ASC = State ? State->GetUmbraAbilitySystemComponent() : nullptr;
    const float Health = ASC ? ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) : 0.f;
    const float MaxHealth = ASC ? ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()) : 0.f;
    const float Resource = ASC ? ASC->GetNumericAttribute(UUmbraAttributeSet::GetResourceAttribute()) : 0.f;
    const float MaxResource = ASC ? ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxResourceAttribute()) : 0.f;
    UmbraPartyEntry::SetProgress(Cast<UUserWidget>(GetWidgetFromName(TEXT("W_ProgressBar_Parent"))), MaxHealth > 0 ? FMath::Clamp(Health/MaxHealth,0.f,1.f) : 0.f);
    UmbraPartyEntry::SetProgress(Cast<UUserWidget>(GetWidgetFromName(TEXT("W_ProgressBar_Parent_C_0"))), MaxResource > 0 ? FMath::Clamp(Resource/MaxResource,0.f,1.f) : 0.f);
    SetToolTipText(State ? FText::Format(NSLOCTEXT("Party","Vitals","{0}\n生命 {1}/{2} · 资源 {3}/{4}\n点击切换角色"), CharacterLabel,
        FText::AsNumber(FMath::RoundToInt(Health)),FText::AsNumber(FMath::RoundToInt(MaxHealth)),FText::AsNumber(FMath::RoundToInt(Resource)),FText::AsNumber(FMath::RoundToInt(MaxResource)))
        : FText::Format(NSLOCTEXT("Party","Uninitialized","{0}\n尚未上场，点击切换角色"), CharacterLabel));

    if (!bUseDynamicPortrait)
    {
        ReleasePreview();
        // Greystone retains the Designer's cropped artwork when no state override exists.
        if (Image)
        {
            if (Identity->CharacterPortrait) UUmbraPortrait::ApplyTexture(Image, Identity->CharacterPortrait,Identity);
            Image->SetVisibility(ESlateVisibility::HitTestInvisible);
        }
        return;
    }
    if (!bShown)
    {
        if (Preview && Preview->IsPreviewActive()) Preview->SetPreviewActive(false);
        return;
    }
    UClass* RigClass = Identity->PortraitCaptureClass ? Identity->PortraitCaptureClass.Get() : FallbackCaptureClass.Get();
    UMaterialInterface* Material = Identity->DynamicPortraitMaterial ? Identity->DynamicPortraitMaterial.Get() : FallbackPortraitMaterial.Get();
    if (!RigClass || !Material) { ReleasePreview(); return; }
    if (!Image) return;
    if (PreviewActor && (PreviewActor->GetClass()!=RigClass || !PortraitMaterial || PortraitMaterial->Parent!=Material)) ReleasePreview();
    if (!PreviewActor)
    {
        FActorSpawnParameters Params;
        Params.ObjectFlags |= RF_Transient;
        Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        PreviewActor = GetWorld()->SpawnActor<AActor>(RigClass, FVector(CharacterIndex*6000.f,0,-140000), FRotator::ZeroRotator, Params);
        if (!PreviewActor) return;
        Preview = NewObject<UUmbraCharacterPreviewComponent>(PreviewActor);
        PreviewActor->AddInstanceComponent(Preview); Preview->RegisterComponent();
        FUmbraCharacterPreviewSettings Settings;
        Settings.bAllowWithoutSource = true;
        Settings.CaptureRate = 20.f;
        auto* Capture = PreviewActor->FindComponentByClass<USceneCaptureComponent2D>();
        // The legacy Greystone studio predates isolated portraits: scene height fog
        // must not tint a roster portrait parked below the playable world.
        if (Capture)
        {
            Capture->ShowFlags.SetAtmosphere(false);
            Capture->ShowFlags.SetFog(false);
            Capture->ShowFlags.SetVolumetricFog(false);
        }
        // Use each studio's authored appearance and idle for both active and inactive heroes.
        if (!Preview->InitializePreview(nullptr, PreviewActor->FindComponentByClass<USkeletalMeshComponent>(),
            Capture, Settings)) { ReleasePreview(); return; }
        PortraitMaterial = UMaterialInstanceDynamic::Create(Material, this);
        PortraitMaterial->SetTextureParameterValue(TEXT("PortraitTexture"), Preview->GetRenderTarget());
        Image->SetBrushFromMaterial(PortraitMaterial);
        Image->SetVisibility(ESlateVisibility::HitTestInvisible);
        auto Brush = Image->GetBrush(); Brush.SetUVRegion(FBox2f(FVector2f(0,0),FVector2f(1,1))); Image->SetBrush(Brush);
    }
    if (Preview && !Preview->IsPreviewActive()) Preview->SetPreviewActive(true);
}

void UUmbraPartyEntry::ReleasePreview()
{
    if (IsValid(Preview)) Preview->SetPreviewActive(false);
    if (IsValid(PreviewActor)) PreviewActor->Destroy();
    Preview = nullptr; PreviewActor = nullptr; PortraitMaterial = nullptr;
}
