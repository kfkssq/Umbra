#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/ButtonSlot.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/Texture2D.h"

bool UUmbraSkillEditorLibrary::PolishCharacterMenu()
{
    auto* Hero=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo"));
    auto* Dialogue=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Dialogue/WBP_MerchantDialogue"));
    auto* Primary=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute"));
    auto* Entry=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry"));
    if (!Hero||!Dialogue||!Primary||!Entry) return false;
    auto* HT=Hero->WidgetTree.Get();
    auto* SourceFrame=Cast<UImage>(Dialogue->WidgetTree->FindWidget(TEXT("PlayerPortraitFrame")));
    auto* TargetFrame=Cast<UImage>(HT->FindWidget(TEXT("CharacterPortraitFrame")));
    if (!SourceFrame||!TargetFrame) return false;
    TargetFrame->SetBrush(SourceFrame->GetBrush());
    TargetFrame->SetColorAndOpacity(SourceFrame->GetColorAndOpacity());
    // Preserve the approved portrait texture/UV and all outer menu geometry.
    if (auto* XP=HT->FindWidget(TEXT("CharacterExperienceBar"))) HT->RemoveWidget(XP);
    const auto Rect=[HT](const TCHAR* Name,float X,float Y,float W,float H)
    {
        if (auto* Widget=HT->FindWidget(Name)) if (auto* S=Cast<UCanvasPanelSlot>(Widget->Slot))
        { S->SetPosition({X,Y});S->SetSize({W,H});
          if (auto* Text=Cast<UTextBlock>(Widget))
          {
              Text->SetJustification(ETextJustify::Left);
              // Reused menu roots can drop cached unchanged level/XP glyphs during possession.
              // Redraw only these four small labels, preserving the menu and portrait caches.
              Text->ForceVolatile(true);
          } }
    };
    CastChecked<USizeBox>(HT->RootWidget)->SetHeightOverride(460);
    Rect(TEXT("CharacterPortrait"),54,40,230,340);
    Rect(TEXT("CharacterPortraitFrame"),40,24,258,374);
    Rect(TEXT("CharacterNameText"),340,42,620,76);
    Rect(TEXT("CharacterClassText"),344,145,612,56);
    Rect(TEXT("CharacterLevelText"),344,225,612,52);
    Rect(TEXT("CharacterExperienceText"),344,303,612,48);
    Rect(TEXT("IdentityDivider"),40,430,920,2);
    if (!SaveAuthoredWidget(Hero)) return false;

    const FLinearColor Gold(.73f,.55f,.29f,1.f), Bright(.95f,.80f,.49f,1.f), Dark(.075f,.053f,.033f,1.f);
    auto* ET=Entry->WidgetTree.Get();
    auto* Button=Cast<UButton>(ET->FindWidget(TEXT("AllocateButton")));
    if (!Button) return false;
    auto* Template=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/widgets/templates/buttons/W_ButtonBrownSquare_Icon"));
    auto* Plus=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/icons/gold/fg4_iconsGold_plus"));
    UButton* SourceButton=nullptr;
    if (Template) Template->WidgetTree->ForEachWidget([&](UWidget* W){if(auto* B=Cast<UButton>(W))SourceButton=B;});
    if (!SourceButton||!Plus) return false;
    auto ButtonStyle=SourceButton->GetStyle();
    ButtonStyle.NormalPadding=FMargin(0);ButtonStyle.PressedPadding=FMargin(0);
    Button->SetStyle(ButtonStyle);
    if (auto* Old=ET->FindWidget(TEXT("AllocateGlyph"))) ET->RemoveWidget(Old);
    if (auto* Old=ET->FindWidget(TEXT("AllocateLabel"))) ET->RemoveWidget(Old);
    auto* PlusImage=Cast<UImage>(ET->FindWidget(TEXT("AllocateIcon")));
    if (!PlusImage)
    {
        auto* Box=ET->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("AllocateIconSize"));
        Box->SetWidthOverride(28);Box->SetHeightOverride(28);
        PlusImage=ET->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("AllocateIcon"));
        Box->AddChild(PlusImage);Button->AddChild(Box);
        auto* Slot=CastChecked<UButtonSlot>(Box->Slot);Slot->SetHorizontalAlignment(HAlign_Center);Slot->SetVerticalAlignment(VAlign_Center);Slot->SetPadding(FMargin(0));
    }
    PlusImage->SetBrushFromTexture(Plus);PlusImage->SetVisibility(ESlateVisibility::HitTestInvisible);
    auto* AllocateSize=CastChecked<USizeBox>(ET->FindWidget(TEXT("AllocateSize")));
    AllocateSize->SetWidthOverride(76);AllocateSize->SetHeightOverride(76);
    auto* AllocateSlot=CastChecked<UHorizontalBoxSlot>(AllocateSize->Slot);
    AllocateSlot->SetVerticalAlignment(VAlign_Center);AllocateSlot->SetPadding(FMargin(12,0,16,0));
    auto* PlusSize=CastChecked<USizeBox>(ET->FindWidget(TEXT("AllocateIconSize")));
    PlusSize->SetWidthOverride(52);PlusSize->SetHeightOverride(52);
    auto* PlusSlot=CastChecked<UButtonSlot>(PlusSize->Slot);
    PlusSlot->SetHorizontalAlignment(HAlign_Center);PlusSlot->SetVerticalAlignment(VAlign_Center);PlusSlot->SetPadding(FMargin(0));
    if (!SaveAuthoredWidget(Entry)) return false;

    auto* PT=Primary->WidgetTree.Get();
    auto* Root=Cast<UVerticalBox>(PT->FindWidget(TEXT("VerticalBox_1")));
    auto* Title=Cast<UTextBlock>(PT->FindWidget(TEXT("TextBlock_109")));
    auto* Points=Cast<UHorizontalBox>(PT->FindWidget(TEXT("PrimaryPointsRow")));
    auto* Number=Cast<UTextBlock>(PT->FindWidget(TEXT("PrimaryPointsText")));
    auto* Label=Cast<UTextBlock>(PT->FindWidget(TEXT("PrimaryPointsLabel")));
    if (!Root||!Title||!Points||!Number||!Label) return false;
    // The left pane owns scrolling; the expanded section must contribute its desired height.
    if (auto* Size=Cast<USizeBox>(PT->RootWidget)) Size->ClearHeightOverride();
    Root->RemoveChild(Points);
    auto* PointsSlot=Cast<UVerticalBoxSlot>(Root->InsertChildAt(2,Points));
    PointsSlot->SetPadding(FMargin(42,18,42,28));PointsSlot->SetHorizontalAlignment(HAlign_Center);
    Label->SetText(FText::FromString(TEXT("可分配点数: ")));
    auto Font=Label->GetFont();Font.Size=38;Label->SetFont(Font);
    Font=Number->GetFont();Font.Size=42;Number->SetFont(Font);Number->SetColorAndOpacity(FSlateColor(Bright));
    Number->SetText(FText::FromString(TEXT("99")));
    if (!PT->FindWidget(TEXT("PrimaryPointsValue")))
    {
        Number->RemoveFromParent();
        if (auto* Badge=PT->FindWidget(TEXT("PrimaryPointsBadge"))) PT->RemoveWidget(Badge);
        auto* Value=PT->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(),TEXT("PrimaryPointsValue"));
        Value->AddChildToVerticalBox(Number)->SetHorizontalAlignment(HAlign_Center);
        auto* Line=PT->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("PrimaryPointsUnderline"));
        Line->SetBrushColor(Bright);Line->SetPadding(FMargin(0,2));
        Value->AddChildToVerticalBox(Line)->SetPadding(FMargin(0,0,0,2));
        Points->AddChildToHorizontalBox(Value)->SetVerticalAlignment(VAlign_Center);
    }
    // Four local units remain approximately one visible pixel in the scaled left panel.
    CastChecked<UBorder>(PT->FindWidget(TEXT("PrimaryPointsUnderline")))->SetPadding(FMargin(0,2));
    if (!PT->FindWidget(TEXT("CharacterStatusSection")))
    {
        auto* Section=PT->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(),TEXT("CharacterStatusSection"));
        Root->AddChildToVerticalBox(Section)->SetPadding(FMargin(28,40,28,24));
        auto* Heading=PT->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("CharacterStatusHeading"));
        Heading->SetText(FText::FromString(TEXT("角色状态")));Heading->SetFont(Title->GetFont());
        Heading->SetColorAndOpacity(Title->GetColorAndOpacity());Heading->SetJustification(ETextJustify::Center);
        Section->AddChildToVerticalBox(Heading)->SetPadding(FMargin(0,0,0,12));
        auto* Divider=PT->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("CharacterStatusDivider"));
        Divider->SetBrushColor(FLinearColor(.4f,.29f,.14f,.65f));Divider->SetPadding(FMargin(0,1));
        Section->AddChildToVerticalBox(Divider)->SetPadding(FMargin(8,0,8,20));
        auto* Card=PT->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("LegendaryPreviewCard"));
        Card->SetBrush(FSlateRoundedBoxBrush(FLinearColor(.12f,.085f,.05f,.35f),4.f,FLinearColor(.48f,.35f,.18f,.7f),1.f));
        Card->SetPadding(FMargin(20,18));Card->SetToolTipText(FText::FromString(TEXT("传奇威能界面占位，仅供展示测试；未接入伤害、属性或触发效果。")));
        Section->AddChildToVerticalBox(Card);
        auto* Row=PT->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass());Card->AddChild(Row);
        auto* IconBox=PT->ConstructWidget<USizeBox>(USizeBox::StaticClass());IconBox->SetWidthOverride(68);IconBox->SetHeightOverride(68);
        auto* Icon=PT->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("LegendaryPreviewIcon"));
        Icon->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/Icons/flat_skills_icons_no_color/warrior/warrior_29")));
        Icon->SetColorAndOpacity(Bright);IconBox->AddChild(Icon);Row->AddChildToHorizontalBox(IconBox)->SetVerticalAlignment(VAlign_Center);
        auto* Lines=PT->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass());
        auto* LinesSlot=Row->AddChildToHorizontalBox(Lines);LinesSlot->SetPadding(FMargin(20,0,0,0));LinesSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
        for (int32 I=0;I<2;++I)
        {
            auto* Text=PT->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),I?TEXT("LegendaryPreviewDescription"):TEXT("LegendaryPreviewName"));
            auto F=Label->GetFont();F.Size=I?30:38;Text->SetFont(F);Text->SetAutoWrapText(true);
            Text->SetText(FText::FromString(I?TEXT("传奇威能展示占位"):TEXT("余烬回响 · 测试")));
            Text->SetColorAndOpacity(I?Title->GetColorAndOpacity():FSlateColor(Bright));Lines->AddChildToVerticalBox(Text)->SetPadding(FMargin(0,I?10:0,0,0));
        }
    }
    auto* Section=CastChecked<UVerticalBox>(PT->FindWidget(TEXT("CharacterStatusSection")));
    CastChecked<UVerticalBoxSlot>(Section->Slot)->SetPadding(FMargin(0,40,0,24));
    if (auto* Old=PT->FindWidget(TEXT("CharacterStatusDivider"))) PT->RemoveWidget(Old);
    if (!PT->FindWidget(TEXT("CharacterStatusSeparator")))
    {
        auto* Source=PT->FindWidget(TEXT("W_Separator_1"));if (!Source) return false;
        auto* Divider=DuplicateObject<UWidget>(Source,PT,TEXT("CharacterStatusSeparator"));Divider->Slot=nullptr;
        auto* Slot=CastChecked<UVerticalBoxSlot>(Section->InsertChildAt(1,Divider));
        auto* SourceSlot=CastChecked<UVerticalBoxSlot>(Source->Slot);
        Slot->SetPadding(SourceSlot->GetPadding());Slot->SetSize(SourceSlot->GetSize());
        Slot->SetHorizontalAlignment(SourceSlot->GetHorizontalAlignment());Slot->SetVerticalAlignment(SourceSlot->GetVerticalAlignment());
    }
    // After extraction the nested entry owns its Designer appearance; do not overwrite it here.
    if (PT->FindWidget(TEXT("LegendaryPowerEntry"))) return SaveAuthoredWidget(Primary);
    auto* Card=CastChecked<UBorder>(PT->FindWidget(TEXT("LegendaryPreviewCard")));
    Card->SetBrush(FSlateRoundedBoxBrush(FLinearColor(.065f,.036f,.018f,1.f),4.f,FLinearColor(.32f,.21f,.105f,1.f),1.5f));
    Card->SetBrushColor(FLinearColor::White);Card->SetPadding(FMargin(28,14));
    if (auto* Description=PT->FindWidget(TEXT("LegendaryPreviewDescription"))) PT->RemoveWidget(Description);
    auto* Name=CastChecked<UTextBlock>(PT->FindWidget(TEXT("LegendaryPreviewName")));
    auto* IconBox=PT->FindWidget(TEXT("LegendaryPreviewIcon"))->GetParent();
    auto* Row=CastChecked<UHorizontalBox>(Card->GetContent());
    IconBox->RemoveFromParent();Name->RemoveFromParent();Row->ClearChildren();
    Row->AddChildToHorizontalBox(IconBox)->SetVerticalAlignment(VAlign_Center);
    auto* NameSlot=Row->AddChildToHorizontalBox(Name);NameSlot->SetPadding(FMargin(20,0,0,0));
    NameSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));NameSlot->SetVerticalAlignment(VAlign_Center);
    Name->SetAutoWrapText(false);Name->SetTextOverflowPolicy(ETextOverflowPolicy::Ellipsis);
    return SaveAuthoredWidget(Primary);
}

bool UUmbraSkillEditorLibrary::ExtractLegendaryPowerEntry()
{
    auto* Primary=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute"));
    if (!Primary) return false;
    auto* T=Primary->WidgetTree.Get();
    auto* Section=Cast<UVerticalBox>(T->FindWidget(TEXT("CharacterStatusSection")));
    if (!Section) return false;
    const TCHAR* Path=TEXT("/Game/UI/CharacterMenu/StatEntry/WBP_LegendaryPowerEntry");
    auto* Entry=LoadObject<UWidgetBlueprint>(nullptr,Path);
    auto* Old=Cast<UBorder>(T->FindWidget(TEXT("LegendaryPreviewCard")));
    if (!Entry)
    {
        if (!Old || !Old->GetContent()) return false;
        Entry=Cast<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUserWidget::StaticClass(),CreatePackage(Path),TEXT("WBP_LegendaryPowerEntry"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        if (!Entry) return false;
        auto* ET=Entry->WidgetTree.Get();
        auto* Frame=ET->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("PowerFrame"));
        Frame->SetBrush(Old->Background);Frame->SetBrushColor(Old->GetBrushColor());
        Frame->SetPadding(FMargin(28,20));Frame->SetToolTipText(Old->GetToolTipText());
        ET->RootWidget=Frame;
        // Widget children are siblings under WidgetTree, so duplicating only their panel
        // retains cross-package references. Copy each leaf into the new tree explicitly.
        auto* SourceIcon=Cast<UImage>(T->FindWidget(TEXT("LegendaryPreviewIcon")));
        auto* SourceName=Cast<UTextBlock>(T->FindWidget(TEXT("LegendaryPreviewName")));
        if (!SourceIcon || !SourceName) return false;
        auto* Contents=ET->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(),TEXT("PowerRow"));
        Frame->AddChild(Contents);
        auto* IconSize=ET->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("PowerIconSize"));
        IconSize->SetWidthOverride(68);IconSize->SetHeightOverride(68);
        auto* Icon=ET->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("LegendaryPreviewIcon"));
        Icon->SetBrush(SourceIcon->GetBrush());Icon->SetColorAndOpacity(SourceIcon->GetColorAndOpacity());
        IconSize->AddChild(Icon);Contents->AddChildToHorizontalBox(IconSize)->SetVerticalAlignment(VAlign_Center);
        auto* Name=ET->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("LegendaryPreviewName"));
        Name->SetText(SourceName->GetText());Name->SetFont(SourceName->GetFont());Name->SetColorAndOpacity(SourceName->GetColorAndOpacity());
        Name->SetAutoWrapText(false);Name->SetTextOverflowPolicy(ETextOverflowPolicy::Ellipsis);
        auto* NameSlot=Contents->AddChildToHorizontalBox(Name);NameSlot->SetPadding(FMargin(20,0,0,0));
        NameSlot->SetVerticalAlignment(VAlign_Center);NameSlot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
        FAssetRegistryModule::AssetCreated(Entry);
        if (!SaveAuthoredWidget(Entry)) return false;
    }
    auto* Instance=T->FindWidget(TEXT("LegendaryPowerEntry"));
    if (!Instance)
    {
        Instance=T->ConstructWidget<UUserWidget>(Entry->GeneratedClass.Get(),TEXT("LegendaryPowerEntry"));
        if (Old)
        {
            const int32 Index=Section->GetChildIndex(Old);
            T->RemoveWidget(Old);Section->InsertChildAt(Index,Instance);
        }
        else Section->AddChildToVerticalBox(Instance);
    }
    auto* Slot=CastChecked<UVerticalBoxSlot>(Instance->Slot);
    Slot->SetPadding(FMargin(40,20,40,24));Slot->SetHorizontalAlignment(HAlign_Fill);Slot->SetVerticalAlignment(VAlign_Center);
    return SaveAuthoredWidget(Primary);
}

