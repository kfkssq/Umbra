#include "UmbraSkillEditorLibrary.h"
#include "UI/UmbraProgressionBar.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Components/SizeBox.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"

namespace UmbraServiceUI { bool Save(UWidgetBlueprint* BP); }

bool UUmbraSkillEditorLibrary::ConfigureProgressionHUD()
{
    auto* XP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/HUD/WBP_PlayerExperienceBar"));
    auto* HUD=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/HUD/WBP_PlayerHUDGroup"));
    auto* Skill=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillSlot"));
    if(!XP||!HUD||!Skill) return false;
    auto* SourceFrame=Cast<UBorder>(Skill->WidgetTree->FindWidget(TEXT("border")));
    auto* SourceText=Cast<UTextBlock>(Skill->WidgetTree->FindWidget(TEXT("keyboard_shortcut_label")));
    if(!SourceFrame||!SourceText) return false;
    XP->Modify();
    CastChecked<USizeBox>(XP->WidgetTree->RootWidget)->SetHeightOverride(14.f);
    if(auto* Text=Cast<UTextBlock>(XP->WidgetTree->FindWidget(TEXT("ValueText"))))
    {
        Text->SetText(FText::GetEmpty());Text->SetVisibility(ESlateVisibility::Collapsed);
    }
    XP->GetPackage()->FullyLoad();ResetLoaders(XP->GetPackage());
    if(!UmbraServiceUI::Save(XP)) return false;

    const TCHAR* Path=TEXT("/Game/UI/HUD/WBP_PlayerLevelBadge");
    auto* Badge=LoadObject<UWidgetBlueprint>(nullptr,Path);
    if(!Badge)
    {
        Badge=CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraProgressionBar::StaticClass(),
            CreatePackage(Path),TEXT("WBP_PlayerLevelBadge"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        auto* T=Badge->WidgetTree.Get();
        auto* Root=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("BadgeSize"));
        Root->SetWidthOverride(50);Root->SetHeightOverride(40);Root->SetVisibility(ESlateVisibility::HitTestInvisible);
        auto* Frame=T->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("LevelFrame"));
        Frame->SetBrush(SourceFrame->Background);Frame->SetBrushColor(SourceFrame->GetBrushColor());
        Frame->SetPadding(FMargin(0));Frame->SetHorizontalAlignment(HAlign_Center);Frame->SetVerticalAlignment(VAlign_Center);
        auto* Text=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("LevelText"));
        auto Font=SourceText->GetFont();Font.Size=24;Text->SetFont(Font);
        Text->SetColorAndOpacity(FSlateColor(FLinearColor(.9f,.85f,.72f)));
        Text->SetJustification(ETextJustify::Center);Text->SetText(FText::AsNumber(1));
        Frame->AddChild(Text);Root->AddChild(Frame);T->RootWidget=Root;
        if(!UmbraServiceUI::Save(Badge)) return false;
    }
    HUD->Modify();auto* T=HUD->WidgetTree.Get();
    CastChecked<USizeBox>(T->FindWidget(TEXT("Size_ExistingVitals")))->SetHeightOverride(84);
    CastChecked<USizeBox>(T->FindWidget(TEXT("SizeBox_33")))->SetHeightOverride(201.33f);
    if(!T->FindWidget(TEXT("PlayerLevelBadge")))
    {
        auto* Row=CastChecked<UHorizontalBox>(T->FindWidget(TEXT("HorizontalBox_63")));
        auto* Portrait=T->FindWidget(TEXT("WBP_HeroPortrait"));
        if(!Portrait||Row->GetChildAt(0)!=Portrait) return false;
        const auto Padding=CastChecked<UHorizontalBoxSlot>(Portrait->Slot)->GetPadding();
        Portrait->RemoveFromParent();
        auto* Column=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("PortraitAndLevel"));
        Column->SetWidthOverride(256);Column->SetHeightOverride(256);
        auto* Canvas=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("PortraitLevelCanvas"));
        Column->AddChild(Canvas);
        auto* P=Canvas->AddChildToCanvas(Portrait);P->SetPosition({0,0});P->SetSize({256,256});
        auto* Level=T->ConstructWidget<UUserWidget>(Badge->GeneratedClass.Get(),TEXT("PlayerLevelBadge"));
        auto* L=Canvas->AddChildToCanvas(Level);L->SetPosition({103,228});L->SetSize({50,32});
        CastChecked<UHorizontalBoxSlot>(Row->InsertChildAt(0,Column))->SetPadding(Padding);
        // The badge overlaps the portrait lower edge and never increases the column height.
        CastChecked<USizeBox>(T->RootWidget)->SetHeightOverride(256);
    }
    HUD->GetPackage()->FullyLoad();ResetLoaders(HUD->GetPackage());
    return UmbraServiceUI::Save(HUD);
}
