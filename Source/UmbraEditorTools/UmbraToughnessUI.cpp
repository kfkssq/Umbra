#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/SizeBox.h"
#include "Components/SizeBoxSlot.h"
#include "Components/Border.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/Image.h"
#include "Components/ProgressBar.h"
#include "Materials/MaterialInterface.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Engine/World.h"

bool UUmbraSkillEditorLibrary::ConfigureEnemyToughnessUI(UMaterialInterface* Material)
{
    // Explicit single-asset scope. Never author the target card, player HUD or vendor templates.
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Enemy/WBP_EnemyHealthBar_01"));
    if (!BP || !Material) return false;
    auto* Tree=BP->WidgetTree.Get();
    auto* Root=Cast<USizeBox>(Tree->RootWidget);
    auto* Health=Cast<UProgressBar>(Tree->FindWidget(TEXT("W_ProgressBar_Red")));
    if (!Root || !Health) return false;
    Health->RemoveFromParent();
    TFunction<void(UWidget*)> Remove=[&](UWidget* Widget)
    {
        if (!Widget) return;
        if (auto* Panel=Cast<UPanelWidget>(Widget))
            for (auto* Child:Panel->GetAllChildren()) Remove(Child);
        BP->WidgetVariableNameToGuidMap.Remove(Widget->GetFName());
        Tree->RemoveWidget(Widget);
        Widget->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    };
    Remove(Root->GetContent());
    Root->SetWidthOverride(144.f);Root->SetHeightOverride(12.f);
    auto* Frame=Tree->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("EnemyVitalsFrame"));
    Frame->SetBrush(FSlateRoundedBoxBrush(FLinearColor::Transparent,1.f,FLinearColor(.075f,.08f,.085f,1),1.f));
    Frame->SetPadding(FMargin(1));Frame->SetHorizontalAlignment(HAlign_Fill);Frame->SetVerticalAlignment(VAlign_Fill);
    CastChecked<USizeBoxSlot>(Root->AddChild(Frame))->SetPadding(FMargin(0));
    auto* Stack=Tree->ConstructWidget<UOverlay>(UOverlay::StaticClass(),TEXT("EnemyVitalsOverlay"));
    Frame->AddChild(Stack);
    auto Fill=[](UOverlaySlot* Slot){Slot->SetPadding(FMargin(0));Slot->SetHorizontalAlignment(HAlign_Fill);Slot->SetVerticalAlignment(VAlign_Fill);};
    Fill(Stack->AddChildToOverlay(Health));
    auto* Overlay=Tree->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("ToughnessOverlay"));
    Overlay->SetBrushFromMaterial(Material);Overlay->SetVisibility(ESlateVisibility::HitTestInvisible);
    Fill(Stack->AddChildToOverlay(Overlay));
    BP->ForEachSourceWidget([BP](UWidget* W){if(!BP->WidgetVariableNameToGuidMap.Contains(W->GetFName()))BP->OnVariableAdded(W->GetFName());});
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    return SaveAuthoredWidget(BP);
}

bool UUmbraSkillEditorLibrary::ApplyToughnessTestHit(AActor* Source,AActor* Target,float Amount,bool bMagical)
{
    if (!Source || !Target || Target->GetWorld()->WorldType!=EWorldType::PIE || !FMath::IsFinite(Amount) || Amount<0.f) return false;
    FUmbraDamageRequest Hit(EUmbraDamageSource::BasicAttack);
    Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;Hit.Config.Typed.bCanCritical=false;
    auto& Channel=Hit.Config.Typed.Channels.AddDefaulted_GetRef();
    Channel.Type=bMagical ? EUmbraWeaponDamageType::Cold : EUmbraWeaponDamageType::Slashing;Channel.BaseDamage=Amount;
    return UmbraDamage::Apply(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Source),UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target),Hit);
}
