#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/Button.h"
#include "Components/WidgetSwitcher.h"
#include "UI/UmbraForgeMenu.h"
#include "Engine/Texture2D.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/ScrollBox.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "UI/UmbraForgeAffixRow.h"

namespace UmbraServiceUI
{
bool Save(UWidgetBlueprint* BP);
UCanvasPanelSlot* Place(UCanvasPanel*,UWidget*,float,float,float,float);
}

bool UUmbraSkillEditorLibrary::PolishForgeScreens()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"));
    auto* Equipment=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_ForgeEquipment"));
    auto* Combat=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatInfo"));
    if(!BP||!Equipment||!Combat)return false;
    auto* T=BP->WidgetTree.Get();if(T->FindWidget(TEXT("ForgePageSwitcher")))return true;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());BP->ParentClass=UUmbraForgeMenu::StaticClass();
    const auto Font=CastChecked<UTextBlock>(T->FindWidget(TEXT("ForgeWorkbenchHeading")))->GetFont();
    const auto Style=CastChecked<UButton>(T->FindWidget(TEXT("UpgradeButton")))->GetStyle();
    auto* FrameTexture=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_simple"));
    const auto Label=[&](UCanvasPanel* Parent,const FString& Name,const FString& Text,float X,float Y,float W,float H,int Size)
    {
        auto* L=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*Name));auto F=Font;F.Size=Size;L->SetFont(F);
        L->SetText(FText::FromString(Text));L->SetColorAndOpacity(FSlateColor(FLinearColor(.84f,.79f,.66f)));
        L->SetJustification(ETextJustify::Center);Place(Parent,L,X,Y,W,H);return L;
    };
    const auto Button=[&](UCanvasPanel* P,const FString& Name,const FString& Text,float X,float Y,float W,float H,bool Enabled=true)
    {
        auto* B=T->ConstructWidget<UButton>(UButton::StaticClass(),FName(*Name));B->SetStyle(Style);B->SetIsEnabled(Enabled);Place(P,B,X,Y,W,H);
        auto* L=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*(Name+TEXT("Label"))));auto F=Font;F.Size=23;L->SetFont(F);L->SetText(FText::FromString(Text));L->SetJustification(ETextJustify::Center);B->AddChild(L);return B;
    };
    const auto Frame=[&](UCanvasPanel* P,const FString& Name,float X,float Y,float W,float H)
    {
        auto* I=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*Name));I->SetBrushFromTexture(FrameTexture);
        auto B=I->GetBrush();B.DrawAs=ESlateBrushDrawType::Border;B.Margin=FMargin(.025f);I->SetBrush(B);
        I->SetColorAndOpacity(FLinearColor(.5f,.43f,.32f));I->SetVisibility(ESlateVisibility::HitTestInvisible);Place(P,I,X,Y,W,H);return I;
    };
    auto* Left=CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ForgeWorkbench")));
    auto* Right=CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ForgeInventory")));
    for(auto* W:Left->GetAllChildren())
        if(W->GetFName()!=TEXT("ForgeWorkbenchFrame")&&W->GetFName()!=TEXT("ForgeWorkbenchHeading"))W->RemoveFromParent();
    for(const TCHAR* N:{TEXT("ForgeWorkbenchFrame"),TEXT("ForgeInventoryFrame")})
    {auto* I=CastChecked<UImage>(T->FindWidget(N));auto B=I->GetBrush();B.DrawAs=ESlateBrushDrawType::Border;B.Margin=FMargin(.025f);I->SetBrush(B);}
    if(auto* Fill=T->FindWidget(TEXT("ForgeInventoryFill")))Fill->RemoveFromParent();
    auto* Scale=CastChecked<UScaleBox>(T->FindWidget(TEXT("ForgeEquipmentScale")));
    auto* Old=Scale->GetContent();Scale->ClearChildren();Old->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    Scale->AddChild(T->ConstructWidget<UUserWidget>(Equipment->GeneratedClass.Get(),TEXT("ForgeEquipment")));
    auto* ES=CastChecked<UCanvasPanelSlot>(Scale->Slot);ES->SetPosition({238,20});ES->SetSize({426,578});
    auto* PS=CastChecked<UCanvasPanelSlot>(T->FindWidget(TEXT("ForgePrimaryAttributesScale"))->Slot);PS->SetPosition({28,270});
    Label(Right,TEXT("ForgeCharacterName"),TEXT("旅者"),28,38,188,44,25);
    Label(Right,TEXT("ForgeCharacterLevel"),TEXT("等级 —"),28,94,188,34,22);
    Button(Right,TEXT("AttributesButton"),TEXT("属性"),28,154,188,52);
    Button(Left,TEXT("MasterworkingButton"),TEXT("精铸"),74,82,250,54);
    Button(Left,TEXT("TemperingButton"),TEXT("回火"),360,82,250,54);
    auto* Switch=T->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass(),TEXT("ForgePageSwitcher"));Place(Left,Switch,20,146,644,790);
    for(int Mode=0;Mode<2;++Mode)
    {
        const FString Prefix=Mode?TEXT("Temper"):TEXT("Masterwork");
        auto* Page=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*(Prefix+TEXT("Page"))));Switch->AddChild(Page);
        Label(Page,Prefix+TEXT("ItemTitle"),Mode?TEXT("待回火物品"):TEXT("待强化物品"),142,190,360,42,25);
        auto* Slot=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),Mode?TEXT("TemperWeaponSlot"):TEXT("UpgradeWeaponSlot"));Place(Page,Slot,242,250,160,160);
        Frame(Slot,Prefix+TEXT("ItemFrame"),0,0,160,160);
        Label(Page,Mode?TEXT("TemperAffixPreview"):TEXT("UpgradeRankPreview"),Mode?TEXT("词缀 —"):TEXT("等级 —  →  等级 —"),122,446,400,40,23);
        Label(Page,Prefix+TEXT("CostHeading"),TEXT("消耗"),142,566,360,40,24);
        for(int I=0;I<4;++I)
        {
            auto* Cost=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*(Prefix+FString::Printf(TEXT("CostSlot%d"),I))));Place(Page,Cost,162+I*84,618,64,64);
            Frame(Cost,Prefix+FString::Printf(TEXT("CostFrame%d"),I),0,0,64,64);
            if(I==3)
            {
                auto* Icon=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(Prefix+TEXT("GoldIcon"))));
                Icon->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr,TEXT("/Game/Items/Currency/T_GoldPile")));Place(Cost,Icon,8,8,48,48);
                Icon->SetToolTipText(FText::FromString(TEXT("金币消耗")));
            }
            Label(Page,Prefix+FString::Printf(TEXT("CostQuantity%d"),I),TEXT("—"),162+I*84,682,64,28,18);
        }
        Button(Page,Mode?TEXT("TemperButton"):TEXT("UpgradeButton"),Mode?TEXT("回火"):TEXT("强化"),192,722,260,62,false);
    }
    Switch->SetActiveWidgetIndex(0);
    auto* Layout=CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ReferenceBLayout")));
    auto* Drawer=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("SecondaryAttributesDrawer"));Place(Layout,Drawer,704,62,510,966)->SetZOrder(20);
    Frame(Drawer,TEXT("SecondaryAttributesFrame"),0,0,510,966);
    Label(Drawer,TEXT("SecondaryAttributesTitle"),TEXT("属性详情"),24,20,386,42,25);
    Button(Drawer,TEXT("CloseAttributesButton"),TEXT("×"),440,16,50,48);
    auto* DetailScale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("SecondaryAttributesScale"));DetailScale->SetStretch(EStretch::ScaleToFit);Place(Drawer,DetailScale,20,78,470,860);
    auto* DetailSize=T->ConstructWidget<USizeBox>();DetailSize->SetWidthOverride(1000);DetailSize->SetHeightOverride(1830);DetailScale->AddChild(DetailSize);
    DetailSize->AddChild(T->ConstructWidget<UUserWidget>(Combat->GeneratedClass.Get(),TEXT("SecondaryAttributes")));
    Drawer->SetVisibility(ESlateVisibility::Collapsed);
    TArray<UWidget*> Reachable;T->GetAllWidgets(Reachable);TArray<UWidget*> Detached;
    BP->ForEachSourceWidget([&](UWidget* W){if(!Reachable.Contains(W))Detached.Add(W);});
    for(auto* W:Detached)W->Rename(*MakeUniqueObjectName(GetTransientPackage(),W->GetClass(),W->GetFName()).ToString(),GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    BP->WidgetVariableNameToGuidMap.Empty();return Save(BP);
}

bool UUmbraSkillEditorLibrary::MatchForgeSharedStyles()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"));
    auto* Shop=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    auto* Slot=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/InventoryMenu/WBP_InventorySlot"));
    auto* Equipment=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment"));
    auto* Bag=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_ForgeInventory"));
    if(!BP||!Shop||!Slot||!Equipment||!Bag)return false;
    auto* T=BP->WidgetTree.Get();if(T->FindWidget(TEXT("ForgeWorkbenchSharedFrameScale")))return true;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* Header=CastChecked<UImage>(Shop->WidgetTree->FindWidget(TEXT("PlayerHeader")));
    auto* Footer=CastChecked<UImage>(Shop->WidgetTree->FindWidget(TEXT("GoldRowFrame")));
    const auto CopyImage=[](UImage* Target,UImage* Source)
    {Target->SetBrush(Source->GetBrush());Target->SetColorAndOpacity(Source->GetColorAndOpacity());Target->SetRenderOpacity(Source->GetRenderOpacity());Target->SetVisibility(ESlateVisibility::HitTestInvisible);};
    // Same serialized frame/background as the trade header, including its 2x source-size wrapper.
    for(const TCHAR* Side:{TEXT("ForgeWorkbench"),TEXT("ForgeInventory")})
    {
        auto* Panel=CastChecked<UCanvasPanel>(T->FindWidget(Side));
        auto* Frame=CastChecked<UImage>(T->FindWidget(FName(*(FString(Side)+TEXT("Frame")))));
        Frame->RemoveFromParent();CopyImage(Frame,Header);
        auto* Scale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),FName(*(FString(Side)+TEXT("SharedFrameScale"))));
        Scale->SetStretch(EStretch::ScaleToFit);Scale->SetVisibility(ESlateVisibility::HitTestInvisible);
        const FVector2D Extent=CastChecked<UCanvasPanelSlot>(Panel->Slot)->GetSize();
        auto* Size=T->ConstructWidget<USizeBox>();Size->SetWidthOverride(Extent.X*2);Size->SetHeightOverride(Extent.Y*2);Size->AddChild(Frame);Scale->AddChild(Size);
        Place(Panel,Scale,0,0,Extent.X,Extent.Y)->SetZOrder(-10);
    }
    auto* Background=CastChecked<UImage>(Slot->WidgetTree->FindWidget(TEXT("SlotBackground")));
    auto* Border=CastChecked<UImage>(Slot->WidgetTree->FindWidget(TEXT("RarityFrame")));
    for(int Mode=0;Mode<2;++Mode)
    {
        const FString Prefix=Mode?TEXT("Temper"):TEXT("Masterwork");
        const auto ApplySlot=[&](UCanvasPanel* Parent,const FString& FrameName,float Size)
        {
            auto* Fill=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(FrameName+TEXT("InventoryBackground"))));CopyImage(Fill,Background);
            Place(Parent,Fill,0,0,Size,Size)->SetZOrder(-1);
            auto* Frame=CastChecked<UImage>(T->FindWidget(FName(*FrameName)));CopyImage(Frame,Border);
            CastChecked<UCanvasPanelSlot>(Frame->Slot)->SetZOrder(0);
        };
        ApplySlot(CastChecked<UCanvasPanel>(T->FindWidget(Mode?TEXT("TemperWeaponSlot"):TEXT("UpgradeWeaponSlot"))),Prefix+TEXT("ItemFrame"),160);
        for(int I=0;I<4;++I)
            ApplySlot(CastChecked<UCanvasPanel>(T->FindWidget(FName(*(Prefix+FString::Printf(TEXT("CostSlot%d"),I))))),Prefix+FString::Printf(TEXT("CostFrame%d"),I),64);
    }
    // Direct reference: no duplicate equipment WBP, no changes to any of its internal widgets/defaults.
    auto* Scale=CastChecked<UScaleBox>(T->FindWidget(TEXT("ForgeEquipmentScale")));
    auto* Old=Scale->GetContent();Scale->ClearChildren();Old->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    Scale->AddChild(T->ConstructWidget<UUserWidget>(Equipment->GeneratedClass.Get(),TEXT("ForgeEquipment")));
    auto* ES=CastChecked<UCanvasPanelSlot>(Scale->Slot);ES->SetPosition({238,20});ES->SetSize({426,578});
    // Footer remains part of the live inventory view so both values retain the existing snapshot bindings.
    auto* BT=Bag->WidgetTree.Get();auto* Canvas=CastChecked<UCanvasPanel>(BT->RootWidget);
    if(!BT->FindWidget(TEXT("InventoryFooterFrame")))
    {
        auto* Frame=BT->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("InventoryFooterFrame"));CopyImage(Frame,Footer);Place(Canvas,Frame,0,302,650,42)->SetZOrder(-1);
        auto* Gold=CastChecked<UTextBlock>(BT->FindWidget(TEXT("GoldText")));
        auto* Count=CastChecked<UTextBlock>(BT->FindWidget(TEXT("CapacityText")));
        auto* G=CastChecked<UCanvasPanelSlot>(Gold->Slot);G->SetPosition({92,310});G->SetSize({230,28});
        auto* C=CastChecked<UCanvasPanelSlot>(Count->Slot);C->SetPosition({454,310});C->SetSize({166,28});Count->SetJustification(ETextJustify::Right);
        for(int I=0;I<2;++I)
        {
            auto* Label=BT->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),I?TEXT("InventoryCapacityLabel"):TEXT("InventoryGoldLabel"));
            Label->SetFont(Gold->GetFont());Label->SetColorAndOpacity(Gold->GetColorAndOpacity());Label->SetText(FText::FromString(I?TEXT("背包"):TEXT("金币")));
            Place(Canvas,Label,I?370:24,310,70,28);
        }
        if(!Save(Bag))return false;
    }
    BP->WidgetVariableNameToGuidMap.Empty();return Save(BP);
}

bool UUmbraSkillEditorLibrary::ConfigureForgeAffixComparison()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"));
    if(!BP)return false;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* T=BP->WidgetTree.Get();
    auto Font=CastChecked<UTextBlock>(T->FindWidget(TEXT("ForgeWorkbenchHeading")))->GetFont();
    const FLinearColor Ivory(.84f,.79f,.66f);
    auto* RowBP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_ForgeAffixRow"));
    if(!RowBP)
    {
        RowBP=CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraForgeAffixRow::StaticClass(),
            CreatePackage(TEXT("/Game/UI/Forge/WBP_ForgeAffixRow")),TEXT("WBP_ForgeAffixRow"),BPTYPE_Normal,
            UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        auto* RT=RowBP->WidgetTree.Get();auto* Root=RT->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(),TEXT("AffixRow"));RT->RootWidget=Root;
        const auto Text=[&](const TCHAR* Name,int Size)
        {
            auto* W=RT->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),Name);auto F=Font;F.Size=Size;W->SetFont(F);
            W->SetColorAndOpacity(Ivory);W->SetAutoWrapText(true);W->SetText(FText::FromString(TEXT("—")));return W;
        };
        auto* Label=Text(TEXT("AffixLabel"),20);Label->SetText(FText::FromString(TEXT("词缀")));
        Root->AddChildToVerticalBox(Label)->SetPadding(FMargin(0,2,0,2));
        auto* Values=RT->ConstructWidget<UHorizontalBox>();Root->AddChildToVerticalBox(Values)->SetPadding(FMargin(0,0,0,6));
        for(const TCHAR* Name:{TEXT("BeforeValue"),TEXT("ChangeMarker"),TEXT("AfterValue")})
        {
            auto* Value=Text(Name,22);const bool bMarker=FString(Name)==TEXT("ChangeMarker");
            Value->SetJustification(bMarker?ETextJustify::Center:ETextJustify::Left);
            FSlateChildSize Size;Size.SizeRule=ESlateSizeRule::Fill;Size.Value=bMarker?.16f:.42f;
            Values->AddChildToHorizontalBox(Value)->SetSize(Size);
        }
        if(!Save(RowBP))return false;
    }
    auto* Default=BP->GeneratedClass->GetDefaultObject();
    FObjectPropertyBase* RowProperty=FindFProperty<FObjectPropertyBase>(Default->GetClass(),TEXT("AffixRowClass"));
    if(!RowProperty)return false;RowProperty->SetObjectPropertyValue_InContainer(Default,RowBP->GeneratedClass.Get());
    if(T->FindWidget(TEXT("MasterworkAffixList")))
    {
        // Upgrade only the exact first-pass spacing; subsequent Designer edits are preserved.
        auto* OldFrame=CastChecked<UCanvasPanelSlot>(T->FindWidget(TEXT("MasterworkComparisonFrame"))->Slot);
        if(FMath::IsNearlyEqual(OldFrame->GetPosition().Y,318.0))
        {
            for(int Mode=0;Mode<2;++Mode)
            {
                const FString Prefix=Mode?TEXT("Temper"):TEXT("Masterwork");
                const auto Position=[&](const FString& Name,FVector2D Value){CastChecked<UCanvasPanelSlot>(T->FindWidget(FName(*Name))->Slot)->SetPosition(Value);};
                Position(Prefix+TEXT("ItemTitle"),{42,20});Position(Mode?TEXT("TemperWeaponSlot"):TEXT("UpgradeWeaponSlot"),{242,68});
                Position(Prefix+TEXT("ComparisonFrame"),{42,252});
                CastChecked<UCanvasPanelSlot>(T->FindWidget(FName(*(Prefix+TEXT("ComparisonFrame"))))->Slot)->SetSize({560,304});
                Position(Prefix+TEXT("ComparisonStatus"),{66,268});Position(Prefix+TEXT("BeforeHeading"),{66,299});Position(Prefix+TEXT("AfterHeading"),{362,299});
                Position(Prefix+TEXT("AffixList"),{66,330});
                CastChecked<UCanvasPanelSlot>(T->FindWidget(FName(*(Prefix+TEXT("AffixList"))))->Slot)->SetSize({512,206});
            }
            RowBP->GetPackage()->FullyLoad();ResetLoaders(RowBP->GetPackage());
            auto* Label=RowBP->WidgetTree->FindWidget(TEXT("AffixLabel"));
            CastChecked<UVerticalBoxSlot>(Label->Slot)->SetPadding(FMargin(0,2,0,2));
            auto* Values=RowBP->WidgetTree->FindWidget(TEXT("BeforeValue"))->GetParent();
            CastChecked<UVerticalBoxSlot>(Values->Slot)->SetPadding(FMargin(0,0,0,6));
            if(!Save(RowBP))return false;
        }
        return Save(BP);
    }
    const auto Label=[&](UCanvasPanel* Parent,const FString& Name,const FString& Text,float X,float Y,float W,float H,int Size)
    {
        auto* L=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*Name));auto F=Font;F.Size=Size;L->SetFont(F);
        L->SetText(FText::FromString(Text));L->SetColorAndOpacity(Ivory);Place(Parent,L,X,Y,W,H);return L;
    };
    for(int Mode=0;Mode<2;++Mode)
    {
        const FString Prefix=Mode?TEXT("Temper"):TEXT("Masterwork");
        auto* Page=CastChecked<UCanvasPanel>(T->FindWidget(FName(*(Prefix+TEXT("Page")))));
        auto* Item=CastChecked<UCanvasPanel>(T->FindWidget(Mode?TEXT("TemperWeaponSlot"):TEXT("UpgradeWeaponSlot")));
        CastChecked<UCanvasPanelSlot>(Item->Slot)->SetPosition({242,68});
        auto* Title=CastChecked<UTextBlock>(T->FindWidget(FName(*(Prefix+TEXT("ItemTitle")))));
        CastChecked<UCanvasPanelSlot>(Title->Slot)->SetPosition({42,20});CastChecked<UCanvasPanelSlot>(Title->Slot)->SetSize({560,44});
        Title->SetClipping(EWidgetClipping::ClipToBounds);
        T->FindWidget(Mode?TEXT("TemperAffixPreview"):TEXT("UpgradeRankPreview"))->SetVisibility(ESlateVisibility::Collapsed);
        T->FindWidget(FName(*(Prefix+TEXT("ItemFrame"))))->SetVisibility(ESlateVisibility::Collapsed);
        auto* Icon=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(Prefix+TEXT("ItemIcon"))));
        Place(Item,Icon,12,12,136,136)->SetZOrder(1);Icon->SetVisibility(ESlateVisibility::Collapsed);
        auto* Background=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(Prefix+TEXT("ComparisonFrame"))));
        Background->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/GUI_elements/info_window_2")));
        auto Brush=Background->GetBrush();Brush.DrawAs=ESlateBrushDrawType::Box;Brush.Margin=FMargin(.12f);Background->SetBrush(Brush);
        Background->SetVisibility(ESlateVisibility::HitTestInvisible);Place(Page,Background,42,252,560,304);
        Label(Page,Prefix+TEXT("ComparisonStatus"),TEXT("尚未放入物品"),66,268,512,26,20);
        Label(Page,Prefix+TEXT("BeforeHeading"),TEXT("当前"),66,299,220,25,18);
        Label(Page,Prefix+TEXT("AfterHeading"),Mode?TEXT("回火后"):TEXT("精铸后"),362,299,210,25,18);
        auto* List=T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),FName(*(Prefix+TEXT("AffixList"))));
        List->SetConsumeMouseWheel(EConsumeMouseWheel::WhenScrollingPossible);Place(Page,List,66,330,512,206);
    }
    return Save(BP);
}
