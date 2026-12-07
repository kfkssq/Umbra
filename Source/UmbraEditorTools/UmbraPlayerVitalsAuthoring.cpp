#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/HorizontalBox.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Components/CanvasPanelSlot.h"
#include "Materials/MaterialInterface.h"
#include "Skills/UmbraSweepDefinition.h"
#include "UI/UmbraPlayerStatusBar.h"
#include "Kismet2/BlueprintEditorUtils.h"

bool UUmbraSkillEditorLibrary::ConfigurePlayerVitals(UMaterialInterface* ShieldMaterial)
{
    if (!ShieldMaterial) return false;
    for (bool bHealth : {true,false})
    {
        auto* BP=LoadObject<UWidgetBlueprint>(nullptr,bHealth ? TEXT("/Game/UI/HUD/WBP_PlayerHealthBar") : TEXT("/Game/UI/HUD/WBP_PlayerResourceBar"));
        if (!BP) return false;
        auto* Tree=BP->WidgetTree.Get();
        auto* Stack=Cast<UOverlay>(Tree->FindWidget(TEXT("Overlay_0")));
        auto* Value=Cast<UTextBlock>(Tree->FindWidget(TEXT("ValueText")));
        auto* Bar=Tree->FindWidget(TEXT("W_ProgressBar_Red"));
        if (!Stack || !Value || !Bar) return false;
        if (bHealth && !Tree->FindWidget(TEXT("ShieldOverlay")))
        {
            // Wrap just the fill. The original frame and value label keep their order and slots.
            auto* Parent=Bar->GetParent();
            const int32 Index=Parent->GetChildIndex(Bar);
            auto* FillStack=Tree->ConstructWidget<UOverlay>(UOverlay::StaticClass(),TEXT("ShieldFillStack"));
            Parent->ReplaceChildAt(Index,FillStack); Bar->Slot=nullptr;
            auto* BaseSlot=FillStack->AddChildToOverlay(Bar);
            BaseSlot->SetHorizontalAlignment(HAlign_Fill); BaseSlot->SetVerticalAlignment(VAlign_Fill);
            auto* Image=Tree->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("ShieldOverlay"));
            Image->SetBrushFromMaterial(ShieldMaterial); Image->SetVisibility(ESlateVisibility::Hidden);
            auto* Slot=FillStack->AddChildToOverlay(Image);
            Slot->SetHorizontalAlignment(HAlign_Fill); Slot->SetVerticalAlignment(VAlign_Fill);
        }
        if (!Tree->FindWidget(TEXT("RecoveryText")))
        {
            auto* Text=Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("RecoveryText"));
            auto Font=Value->GetFont(); Font.Size=FMath::Max(10,FMath::RoundToInt(Font.Size*.7f)); Font.OutlineSettings.OutlineSize=1;
            Text->SetFont(Font); Text->SetColorAndOpacity(FSlateColor(bHealth ? FLinearColor(.65f,1.f,.65f) : FLinearColor(.6f,.85f,1.f)));
            Text->SetText(FText::FromString(TEXT("+2.5"))); Text->SetVisibility(ESlateVisibility::Hidden);
            Text->SetToolTipText(NSLOCTEXT("Umbra","RecoveryUnits","每秒回复"));
            auto* Slot=Stack->AddChildToOverlay(Text); Slot->SetHorizontalAlignment(HAlign_Right); Slot->SetVerticalAlignment(VAlign_Center); Slot->SetPadding(FMargin(0,0,12,3));
        }
        BP->ForEachSourceWidget([BP](UWidget* W){if(!BP->WidgetVariableNameToGuidMap.Contains(W->GetFName()))BP->OnVariableAdded(W->GetFName());});
        FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
        if (!SaveAuthoredWidget(BP)) return false;
    }
    auto* Status=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/HUD/WBP_PlayerStatusBar"));
    auto* Group=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/HUD/WBP_PlayerHUDGroup"));
    auto* Source=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/widgets/templates/item/W_Buff"));
    auto* Definition=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Greystone/DA_Guard"));
    if (!Status || !Group || !Source || !Definition) return false;
    auto* T=Status->WidgetTree.Get();
    if (!T->FindWidget(TEXT("GuardStatusSlot")))
    {
        auto* Original=T->RootWidget.Get();
        auto* Row=T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(),TEXT("PlayerStatusRow"));
        T->RootWidget=Row; Row->AddChildToHorizontalBox(Original);
        auto* Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("GuardStatusSlot"));
        Size->SetWidthOverride(40); Size->SetHeightOverride(40); Row->AddChildToHorizontalBox(Size);
        auto* Scale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("GuardStatusScale"));
        Scale->SetStretch(EStretch::ScaleToFit); Size->AddChild(Scale);
        auto* Guard=T->ConstructWidget<UUserWidget>(Source->GeneratedClass.Get(),TEXT("GuardStatusVisual"));
        Scale->AddChild(Guard);
    }
    if (auto* Slot=Cast<UCanvasPanelSlot>(Group->WidgetTree->FindWidget(TEXT("PlayerStatusBar"))->Slot)) Slot->SetAutoSize(true);
    Status->ForEachSourceWidget([Status](UWidget* W){if(!Status->WidgetVariableNameToGuidMap.Contains(W->GetFName()))Status->OnVariableAdded(W->GetFName());});
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(Status);
    if (!SaveAuthoredWidget(Status)) return false;
    CastChecked<UUmbraPlayerStatusBar>(Status->GeneratedClass->GetDefaultObject())->GuardIcon=Definition->Icon;
    // Existing embedded WBP instances can retain their serialized null override.
    if (auto* Embedded=Cast<UUmbraPlayerStatusBar>(Group->WidgetTree->FindWidget(TEXT("PlayerStatusBar")))) Embedded->GuardIcon=Definition->Icon;
    return SaveAuthoredWidget(Status) && SaveAuthoredWidget(Group);
}
