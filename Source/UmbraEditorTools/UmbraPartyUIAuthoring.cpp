#include "UmbraSkillEditorLibrary.h"
#include "UI/UmbraPartyEntry.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Components/Button.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/ScaleBox.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Engine/Font.h"
#include "Materials/MaterialInterface.h"

namespace
{
bool ConfigureShopPortraits()
{
    auto* Shop = LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    if (!Shop) return false;
    auto* Layout = Cast<UCanvasPanel>(Shop->WidgetTree->FindWidget(TEXT("ReferenceALayout")));
    auto* OldFrame = Cast<UImage>(Shop->WidgetTree->FindWidget(TEXT("PartyPortraitFrame0")));
    if (!Layout || !OldFrame) return false;
    const TCHAR* Path = TEXT("/Game/UI/Party/WBP_ShopPartyPortrait");
    auto* Entry = LoadObject<UWidgetBlueprint>(nullptr,Path);
    if (!Entry)
    {
        Entry = CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraPartyEntry::StaticClass(),
            CreatePackage(Path),TEXT("WBP_ShopPartyPortrait"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        auto* Tree = Entry->WidgetTree.Get();
        auto* Button = Tree->ConstructWidget<UButton>(UButton::StaticClass(),TEXT("SelectCharacterButton"));
        auto Style = Button->GetStyle();
        Style.Normal = FSlateNoResource(); Style.Hovered = FSlateNoResource(); Style.Pressed = FSlateNoResource(); Style.Disabled = FSlateNoResource();
        Style.NormalPadding = FMargin(0); Style.PressedPadding = FMargin(0); Button->SetStyle(Style);
        auto* Canvas = Tree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("PortraitLayout"));
        Canvas->SetVisibility(ESlateVisibility::HitTestInvisible); Button->AddChild(Canvas); Tree->RootWidget = Button;
        // Match the existing shop's 124 x 180 frame and its half-scale source border.
        auto* Scale = Tree->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("PortraitFrameScale"));
        Scale->SetStretch(EStretch::ScaleToFit);
        auto* Size = Tree->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("PortraitFrameSource"));
        Size->SetWidthOverride(248); Size->SetHeightOverride(360); Scale->AddChild(Size);
        auto* Frame = Tree->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("PortraitFrame"));
        Frame->SetBrush(OldFrame->GetBrush()); Size->AddChild(Frame);
        auto* FrameSlot = Canvas->AddChildToCanvas(Scale); FrameSlot->SetPosition({0,0}); FrameSlot->SetSize({124,180});
        auto* Portrait = Tree->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("PortraitImage"));
        auto* PortraitSlot = Canvas->AddChildToCanvas(Portrait); PortraitSlot->SetPosition({7,7}); PortraitSlot->SetSize({110,166}); PortraitSlot->SetZOrder(1);
        if (!UUmbraSkillEditorLibrary::SaveAuthoredWidget(Entry)) return false;
        auto* Defaults = CastChecked<UUmbraPartyEntry>(Entry->GeneratedClass->GetDefaultObject());
        Defaults->FallbackCaptureClass = LoadClass<AActor>(nullptr,TEXT("/Game/UI/HeroPortrait/BP_HerorPortraitCapture.BP_HerorPortraitCapture_C"));
        Defaults->FallbackPortraitMaterial = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/UI/HeroPortrait/M_UI_HeroPortrait"));
        if (!UUmbraSkillEditorLibrary::SaveAuthoredWidget(Entry)) return false;
    }
    auto* Portrait = Cast<UImage>(Entry->WidgetTree->FindWidget(TEXT("PortraitImage")));
    auto* OldPortrait = Cast<UImage>(Shop->WidgetTree->FindWidget(TEXT("PlayerPortrait")));
    if (!Portrait || !OldPortrait) return false;
    Portrait->SetBrush(OldPortrait->GetBrush());
    CastChecked<UUmbraPartyEntry>(Entry->GeneratedClass->GetDefaultObject())->bUseDynamicPortrait = false;
    if (!UUmbraSkillEditorLibrary::SaveAuthoredWidget(Entry)) return false;
    for (const TCHAR* Name : {TEXT("PlayerPortrait"),TEXT("PartyPortraitFrame0Scale"),TEXT("PartyPortraitFrame1Scale"),TEXT("PartyPortraitFrame2Scale")})
        if (auto* Widget = Shop->WidgetTree->FindWidget(Name)) Widget->SetVisibility(ESlateVisibility::Collapsed);
    for (int32 I=0; I<2; ++I)
    {
        const FName Name(*FString::Printf(TEXT("ShopCharacter%d"),I));
        if (auto* Existing = Cast<UUmbraPartyEntry>(Shop->WidgetTree->FindWidget(Name)))
        {
            Existing->bUseDynamicPortrait=false;
            continue;
        }
        auto* Widget = Shop->WidgetTree->ConstructWidget<UUmbraPartyEntry>(Entry->GeneratedClass.Get(),Name);
        Widget->CharacterIndex=I; Widget->CharacterLabel=FText::FromString(I==0 ? TEXT("Greystone") : TEXT("Rogue"));
        Widget->bUseDynamicPortrait=false;
        Widget->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
        auto* Slot=Layout->AddChildToCanvas(Widget); Slot->SetPosition({32.f+I*136.f,18}); Slot->SetSize({124,180}); Slot->SetZOrder(20);
    }
    return UUmbraSkillEditorLibrary::SaveAuthoredWidget(Shop);
}
}

bool UUmbraSkillEditorLibrary::ConfigurePartyUI()
{
    auto* Source = LoadObject<UWidgetBlueprint>(nullptr, TEXT("/Game/Asset/fantasy_gui_4/widgets/templates/nameplates/W_Nameplate_4"));
    auto* HUD = LoadObject<UWidgetBlueprint>(nullptr, TEXT("/Game/UI/HUD/WBP_CombatHUD"));
    auto* Font = LoadObject<UFont>(nullptr, TEXT("/Game/Asset/Font/SourceHanSerifSC-Regular_Font"));
    if (!Source || !HUD || !Font) return false;
    auto* HUDCanvas = Cast<UCanvasPanel>(HUD->WidgetTree->RootWidget);
    if (!HUDCanvas) return false;
    const TCHAR* Path = TEXT("/Game/UI/Party/WBP_PartyEntry");
    auto* Entry = LoadObject<UWidgetBlueprint>(nullptr, Path);
    if (!Entry)
    {
        Entry = CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraPartyEntry::StaticClass(),
            CreatePackage(Path),TEXT("WBP_PartyEntry"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        Entry->WidgetTree->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
        Entry->WidgetTree = DuplicateObject<UWidgetTree>(Source->WidgetTree,Entry,TEXT("WidgetTree"));
        auto* Tree = Entry->WidgetTree.Get();
        UWidget* Original = Tree->RootWidget;
        auto* Scale = Tree->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("PartyTemplateViewport"));
        Scale->SetStretch(EStretch::ScaleToFit); Scale->AddChild(Original);
        auto* Button = Tree->ConstructWidget<UButton>(UButton::StaticClass(),TEXT("SelectCharacterButton"));
        auto Style = Button->GetStyle();
        Style.Normal = FSlateNoResource(); Style.Hovered = FSlateNoResource(); Style.Pressed = FSlateNoResource(); Style.Disabled = FSlateNoResource();
        Style.NormalPadding = FMargin(0); Style.PressedPadding = FMargin(0);
        Button->SetStyle(Style); Button->AddChild(Scale);
        Tree->RootWidget = Button;
        // Hit testing belongs to one encompassing button; preserve all vendor visuals.
        Scale->SetVisibility(ESlateVisibility::HitTestInvisible);
        if (auto* Label = Cast<UTextBlock>(Tree->FindWidget(TEXT("TextBlock_0"))))
        {
            auto Info = Label->GetFont(); Info.FontObject = Font; Info.TypefaceFontName = TEXT("Default"); Label->SetFont(Info);
            Label->SetText(FText::FromString(TEXT("角色")));
        }
        if (!SaveAuthoredWidget(Entry)) return false;
        auto* Defaults = CastChecked<UUmbraPartyEntry>(Entry->GeneratedClass->GetDefaultObject());
        Defaults->FallbackCaptureClass = LoadClass<AActor>(nullptr,TEXT("/Game/UI/HeroPortrait/BP_HerorPortraitCapture.BP_HerorPortraitCapture_C"));
        Defaults->FallbackPortraitMaterial = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/UI/HeroPortrait/M_UI_HeroPortrait"));
        if (!Defaults->FallbackCaptureClass || !Defaults->FallbackPortraitMaterial || !SaveAuthoredWidget(Entry)) return false;
    }
    const auto Add = [Entry](UWidgetBlueprint* Owner,UCanvasPanel* Canvas,int32 Index,FVector2D Position,FVector2D Size)
    {
        const FName Name(*FString::Printf(TEXT("PartyCharacter%d"),Index));
        if (Owner->WidgetTree->FindWidget(Name)) return;
        auto* Widget = Owner->WidgetTree->ConstructWidget<UUmbraPartyEntry>(Entry->GeneratedClass.Get(),Name);
        Widget->CharacterIndex = Index;
        Widget->CharacterLabel = FText::FromString(Index == 0 ? TEXT("Greystone") : TEXT("Sparrow"));
        Widget->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
        auto* Slot = Canvas->AddChildToCanvas(Widget); Slot->SetPosition(Position); Slot->SetSize(Size); Slot->SetZOrder(20);
    };
    HUDCanvas->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    for (int32 I=0; I<2; ++I)
    {
        Add(HUD,HUDCanvas,I,FVector2D(22,200+I*108),FVector2D(320,96));
    }
    return SaveAuthoredWidget(HUD) && ConfigureShopPortraits();
}
