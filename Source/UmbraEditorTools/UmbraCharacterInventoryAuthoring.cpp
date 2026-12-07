#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/Button.h"
#include "Components/ButtonSlot.h"
#include "Components/ProgressBar.h"
#include "Engine/Texture2D.h"
#include "UI/UmbraHeroInfo.h"

namespace UmbraServiceUI
{
bool Save(UWidgetBlueprint* BP);
UCanvasPanelSlot* Place(UCanvasPanel*,UWidget*,float,float,float,float);
}

bool UUmbraSkillEditorLibrary::ReviseCharacterInventoryUI()
{
    using namespace UmbraServiceUI;
    auto* Tooltip=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Tooltip/WBP_ItemTooltip"));
    auto* Shop=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    auto* Hero=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo"));
    auto* Coin=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/DrummyfishFantasyRPGIcons2/icon_moneygold"));
    if(!Tooltip||!Shop||!Hero||!Coin) return false;
    const auto Font=CastChecked<UTextBlock>(Tooltip->WidgetTree->FindWidget(TEXT("ItemName")))->GetFont();
    const auto ButtonStyle=CastChecked<UButton>(Shop->WidgetTree->FindWidget(TEXT("ConfirmTradeButton")))->GetStyle();
    auto Text=[&](UWidgetTree* T,const TCHAR* Name,const TCHAR* Value,int32 Size)
    {
        auto* W=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),Name);auto F=Font;F.Size=Size;W->SetFont(F);
        W->SetText(FText::FromString(Value));W->SetColorAndOpacity(FSlateColor(FLinearColor(.86,.78,.60)));
        W->SetVisibility(ESlateVisibility::HitTestInvisible);return W;
    };
    auto Image=[&](UWidgetTree* T,const TCHAR* Name)
    {auto* W=T->ConstructWidget<UImage>(UImage::StaticClass(),Name);W->SetBrushFromTexture(Coin);W->SetVisibility(ESlateVisibility::HitTestInvisible);return W;};
    const auto SaveRevision=[](UWidgetBlueprint* BP)
    {
        BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
        TSet<FName> Names;
        BP->ForEachSourceWidget([&Names](UWidget* W){Names.Add(W->GetFName());});
        for(auto It=BP->WidgetVariableNameToGuidMap.CreateIterator();It;++It) if(!Names.Contains(It.Key())) It.RemoveCurrent();
        return UmbraServiceUI::Save(BP);
    };
    // Add a serialized footer after flavor text; it remains editable in the Designer.
    auto* T=Tooltip->WidgetTree.Get();
    if(!T->FindWidget(TEXT("ValueSection")))
    {
        auto* Root=CastChecked<UVerticalBox>(T->FindWidget(TEXT("VerticalBox_1")));
        auto* Row=T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(),TEXT("ValueSection"));
        auto* S=Root->AddChildToVerticalBox(Row);S->SetHorizontalAlignment(HAlign_Right);S->SetPadding(FMargin(12,14,12,6));
        auto* IconSize=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("ValueIconSize"));IconSize->SetWidthOverride(32);IconSize->SetHeightOverride(32);
        IconSize->AddChild(Image(T,TEXT("ValueGoldIcon")));Row->AddChildToHorizontalBox(IconSize)->SetVerticalAlignment(VAlign_Center);
        auto* Value=Text(T,TEXT("ItemValueText"),TEXT("—"),24);Value->SetToolTipText(FText::FromString(TEXT("单件价值（金币）")));
        auto* VS=Row->AddChildToHorizontalBox(Value);VS->SetPadding(FMargin(10,0,0,0));VS->SetVerticalAlignment(VAlign_Center);
    }
    if(!SaveRevision(Tooltip))return false;
    // Reuse the trade portrait including its exact crop, and leave the four GAS rows outside this WBP intact.
    T=Hero->WidgetTree.Get();
    if(!T->FindWidget(TEXT("CharacterNameText")))
    {
        Hero->GetPackage()->FullyLoad();ResetLoaders(Hero->GetPackage());Hero->ParentClass=UUmbraHeroInfo::StaticClass();
        auto* Root=CastChecked<USizeBox>(T->RootWidget);Root->ClearChildren();Root->SetWidthOverride(1000);Root->SetHeightOverride(500);
        auto* C=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("IdentityLayout"));Root->AddChild(C);
        auto* Portrait=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("CharacterPortrait"));
        Portrait->SetBrush(CastChecked<UImage>(Shop->WidgetTree->FindWidget(TEXT("PlayerPortrait")))->GetBrush());
        Place(C,Portrait,40,40,230,340);
        auto* Frame=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("CharacterPortraitFrame"));
        Frame->SetBrush(CastChecked<UImage>(Shop->WidgetTree->FindWidget(TEXT("PartyPortraitFrame0")))->GetBrush());Place(C,Frame,26,24,258,374);
        Place(C,Text(T,TEXT("CharacterNameText"),TEXT("—"),52),320,48,630,76);
        Place(C,Text(T,TEXT("CharacterClassText"),TEXT("—"),38),324,150,610,56);
        Place(C,Text(T,TEXT("CharacterLevelText"),TEXT("等级 —"),34),324,222,610,52);
        Place(C,Text(T,TEXT("CharacterExperienceText"),TEXT("经验 — / —"),30),324,300,620,48);
        auto* Progress=T->ConstructWidget<UProgressBar>(UProgressBar::StaticClass(),TEXT("CharacterExperienceBar"));
        Progress->SetFillColorAndOpacity(FLinearColor(.68,.39,.09));Place(C,Progress,324,366,610,14);
        auto* Rule=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("IdentityDivider"));Rule->SetColorAndOpacity(FLinearColor(.4,.29,.14));Place(C,Rule,40,444,920,2);
    }
    CastChecked<USizeBox>(T->RootWidget)->SetHeightOverride(760);
    const auto IdentityRect=[T](const TCHAR* Name,float X,float Y,float W,float H)
    {
        auto* Widget=T->FindWidget(Name);if (!Widget) return; // XP bar is optional after the menu polish migration.
        auto* Slot=CastChecked<UCanvasPanelSlot>(Widget->Slot);
        Slot->SetPosition({X,Y});Slot->SetSize({W,H});
        if(auto* Label=Cast<UTextBlock>(Widget))Label->SetJustification(ETextJustify::Center);
    };
    IdentityRect(TEXT("CharacterPortrait"),385,40,230,340);
    IdentityRect(TEXT("CharacterPortraitFrame"),371,24,258,374);
    IdentityRect(TEXT("CharacterNameText"),64,420,872,68);
    IdentityRect(TEXT("CharacterClassText"),64,492,872,50);
    IdentityRect(TEXT("CharacterLevelText"),64,550,872,48);
    IdentityRect(TEXT("CharacterExperienceText"),64,610,872,44);
    IdentityRect(TEXT("CharacterExperienceBar"),200,674,600,14);
    IdentityRect(TEXT("IdentityDivider"),40,724,920,2);
    CastChecked<UCanvasPanelSlot>(T->FindWidget(TEXT("CharacterPortrait"))->Slot)->SetZOrder(1);
    CastChecked<UCanvasPanelSlot>(T->FindWidget(TEXT("CharacterPortraitFrame"))->Slot)->SetZOrder(0);
    CastChecked<UTextBlock>(T->FindWidget(TEXT("CharacterNameText")))->SetTextOverflowPolicy(ETextOverflowPolicy::Ellipsis);
    if(!SaveRevision(Hero))return false;
    const TCHAR* Names[]={TEXT("FilterAll"),TEXT("FilterArmor"),TEXT("FilterWeapons"),TEXT("FilterAccessories"),TEXT("FilterMaterials"),TEXT("FilterOther")};
    const TCHAR* Labels[]={TEXT("全部"),TEXT("装备"),TEXT("武器"),TEXT("饰品"),TEXT("材料"),TEXT("其他")};
    const TCHAR* Paths[]={TEXT("/Game/UI/CharacterMenu/InventoryMenu/WBP_Inventory"),TEXT("/Game/UI/Forge/WBP_ForgeInventory"),TEXT("/Game/UI/Shop/WBP_TradePlayerInventory"),TEXT("/Game/UI/Shop/WBP_TradeMerchantInventory")};
    for(int32 View=0;View<4;++View)
    {
        auto* BP=LoadObject<UWidgetBlueprint>(nullptr,Paths[View]);if(!BP)return false;
        T=BP->WidgetTree.Get();
        if(!T->FindWidget(TEXT("FilterAll")))
        {
            auto* Bar=Cast<UHorizontalBox>(T->FindWidget(TEXT("FilterBar")));
            auto* Canvas=Cast<UCanvasPanel>(T->RootWidget);
            if(Bar)Bar->ClearChildren();
            if(View==1) for(int32 I=0;I<6;++I)if(auto* Old=T->FindWidget(FName(*FString::Printf(TEXT("BackpackButtonScale%d"),I))))Old->RemoveFromParent();
            for(int32 I=0;I<6;++I)
            {
                auto* B=T->ConstructWidget<UButton>(UButton::StaticClass(),Names[I]);B->SetStyle(ButtonStyle);B->SetToolTipText(FText::FromString(Labels[I]));
                auto* L=Text(T,*FString::Printf(TEXT("%sLabel"),Names[I]),Labels[I],View==0?30:View==1?19:16);L->SetJustification(ETextJustify::Center);B->AddChild(L);
                if(Bar){auto* S=Bar->AddChildToHorizontalBox(B);S->SetSize(FSlateChildSize(ESlateSizeRule::Fill));S->SetPadding(FMargin(2,6));}
                else Place(Canvas,B,I*(View==1?108:77),View==1?0:-110,View==1?104:73,View==1?46:36);
            }
        }
        if(View>=2)for(int32 I=0;I<6;++I)
        {
            auto* B=T->FindWidget(Names[I]);auto* S=CastChecked<UCanvasPanelSlot>(B->Slot);
            S->SetPosition(FVector2D(View==2?-68:480,I*56-4));S->SetSize(FVector2D(64,52));
        }
        if(View==0&&!T->FindWidget(TEXT("GoldText")))
        {
            auto* Footer=CastChecked<UHorizontalBox>(T->FindWidget(TEXT("HorizontalBox_618")));
            if(auto* Old=T->FindWidget(TEXT("FooterText")))Old->SetVisibility(ESlateVisibility::Collapsed);
            auto* Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("InventoryGoldIconSize"));Size->SetWidthOverride(42);Size->SetHeightOverride(42);
            Size->AddChild(Image(T,TEXT("InventoryGoldIcon")));Footer->AddChildToHorizontalBox(Size)->SetPadding(FMargin(12));
            Footer->AddChildToHorizontalBox(Text(T,TEXT("GoldText"),TEXT("—"),32))->SetVerticalAlignment(VAlign_Center);
        }
        if(View==1&&!T->FindWidget(TEXT("InventoryGoldIcon")))
        {
            if(auto* Old=T->FindWidget(TEXT("InventoryGoldLabel")))Old->SetVisibility(ESlateVisibility::Collapsed);
            Place(CastChecked<UCanvasPanel>(T->RootWidget),Image(T,TEXT("InventoryGoldIcon")),42,308,32,32);
        }
        if(!SaveRevision(BP))return false;
    }
    // Trade filters now live inside the two inventory views so each has its own real data binding.
    for(const TCHAR* Side:{TEXT("Player"),TEXT("Merchant")})for(int32 I=0;I<5;++I)
        for(const TCHAR* Kind:{TEXT("Filter"),TEXT("Icon")})
            if(auto* W=Shop->WidgetTree->FindWidget(FName(*FString::Printf(TEXT("%sBackpack%s%d"),Side,Kind,I))))W->RemoveFromParent();
    if(!SaveRevision(Shop))return false;
    for(const TCHAR* Path:{TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_AttributeMenu"),TEXT("/Game/UI/CharacterMenu/WBP_CharacterMenu"),TEXT("/Game/UI/Forge/WBP_WeaponUpgrade")})
    {auto* BP=LoadObject<UWidgetBlueprint>(nullptr,Path);if(!BP||!SaveRevision(BP))return false;}
    return true;
}

bool UUmbraSkillEditorLibrary::RefineInventorySortingUI()
{
    using namespace UmbraServiceUI;
    auto* Shop = LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    auto* Tooltip = LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Tooltip/WBP_ItemTooltip"));
    if (!Shop || !Tooltip) return false;
    const auto Style = CastChecked<UButton>(Shop->WidgetTree->FindWidget(TEXT("ConfirmTradeButton")))->GetStyle();
    auto Font = CastChecked<UTextBlock>(Tooltip->WidgetTree->FindWidget(TEXT("ItemName")))->GetFont(); Font.Size = 28;
    const TCHAR* Paths[] = {TEXT("/Game/UI/CharacterMenu/InventoryMenu/WBP_Inventory"),TEXT("/Game/UI/Forge/WBP_ForgeInventory"),TEXT("/Game/UI/Shop/WBP_TradePlayerInventory"),TEXT("/Game/UI/Shop/WBP_TradeMerchantInventory")};
    const TCHAR* Names[] = {TEXT("FilterAll"),TEXT("FilterArmor"),TEXT("FilterWeapons"),TEXT("FilterAccessories"),TEXT("FilterMaterials"),TEXT("FilterOther"),TEXT("SortByValueButton"),TEXT("SortByTypeButton")};
    const TCHAR* Labels[] = {TEXT("全部"),TEXT("装备"),TEXT("武器"),TEXT("饰品"),TEXT("材料"),TEXT("其他"),TEXT("整理"),TEXT("按类型")};
    const TCHAR* Icons[] = {TEXT("backpack"),TEXT("armor"),TEXT("daggers"),TEXT("neckless"),TEXT("anvil"),TEXT("questlog"),TEXT("backpack"),TEXT("menu")};
    for (int32 View = 0; View < 4; ++View)
    {
        auto* BP = LoadObject<UWidgetBlueprint>(nullptr,Paths[View]); if (!BP) return false;
        auto* T = BP->WidgetTree.Get();
        auto* Footer = Cast<UHorizontalBox>(T->FindWidget(TEXT("HorizontalBox_618")));
        // The imported decorative sort control has no native click binding.
        if (View == 0 && Footer)
            for (auto* Child : Footer->GetAllChildren())
                if (Cast<UUserWidget>(Child)) Child->RemoveFromParent();
        for (int32 I = View >= 2 ? 0 : 6; I < 8; ++I)
        {
            auto* B = Cast<UButton>(T->FindWidget(Names[I]));
            if (!B)
            {
                B = T->ConstructWidget<UButton>(UButton::StaticClass(),Names[I]); B->SetStyle(Style);
                if (Footer)
                {
                    auto* S = Footer->AddChildToHorizontalBox(B); S->SetSize(FSlateChildSize(ESlateSizeRule::Fill)); S->SetPadding(FMargin(4,6));
                }
                else Place(CastChecked<UCanvasPanel>(T->RootWidget),B,View == 1 ? 380+(I-6)*125 : View == 2 ? -68 : 480,View == 1 ? 300 : I*56-4,View == 1 ? 120 : 64,View == 1 ? 44 : 52);
            }
            B->ClearChildren(); B->SetToolTipText(FText::FromString(I == 6 ? TEXT("整理：金币优先，其余按价值从高到低") : I == 7 ? TEXT("按类型排列，同类按价值从高到低") : Labels[I]));
            if (View >= 2)
            {
                const FString Path = I == 6 ? TEXT("/Game/Asset/DrummyfishFantasyRPGIcons2/icon_moneygold") : FString::Printf(TEXT("/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_%s"),Icons[I]);
                auto* Texture = LoadObject<UTexture2D>(nullptr,*Path); if (!Texture) return false;
                const FName IconName(*FString::Printf(TEXT("%sSortIcon"),Names[I]));
                auto* Icon = Cast<UImage>(T->FindWidget(IconName)); if (!Icon) Icon = T->ConstructWidget<UImage>(UImage::StaticClass(),IconName);
                Icon->SetBrushFromTexture(Texture); Icon->SetDesiredSizeOverride(FVector2D(32,32)); Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
                CastChecked<UButtonSlot>(B->AddChild(Icon))->SetPadding(FMargin(12,8));
            }
            else
            {
                const FName LabelName(*FString::Printf(TEXT("%sSortLabel"),Names[I]));
                auto* Label = Cast<UTextBlock>(T->FindWidget(LabelName)); if (!Label) Label = T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),LabelName);
                Label->SetFont(Font); Label->SetText(FText::FromString(Labels[I])); Label->SetJustification(ETextJustify::Center); Label->SetVisibility(ESlateVisibility::HitTestInvisible); B->AddChild(Label);
            }
        }
        TSet<FName> LiveNames;
        BP->ForEachSourceWidget([&LiveNames](UWidget* W){ LiveNames.Add(W->GetFName()); });
        for (auto It = BP->WidgetVariableNameToGuidMap.CreateIterator(); It; ++It)
            if (!LiveNames.Contains(It.Key())) It.RemoveCurrent();
        if (!Save(BP)) return false;
    }
    return true;
}

bool UUmbraSkillEditorLibrary::ConfigurePrimaryAllocationUI()
{
    auto* Entry=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry"));
    auto* Panel=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute"));
    if(!Entry||!Panel)return false;
    auto* T=Entry->WidgetTree.Get();
    auto* Value=CastChecked<UTextBlock>(T->FindWidget(TEXT("StatValueText")));
    if(!T->FindWidget(TEXT("AllocateButton")))
    {
        auto* Row=CastChecked<UHorizontalBox>(T->FindWidget(TEXT("HorizontalBox_50")));
        auto* Box=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("AllocateSize"));
        Box->SetWidthOverride(54);Box->SetHeightOverride(54);
        auto* Button=T->ConstructWidget<UButton>(UButton::StaticClass(),TEXT("AllocateButton"));
        auto* Label=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("AllocateLabel"));
        auto Font=Value->GetFont();Font.Size=32;Label->SetFont(Font);Label->SetText(FText::FromString(TEXT("+")));
        Label->SetColorAndOpacity(Value->GetColorAndOpacity());Label->SetVisibility(ESlateVisibility::HitTestInvisible);
        Button->AddChild(Label);Box->AddChild(Button);
        auto* Slot=Row->AddChildToHorizontalBox(Box);Slot->SetVerticalAlignment(VAlign_Center);Slot->SetPadding(FMargin(12,0,0,0));
    }
    for (UWidget* W=T->FindWidget(TEXT("AllocateButton")); W; W=W->GetParent())
        W->SetVisibility(W->IsA<UButton>() ? ESlateVisibility::Visible : ESlateVisibility::SelfHitTestInvisible);
    if(!UmbraServiceUI::Save(Entry))return false;
    auto* P=Panel->WidgetTree.Get();
    if(!P->FindWidget(TEXT("PrimaryPointsText")))
    {
        auto* Root=CastChecked<UVerticalBox>(P->FindWidget(TEXT("VerticalBox_1")));
        auto* Row=P->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(),TEXT("PrimaryPointsRow"));
        auto Font=Value->GetFont();Font.Size=32;
        for(const bool IsValue:{false,true})
        {
            auto* Text=P->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),IsValue?TEXT("PrimaryPointsText"):TEXT("PrimaryPointsLabel"));
            Text->SetFont(Font);Text->SetColorAndOpacity(Value->GetColorAndOpacity());
            Text->SetText(FText::FromString(IsValue?TEXT("99"):TEXT("可分配点数")));
            auto* Slot=Row->AddChildToHorizontalBox(Text);Slot->SetPadding(FMargin(12,8));
            if(!IsValue)Slot->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
        }
        Root->AddChildToVerticalBox(Row);
    }
    return UmbraServiceUI::Save(Panel);
}
