#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/SizeBoxSlot.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/ProgressBar.h"
#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/Texture2D.h"

namespace UmbraServiceUI { bool Save(UWidgetBlueprint* BP); }

bool UUmbraSkillEditorLibrary::AddEquipmentLoadUI()
{
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment"));
    auto* Hero=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo"));
    auto* Icon=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/GameIconsDelapouite/T_Weight"));
    if(!BP||!Hero||!Icon)return false;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* T=BP->WidgetTree.Get();auto* Overlay=Cast<UOverlay>(T->FindWidget(TEXT("Overlay_23")));
    if(!Overlay)return false;
    if(!T->FindWidget(TEXT("EquipLoadFooter")))
    {
        auto* Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("EquipLoadFooter"));Size->SetHeightOverride(64);
        auto* S=Overlay->AddChildToOverlay(Size);S->SetVerticalAlignment(VAlign_Bottom);S->SetHorizontalAlignment(HAlign_Fill);S->SetPadding(FMargin(48,0,48,24));
        Size->SetToolTipText(FText::FromString(TEXT("装备负重：当前 / 上限")));
        auto* Row=T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(),TEXT("EquipLoadRow"));Size->AddChild(Row);
        auto* IconSize=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("EquipLoadIconSize"));IconSize->SetWidthOverride(48);IconSize->SetHeightOverride(48);
        auto* Image=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("EquipLoadIcon"));Image->SetBrushFromTexture(Icon);Image->SetColorAndOpacity(FLinearColor::White);IconSize->AddChild(Image);
        Row->AddChildToHorizontalBox(IconSize)->SetVerticalAlignment(VAlign_Center);
        auto* BarSize=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("EquipLoadBarSize"));BarSize->SetHeightOverride(12);
        auto* BS=Row->AddChildToHorizontalBox(BarSize);BS->SetSize(FSlateChildSize(ESlateSizeRule::Fill));BS->SetVerticalAlignment(VAlign_Center);BS->SetPadding(FMargin(20,0,24,0));
        auto* Bar=T->ConstructWidget<UProgressBar>(UProgressBar::StaticClass(),TEXT("EquipLoadBar"));
        FProgressBarStyle Style;Style.BackgroundImage=FSlateColorBrush(FLinearColor(.12f,.12f,.12f,.85f));Style.FillImage=FSlateColorBrush(FLinearColor::White);
        Bar->SetWidgetStyle(Style);Bar->SetFillColorAndOpacity(FLinearColor::White);BarSize->AddChild(Bar);
        auto* Value=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("EquipLoadText"));
        auto Font=CastChecked<UTextBlock>(Hero->WidgetTree->FindWidget(TEXT("CharacterLevelText")))->GetFont();Font.Size=34;
        Value->SetFont(Font);Value->SetColorAndOpacity(FSlateColor(FLinearColor::White));Value->SetText(FText::FromString(TEXT("— / —")));Value->SetMinDesiredWidth(210);Value->SetJustification(ETextJustify::Right);
        Row->AddChildToHorizontalBox(Value)->SetVerticalAlignment(VAlign_Center);
    }
    // Apply to existing authored panels too; keep the whole footer centered with breathing room below.
    auto* Footer=CastChecked<USizeBox>(T->FindWidget(TEXT("EquipLoadFooter")));
    Footer->SetWidthOverride(900);Footer->SetHeightOverride(64);
    auto* FooterSlot=CastChecked<UOverlaySlot>(Footer->Slot);
    FooterSlot->SetHorizontalAlignment(HAlign_Center);FooterSlot->SetVerticalAlignment(VAlign_Bottom);
    FooterSlot->SetPadding(FMargin(0,0,0,80));
    // Equal side regions center the bar itself, independent of the numeric text width.
    auto* Row=CastChecked<UHorizontalBox>(T->FindWidget(TEXT("EquipLoadRow")));
    auto* IconSize=CastChecked<USizeBox>(T->FindWidget(TEXT("EquipLoadIconSize")));
    auto* BarSize=CastChecked<USizeBox>(T->FindWidget(TEXT("EquipLoadBarSize")));
    auto* Value=CastChecked<UTextBlock>(T->FindWidget(TEXT("EquipLoadText")));
    auto* Left=Cast<USizeBox>(T->FindWidget(TEXT("EquipLoadLeft")));
    auto* Right=Cast<USizeBox>(T->FindWidget(TEXT("EquipLoadRight")));
    if(!Left) Left=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("EquipLoadLeft"));
    if(!Right) Right=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("EquipLoadRight"));
    IconSize->RemoveFromParent();Value->RemoveFromParent();Row->ClearChildren();
    Left->SetWidthOverride(200);Right->SetWidthOverride(200);
    auto* IS=CastChecked<USizeBoxSlot>(Left->AddChild(IconSize));
    IS->SetHorizontalAlignment(HAlign_Right);IS->SetVerticalAlignment(VAlign_Center);IS->SetPadding(FMargin(0,0,16,0));
    Value->SetMinDesiredWidth(0);Value->SetJustification(ETextJustify::Left);
    auto* VS=CastChecked<USizeBoxSlot>(Right->AddChild(Value));
    VS->SetHorizontalAlignment(HAlign_Left);VS->SetVerticalAlignment(VAlign_Center);VS->SetPadding(FMargin(16,0,0,0));
    BarSize->SetWidthOverride(500);BarSize->SetHeightOverride(16);
    Row->AddChildToHorizontalBox(Left)->SetVerticalAlignment(VAlign_Center);
    Row->AddChildToHorizontalBox(BarSize)->SetVerticalAlignment(VAlign_Center);
    Row->AddChildToHorizontalBox(Right)->SetVerticalAlignment(VAlign_Center);
    auto* LoadBar=CastChecked<UProgressBar>(T->FindWidget(TEXT("EquipLoadBar")));
    FProgressBarStyle RoundedStyle;
    RoundedStyle.BackgroundImage=FSlateRoundedBoxBrush(FLinearColor(.12f,.12f,.12f,.85f));
    RoundedStyle.FillImage=FSlateRoundedBoxBrush(FLinearColor::White);
    LoadBar->SetWidgetStyle(RoundedStyle);LoadBar->SetBarFillStyle(EProgressBarFillStyle::Scale);
    LoadBar->SetBorderPadding(FVector2D::ZeroVector);
    return UmbraServiceUI::Save(BP);
}
