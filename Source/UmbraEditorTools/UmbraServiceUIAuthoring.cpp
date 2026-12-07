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
#include "Components/ButtonSlot.h"
#include "Components/Border.h"
#include "Components/ScrollBox.h"
#include "Components/ScrollBoxSlot.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/Texture2D.h"
#include "Engine/Font.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Editor.h"
#include "Slate/WidgetRenderer.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "UObject/SavePackage.h"
#include "RenderingThread.h"
#include "GameFramework/PlayerController.h"
#include "UI/Inventory/UmbraInventoryMenu.h"
#include "Components/UniformGridPanel.h"
#include "UObject/UnrealType.h"
#include "UI/UmbraSkillTreeView.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Components/BorderSlot.h"
#include "Components/WidgetSwitcher.h"
#include "Components/WidgetSwitcherSlot.h"
#include "UI/UmbraCharacterMenu.h"
#include "UI/UmbraCharacterStatsPanel.h"
#include "UI/UmbraStatEntry.h"
#include "UI/UmbraSchoolBanner.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/SizeBoxSlot.h"

namespace UmbraServiceUI
{
const FString Fantasy = TEXT("/Game/Asset/fantasy_gui_4/textures/");
const FString Classic = TEXT("/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/");
const FLinearColor Gold(.72f,.52f,.25f), Ivory(.84f,.79f,.66f), Muted(.40f,.44f,.48f);

UTexture2D* Texture(const FString& Path)
{
    auto* Result = LoadObject<UTexture2D>(nullptr, *Path);
    checkf(Result, TEXT("Missing service UI texture: %s"), *Path);
    return Result;
}
UCanvasPanelSlot* Place(UCanvasPanel* Parent, UWidget* W, float X, float Y, float Width, float Height)
{
    auto* S = Parent->AddChildToCanvas(W); S->SetPosition({X,Y}); S->SetSize({Width,Height}); return S;
}
bool Save(UWidgetBlueprint* BP)
{
    BP->ForEachSourceWidget([BP](UWidget* W)
    {
        if (!BP->WidgetVariableNameToGuidMap.Contains(W->GetFName())) BP->OnVariableAdded(W->GetFName());
    });
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    if (BP->Status == BS_Error) return false;
    BP->MarkPackageDirty(); FSavePackageArgs Args; Args.TopLevelFlags = RF_Public|RF_Standalone;
    return UPackage::SavePackage(BP->GetPackage(), BP, *FPackageName::LongPackageNameToFilename(BP->GetPackage()->GetName(),FPackageName::GetAssetPackageExtension()), Args);
}

// The helpers only author serialized Designer widgets. No runtime construction or styling overrides.
struct FScreen
{
    UWidgetBlueprint* BP;
    UWidgetTree* T;
    UCanvasPanel* C;
    FSlateFontInfo Font;
    FSlateBrush Background;
    FButtonStyle ButtonStyle;

    FScreen(const TCHAR* Path, const TCHAR* Title, const TCHAR* Subtitle, UWidgetBlueprint* Existing=nullptr)
    {
        BP = Existing ? Existing : CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUserWidget::StaticClass(),
            CreatePackage(Path), FName(*FPackageName::GetShortName(Path)), BPTYPE_Normal,
            UWidgetBlueprint::StaticClass(), UWidgetBlueprintGeneratedClass::StaticClass()));
        if(Existing)
        {
            BP->Modify();
            BP->WidgetTree->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
            BP->WidgetTree=NewObject<UWidgetTree>(BP,TEXT("WidgetTree"),RF_Transactional);
            BP->WidgetVariableNameToGuidMap.Empty();
        }
        else FAssetRegistryModule::AssetCreated(BP);
        T=BP->WidgetTree;
        auto* Scale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("ViewportScale"));
        Scale->SetStretch(EStretch::ScaleToFit); T->RootWidget=Scale;
        auto* Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("DesignSize"));
        Size->SetWidthOverride(1440); Size->SetHeightOverride(900); Scale->AddChild(Size);
        C=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("ScreenCanvas")); Size->AddChild(C);
        auto* Menu=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/WBP_CharacterMenu"));
        Background=CastChecked<UImage>(Menu->WidgetTree->FindWidget(TEXT("Image_162")))->GetBrush();
        auto* Tooltip=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Tooltip/WBP_ItemTooltip"));
        Font=CastChecked<UTextBlock>(Tooltip->WidgetTree->FindWidget(TEXT("ItemName")))->GetFont();
        Font.OutlineSettings.OutlineSize=0;
        ButtonStyle=CastChecked<UButton>(Menu->WidgetTree->FindWidget(TEXT("CharacterPageButton")))->GetStyle();
        // Opaque backing keeps the inherited translucent navy readable over bright levels.
        Rect(C,TEXT("OpaqueBacking"),0,0,1440,900,FLinearColor(.004f,.006f,.012f,1));
        auto* Back=Image(C,TEXT("CharacterMenuBackground"),0,0,1440,900,TEXT("")); Back->SetBrush(Background);
        auto* Rim=Image(C,TEXT("WindowFrame"),0,0,1440,900,Fantasy+TEXT("borders/fg4_borders_tooltip"));
        auto Brush=Rim->GetBrush(); Brush.DrawAs=ESlateBrushDrawType::Box; Brush.Margin=FMargin(.2f); Rim->SetBrush(Brush);
        Rim->SetColorAndOpacity(FLinearColor(.14f,.17f,.24f));
        Label(C,TEXT("Brand"),TEXT("U M B R A"),36,25,210,26,15,Gold);
        Label(C,TEXT("ScreenTitle"),Title,260,24,920,55,32,Ivory,true);
        Label(C,TEXT("ScreenSubtitle"),Subtitle,330,79,780,30,14,Muted,true);
        Image(C,TEXT("HeaderOrnament"),380,111,680,14,Fantasy+TEXT("borders/fg4_separator2"));
        Label(C,TEXT("PresentationBadge"),TEXT("界面预览"),1260,36,130,28,15,Muted,true);
        Rect(C,TEXT("FooterRule"),38,829,1364,1,FLinearColor(.13f,.11f,.08f));
        Label(C,TEXT("FooterHint"),TEXT("选择物品以查看详情"),42,850,780,25,15,Muted);
        Label(C,TEXT("FooterEdition"),TEXT("UMBRA   /   庇护所"),1110,850,280,25,14,Gold,false);
    }
    UImage* Image(UCanvasPanel* P,const FString& Name,float X,float Y,float W,float H,const FString& Path)
    {
        auto* I=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*Name));
        if (!Path.IsEmpty()) I->SetBrushFromTexture(Texture(Path));
        I->SetVisibility(ESlateVisibility::HitTestInvisible); Place(P,I,X,Y,W,H); return I;
    }
    void Rect(UCanvasPanel* P,const FString& N,float X,float Y,float W,float H,FLinearColor Color)
    { auto* I=Image(P,N,X,Y,W,H,TEXT("")); I->SetColorAndOpacity(Color); }
    UTextBlock* Label(UCanvasPanel* P,const FString& Name,const FString& Text,float X,float Y,float W,float H,int Size=18,FLinearColor Color=Ivory,bool Center=false)
    {
        auto* L=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*Name));
        auto F=Font; F.Size=Size; L->SetFont(F); L->SetText(FText::FromString(Text)); L->SetColorAndOpacity(FSlateColor(Color));
        L->SetJustification(Center?ETextJustify::Center:ETextJustify::Left); L->SetAutoWrapText(true);
        L->SetVisibility(ESlateVisibility::HitTestInvisible); Place(P,L,X,Y,W,H); return L;
    }
    UCanvasPanel* Panel(const FString& Name,float X,float Y,float W,float H,const FString& Title)
    {
        auto* P=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*Name)); Place(C,P,X,Y,W,H);
        Rect(P,Name+TEXT("Fill"),0,0,W,H,FLinearColor(.009f,.012f,.019f));
        auto* Frame=Image(P,Name+TEXT("Frame"),0,0,W,H,Fantasy+TEXT("borders/fg4_borders_simple"));
        auto B=Frame->GetBrush(); B.DrawAs=ESlateBrushDrawType::Box;B.Margin=FMargin(.25f);Frame->SetBrush(B);
        Frame->SetColorAndOpacity(FLinearColor(.14f,.17f,.24f));
        Label(P,Name+TEXT("Heading"),Title,24,18,W-48,34,23,Gold);
        Rect(P,Name+TEXT("Rule"),24,62,W-48,1,FLinearColor(.16f,.12f,.07f)); return P;
    }
    UButton* Button(UCanvasPanel* P,const FString& Name,const FString& Text,float X,float Y,float W,float H,bool Enabled=true)
    {
        auto* B=T->ConstructWidget<UButton>(UButton::StaticClass(),FName(*Name)); B->SetStyle(ButtonStyle);
        auto* L=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*(Name+TEXT("Label"))));
        auto F=Font;F.Size=17;L->SetFont(F);L->SetText(FText::FromString(Text));L->SetColorAndOpacity(FSlateColor(Ivory));
        L->SetJustification(ETextJustify::Center);B->AddChild(L);B->SetIsEnabled(Enabled); Place(P,B,X,Y,W,H);return B;
    }
    void Slot(UCanvasPanel* P,const FString& Name,float X,float Y,float Size,const FString& Icon=TEXT(""),const FString& Rarity=TEXT("grey"))
    {
        auto* Slot=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*Name));Place(P,Slot,X,Y,Size,Size);
        Image(Slot,Name+TEXT("Background"),0,0,Size,Size,Classic+TEXT("SpecialFrames/Background_grey"));
        if(!Icon.IsEmpty()) Image(Slot,Name+TEXT("Icon"),Size*.15f,Size*.15f,Size*.7f,Size*.7f,Fantasy+TEXT("icons/items/fg4_icons_")+Icon);
        Image(Slot,Name+TEXT("Frame"),0,0,Size,Size,Classic+TEXT("SpecialFrames/Frame_")+Rarity);
    }
    void Grid(UCanvasPanel* P,const FString& Name,float X,float Y,int Columns,int Rows,int Filled,bool WeaponsOnly=false)
    {
        // All entries stay in the Designer. ScrollBox is ready for additional authored rows.
        auto* Scroll=T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),FName(*(Name+TEXT("Scroll"))));
        Place(P,Scroll,X,Y,Columns*76+14,Rows*76);
        auto* Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),FName(*(Name+TEXT("Size"))));
        Size->SetWidthOverride(Columns*76);Size->SetHeightOverride(Rows*76);Scroll->AddChild(Size);
        auto* Canvas=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*Name));Size->AddChild(Canvas);
        const TCHAR* Icons[]={TEXT("daggers"),TEXT("axe"),TEXT("shield"),TEXT("helmet"),TEXT("armor"),TEXT("ring"),TEXT("bow"),TEXT("boots"),TEXT("neckless"),TEXT("gloves")};
        const TCHAR* Rarities[]={TEXT("grey"),TEXT("green"),TEXT("blue"),TEXT("purple")};
        const TCHAR* Weapons[]={TEXT("daggers"),TEXT("axe"),TEXT("bow"),TEXT("firesword")};
        for(int I=0;I<Columns*Rows;++I)Slot(Canvas,FString::Printf(TEXT("%s_%02d"),*Name,I+1),(I%Columns)*76,(I/Columns)*76,70,I<Filled?(WeaponsOnly?Weapons[I%4]:Icons[I%10]):TEXT(""),I<Filled?Rarities[I%4]:TEXT("grey"));
    }
    void Hint(const TCHAR* Value)
    { CastChecked<UTextBlock>(T->FindWidget(TEXT("FooterHint")))->SetText(FText::FromString(Value)); }
};

void Shop(FScreen& S)
{
    auto* Player=S.Panel(TEXT("PlayerInventory"),36,145,454,660,TEXT("旅者行囊"));
    S.Label(Player,TEXT("PlayerGold"),TEXT("持有金币    —"),24,78,390,28,17,Gold);
    S.Label(Player,TEXT("PlayerCategories"),TEXT("全部    /    武器    /    护甲    /    材料"),24,123,410,28,15,Muted);
    S.Grid(Player,TEXT("PlayerItemGrid"),32,176,5,4,12);
    S.Label(Player,TEXT("PlayerGridNote"),TEXT("旅途珍藏与随身补给"),32,492,380,28,14,Muted);
    S.Label(Player,TEXT("SellTrayTitle"),TEXT("待售物品"),28,542,130,28,18,Gold);
    for(int I=0;I<4;++I)S.Slot(Player,FString::Printf(TEXT("SellOffer_%d"),I),30+I*77,581,62);
    auto* Merchant=S.Panel(TEXT("MerchantInventory"),950,145,454,660,TEXT("行商"));
    S.Label(Merchant,TEXT("MerchantGold"),TEXT("行商金币    —"),24,78,390,28,17,Gold);
    S.Label(Merchant,TEXT("MerchantCategories"),TEXT("全部    /    武器    /    护甲    /    材料"),24,123,410,28,15,Muted);
    S.Grid(Merchant,TEXT("MerchantItemGrid"),32,176,5,4,17);
    S.Label(Merchant,TEXT("MerchantGridNote"),TEXT("远道而来的珍稀货物"),32,492,380,28,14,Muted);
    S.Label(Merchant,TEXT("BuyTrayTitle"),TEXT("待购物品"),28,542,130,28,18,Gold);
    for(int I=0;I<4;++I)S.Slot(Merchant,FString::Printf(TEXT("BuyOffer_%d"),I),30+I*77,581,62);
    auto* Offer=S.Panel(TEXT("TradeSummary"),510,145,420,660,TEXT("交易清单"));
    S.Image(Offer,TEXT("TradeEmblem"),154,86,112,112,Fantasy+TEXT("icons/items/fg4_icons_backpack"));
    S.Label(Offer,TEXT("SelectedItemName"),TEXT("尚未选择物品"),30,224,360,38,25,Ivory,true);
    S.Label(Offer,TEXT("SelectedItemDescription"),TEXT("物品说明、品质与需求\n将在此显示"),45,278,330,80,17,Muted,true);
    S.Rect(Offer,TEXT("TradeDivider"),32,378,356,1,FLinearColor(.17f,.13f,.08f));
    S.Label(Offer,TEXT("BuyTotalLabel"),TEXT("购买合计"),32,410,250,28,18,Muted);
    S.Label(Offer,TEXT("BuyTotalValue"),TEXT("—"),322,410,60,28,18,Gold,true);
    S.Label(Offer,TEXT("SellTotalLabel"),TEXT("出售合计"),32,454,250,28,18,Muted);
    S.Label(Offer,TEXT("SellTotalValue"),TEXT("—"),322,454,60,28,18,Gold,true);
    S.Label(Offer,TEXT("BalanceLabel"),TEXT("需支付"),32,510,250,34,23,Ivory);
    S.Label(Offer,TEXT("BalanceValue"),TEXT("—"),322,510,60,34,23,Gold,true);
    S.Button(Offer,TEXT("ConfirmTradeButton"),TEXT("确认交易"),32,576,356,52,false);
    S.Hint(TEXT("行囊  /  待售清单                         行商货架  /  待购清单"));
}

void Forge(FScreen& S)
{
    // Measured from the approved 1920x1080 reference B. Keep the centre transparent.
    S.C->ClearChildren(); S.BP->WidgetVariableNameToGuidMap.Empty();
    // The shared header is intentionally removed. Rehome detached source widgets so
    // UMG does not register GUIDs for objects that compilation will later discard.
    TArray<UWidget*> Reachable; S.T->GetAllWidgets(Reachable);
    TArray<UWidget*> Detached;
    S.BP->ForEachSourceWidget([&](UWidget* W){ if(!Reachable.Contains(W))Detached.Add(W); });
    for(auto* W:Detached)W->Rename(*MakeUniqueObjectName(GetTransientPackage(),W->GetClass(),W->GetFName()).ToString(),GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    auto* Size=CastChecked<USizeBox>(S.T->FindWidget(TEXT("DesignSize")));
    Size->SetWidthOverride(1920); Size->SetHeightOverride(1080);
    S.C->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    auto* Layout=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("ReferenceBLayout"));
    Place(S.C,Layout,0,0,1920,1080);Layout->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    // Panel helper uses C; all screen geometry lives under the named layout revision.
    S.C=Layout;
    auto* Left=S.Panel(TEXT("ForgeWorkbench"),8,62,684,966,TEXT("铁 匠  ·  武 器 强 化"));
    auto* Title=CastChecked<UTextBlock>(S.T->FindWidget(TEXT("ForgeWorkbenchHeading")));
    Title->SetJustification(ETextJustify::Center);
    CastChecked<UCanvasPanelSlot>(Title->Slot)->SetSize({636,40});
    S.Rect(Left,TEXT("ForgeTitleBacking"),20,16,644,52,FLinearColor(.12f,.12f,.11f,.28f));
    // Put the title above its backing without changing its editable slot.
    CastChecked<UCanvasPanelSlot>(Title->Slot)->SetZOrder(2);
    S.Label(Left,TEXT("MasterworkingTab"),TEXT("精 铸"),40,86,330,36,24,Ivory);
    const TCHAR* TabIcons[]={TEXT("shieldSword"),TEXT("shield"),TEXT("anvil"),TEXT("anvil")};
    for(int I=0;I<4;++I)
    {
        if(I==3)S.Rect(Left,TEXT("ActiveForgeTab"),608,78,52,44,FLinearColor(.28f,.008f,.009f));
        S.Image(Left,FString::Printf(TEXT("ForgeTabIcon%d"),I),440+I*56,82,40,36,Fantasy+TEXT("icons/items/fg4_icons_")+TabIcons[I]);
    }
    S.Rect(Left,TEXT("ForgeTabDivider"),20,128,644,1,FLinearColor(.18f,.14f,.09f));
    S.Image(Left,TEXT("ForgeWheel"),26,139,632,590,Classic+TEXT("SpecialFrames/RoundFrame_grey"))->SetColorAndOpacity(FLinearColor(.10f,.07f,.05f,.5f));
    S.Label(Left,TEXT("WeaponPrompt"),TEXT("待强化物品"),190,176,304,36,25,Ivory,true);
    S.Label(Left,TEXT("WeaponHint"),TEXT("选择一件武器"),190,216,304,30,19,Muted,true);
    auto RectSlot=[&S](UCanvasPanel* P,const FString& N,float X,float Y,float W,float H,const FString& Icon=TEXT(""))
    {
        auto* C=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*N));Place(P,C,X,Y,W,H);
        S.Image(C,N+TEXT("Background"),0,0,W,H,Classic+TEXT("SpecialFrames/Background_grey"))->SetColorAndOpacity(FLinearColor(.35f,.35f,.35f));
        if(!Icon.IsEmpty())S.Image(C,N+TEXT("Icon"),W*.12f,(H-W*.76f)*.5f,W*.76f,W*.76f,Fantasy+TEXT("icons/items/fg4_icons_")+Icon);
        S.Image(C,N+TEXT("Frame"),0,0,W,H,Classic+TEXT("SpecialFrames/Frame_grey"))->SetColorAndOpacity(FLinearColor(.35f,.31f,.25f));
    };
    RectSlot(Left,TEXT("UpgradeWeaponSlot"),308,244,70,104);
    S.Label(Left,TEXT("UpgradeFlowArrow"),TEXT("⌃"),300,404,84,42,30,Gold,true);
    S.Label(Left,TEXT("NextRankTitle"),TEXT("下一阶强化"),210,470,264,36,25,Ivory,true);
    S.Rect(Left,TEXT("RankBand"),212,514,260,36,FLinearColor(.04f,.042f,.048f));
    S.Label(Left,TEXT("UpgradeRankPreview"),TEXT("等级 —  →  等级 —"),214,516,256,34,21,Ivory,true);
    S.Rect(Left,TEXT("SuccessBand"),212,559,260,36,FLinearColor(.04f,.042f,.048f));
    S.Label(Left,TEXT("SuccessChance"),TEXT("成功率  —"),214,561,256,34,20,Gold,true);
    S.Rect(Left,TEXT("UpgradeEffectBand"),212,607,260,72,FLinearColor(.025f,.027f,.033f));
    S.Label(Left,TEXT("UpgradeExplanation"),TEXT("选择武器以查看\n属性提升"),224,618,236,58,20,Muted,true);
    S.Rect(Left,TEXT("CostDivider"),22,742,640,1,FLinearColor(.18f,.14f,.09f));
    S.Label(Left,TEXT("MaterialCostHeading"),TEXT("材 料 消 耗"),24,753,636,34,23,Ivory,true);
    for(int I=0;I<3;++I)
    {
        RectSlot(Left,I==0?TEXT("UpgradeMaterialSlot"):FString::Printf(TEXT("UpgradeMaterialSlot%d"),I),150+I*60,801,48,54);
        S.Label(Left,FString::Printf(TEXT("MaterialQuantity%d"),I),TEXT("—"),150+I*60,858,48,27,19,Muted,true);
    }
    auto* Upgrade=S.Button(Left,TEXT("UpgradeButton"),TEXT("强 化\n金币  —"),334,801,310,84,false);
    auto ButtonStyle=Upgrade->GetStyle();
    ButtonStyle.Disabled=ButtonStyle.Normal;ButtonStyle.Disabled.TintColor=FSlateColor(FLinearColor(.42f,.055f,.045f));
    Upgrade->SetStyle(ButtonStyle);
    S.Rect(Left,TEXT("ForgeWalletDivider"),20,902,644,1,FLinearColor(.18f,.14f,.09f));
    S.Label(Left,TEXT("ForgeGoldBalance"),TEXT("金币   —"),38,918,550,32,24,Gold);

    auto* Right=S.Panel(TEXT("ForgeInventory"),1226,62,686,966,TEXT(""));
    S.T->FindWidget(TEXT("ForgeInventoryRule"))->SetVisibility(ESlateVisibility::Collapsed);
    S.Label(Right,TEXT("CharacterName"),TEXT("旅 者"),28,36,198,34,24,Ivory,true);
    S.Label(Right,TEXT("CharacterTitle"),TEXT("庇护所的来客"),28,78,198,30,18,Muted,true);
    S.Button(Right,TEXT("ProfileButton"),TEXT("角色"),56,130,144,40,false);
    S.Button(Right,TEXT("StatsMaterialsButton"),TEXT("属性与材料"),28,182,198,44,false);
    S.Rect(Right,TEXT("CharacterStatDivider"),228,20,1,580,FLinearColor(.16f,.12f,.07f));
    const TCHAR* Stats[]={TEXT("攻击强度"),TEXT("护甲"),TEXT("生命")};
    for(int I=0;I<3;++I)
    {
        S.Label(Right,FString::Printf(TEXT("CharacterStatLabel%d"),I),Stats[I],70,260+I*58,148,28,20,Ivory);
        S.Label(Right,FString::Printf(TEXT("CharacterStatValue%d"),I),TEXT("—"),70,288+I*58,148,26,20,Gold);
        S.Image(Right,FString::Printf(TEXT("CharacterStatIcon%d"),I),30,264+I*58,32,32,Fantasy+TEXT("icons/items/fg4_icons_")+(I==0?TEXT("daggers"):I==1?TEXT("shield"):TEXT("emblemShield")));
    }
    const TCHAR* Attributes[]={TEXT("力量"),TEXT("智力"),TEXT("信仰"),TEXT("敏捷")};
    for(int I=0;I<4;++I)
    {
        S.Rect(Right,FString::Printf(TEXT("AttributeRule%d"),I),28,431+I*44,190,1,FLinearColor(.11f,.1f,.08f));
        S.Label(Right,FString::Printf(TEXT("AttributeLabel%d"),I),Attributes[I],30,440+I*44,132,32,20,Ivory);
        S.Label(Right,FString::Printf(TEXT("AttributeValue%d"),I),TEXT("—"),174,440+I*44,40,32,20,Gold,true);
    }
    // An editable presentation placeholder, not a stale shared render target or fake gameplay data.
    S.Rect(Right,TEXT("CharacterPreviewBackdrop"),238,20,426,578,FLinearColor(.008f,.015f,.014f));
    S.Image(Right,TEXT("CharacterPreviewPlaceholder"),338,150,226,300,Fantasy+TEXT("icons/items/fg4_icons_creatorBody"))->SetColorAndOpacity(FLinearColor(.2f,.22f,.21f,.35f));
    S.Label(Right,TEXT("CharacterPreviewCaption"),TEXT("角色预览"),334,472,232,32,18,Muted,true);
    for(int I=0;I<5;++I)RectSlot(Right,FString::Printf(TEXT("CharacterEquipmentLeft%d"),I),244,24+I*94,56,86);
    for(int I=0;I<3;++I)RectSlot(Right,FString::Printf(TEXT("CharacterEquipmentRight%d"),I),604,114+I*94,56,86);
    RectSlot(Right,TEXT("CharacterWeaponLeft"),244,494,60,96);
    RectSlot(Right,TEXT("CharacterWeaponRight"),594,494,66,96);
    S.Rect(Right,TEXT("InventoryHeader"),18,606,650,50,FLinearColor(.025f,.028f,.029f));
    S.Label(Right,TEXT("InventoryHeading"),TEXT("背包 · 装备"),40,615,400,34,23,Ivory);
    const TCHAR* Filters[]={TEXT("daggers"),TEXT("questlog"),TEXT("backpack")};
    for(int I=0;I<3;++I)S.Image(Right,FString::Printf(TEXT("InventoryFilter%d"),I),516+I*48,615,32,32,Fantasy+TEXT("icons/items/fg4_icons_")+Filters[I]);
    auto* Grid=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("ForgeWeaponGrid"));Place(Right,Grid,40,662,606,242);
    for(int I=0;I<33;++I)RectSlot(Grid,FString::Printf(TEXT("ForgeWeaponGrid_%02d"),I+1),(I%11)*55.09f,(I/11)*80.67f,55.09f,80.67f,I<3?TEXT("ring"):TEXT(""));
    S.Rect(Right,TEXT("InventoryWalletDivider"),20,912,646,1,FLinearColor(.18f,.14f,.09f));
    S.Label(Right,TEXT("InventoryGoldBalance"),TEXT("金币   —"),32,922,260,32,23,Gold);
    S.Label(Right,TEXT("InventoryMaterialsBalance"),TEXT("材料   —"),350,922,290,32,21,Muted);
}

void Link(FScreen& S,UCanvasPanel* Canvas,const FString& Name,FVector2D A,FVector2D B)
{
    const auto D=B-A;
    auto* L=S.Image(Canvas,Name,(A.X+B.X)*.5f-D.Size()*.5f,(A.Y+B.Y)*.5f-1,D.Size(),2,TEXT(""));
    L->SetColorAndOpacity(FLinearColor(.23f,.16f,.09f));L->SetRenderTransformPivot({.5,.5});L->SetRenderTransformAngle(FMath::RadiansToDegrees(FMath::Atan2(D.Y,D.X)));
}
void Skills(FScreen& S)
{
    auto* Tree=S.Panel(TEXT("SkillTreePanel"),36,145,950,660,TEXT("技能图谱"));
    S.Label(Tree,TEXT("PointCounter"),TEXT("可用点数  —"),718,22,206,30,18,Gold,true);
    auto* Scroll=S.T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),TEXT("SkillTreeScroll"));Place(Tree,Scroll,20,80,910,552);
    auto* Extent=S.T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("TreeCanvasExtent"));Extent->SetWidthOverride(890);Extent->SetHeightOverride(550);Scroll->AddChild(Extent);
    auto* Graph=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("BranchPlaceholderCanvas"));Extent->AddChild(Graph);Graph->SetClipping(EWidgetClipping::ClipToBounds);
    S.Image(Graph,TEXT("TreeWatermark"),288,130,310,310,Fantasy+TEXT("icons/items/fg4_icons_emblemLion"))->SetColorAndOpacity(FLinearColor(.12f,.10f,.07f,.2f));
    const FVector2D Root(445,68);
    const TCHAR* BranchLabels[]={TEXT("分支 I"),TEXT("分支 II"),TEXT("分支 III")};
    for(int I=0;I<3;++I)
    {
        const float X=155+I*290;
        const FString Prefix=FString::Printf(TEXT("Branch%d"),I+1);
        Link(S,Graph,Prefix+TEXT("Trunk"),Root,{X,228});
        Link(S,Graph,Prefix+TEXT("VariantLinkA"),{X,228},{X-70,412});
        Link(S,Graph,Prefix+TEXT("VariantLinkB"),{X,228},{X+70,412});
    }
    S.Image(Graph,TEXT("RootSeal"),405,28,80,80,Classic+TEXT("SpecialFrames/RoundFrame_grey"));
    S.Image(Graph,TEXT("RootEmblem"),424,47,42,42,Fantasy+TEXT("icons/items/fg4_icons_firesword"));
    for(int I=0;I<3;++I)
    {
        const float X=155+I*290;const FString Prefix=FString::Printf(TEXT("Branch%d"),I+1);
        S.Label(Graph,Prefix+TEXT("Title"),BranchLabels[I],X-95,140,190,30,20,Gold,true);
        S.Slot(Graph,Prefix+TEXT("Node"),X-43,185,86,TEXT(""));
        S.Label(Graph,Prefix+TEXT("NodeSymbol"),TEXT("◇"),X-30,203,60,50,28,Muted,true);
        S.Label(Graph,Prefix+TEXT("NodeCaption"),TEXT("技能占位"),X-90,283,180,30,17,Muted,true);
        for(int V=0;V<2;++V)
        {
            const float VX=X+(V==0?-70:70);const FString N=Prefix+FString::Printf(TEXT("Variant%d"),V+1);
            S.Image(Graph,N+TEXT("Frame"),VX-27,385,54,54,Classic+TEXT("SpecialFrames/RoundFrame_grey"));
            S.Label(Graph,N+TEXT("Symbol"),TEXT("·"),VX-20,390,40,40,25,Muted,true);
            S.Label(Graph,N+TEXT("Caption"),TEXT("变体占位"),VX-58,456,116,26,14,Muted,true);
        }
    }
    auto* Detail=S.Panel(TEXT("SkillDetails"),1006,145,398,660,TEXT("技能详情"));
    S.Slot(Detail,TEXT("SelectedSkillIcon"),151,100,96);
    S.Label(Detail,TEXT("SelectedSkillName"),TEXT("待探索的力量"),28,230,342,40,26,Ivory,true);
    S.Label(Detail,TEXT("SelectedSkillDescription"),TEXT("技能说明、效果与等级\n将在此呈现"),36,296,326,90,18,Muted,true);
    S.Rect(Detail,TEXT("DetailDivider"),30,407,338,1,FLinearColor(.17f,.13f,.08f));
    S.Label(Detail,TEXT("SkillVariantHeading"),TEXT("技能变体"),30,435,338,30,20,Gold);
    S.Label(Detail,TEXT("SkillVariantDescription"),TEXT("分支与变体尚未开放"),30,485,338,50,18,Muted);
    S.Button(Detail,TEXT("LearnSkillButton"),TEXT("尚未开放"),30,578,338,52,false);
    S.Hint(TEXT("技能树布局占位    ·    分支、技能变体与加点尚未开放"));
}
}

bool UUmbraSkillEditorLibrary::CreateServiceScreens()
{
    using namespace UmbraServiceUI;
    const TCHAR* Paths[]={TEXT("/Game/UI/Shop/WBP_Shop"),TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"),TEXT("/Game/UI/Skills/WBP_SkillTree")};
    const TCHAR* Titles[]={TEXT("商 店"),TEXT("武 器 强 化"),TEXT("技 能 树")};
    const TCHAR* Subtitles[]={TEXT("旅途中的每一件珍藏，都有它的价值"),TEXT("炉火不熄，锋芒重铸"),TEXT("循着余烬，探寻尚未觉醒的力量")};
    for(int I=0;I<3;++I)
    {
        if(FPackageName::DoesPackageExist(Paths[I])) continue;
        FScreen S(Paths[I],Titles[I],Subtitles[I]);
        if(I==0)Shop(S);else if(I==1)Forge(S);else Skills(S);
        if(!Save(S.BP))return false;
    }
    auto* Menu=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/WBP_CharacterMenu"));
    auto* Page=Cast<UCanvasPanel>(Menu->WidgetTree->FindWidget(TEXT("SkillsPage")));
    if(!Page)return false;
    if(Page->GetChildrenCount()==0)
    {
        auto* SkillBP=LoadObject<UWidgetBlueprint>(nullptr,Paths[2]);
        auto* View=Menu->WidgetTree->ConstructWidget<UUserWidget>(SkillBP->GeneratedClass.Get(),TEXT("SkillTreeView"));
        auto* Slot=Page->AddChildToCanvas(View);Slot->SetAnchors(FAnchors(0,0,1,1));Slot->SetOffsets(FMargin(0));
        return Save(Menu);
    }
    // Refuse to overwrite a user's populated page. Existing correct integration is idempotent.
    return Page->GetChildrenCount()==1 && Page->GetChildAt(0)->GetFName()==TEXT("SkillTreeView");
}

bool UUmbraSkillEditorLibrary::MigrateForgeReferenceB()
{
    using namespace UmbraServiceUI;
    const TCHAR* Path=TEXT("/Game/UI/Forge/WBP_WeaponUpgrade");
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,Path);
    if(!BP)return false;
    if(BP->WidgetTree->FindWidget(TEXT("ReferenceBLayout")))return true;
    FScreen S(Path,TEXT(""),TEXT(""),BP);
    Forge(S);
    return Save(BP);
}

bool UUmbraSkillEditorLibrary::MigrateSixSkillTree(const TArray<UUmbraSweepDefinition*>& Definitions)
{
    using namespace UmbraServiceUI;
    if(Definitions.Num()!=6)return false;
    for(auto* D:Definitions)if(!D||!D->Icon)return false;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillTree"));
    if(!BP)return false;
    if(BP->WidgetTree->FindWidget(TEXT("ParchmentSkillPages")))return true;
    if(BP->WidgetTree->FindWidget(TEXT("SixSkillTreeLayout")))
    {
        BP->GetPackage()->FullyLoad();
        ResetLoaders(BP->GetPackage());
        return Save(BP);
    }
    FScreen S(TEXT("/Game/UI/Skills/WBP_SkillTree"),TEXT(""),TEXT(""),BP);
    BP->ParentClass=UUmbraSkillTreeView::StaticClass();
    S.C->ClearChildren();
    S.Rect(S.C,TEXT("SixSkillTreeLayout"),0,0,1440,900,FLinearColor(.006f,.007f,.01f));
    auto* Stone=S.Image(S.C,TEXT("StoneBackdrop"),0,0,1440,900,Fantasy+TEXT("fg4_borders_stone_bg_01"));
    Stone->SetColorAndOpacity(FLinearColor(.09f,.095f,.105f));
    S.Label(S.C,TEXT("TreeHeading"),TEXT("技 能 树"),500,25,440,44,30,Ivory,true);
    S.Label(S.C,TEXT("AvailablePoints"),TEXT("可用点数   —"),34,35,360,30,18,Gold);
    S.Label(S.C,TEXT("TreeStatus"),TEXT("战士  /  六技能"),1110,35,290,30,17,Muted,true);
    S.Rect(S.C,TEXT("HeaderLine"),30,87,1380,1,FLinearColor(.18f,.14f,.09f));
    S.Label(S.C,TEXT("NavigationHint"),TEXT("拖动画布 · 滚轮缩放 · 点击节点查看"),36,99,760,26,16,Muted);
    S.Label(S.C,TEXT("ZoomLabel"),TEXT("36%"),900,99,120,26,16,Gold,true);

    auto* Viewport=S.T->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("TreeViewport"));
    Viewport->SetPadding(FMargin(0));Viewport->SetBrushColor(FLinearColor(.008f,.009f,.012f,.7f));
    Viewport->SetClipping(EWidgetClipping::ClipToBoundsAlways);Place(S.C,Viewport,30,136,1000,620);
    auto* Surface=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("TreeSurface"));
    Viewport->AddChild(Surface);CastChecked<UBorderSlot>(Surface->Slot)->SetHorizontalAlignment(HAlign_Fill);
    CastChecked<UBorderSlot>(Surface->Slot)->SetVerticalAlignment(VAlign_Fill);
    auto* Graph=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("BranchPlaceholderCanvas"));
    Place(Surface,Graph,0,0,2200,1700);
    Graph->SetRenderTransformPivot(FVector2D::ZeroVector);Graph->SetRenderScale({.35f,.35f});Graph->SetRenderTranslation({115,12});
    Graph->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    const auto Edge=[&](const FString& N,FVector2D A,FVector2D B)
    {
        Link(S,Graph,N,A,B);
        auto* L=CastChecked<UImage>(S.T->FindWidget(FName(*N)));
        auto* Slot=CastChecked<UCanvasPanelSlot>(L->Slot);auto Size=Slot->GetSize();Size.Y=5;Slot->SetSize(Size);
        L->SetColorAndOpacity(FLinearColor(.13f,.13f,.14f));
    };
    const auto MakeNode=[&](UCanvasPanel* Parent,const FString& Name,int I,int Kind,FVector2D Center,float Size,bool Shortcut)
    {
        auto* N=S.T->ConstructWidget<UUmbraSkillTreeNode>(UUmbraSkillTreeNode::StaticClass(),FName(*Name));
        N->SkillIndex=I;N->NodeKind=Kind;N->Definition=Definitions[I];N->bShortcut=Shortcut;
        auto Style=S.ButtonStyle;
        auto Frame=FSlateBrush();Frame.SetResourceObject(Texture(Classic+TEXT("SpecialFrames/Frame_")+(Kind==0?TEXT("red"):TEXT("grey"))));
        Frame.ImageSize=FVector2D(128,128);Frame.DrawAs=ESlateBrushDrawType::Image;
        Style.Normal=Frame;Style.Hovered=Frame;Style.Pressed=Frame;
        Style.Hovered.TintColor=FSlateColor(FLinearColor(1.4f,1.1f,.65f));
        Style.Pressed.TintColor=FSlateColor(FLinearColor(.7f,.24f,.12f));
        Style.NormalPadding=FMargin(10);Style.PressedPadding=FMargin(10);
        N->SetStyle(Style);Place(Parent,N,Center.X-Size*.5f,Center.Y-Size*.5f,Size,Size);
        if(Kind==0)
        {
            auto* Icon=S.T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(Name+TEXT("Icon"))));
            Icon->SetBrushFromTexture(Definitions[I]->Icon);Icon->SetVisibility(ESlateVisibility::HitTestInvisible);N->AddChild(Icon);
            auto* IconSlot=CastChecked<UButtonSlot>(Icon->Slot);
            IconSlot->SetHorizontalAlignment(HAlign_Fill);IconSlot->SetVerticalAlignment(VAlign_Fill);
            IconSlot->SetPadding(FMargin(2));
        }
        else
        {
            N->SetRenderTransformAngle(45);
            auto* Symbol=S.T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*(Name+TEXT("Symbol"))));
            auto F=S.Font;F.Size=28;Symbol->SetFont(F);Symbol->SetText(FText::FromString(Kind==1?TEXT("+"):TEXT("·")));
            Symbol->SetColorAndOpacity(FSlateColor(Muted));Symbol->SetJustification(ETextJustify::Center);
            Symbol->SetRenderTransformAngle(-45);Symbol->SetVisibility(ESlateVisibility::HitTestInvisible);N->AddChild(Symbol);
        }
        return N;
    };
    for(int I=0;I<6;++I)
    {
        const FVector2D Root(180+(I%2)*1080,230+(I/2)*520+(I%2)*70);
        const FVector2D Positions[]={Root,Root+FVector2D(260,0),Root+FVector2D(500,-120),Root+FVector2D(500,120),Root+FVector2D(780,-120),Root+FVector2D(780,120)};
        const int Starts[]={0,1,1,2,3},Ends[]={1,2,3,4,5};
        for(int J=0;J<5;++J)Edge(FString::Printf(TEXT("BranchEdge_%d_%d"),I,J),Positions[Starts[J]],Positions[Ends[J]]);
        S.Label(Graph,FString::Printf(TEXT("SkillTitle%d"),I),Definitions[I]->DisplayName.ToString(),Root.X-150,Root.Y-144,420,68,44,Ivory);
        S.Label(Graph,FString::Printf(TEXT("SkillNumber%d"),I),FString::Printf(TEXT("0%d"),I+1),Root.X-150,Root.Y-210,200,45,30,Gold);
        const TCHAR* Captions[]={TEXT("现有技能"),TEXT("强化"),TEXT("变体 A"),TEXT("变体 B"),TEXT("扩展 A"),TEXT("扩展 B")};
        for(int J=0;J<6;++J)
        {
            MakeNode(Graph,FString::Printf(TEXT("SkillNode_%d_%d"),I,J),I,J,Positions[J],J==0?120:72,false);
            S.Label(Graph,FString::Printf(TEXT("NodeCaption_%d_%d"),I,J),Captions[J],Positions[J].X-100,Positions[J].Y+(J==0?78:65),200,46,28,J==0?Gold:Muted,true);
        }
        auto* Quick=MakeNode(S.C,FString::Printf(TEXT("SkillShortcut%d"),I),I,0,{69.+I*165.,824},62,true);
        Quick->SetToolTipText(Definitions[I]->DisplayName);
        S.Label(S.C,FString::Printf(TEXT("ShortcutLabel%d"),I),Definitions[I]->DisplayName.ToString(),106+I*165,797,92,57,16,Ivory);
    }
    S.Rect(S.C,TEXT("FooterLine"),30,776,1000,1,FLinearColor(.18f,.14f,.09f));
    S.Label(S.C,TEXT("PreviewLegend"),TEXT("红线：当前查看分支    /    灰色：待配置节点"),36,866,980,25,15,Muted);

    auto* Details=S.Panel(TEXT("SkillDetails"),1050,136,360,620,TEXT("技能详情"));
    auto* DetailFrame=CastChecked<UImage>(S.T->FindWidget(TEXT("SkillDetailsFrame")));DetailFrame->SetColorAndOpacity(FLinearColor(.10f,.105f,.12f));
    S.Image(Details,TEXT("DetailIconFrame"),24,86,92,92,Classic+TEXT("SpecialFrames/Frame_red"));
    auto* Icon=S.Image(Details,TEXT("SelectedSkillIcon"),37,99,66,66,TEXT(""));Icon->SetBrushFromTexture(Definitions[0]->Icon);
    S.Label(Details,TEXT("SelectedSkillName"),Definitions[0]->DisplayName.ToString(),136,88,200,64,26,Ivory);
    S.Label(Details,TEXT("SelectedNodeType"),TEXT("现有技能"),136,157,200,48,17,Gold);
    auto* Scroll=S.T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),TEXT("SkillDescriptionScroll"));Place(Details,Scroll,24,224,312,284);
    auto* Desc=S.T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("SelectedSkillDescription"));
    auto F=S.Font;F.Size=20;Desc->SetFont(F);Desc->SetText(Definitions[0]->Description);Desc->SetAutoWrapText(true);Desc->SetColorAndOpacity(FSlateColor(Ivory));Scroll->AddChild(Desc);
    S.Label(Details,TEXT("PlaceholderNotice"),TEXT("分支效果尚未开放"),24,539,312,30,17,Muted,true);
    S.Button(Details,TEXT("LearnSkillButton"),TEXT("仅供查看"),24,576,312,34,false);
    S.Button(S.C,TEXT("OverviewButton"),TEXT("总 览"),1050,786,170,46);
    S.Button(S.C,TEXT("ResetViewButton"),TEXT("重置视图"),1234,786,176,46);
    S.Label(S.C,TEXT("PointsNotice"),TEXT("技能点与加点尚未开放"),1050,850,360,28,15,Muted,true);
    if(!Save(BP))return false;
    // Refresh the existing nested class after reparenting, preserving the rest of the menu.
    auto* Menu=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/WBP_CharacterMenu"));
    if(!Menu)return false;
    return Save(Menu);
}

bool UUmbraSkillEditorLibrary::MigrateSkillPages(const TArray<UUmbraSweepDefinition*>& Definitions)
{
    using namespace UmbraServiceUI;
    if(Definitions.Num()!=6)return false;
    for(auto* D:Definitions)if(!D||!D->Icon)return false;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillTree"));
    auto* Attributes=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_AttributeMenu"));
    if(!BP||!Attributes)return false;
    if(BP->WidgetTree->FindWidget(TEXT("ThreeColumnSkillLayout")))return true;
    auto* Paper=Cast<UImage>(Attributes->WidgetTree->FindWidget(TEXT("Image_188")));
    if(!Paper||!Paper->GetBrush().GetResourceObject())return false;
    if(BP->WidgetTree->FindWidget(TEXT("CompactSkillPanels")))
    {
        BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
        auto* Canvas=CastChecked<UCanvasPanel>(BP->WidgetTree->FindWidget(TEXT("ScreenCanvas")));
        if(Canvas->GetParent()!=BP->WidgetTree->RootWidget)
        {
            auto* RootCanvas=CastChecked<UCanvasPanel>(BP->WidgetTree->RootWidget);
            auto* OldScale=BP->WidgetTree->FindWidget(TEXT("ViewportScale"));
            auto* OldDesign=BP->WidgetTree->FindWidget(TEXT("DesignSize"));
            Canvas->RemoveFromParent();if(OldScale)OldScale->RemoveFromParent();
            if(OldDesign){OldDesign->RemoveFromParent();OldDesign->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);}
            if(OldScale)OldScale->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
            auto* Slot=RootCanvas->AddChildToCanvas(Canvas);Slot->SetAnchors(FAnchors(0,0,1,1));Slot->SetOffsets(FMargin(0));
            const auto SetArt=[&](const TCHAR* Name,const FString& Path)
            {auto* I=CastChecked<UImage>(BP->WidgetTree->FindWidget(Name));I->SetBrushFromTexture(Texture(Path));auto B=I->GetBrush();B.DrawAs=ESlateBrushDrawType::Box;B.Margin=FMargin(.2f);I->SetBrush(B);};
            SetArt(TEXT("HeaderPanel"),Fantasy+TEXT("borders/fg4_borders_simple"));
            SetArt(TEXT("DetailPanel"),Fantasy+TEXT("borders/fg4_borders_tooltip"));
        }
        BP->WidgetVariableNameToGuidMap.Empty();
        return Save(BP);
    }
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    FScreen S(TEXT("/Game/UI/Skills/WBP_SkillTree"),TEXT(""),TEXT(""),BP);
    BP->ParentClass=UUmbraSkillTreeView::StaticClass();S.C->ClearChildren();
    // A root Canvas reports no oversized desired size to the parent switcher.
    // The common backdrop fills the menu; parchment belongs only to the branch viewport.
    auto* Scale=CastChecked<UScaleBox>(S.T->RootWidget);Scale->SetStretch(EStretch::Fill);
    auto* Design=CastChecked<USizeBox>(S.T->FindWidget(TEXT("DesignSize")));
    Design->SetWidthOverride(1695);Design->SetHeightOverride(900);
    auto* Root=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("SkillPageRoot"));S.T->RootWidget=Root;
    auto* Back=S.Image(Root,TEXT("CompactSkillPanels"),0,0,1695,900,TEXT(""));Back->SetBrush(S.Background);
    auto* BackSlot=CastChecked<UCanvasPanelSlot>(Back->Slot);BackSlot->SetAnchors(FAnchors(0,0,1,1));BackSlot->SetOffsets(FMargin(0));
    auto* ContentSlot=Root->AddChildToCanvas(Scale);ContentSlot->SetAnchors(FAnchors(0,0,1,1));ContentSlot->SetOffsets(FMargin(0));
    const FLinearColor Ink=Ivory,SoftInk(.60f,.55f,.43f),PaperInk(.018f,.009f,.004f),PaperMuted(.055f,.03f,.012f),Rule(.24f,.18f,.09f);
    const auto Frame=[&](UCanvasPanel* Parent,const FString& Name,float X,float Y,float W,float H)
    {
        S.Rect(Parent,Name+TEXT("Fill"),X,Y,W,H,FLinearColor(.009f,.012f,.019f,.98f));
        auto* Image=S.Image(Parent,Name,X,Y,W,H,Fantasy+TEXT("borders/fg4_borders_simple"));
        auto Brush=Image->GetBrush();Brush.DrawAs=ESlateBrushDrawType::Box;Brush.Margin=FMargin(.2f);Image->SetBrush(Brush);
    };
    const auto Value=[&](UCanvasPanel* Parent,const FString& Name,const FString& Text,float X,float Y,float W,float H,int FontSize)
    {
        Frame(Parent,Name+TEXT("Frame"),X,Y,W,H);
        return S.Label(Parent,Name,Text,X+5,Y+3,W-10,H-6,FontSize,Ivory,true);
    };
    Frame(S.C,TEXT("HeaderPanel"),65,35,1555,140);
    Frame(S.C,TEXT("ShortcutPanel"),65,725,1045,165);
    Frame(S.C,TEXT("DetailPanel"),1120,183,500,707);
    auto* BranchPaper=S.Image(S.C,TEXT("ParchmentSkillPages"),78,183,1020,526,TEXT(""));BranchPaper->SetBrush(Paper->GetBrush());
    S.Label(S.C,TEXT("TreeHeading"),TEXT("技能研习"),90,58,450,54,36,Ink);
    S.Label(S.C,TEXT("AvailablePointsLabel"),TEXT("可用技能点"),1200,73,240,36,23,SoftInk);
    Value(S.C,TEXT("AvailablePoints"),TEXT("—"),1450,66,120,46,23);
    S.Rect(S.C,TEXT("HeaderLine"),88,123,1510,2,Rule);
    S.Label(S.C,TEXT("NavigationHint"),TEXT("选择下方技能切换页面  ·  点击节点查看详情"),92,127,860,32,20,SoftInk);
    Value(S.C,TEXT("ZoomLabel"),TEXT("100%"),975,127,105,36,18);

    auto* Viewport=S.T->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("TreeViewport"));
    Viewport->SetPadding(FMargin(0));Viewport->SetBrushColor(FLinearColor::Transparent);
    Viewport->SetClipping(EWidgetClipping::ClipToBoundsAlways);Place(S.C,Viewport,88,190,1000,500);
    auto* Surface=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("TreeSurface"));Viewport->AddChild(Surface);
    CastChecked<UBorderSlot>(Surface->Slot)->SetHorizontalAlignment(HAlign_Fill);CastChecked<UBorderSlot>(Surface->Slot)->SetVerticalAlignment(VAlign_Fill);
    auto* Graph=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("BranchPlaceholderCanvas"));
    Place(Surface,Graph,0,0,1000,500);Graph->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    auto* Pages=S.T->ConstructWidget<UWidgetSwitcher>(UWidgetSwitcher::StaticClass(),TEXT("SkillPageSwitcher"));
    Place(Graph,Pages,0,0,1000,500);
    const auto Node=[&](UCanvasPanel* Parent,const FString& Name,int I,int K,FVector2D Center,float Size,bool Shortcut)
    {
        auto* N=S.T->ConstructWidget<UUmbraSkillTreeNode>(UUmbraSkillTreeNode::StaticClass(),FName(*Name));
        N->SkillIndex=I;N->NodeKind=K;N->Definition=Definitions[I];N->bShortcut=Shortcut;
        auto Style=S.ButtonStyle;FSlateBrush NodeBrush;
        NodeBrush.SetResourceObject(Texture(Fantasy+TEXT("borders/fg4_borders_simple")));
        NodeBrush.ImageSize=FVector2D(128);NodeBrush.DrawAs=ESlateBrushDrawType::Box;NodeBrush.Margin=FMargin(.2f);
        Style.Normal=Style.Hovered=Style.Pressed=NodeBrush;
        Style.Hovered.TintColor=FSlateColor(FLinearColor(1.25f,.9f,.5f));
        Style.NormalPadding=Style.PressedPadding=FMargin(8);N->SetStyle(Style);
        Place(Parent,N,Center.X-Size*.5f,Center.Y-Size*.5f,Size,Size);
        if(K==0)
        {
            auto* Icon=S.T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(Name+TEXT("Icon"))));
            Icon->SetBrushFromTexture(Definitions[I]->Icon);Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
            auto* Slot=CastChecked<UButtonSlot>(N->AddChild(Icon));Slot->SetPadding(FMargin(2));Slot->SetHorizontalAlignment(HAlign_Fill);Slot->SetVerticalAlignment(VAlign_Fill);
        }
        else
        {
            N->SetRenderTransformAngle(45);
            auto* T=S.T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*(Name+TEXT("Symbol"))));
            auto F=S.Font;F.Size=26;T->SetFont(F);T->SetText(FText::FromString(K==1?TEXT("+"):TEXT("·")));T->SetColorAndOpacity(FSlateColor(Ivory));
            T->SetRenderTransformAngle(-45);T->SetVisibility(ESlateVisibility::HitTestInvisible);N->AddChild(T);
        }
        return N;
    };
    for(int I=0;I<6;++I)
    {
        auto* Page=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*FString::Printf(TEXT("SkillPage%d"),I)));
        auto* PageSlot=CastChecked<UWidgetSwitcherSlot>(Pages->AddChild(Page));PageSlot->SetHorizontalAlignment(HAlign_Fill);PageSlot->SetVerticalAlignment(VAlign_Fill);
        S.Label(Page,FString::Printf(TEXT("SkillTitle%d"),I),Definitions[I]->DisplayName.ToString(),35,20,660,54,36,PaperInk);
        S.Label(Page,FString::Printf(TEXT("SkillPageSubtitle%d"),I),TEXT("基础技能 → 强化 → 分支变体"),35,80,730,36,22,PaperMuted);
        const FVector2D P[]={{120,275},{355,275},{590,180},{590,385},{850,180},{850,385}};
        const int A[]={0,1,1,2,3},B[]={1,2,3,4,5};
        for(int J=0;J<5;++J)
        {
            const auto Name=FString::Printf(TEXT("BranchEdge_%d_%d"),I,J);Link(S,Page,Name,P[A[J]],P[B[J]]);
            auto* Line=CastChecked<UImage>(S.T->FindWidget(FName(*Name)));Line->SetColorAndOpacity(Rule);
            auto* Slot=CastChecked<UCanvasPanelSlot>(Line->Slot);auto Size=Slot->GetSize();Size.Y=3;Slot->SetSize(Size);
        }
        const TCHAR* Captions[]={TEXT("等级 — / —"),TEXT("强化 · 待开放"),TEXT("变体 A"),TEXT("变体 B"),TEXT("扩展 A"),TEXT("扩展 B")};
        for(int J=0;J<6;++J)
        {
            Node(Page,FString::Printf(TEXT("SkillNode_%d_%d"),I,J),I,J,P[J],J==0?110:64,false);
            if(J==0)Value(Page,FString::Printf(TEXT("NodeCaption_%d_%d"),I,J),Captions[J],P[J].X-105,P[J].Y+65,210,42,22);
            else S.Label(Page,FString::Printf(TEXT("NodeCaption_%d_%d"),I,J),Captions[J],P[J].X-105,P[J].Y+51,210,38,22,PaperMuted,true);
        }
        const float X=105+I*165;
        Node(S.C,FString::Printf(TEXT("SkillShortcut%d"),I),I,0,{X+55,774},74,true);
        S.Label(S.C,FString::Printf(TEXT("ShortcutLabel%d"),I),Definitions[I]->DisplayName.ToString(),X-15,817,145,33,22,Ink,true);
        Value(S.C,FString::Printf(TEXT("ShortcutLevel%d"),I),TEXT("Lv. —"),X+10,852,100,32,17);
    }
    Pages->SetActiveWidgetIndex(0);
    S.Rect(S.C,TEXT("FooterLine"),88,716,1000,2,Rule);
    auto* Details=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("SkillDetails"));Place(S.C,Details,1150,207,445,560);
    Frame(Details,TEXT("DetailIconFrame"),0,0,85,85);
    auto* Icon=S.Image(Details,TEXT("SelectedSkillIcon"),12,12,61,61,TEXT(""));Icon->SetBrushFromTexture(Definitions[0]->Icon);
    S.Label(Details,TEXT("SelectedSkillName"),Definitions[0]->DisplayName.ToString(),102,0,325,45,30,Ink);
    Value(Details,TEXT("SelectedSkillLevel"),TEXT("等级 — / —"),105,48,280,40,22);
    S.Label(Details,TEXT("SelectedNodeType"),TEXT("现有技能"),0,102,420,30,20,SoftInk);
    S.Label(Details,TEXT("DescriptionHeading"),TEXT("当前说明"),0,140,420,34,23,Ink);
    auto* Scroll=S.T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),TEXT("SkillDescriptionScroll"));Place(Details,Scroll,0,180,435,145);
    auto* Desc=S.T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("SelectedSkillDescription"));
    auto F=S.Font;F.Size=23;Desc->SetFont(F);Desc->SetColorAndOpacity(FSlateColor(Ink));Desc->SetAutoWrapText(true);Desc->SetText(Definitions[0]->Description);Scroll->AddChild(Desc);
    S.Rect(Details,TEXT("UpgradeRule"),0,340,435,1,Rule);
    S.Label(Details,TEXT("NextLevelHeading"),TEXT("下一级预览"),0,353,420,32,24,Ink);
    const TCHAR* Rows[]={TEXT("效果"),TEXT("冷却"),TEXT("消耗")};
    for(int R=0;R<3;++R)
    {
        const float Y=393+R*43;
        S.Label(Details,FString::Printf(TEXT("PreviewRowLabel%d"),R),Rows[R],0,Y+4,120,32,21,SoftInk);
        Value(Details,FString::Printf(TEXT("PreviewCurrent%d"),R),TEXT("—"),130,Y,120,36,20);
        S.Label(Details,FString::Printf(TEXT("PreviewArrow%d"),R),TEXT("→"),258,Y+3,40,30,20,SoftInk,true);
        Value(Details,FString::Printf(TEXT("PreviewNext%d"),R),TEXT("—"),307,Y,120,36,20);
    }
    S.Label(Details,TEXT("UpgradeRequirementsLabel"),TEXT("条件"),0,528,65,32,19,SoftInk);
    Value(Details,TEXT("UpgradeRequirements"),TEXT("—"),68,524,110,36,19);
    S.Label(Details,TEXT("UpgradeCostLabel"),TEXT("技能点"),204,528,100,32,19,SoftInk);
    Value(Details,TEXT("UpgradeCost"),TEXT("—"),307,524,120,36,19);
    auto* Upgrade=S.Button(S.C,TEXT("LearnSkillButton"),TEXT(""),1150,777,435,58,false);
    auto* Action=CastChecked<UTextBlock>(Upgrade->GetContent());Action->Rename(TEXT("UpgradeActionLabel"));
    Action->SetText(FText::FromString(TEXT("升级技能 · 待开放")));auto ActionFont=Action->GetFont();ActionFont.Size=24;Action->SetFont(ActionFont);
    S.Label(S.C,TEXT("UpgradeAvailability"),TEXT("等级、成长与消耗尚未开放"),1150,840,435,30,18,SoftInk,true);
    S.Button(S.C,TEXT("ResetViewButton"),TEXT("重置本页视图"),820,666,250,40);
    // Compact functional layout: all outer panels reach the same menu edges.
    const auto Move=[&](const FString& Name,float X,float Y,float W,float H)
    {
        if(auto* Widget=S.T->FindWidget(FName(*Name)))
        {auto* Slot=CastChecked<UCanvasPanelSlot>(Widget->Slot);Slot->SetPosition({X,Y});Slot->SetSize({W,H});}
    };
    const auto MoveFrame=[&](const FString& Name,float X,float Y,float W,float H)
    {Move(Name,X,Y,W,H);Move(Name+TEXT("Fill"),X,Y,W,H);};
    for(const TCHAR* Name:{TEXT("NavigationHint"),TEXT("HeaderLine"),TEXT("FooterLine"),TEXT("SelectedSkillName"),TEXT("SelectedSkillIcon"),TEXT("DetailIconFrame"),TEXT("DetailIconFrameFill"),TEXT("SelectedSkillLevel"),TEXT("SelectedSkillLevelFrame"),TEXT("SelectedSkillLevelFrameFill"),TEXT("SelectedNodeType"),TEXT("DescriptionHeading"),TEXT("UpgradeRule"),TEXT("NextLevelHeading"),TEXT("UpgradeRequirementsLabel"),TEXT("UpgradeRequirements"),TEXT("UpgradeRequirementsFrame"),TEXT("UpgradeRequirementsFrameFill"),TEXT("UpgradeCostLabel"),TEXT("UpgradeCost"),TEXT("UpgradeCostFrame"),TEXT("UpgradeCostFrameFill"),TEXT("UpgradeAvailability")})
        if(auto* W=S.T->FindWidget(Name))W->RemoveFromParent();
    for(int I=0;I<6;++I)
        if(auto* W=S.T->FindWidget(FName(*FString::Printf(TEXT("SkillPageSubtitle%d"),I))))W->RemoveFromParent();
    for(int I=0;I<3;++I)
        for(const TCHAR* Prefix:{TEXT("PreviewRowLabel"),TEXT("PreviewArrow"),TEXT("PreviewCurrent"),TEXT("PreviewNext")})
            for(const TCHAR* Suffix:{TEXT(""),TEXT("Frame"),TEXT("FrameFill")})
                if(auto* W=S.T->FindWidget(FName(*FString::Printf(TEXT("%s%d%s"),Prefix,I,Suffix))))W->RemoveFromParent();
    MoveFrame(TEXT("HeaderPanel"),0,0,1695,110);
    MoveFrame(TEXT("ShortcutPanel"),0,730,1110,170);
    MoveFrame(TEXT("DetailPanel"),1110,110,585,790);
    Move(TEXT("ParchmentSkillPages"),0,110,1110,620);
    Move(TEXT("TreeViewport"),20,130,1070,540);
    Move(TEXT("TreeHeading"),35,30,450,50);CastChecked<UTextBlock>(S.T->FindWidget(TEXT("TreeHeading")))->SetText(FText::FromString(TEXT("技能")));
    Move(TEXT("AvailablePointsLabel"),1260,38,240,36);MoveFrame(TEXT("AvailablePointsFrame"),1510,30,135,46);Move(TEXT("AvailablePoints"),1515,33,125,40);
    MoveFrame(TEXT("ZoomLabelFrame"),970,35,105,36);Move(TEXT("ZoomLabel"),975,38,95,30);
    Move(TEXT("SkillDetails"),1150,150,505,620);Move(TEXT("SkillDescriptionScroll"),0,0,505,590);
    Move(TEXT("LearnSkillButton"),1150,805,505,58);Action->SetText(FText::FromString(TEXT("升级技能")));
    Upgrade->SetToolTipText(FText::FromString(TEXT("升级尚未开放")));
    Move(TEXT("ResetViewButton"),820,680,250,40);
    CastChecked<UTextBlock>(CastChecked<UButton>(S.T->FindWidget(TEXT("ResetViewButton")))->GetContent())->SetText(FText::FromString(TEXT("重置视图")));
    for(int I=0;I<6;++I)
        CastChecked<UTextBlock>(S.T->FindWidget(FName(*FString::Printf(TEXT("NodeCaption_%d_1"),I))))->SetText(FText::FromString(TEXT("强化")));
    // Use the dialogue panel's authored brush, the tooltip frame, and a separate tab trim.
    auto* Dialogue=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Dialogue/WBP_MerchantDialogue"));
    auto* DialogueFrame=Dialogue?Cast<UImage>(Dialogue->WidgetTree->FindWidget(TEXT("DialoguePanelFrame"))):nullptr;
    if(!DialogueFrame)return false;
    CastChecked<UImage>(S.T->FindWidget(TEXT("DetailPanel")))->SetBrush(DialogueFrame->GetBrush());
    const auto SetFrameArt=[&](const TCHAR* Name,const FString& Path)
    {auto* I=CastChecked<UImage>(S.T->FindWidget(Name));I->SetBrushFromTexture(Texture(Path));auto B=I->GetBrush();B.DrawAs=ESlateBrushDrawType::Box;B.Margin=FMargin(.2f);I->SetBrush(B);};
    SetFrameArt(TEXT("HeaderPanel"),Fantasy+TEXT("borders/fg4_borders_tooltip"));
    SetFrameArt(TEXT("ShortcutPanel"),Fantasy+TEXT("borders/fg4_borders_leather"));
    auto* TabFrame=CastChecked<UImage>(S.T->FindWidget(TEXT("ShortcutPanel")));auto TabBrush=TabFrame->GetBrush();TabBrush.Margin=FMargin(.06f);TabFrame->SetBrush(TabBrush);
    auto* TabFill=CastChecked<UImage>(S.T->FindWidget(TEXT("ShortcutPanelFill")));TabFill->SetBrushFromTexture(Texture(Fantasy+TEXT("borders/fg4_borders_leather_bg")));TabFill->SetColorAndOpacity(FLinearColor::White);
    S.C->RemoveFromParent();Scale->RemoveFromParent();
    Design->RemoveFromParent();Design->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    Scale->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    auto* ResponsiveSlot=Root->AddChildToCanvas(S.C);ResponsiveSlot->SetAnchors(FAnchors(0,0,1,1));ResponsiveSlot->SetOffsets(FMargin(0));
    SetFrameArt(TEXT("HeaderPanel"),Fantasy+TEXT("borders/fg4_borders_simple"));
    SetFrameArt(TEXT("DetailPanel"),Fantasy+TEXT("borders/fg4_borders_tooltip"));
    BP->WidgetVariableNameToGuidMap.Empty();
    if(!Save(BP))return false;
    auto* Menu=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/WBP_CharacterMenu"));
    if(!Menu)return false;Menu->GetPackage()->FullyLoad();ResetLoaders(Menu->GetPackage());
    return Save(Menu);
}

bool UUmbraSkillEditorLibrary::SaveAuthoredWidget(UBlueprint* Blueprint)
{
    auto* WidgetBP=Cast<UWidgetBlueprint>(Blueprint);
    if(WidgetBP)
    {
        TSet<FName> Names;
        WidgetBP->WidgetTree->ForEachWidget([&Names](UWidget* W){Names.Add(W->GetFName());});
        // ForEachSourceWidget also sees detached owned objects until compilation; detach
        // those objects first so Save() cannot re-register their obsolete identities.
        TArray<UWidget*> Detached;
        WidgetBP->ForEachSourceWidget([&](UWidget* W){if(!Names.Contains(W->GetFName()))Detached.Add(W);});
        for(auto* W:Detached)W->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
        for(auto It=WidgetBP->WidgetVariableNameToGuidMap.CreateIterator();It;++It)
            if(!Names.Contains(It.Key()))It.RemoveCurrent();
    }
    return WidgetBP && UmbraServiceUI::Save(WidgetBP);
}

bool UUmbraSkillEditorLibrary::ConfigureSchoolBanner()
{
    using namespace UmbraServiceUI;
    const FString Path=TEXT("/Game/UI/Skills/WBP_SchoolBanner");
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,*Path);
    if(!BP)
    {
        auto* Package=CreatePackage(*Path);
        BP=Cast<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraSchoolBanner::StaticClass(),Package,
            TEXT("WBP_SchoolBanner"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        FAssetRegistryModule::AssetCreated(BP);
        auto* T=BP->WidgetTree.Get();
        auto* Fit=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("BannerFit"));T->RootWidget=Fit;
        Fit->SetStretch(EStretch::ScaleToFit);
        auto* Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("BannerDesignSize"));
        Size->SetWidthOverride(1024);Size->SetHeightOverride(1024);Fit->AddChild(Size);
        auto* Layers=T->ConstructWidget<UOverlay>(UOverlay::StaticClass(),TEXT("BannerLayers"));Size->AddChild(Layers);
        auto* Image=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("BannerImage"));
        auto* ImageSlot=Layers->AddChildToOverlay(Image);ImageSlot->SetHorizontalAlignment(HAlign_Fill);ImageSlot->SetVerticalAlignment(VAlign_Fill);
        auto* EmblemSize=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("EmblemSizeBox"));
        EmblemSize->SetWidthOverride(190);EmblemSize->SetHeightOverride(190);
        auto* EmblemSlot=Layers->AddChildToOverlay(EmblemSize);EmblemSlot->SetHorizontalAlignment(HAlign_Center);EmblemSlot->SetVerticalAlignment(VAlign_Center);
        auto* EmblemFit=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("EmblemFit"));EmblemFit->SetStretch(EStretch::ScaleToFit);EmblemSize->AddChild(EmblemFit);
        auto* Emblem=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("EmblemImage"));EmblemFit->AddChild(Emblem);
    }
    if(!Save(BP))return false;
    auto* Styles=LoadObject<UUmbraSchoolBannerStyles>(nullptr,TEXT("/Game/UI/Skills/DA_SchoolBannerStyles"));
    if(!Styles)return false;
    CastChecked<UUmbraSchoolBanner>(BP->GeneratedClass->GetDefaultObject())->Styles=Styles;
    if(!Save(BP))return false;
    auto* TreeBP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillTree"));
    if(!TreeBP)return false;
    auto* T=TreeBP->WidgetTree.Get();auto* Left=Cast<UCanvasPanel>(T->FindWidget(TEXT("LeftColumn")));
    if(!Left)return false;
    if(auto* Old=T->FindWidget(TEXT("SchoolBannerSwitcher")))
    {Old->RemoveFromParent();T->RemoveWidget(Old);}
    auto* Banner=Cast<UUmbraSchoolBanner>(T->FindWidget(TEXT("SchoolBanner")));
    if(!Banner)Banner=T->ConstructWidget<UUmbraSchoolBanner>(BP->GeneratedClass.Get(),TEXT("SchoolBanner"));
    Banner->Styles=Styles;Banner->SetVisibility(ESlateVisibility::HitTestInvisible);
    if(!Banner->GetParent())Left->AddChildToCanvas(Banner);
    if(T->FindWidget(TEXT("SkillSpecializationLayout")))return SaveAuthoredWidget(TreeBP);
    auto* Slot=CastChecked<UCanvasPanelSlot>(Banner->Slot);
    Slot->SetAnchors(FAnchors(.5f,0));Slot->SetAlignment({.5f,0});Slot->SetPosition({0,145});Slot->SetSize({420,530});
    // Recover space for the main visual while retaining all original functional controls.
    const auto Move=[T](const TCHAR* Name,FVector2D P,FVector2D S)
    {if(auto* W=T->FindWidget(Name))if(auto* C=Cast<UCanvasPanelSlot>(W->Slot)){C->SetPosition(P);C->SetSize(S);}};
    Move(TEXT("AvailablePointsLabel"),{24,24},{252,44});
    Move(TEXT("AvailablePointsFrameFill"),{95,78},{110,48});Move(TEXT("AvailablePointsFrame"),{95,78},{110,48});Move(TEXT("AvailablePoints"),{100,81},{100,42});
    Move(TEXT("ZoomLabelFrameFill"),{70,650},{160,48});Move(TEXT("ZoomLabelFrame"),{70,650},{160,48});Move(TEXT("ZoomLabel"),{75,653},{150,42});
    Move(TEXT("ResetViewButton"),{24,712},{252,56});
    // Removed legacy selector pages must not leave stale Designer variable identities.
    TSet<FName> Names;
    TreeBP->ForEachSourceWidget([&Names](UWidget* W){Names.Add(W->GetFName());});
    for(auto It=TreeBP->WidgetVariableNameToGuidMap.CreateIterator();It;++It)
        if(!Names.Contains(It.Key()))It.RemoveCurrent();
    return Save(TreeBP);
}

bool UUmbraSkillEditorLibrary::MigrateSkillColumns()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillTree"));
    auto* Hud=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillSlot"));
    auto* Stats=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatStatEntry"));
    if(!BP||!Hud||!Stats)return false;
    auto* T=BP->WidgetTree.Get();
    if(T->FindWidget(TEXT("ThreeColumnSkillLayout")))return true;
    auto* KeyBorder=Cast<UBorder>(Hud->WidgetTree->FindWidget(TEXT("border")));
    auto* BodyText=Cast<UTextBlock>(Stats->WidgetTree->FindWidget(TEXT("StatValueText")));
    if(!KeyBorder||!BodyText)return false;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* C=CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ScreenCanvas")));
    T->FindWidget(TEXT("CompactSkillPanels"))->Rename(TEXT("ThreeColumnSkillLayout"));
    const auto Group=[&](const TCHAR* Name,UCanvasPanel* Parent,float X,float Y,float W,float H)
    {auto* P=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),Name);Place(Parent,P,X,Y,W,H);return P;};
    auto* Left=Group(TEXT("LeftColumn"),C,0,110,300,790);
    auto* Middle=Group(TEXT("MiddleColumn"),C,300,110,1030,790);
    auto* Right=Group(TEXT("RightColumn"),C,1330,110,365,790);
    const auto Move=[&](const FString& Name,UCanvasPanel* Parent,float X,float Y,float W,float H)
    {if(auto* Widget=T->FindWidget(FName(*Name))){Widget->RemoveFromParent();Place(Parent,Widget,X,Y,W,H);}};
    const auto Remove=[&](const FString& Name)
    {if(auto* W=T->FindWidget(FName(*Name))){W->RemoveFromParent();W->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);}};
    const FSlateBrush SideBrush=CastChecked<UImage>(T->FindWidget(TEXT("DetailPanel")))->GetBrush();
    auto* LeftFrame=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("LeftPanel"));LeftFrame->SetBrush(SideBrush);LeftFrame->SetVisibility(ESlateVisibility::HitTestInvisible);Place(Left,LeftFrame,0,0,300,790);
    Move(TEXT("DetailPanelFill"),Right,0,0,365,790);Move(TEXT("DetailPanel"),Right,0,0,365,790);
    Move(TEXT("SkillDescriptionScroll"),Right,24,32,317,640);Move(TEXT("LearnSkillButton"),Right,24,704,317,56);
    Remove(TEXT("SkillDetails"));
    Move(TEXT("ParchmentSkillPages"),Middle,0,0,1030,620);Move(TEXT("TreeViewport"),Middle,16,16,998,588);
    Move(TEXT("ShortcutPanelFill"),Middle,0,620,1030,170);Move(TEXT("ShortcutPanel"),Middle,0,620,1030,170);
    auto* Tabs=Group(TEXT("SkillTabs"),Middle,0,620,1030,170);
    const auto Art=[&](const TCHAR* Name,UTexture2D* Texture,float Margin)
    {auto* I=CastChecked<UImage>(T->FindWidget(Name));I->SetBrushFromTexture(Texture);auto B=I->GetBrush();B.DrawAs=ESlateBrushDrawType::Box;B.Margin=FMargin(Margin);I->SetBrush(B);I->SetColorAndOpacity(FLinearColor::White);};
    auto* Info=Texture(Classic+TEXT("GUI_elements/info_window_2"));
    Art(TEXT("HeaderPanel"),Info,.15f);Art(TEXT("ShortcutPanel"),Info,.15f);
    Remove(TEXT("HeaderPanelFill"));Remove(TEXT("ShortcutPanelFill"));
    Move(TEXT("AvailablePointsLabel"),Left,24,42,252,44);
    Move(TEXT("AvailablePointsFrameFill"),Left,95,100,110,48);Move(TEXT("AvailablePointsFrame"),Left,95,100,110,48);Move(TEXT("AvailablePoints"),Left,100,103,100,42);
    Move(TEXT("ZoomLabelFrameFill"),Left,70,216,160,48);Move(TEXT("ZoomLabelFrame"),Left,70,216,160,48);Move(TEXT("ZoomLabel"),Left,75,219,150,42);
    Move(TEXT("ResetViewButton"),Left,24,300,252,56);
    auto* GoldTexture=Texture(Fantasy+TEXT("quality/fg4_slotYellow"));
    for(int I=0;I<6;++I)
    {
        Remove(FString::Printf(TEXT("SkillTitle%d"),I));Remove(FString::Printf(TEXT("ShortcutLabel%d"),I));
        const float X=40+I*164;
        Move(FString::Printf(TEXT("SkillShortcut%d"),I),Tabs,X,20,100,100);
        const FString Level=FString::Printf(TEXT("ShortcutLevel%d"),I);
        Remove(Level+TEXT("FrameFill"));
        Move(Level+TEXT("Frame"),Tabs,X+20,121,60,44);Move(Level,Tabs,X+24,124,52,38);
        CastChecked<UImage>(T->FindWidget(FName(*(Level+TEXT("Frame")))))->SetBrush(KeyBorder->Background);
        CastChecked<UTextBlock>(T->FindWidget(FName(*Level)))->SetText(FText::FromString(TEXT("—")));
        const FString MainLevel=FString::Printf(TEXT("NodeCaption_%d_0"),I);
        Remove(MainLevel+TEXT("FrameFill"));
        auto* Image=CastChecked<UImage>(T->FindWidget(FName(*(MainLevel+TEXT("Frame")))));Image->SetBrush(KeyBorder->Background);
        auto* IS=CastChecked<UCanvasPanelSlot>(Image->Slot);const auto Old=IS->GetPosition();IS->SetPosition({Old.X+75,Old.Y});IS->SetSize({60,44});
        auto* Label=CastChecked<UTextBlock>(T->FindWidget(FName(*MainLevel)));Label->SetText(FText::FromString(TEXT("—")));
        auto* LS=CastChecked<UCanvasPanelSlot>(Label->Slot);LS->SetPosition({Old.X+79,Old.Y+3});LS->SetSize({52,38});
    }
    // Character stat rows use 40pt in their larger nested design canvas; 24pt here
    // matches that panel's effective UI scale while preserving its font/typeface.
    auto BodyFont=BodyText->GetFont();BodyFont.Size=FMath::RoundToInt(BodyFont.Size*.6f);
    T->ForEachWidget([&](UWidget* W)
    {
        if(auto* Text=Cast<UTextBlock>(W)){if(Text->GetName()!=TEXT("TreeHeading"))Text->SetFont(BodyFont);}
        if(auto* Node=Cast<UUmbraSkillTreeNode>(W))
        {
            auto Style=Node->GetStyle();FSlateBrush B;B.SetResourceObject(GoldTexture);B.DrawAs=ESlateBrushDrawType::Image;B.ImageSize=FVector2D(128);
            Style.Normal=Style.Hovered=Style.Pressed=B;Style.Hovered.TintColor=FSlateColor(FLinearColor(1.2f,1.2f,1.2f));Node->SetStyle(Style);
            Node->SetToolTipText(Node->Definition?Node->Definition->DisplayName:FText::GetEmpty());
        }
    });
    BP->WidgetVariableNameToGuidMap.Empty();return Save(BP);
}

bool UUmbraSkillEditorLibrary::RenderServiceScreen(UBlueprint* Blueprint,const FString& Filename,FVector2D Size)
{
    if(!Blueprint||!Blueprint->GeneratedClass||!GEditor)return false;
    auto* W=CreateWidget<UUserWidget>(GEditor->GetEditorWorldContext().World(),Blueprint->GeneratedClass.Get());
    if(!W)return false;
    auto Slate=W->TakeWidget();
    if(auto* Tree=Cast<UUmbraSkillTreeView>(W))Tree->FitLayout(Size);
    Slate->SlatePrepass(1.f);
    auto* Renderer=new FWidgetRenderer(true);
    auto* Target=Renderer->DrawWidget(Slate,Size);
    FlushRenderingCommands();
    TArray<FColor> Pixels;
    bool OK=Target && Target->GameThread_GetRenderTargetResource()->ReadPixels(Pixels);
    if(OK)
    {
        for(auto& Pixel:Pixels)Pixel.A=255;
        TArray64<uint8> PNG;FImageUtils::PNGCompressImageArray(Size.X,Size.Y,Pixels,PNG);
        OK=FFileHelper::SaveArrayToFile(PNG,*Filename);
    }
    BeginCleanup(Renderer); W->ReleaseSlateResources(true); return OK;
}

bool UUmbraSkillEditorLibrary::RefineShopGoldRow()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    auto* CellBP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_TradeItemSlot"));
    auto* Scales=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/GameIconsLorc/T_Scales"));
    if(!BP||!CellBP||!Scales)return false;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* T=BP->WidgetTree.Get();auto* Layout=Cast<UCanvasPanel>(T->FindWidget(TEXT("ReferenceALayout")));
    if(!Layout)return false;
    const auto Rect=[](UWidget* W,float X,float Y,float Width,float Height)
    {auto* Slot=CastChecked<UCanvasPanelSlot>(W->Slot);Slot->SetPosition({X,Y});Slot->SetSize({Width,Height});};
    const auto GetImage=[&](const FString& N)->UImage*
    {if(auto* W=Cast<UImage>(T->FindWidget(FName(*N))))return W;return T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*N));};
    // Double-size art is fitted back into its final rectangle: stroke widths halve without changing panel size.
    const auto ThinFrame=[&](const FString& N,float X,float Y,float W,float H,const FString& TexturePath)
    {
        auto* I=GetImage(N);I->RemoveFromParent();I->SetVisibility(ESlateVisibility::HitTestInvisible);
        I->SetBrushFromTexture(Texture(TexturePath));auto Brush=I->GetBrush();Brush.DrawAs=ESlateBrushDrawType::Box;
        Brush.Margin=FMargin(TexturePath.Contains(TEXT("leather"))?.06f:.2f);I->SetBrush(Brush);I->SetColorAndOpacity(FLinearColor::White);
        auto* Scale=Cast<UScaleBox>(T->FindWidget(FName(*(N+TEXT("Scale")))));
        if(!Scale)Scale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),FName(*(N+TEXT("Scale"))));
        Scale->RemoveFromParent();Scale->ClearChildren();Scale->SetStretch(EStretch::ScaleToFit);Scale->SetVisibility(ESlateVisibility::HitTestInvisible);
        auto* Size=Cast<USizeBox>(T->FindWidget(FName(*(N+TEXT("SourceSize")))));
        if(!Size)Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),FName(*(N+TEXT("SourceSize"))));
        Size->RemoveFromParent();Size->ClearChildren();Size->SetWidthOverride(W*2);Size->SetHeightOverride(H*2);Size->AddChild(I);Scale->AddChild(Size);
        Place(Layout,Scale,X,Y,W,H)->SetZOrder(-1);
    };
    for(const TCHAR* N:{TEXT("OuterBrownFrame"),TEXT("BarterCrestFrame"),TEXT("BalanceIcon"),TEXT("BarterCrest"),TEXT("BarterModeLabel"),TEXT("PlayerName"),TEXT("MerchantCaption")})
        if(auto* W=T->FindWidget(N))W->SetVisibility(ESlateVisibility::Collapsed);
    for(int Side=0;Side<2;++Side)
    {
        const FString N=Side==0?TEXT("PlayerHeader"):TEXT("MerchantHeader");
        auto* Fill=GetImage(N+TEXT("LeatherFill"));Fill->RemoveFromParent();Fill->SetBrushFromTexture(Texture(Fantasy+TEXT("borders/fg4_borders_leather_bg")));
        Place(Layout,Fill,Side*676+3,3,670,168)->SetZOrder(-2);Fill->SetVisibility(ESlateVisibility::HitTestInvisible);
        ThinFrame(N,Side*676,0,676,174,Fantasy+TEXT("borders/fg4_borders_leather"));
    }
    ThinFrame(TEXT("PlayerInventoryFrame"),0,226,500,782,Fantasy+TEXT("borders/fg4_borders_simple"));
    ThinFrame(TEXT("MerchantInventoryFrame"),852,226,500,782,Fantasy+TEXT("borders/fg4_borders_simple"));
    ThinFrame(TEXT("PlayerOfferFrame"),500,226,176,732,Fantasy+TEXT("borders/fg4_borders_simple"));
    ThinFrame(TEXT("MerchantOfferFrame"),676,226,176,732,Fantasy+TEXT("borders/fg4_borders_simple"));
    ThinFrame(TEXT("GoldRowFrame"),0,174,1352,52,Fantasy+TEXT("borders/fg4_borders_simple"));
    for(int I=0;I<3;++I)
        ThinFrame(FString::Printf(TEXT("PartyPortraitFrame%d"),I),40+I*92,24,86,126,Fantasy+TEXT("borders/fg4_borders_tooltip"));
    ThinFrame(TEXT("MerchantPortraitFrame"),1220,24,92,126,Fantasy+TEXT("borders/fg4_borders_tooltip"));
    Rect(T->FindWidget(TEXT("PlayerPortrait")),53,49,60,76);
    Rect(T->FindWidget(TEXT("MerchantPortrait")),1236,45,60,76);
    Rect(T->FindWidget(TEXT("DialoguePanelHeading")),890,69,280,42);
    Rect(T->FindWidget(TEXT("ConfirmTradeButton")),506,960,340,48);
    // One common 80px cell size; no side gutter beyond the border and scrollbar.
    CellBP->GetPackage()->FullyLoad();ResetLoaders(CellBP->GetPackage());
    auto* Root=CastChecked<USizeBox>(CellBP->WidgetTree->FindWidget(TEXT("SizeBox_Root")));Root->SetWidthOverride(80);Root->SetHeightOverride(80);
    for(const TCHAR* Name:{TEXT("SlotBackground"),TEXT("RarityFrame"),TEXT("HighlightFrame")})
    {
        auto* I=CellBP->WidgetTree->FindWidget(Name);if(!I)return false;
        if(Cast<USizeBox>(I->GetParent()))continue;
        auto* Parent=I->GetParent();const int Index=Parent->GetChildIndex(I);
        auto* Scale=CellBP->WidgetTree->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),FName(*(FString(Name)+TEXT("Scale"))));
        auto* Size=CellBP->WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(),FName(*(FString(Name)+TEXT("SourceSize"))));
        Scale->SetStretch(EStretch::ScaleToFit);Scale->SetVisibility(ESlateVisibility::HitTestInvisible);Size->SetWidthOverride(160);Size->SetHeightOverride(160);
        Parent->ReplaceChildAt(Index,Scale);Size->AddChild(I);Scale->AddChild(Size);
    }
    if(!Save(CellBP))return false;
    for(int Side=0;Side<2;++Side)
    {
        const FString Prefix=Side==0?TEXT("PlayerOffer"):TEXT("MerchantOffer");
        auto* Grid=CastChecked<UUniformGridPanel>(T->FindWidget(FName(*(Prefix+TEXT("Grid")))));
        Grid->ClearChildren();Grid->SetSlotPadding(FMargin(0));Rect(Grid,Side==0?508:684,232,160,720);
        for(int I=0;I<18;++I)
        {
            const FName Name(*FString::Printf(TEXT("%sSlot%02d"),*Prefix,I));
            auto* Cell=T->FindWidget(Name);
            if(!Cell)Cell=T->ConstructWidget<UUserWidget>(CellBP->GeneratedClass.Get(),Name);
            Grid->AddChildToUniformGrid(Cell,I/2,I%2);
        }
        auto* Value=CastChecked<UTextBlock>(T->FindWidget(FName(*(Prefix+TEXT("Value")))));
        Value->SetText(FText::AsNumber(0));Value->SetVisibility(ESlateVisibility::HitTestInvisible);Value->SetToolTipText(FText::FromString(Side==0?TEXT("玩家议价金币"):TEXT("行商议价金币")));
        Rect(Value,Side==0?544:730,184,72,30);
        auto* Coin=GetImage(Prefix+TEXT("GoldIcon"));Coin->RemoveFromParent();Coin->SetBrushFromTexture(Texture(TEXT("/Game/Items/Currency/T_GoldPile")));
        Place(Layout,Coin,Side==0?514:704,188,24,24);Coin->SetVisibility(ESlateVisibility::HitTestInvisible);
        auto* Bag=T->FindWidget(Side==0?TEXT("PlayerInventory"):TEXT("MerchantInventory"));Rect(Bag,Side==0?6:858,232,488,770);
        auto* OwnedCoin=GetImage(Side==0?TEXT("PlayerGoldIcon"):TEXT("MerchantGoldIcon"));OwnedCoin->RemoveFromParent();OwnedCoin->SetBrushFromTexture(Texture(TEXT("/Game/Items/Currency/T_GoldPile")));
        Place(Layout,OwnedCoin,Side==0?14:866,188,24,24);OwnedCoin->SetVisibility(ESlateVisibility::HitTestInvisible);
    }
    auto* Barter=Cast<UButton>(T->FindWidget(TEXT("BarterButton")));
    if(!Barter)Barter=T->ConstructWidget<UButton>(UButton::StaticClass(),TEXT("BarterButton"));
    Barter->RemoveFromParent();Barter->ClearChildren();Barter->SetStyle(CastChecked<UButton>(T->FindWidget(TEXT("LeaveResponseButton")))->GetStyle());
    Barter->SetToolTipText(FText::FromString(TEXT("议价")));Place(Layout,Barter,654,178,44,44)->SetZOrder(5);
    auto* Picture=GetImage(TEXT("BarterImage"));Picture->RemoveFromParent();Picture->SetBrushFromTexture(Scales);Picture->SetColorAndOpacity(Gold);
    Barter->AddChild(Picture);CastChecked<UButtonSlot>(Picture->Slot)->SetPadding(FMargin(7));Picture->SetVisibility(ESlateVisibility::HitTestInvisible);
    BP->WidgetVariableNameToGuidMap.Empty();if(!Save(BP))return false;
    for(const TCHAR* Path:{TEXT("/Game/UI/Shop/WBP_TradePlayerInventory"),TEXT("/Game/UI/Shop/WBP_TradeMerchantInventory")})
    {
        auto* Bag=LoadObject<UWidgetBlueprint>(nullptr,Path);if(!Bag)return false;
        Bag->GetPackage()->FullyLoad();ResetLoaders(Bag->GetPackage());
        auto* Scroll=CastChecked<UScrollBox>(Bag->WidgetTree->FindWidget(TEXT("InventoryScroll")));Rect(Scroll,0,0,488,770);
        Scroll->SetScrollbarThickness({8,8});Scroll->SetScrollbarPadding(FMargin(0));Scroll->SetAlwaysShowScrollbar(true);
        CastChecked<UUniformGridPanel>(Bag->WidgetTree->FindWidget(TEXT("InventoryGrid")))->SetSlotPadding(FMargin(0));
        auto* GoldLabel=CastChecked<UTextBlock>(Bag->WidgetTree->FindWidget(TEXT("GoldText")));GoldLabel->SetVisibility(ESlateVisibility::HitTestInvisible);GoldLabel->SetJustification(ETextJustify::Left);
        Rect(GoldLabel,40,-48,220,30);if(!Save(Bag))return false;
    }
    BP->WidgetVariableNameToGuidMap.Empty();return Save(BP);
}

bool UUmbraSkillEditorLibrary::RefineShopControls()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    auto* Inventory=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/InventoryMenu/WBP_Inventory"));
    if(!BP||!Inventory)return false;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* T=BP->WidgetTree.Get();
    auto* Layout=Cast<UCanvasPanel>(T->FindWidget(TEXT("ReferenceALayout")));
    if(!Layout)return false;
    for(const TCHAR* Prefix:{TEXT("PlayerOffer"),TEXT("MerchantOffer")})
    {
        auto* Grid=Cast<UUniformGridPanel>(T->FindWidget(FName(*(FString(Prefix)+TEXT("Grid")))));
        if(!Grid)return false;
        Grid->RemoveFromParent();
        if(auto* Scroll=T->FindWidget(FName(*(FString(Prefix)+TEXT("Scroll")))))Scroll->RemoveFromParent();
        Place(Layout,Grid,FString(Prefix)==TEXT("PlayerOffer")?536:696,222,114,684);
    }
    for(const TCHAR* Name:{TEXT("PlayerName"),TEXT("PlayerOfferValue"),TEXT("MerchantOfferValue"),TEXT("MerchantCaption"),TEXT("BarterModeLabel")})
        if(auto* W=T->FindWidget(Name))W->SetVisibility(ESlateVisibility::Collapsed);
    auto* Close=Cast<UCanvasPanelSlot>(T->FindWidget(TEXT("LeaveResponseButton"))->Slot);
    Close->SetPosition(FVector2D(1356,4));Close->SetSize(FVector2D(44,44));Close->SetZOrder(10);
    const TCHAR* SourceNames[]={TEXT("W_ButtonBrownSquare_1"),TEXT("W_ButtonBrownSquare_249"),TEXT("W_ButtonBrownSquare_356"),TEXT("W_ButtonBrownSquare_526"),TEXT("W_ButtonBrownSquare_678")};
    for(int Side=0;Side<2;++Side)
    {
        for(int I=0;I<6;++I)
            if(auto* Old=T->FindWidget(FName(*FString::Printf(TEXT("%sCategory%d"),Side==0?TEXT("Player"):TEXT("Merchant"),I))))Old->RemoveFromParent();
        for(int I=0;I<5;++I)
        {
            const FName Name(*FString::Printf(TEXT("%sBackpackFilter%d"),Side==0?TEXT("Player"):TEXT("Merchant"),I));
            auto* Button=T->FindWidget(Name);
            if(!Button)
            {
                auto* Source=Inventory->WidgetTree->FindWidget(SourceNames[I]);if(!Source)return false;
                Button=DuplicateObject<UWidget>(Source,T,Name);Button->Slot=nullptr;
            }
            else Button->RemoveFromParent();
            // Retain the backpack's button class/style, replacing its text with a category icon.
            for(TFieldIterator<FTextProperty> It(Button->GetClass());It;++It)
                It->SetPropertyValue_InContainer(Button,FText::GetEmpty());
            Place(Layout,Button,Side==0?-58:1360,222+I*62,52,52);
            const FName IconName(*FString::Printf(TEXT("%sBackpackIcon%d"),Side==0?TEXT("Player"):TEXT("Merchant"),I));
            if(!T->FindWidget(IconName))
            {
                const TCHAR* Icons[]={TEXT("backpack"),TEXT("daggers"),TEXT("armor"),TEXT("neckless"),TEXT("questlog")};
                auto* Icon=T->ConstructWidget<UImage>(UImage::StaticClass(),IconName);
                Icon->SetBrushFromTexture(Texture(Fantasy+TEXT("icons/items/fg4_icons_")+Icons[I]));
                Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
                Place(Layout,Icon,Side==0?-50:1368,230+I*62,36,36)->SetZOrder(1);
            }
        }
    }
    if(auto* Old=T->FindWidget(TEXT("BarterCrest")))Old->SetVisibility(ESlateVisibility::Collapsed);
    if(!T->FindWidget(TEXT("BalanceIcon")))
    {
        // Native Designer geometry: an editable balance symbol, no external artwork dependency.
        auto* Icon=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("BalanceIcon"));
        Place(Layout,Icon,626,40,100,100);Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
        const auto Line=[&](const TCHAR* Name,float X,float Y,float W,float H,float Angle=0.f)
        {
            auto* Part=T->ConstructWidget<UImage>(UImage::StaticClass(),Name);
            Part->SetColorAndOpacity(FLinearColor(.72f,.52f,.25f,1));
            Place(Icon,Part,X,Y,W,H);Part->SetRenderTransformAngle(Angle);
        };
        Line(TEXT("BalanceStem"),48,12,4,72);Line(TEXT("BalanceBeam"),12,24,76,4);
        Line(TEXT("BalanceFinial"),45,8,10,10,45);Line(TEXT("BalanceFoot"),32,84,36,5);
        Line(TEXT("BalanceBase"),24,91,52,4);
        for(int Side=0;Side<2;++Side)
        {
            const float X=Side==0?20:80;
            Line(Side==0?TEXT("LeftChainA"):TEXT("RightChainA"),X-9,27,2,34,23);
            Line(Side==0?TEXT("LeftChainB"):TEXT("RightChainB"),X+7,27,2,34,-23);
            Line(Side==0?TEXT("LeftPanRim"):TEXT("RightPanRim"),X-17,59,34,3);
            Line(Side==0?TEXT("LeftPanA"):TEXT("RightPanA"),X-16,65,18,3,30);
            Line(Side==0?TEXT("LeftPanB"):TEXT("RightPanB"),X-2,65,18,3,-30);
        }
    }
    BP->WidgetVariableNameToGuidMap.Empty();
    if(!Save(BP))return false;
    for(const TCHAR* Path:{TEXT("/Game/UI/Shop/WBP_TradePlayerInventory"),TEXT("/Game/UI/Shop/WBP_TradeMerchantInventory")})
    {
        auto* Bag=LoadObject<UWidgetBlueprint>(nullptr,Path);if(!Bag)return false;
        Bag->GetPackage()->FullyLoad();ResetLoaders(Bag->GetPackage());
        if(auto* GoldLabel=Bag->WidgetTree->FindWidget(TEXT("GoldText")))GoldLabel->SetVisibility(ESlateVisibility::Collapsed);
        if(!Save(Bag))return false;
    }
    BP->WidgetVariableNameToGuidMap.Empty();
    return Save(BP);
}

bool UUmbraSkillEditorLibrary::MigrateShopReferenceA()
{
    using namespace UmbraServiceUI;
    auto* ShopBP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    auto* CellBP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_TradeItemSlot"));
    if(!ShopBP||!CellBP)return false;
    if(ShopBP->WidgetTree->FindWidget(TEXT("ReferenceALayout")))
    {
        ShopBP->GetPackage()->FullyLoad();
        ResetLoaders(ShopBP->GetPackage());
        ShopBP->WidgetVariableNameToGuidMap.Empty();
        return Save(ShopBP);
    }
    // One common inventory view class/layout, two independently configured data sources.
    UWidgetBlueprint* InventoryBPs[2]={};
    for(int I=0;I<2;++I)
    {
        const FString Path=I==0?TEXT("/Game/UI/Shop/WBP_TradePlayerInventory"):TEXT("/Game/UI/Shop/WBP_TradeMerchantInventory");
        auto* BP=LoadObject<UWidgetBlueprint>(nullptr,*Path);
        if(!BP)
        {
            BP=CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraInventoryMenu::StaticClass(),CreatePackage(*Path),FName(*FPackageName::GetShortName(Path)),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
            FAssetRegistryModule::AssetCreated(BP);
            auto* T=BP->WidgetTree.Get();auto* C=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("InventoryCanvas"));T->RootWidget=C;
            auto* Scroll=T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),TEXT("InventoryScroll"));
            Place(C,Scroll,0,0,378,762);
            auto* Grid=T->ConstructWidget<UUniformGridPanel>(UUniformGridPanel::StaticClass(),TEXT("InventoryGrid"));
            Grid->SetSlotPadding(FMargin(1));Scroll->AddChild(Grid);
            auto* Count=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("CapacityText"));Count->SetVisibility(ESlateVisibility::Collapsed);Place(C,Count,0,0,100,24);
            auto* GoldLabel=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("GoldText"));
            auto F=GoldLabel->GetFont();F.FontObject=LoadObject<UFont>(nullptr,TEXT("/Game/Asset/Font/SourceHanSerifSC-Regular_Font"));F.TypefaceFontName=TEXT("Default");F.Size=18;GoldLabel->SetFont(F);
            GoldLabel->SetColorAndOpacity(FSlateColor(Ivory));GoldLabel->SetText(FText::FromString(TEXT("—")));GoldLabel->SetJustification(ETextJustify::Right);
            Place(C,GoldLabel,210,-36,116,28);
            if(!Save(BP))return false;
            auto* Defaults=CastChecked<UUmbraInventoryMenu>(BP->GeneratedClass->GetDefaultObject());
            Defaults->bBindInventoryData=I==0;Defaults->bAllowItemTransfers=false;
            auto* Original=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/InventoryMenu/WBP_Inventory"));
            Defaults->ItemTooltipClass=CastChecked<UUmbraInventoryMenu>(Original->GeneratedClass->GetDefaultObject())->ItemTooltipClass;
            FindFProperty<FIntProperty>(Defaults->GetClass(),TEXT("Columns"))->SetPropertyValue_InContainer(Defaults,6);
            FindFProperty<FIntProperty>(Defaults->GetClass(),TEXT("InventoryCapacity"))->SetPropertyValue_InContainer(Defaults,78);
            FindFProperty<FObjectPropertyBase>(Defaults->GetClass(),TEXT("InventorySlotClass"))->SetObjectPropertyValue_InContainer(Defaults,CellBP->GeneratedClass.Get());
            if(!Save(BP))return false;
        }
        InventoryBPs[I]=BP;
    }
    FScreen S(TEXT("/Game/UI/Shop/WBP_Shop"),TEXT(""),TEXT(""),ShopBP);
    S.C->ClearChildren();S.BP->WidgetVariableNameToGuidMap.Empty();S.C->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    auto* Size=CastChecked<USizeBox>(S.T->FindWidget(TEXT("DesignSize")));Size->SetWidthOverride(1920);Size->SetHeightOverride(1080);
    auto* Layout=S.T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("ReferenceALayout"));Place(S.C,Layout,284,0,1352,1008);
    // Measured from the approved 1920x1080 screenshot. Brown texture is untinted vendor art.
    const auto Frame=[&](UCanvasPanel* C,const FString& N,float X,float Y,float W,float H)
    {
        auto* I=S.Image(C,N,X,Y,W,H,Fantasy+TEXT("borders/fg4_borders_tooltip"));
        auto B=I->GetBrush();B.DrawAs=ESlateBrushDrawType::Box;B.Margin=FMargin(.2f);I->SetBrush(B);I->SetColorAndOpacity(FLinearColor::White);
    };
    Frame(Layout,TEXT("OuterBrownFrame"),0,0,1352,1008);
    Frame(Layout,TEXT("PlayerHeader"),0,0,516,180);
    Frame(Layout,TEXT("MerchantHeader"),836,0,516,180);
    Frame(Layout,TEXT("PlayerInventoryFrame"),0,180,516,828);
    Frame(Layout,TEXT("MerchantInventoryFrame"),836,180,516,828);
    Frame(Layout,TEXT("PlayerOfferFrame"),516,180,160,744);
    Frame(Layout,TEXT("MerchantOfferFrame"),676,180,160,744);
    Frame(Layout,TEXT("BarterCrestFrame"),516,0,320,180);
    S.Image(Layout,TEXT("BarterCrest"),634,36,84,84,Fantasy+TEXT("icons/items/fg4_icons_backpack"));
    S.Label(Layout,TEXT("BarterModeLabel"),TEXT("议 价"),560,130,232,30,19,Ivory,true);
    for(int I=0;I<3;++I)
    {
        Frame(Layout,FString::Printf(TEXT("PartyPortraitFrame%d"),I),86+I*90,40,86,126);
        if(I==0)S.Image(Layout,TEXT("PlayerPortrait"),99,65,60,76,Fantasy+TEXT("icons/gold/fg4_iconsGold_profile"));
    }
    S.Label(Layout,TEXT("PlayerName"),TEXT("旅者"),82,183,250,30,18,Ivory);
    S.Label(Layout,TEXT("DialoguePanelHeading"),TEXT("行商"),898,72,270,42,25,Gold,true);
    S.Label(Layout,TEXT("MerchantCaption"),TEXT("与行商交易"),898,35,270,30,18,Ivory,true);
    Frame(Layout,TEXT("MerchantPortraitFrame"),1210,28,92,126);
    S.Image(Layout,TEXT("MerchantPortrait"),1226,49,60,76,Fantasy+TEXT("icons/gold/fg4_iconsGold_profile"));
    S.Button(Layout,TEXT("LeaveResponseButton"),TEXT("×"),1130,32,40,40);
    for(int I=0;I<2;++I)
    {
        auto* W=S.T->ConstructWidget<UUserWidget>(InventoryBPs[I]->GeneratedClass.Get(),I==0?TEXT("PlayerInventory"):TEXT("MerchantInventory"));
        Place(Layout,W,I==0?96:908,222,378,762);
        // Mirror the reference's outside category rails. Categories await a dedicated trade filter.
        const TCHAR* Icons[]={TEXT("backpack"),TEXT("daggers"),TEXT("armor"),TEXT("neckless"),TEXT("questlog"),TEXT("gloves")};
        const TCHAR* Labels[]={TEXT("全部"),TEXT("武器"),TEXT("护甲"),TEXT("饰品"),TEXT("其他"),TEXT("材料")};
        for(int J=0;J<6;++J)
        {
            const FString N=FString::Printf(TEXT("%sCategory%d"),I==0?TEXT("Player"):TEXT("Merchant"),J);
            auto* B=S.Button(Layout,N,TEXT(""),I==0?18:1292,222+J*59,44,44,false);
            auto* Icon=S.T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(N+TEXT("Icon"))));Icon->SetBrushFromTexture(Texture(Fantasy+TEXT("icons/items/fg4_icons_")+Icons[J]));
            B->ClearChildren();B->AddChild(Icon);B->SetToolTipText(FText::FromString(Labels[J]));
        }
        const FString Prefix=I==0?TEXT("PlayerOffer"):TEXT("MerchantOffer");
        S.Label(Layout,Prefix+TEXT("Value"),TEXT("—"),I==0?532:692,183,128,28,18,Ivory,true);
        auto* Scroll=S.T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),FName(*(Prefix+TEXT("Scroll"))));Place(Layout,Scroll,I==0?536:696,222,128,684);
        auto* Grid=S.T->ConstructWidget<UUniformGridPanel>(UUniformGridPanel::StaticClass(),FName(*(Prefix+TEXT("Grid"))));Grid->SetSlotPadding(FMargin(1));Scroll->AddChild(Grid);
        for(int J=0;J<24;++J)
        {
            auto* Cell=S.T->ConstructWidget<UUserWidget>(CellBP->GeneratedClass.Get(),FName(*FString::Printf(TEXT("%sSlot%02d"),*Prefix,J)));
            Grid->AddChildToUniformGrid(Cell,J/2,J%2);
        }
    }
    S.Button(Layout,TEXT("ConfirmTradeButton"),TEXT("确认交易"),522,928,308,54,false);
    return Save(ShopBP);
}

bool UUmbraSkillEditorLibrary::CreateMerchantDialogue()
{
    using namespace UmbraServiceUI;
    const TCHAR* Path=TEXT("/Game/UI/Dialogue/WBP_MerchantDialogue");
    if(FPackageName::DoesPackageExist(Path))return true;
    FScreen S(Path,TEXT(""),TEXT(""));
    // Conversation overlays the lower viewport; the level remains visible above it.
    // These are newly constructed widgets only, never an existing user's authored tree.
    S.C->ClearChildren();
    S.C->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    auto* Panel=S.Panel(TEXT("DialoguePanel"),60,402,1320,458,TEXT("行商"));
    auto* Heading=S.T->FindWidget(TEXT("DialoguePanelHeading"));
    CastChecked<UCanvasPanelSlot>(Heading->Slot)->SetPosition({224,24});
    CastChecked<UCanvasPanelSlot>(Heading->Slot)->SetSize({820,40});
    Heading->SetToolTipText(FText::FromString(TEXT("行商显示名，可在 Designer 修改")));
    S.T->FindWidget(TEXT("DialoguePanelRule"))->SetVisibility(ESlateVisibility::Collapsed);
    S.Image(Panel,TEXT("PortraitBackground"),36,35,148,148,Classic+TEXT("SpecialFrames/Background_r_grey"));
    S.Image(Panel,TEXT("MerchantPortrait"),65,64,90,90,Fantasy+TEXT("icons/gold/fg4_iconsGold_profile"));
    S.Image(Panel,TEXT("PortraitFrame"),36,35,148,148,Classic+TEXT("SpecialFrames/RoundFrame_grey"));
    S.Label(Panel,TEXT("MerchantRole"),TEXT("行商"),32,204,160,32,22,Gold,true);
    S.Label(Panel,TEXT("MerchantLocation"),TEXT("庇护所集市"),26,246,172,30,16,Muted,true);
    S.Image(Panel,TEXT("MerchantEmblem"),78,305,64,64,Fantasy+TEXT("icons/items/fg4_icons_backpack"));
    S.Rect(Panel,TEXT("PortraitDivider"),204,32,1,386,FLinearColor(.16f,.12f,.07f));
    S.Label(Panel,TEXT("ConversationContext"),TEXT("交 谈"),1130,30,140,26,15,Muted,true);
    auto* Scroll=S.T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),TEXT("DialogueBodyScroll"));
    Place(Panel,Scroll,224,84,1044,92);
    auto* Body=S.T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("DialogueBody"));
    auto Font=S.Font;Font.Size=22;Body->SetFont(Font);
    Body->SetColorAndOpacity(FSlateColor(Ivory));Body->SetAutoWrapText(true);
    Body->SetText(FText::FromString(TEXT("旅人，先歇歇脚。路上捡来的珍物，还是趁手的兵器？\n只要价钱公道，我这里总有你需要的东西。")));
    Body->SetVisibility(ESlateVisibility::HitTestInvisible);
    CastChecked<UScrollBoxSlot>(Scroll->AddChild(Body))->SetPadding(FMargin(0,0,12,0));
    S.Rect(Panel,TEXT("ResponseDivider"),224,189,1044,1,FLinearColor(.16f,.12f,.07f));
    const TCHAR* Names[]={TEXT("TradeResponseButton"),TEXT("RumourResponseButton"),TEXT("UpgradeResponseButton"),TEXT("LeaveResponseButton")};
    const TCHAR* Labels[]={TEXT("1.  让我看看你的货物。"),TEXT("2.  最近有什么值得留意的消息？"),TEXT("3.  我想打听武器强化的事。"),TEXT("4.  暂时没有别的事了，告辞。")};
    for(int I=0;I<4;++I)
    {
        auto* B=S.Button(Panel,Names[I],Labels[I],224,208+I*53,1044,45);
        auto Style=B->GetStyle();
        // Flat resting state, inherited textured hover/press states; text remains fully editable.
        Style.Normal.SetResourceObject(nullptr);Style.Normal.DrawAs=ESlateBrushDrawType::Image;
        Style.Normal.TintColor=FSlateColor(FLinearColor(.012f,.015f,.023f,.8f));
        B->SetStyle(Style);
        auto* Text=CastChecked<UTextBlock>(B->GetContent());Text->SetJustification(ETextJustify::Left);
        auto F=Text->GetFont();F.Size=20;Text->SetFont(F);Text->SetAutoWrapText(true);
        B->SetToolTipText(FText::FromString(TEXT("对话选项展示，事件待行商交互接入")));
        CastChecked<UButtonSlot>(Text->Slot)->SetPadding(FMargin(16,4));
        CastChecked<UButtonSlot>(Text->Slot)->SetHorizontalAlignment(HAlign_Fill);
    }
    return Save(S.BP);
}

UUserWidget* UUmbraSkillEditorLibrary::ShowServiceScreen(APlayerController* Player,UBlueprint* Blueprint)
{
    if(!Player||!Player->GetWorld()->IsPlayInEditor()||!Blueprint)return nullptr;
    auto* W=CreateWidget<UUserWidget>(Player,Blueprint->GeneratedClass.Get());
    if(W)W->AddToViewport(200);
    return W;
}

bool UUmbraSkillEditorLibrary::ConfigureForgeReuse()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"));
    auto* Original=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/InventoryMenu/WBP_Inventory"));
    auto* Equipment=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/EquipmentMenu/WBP_Equipment"));
    auto* Primary=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute"));
    auto* Cell=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_ForgeInventorySlot"));
    if(!BP||!Original||!Equipment||!Primary||!Cell)return false;
    if(BP->WidgetTree->FindWidget(TEXT("ForgeEquipment")))return true;
    const TCHAR* Path=TEXT("/Game/UI/Forge/WBP_ForgeInventory");
    auto* Inventory=LoadObject<UWidgetBlueprint>(nullptr,Path);
    if(!Inventory)
    {
        // Reuse the inventory controller and slot class; do not copy the source's TestShowItem graph.
        Inventory=CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraInventoryMenu::StaticClass(),CreatePackage(Path),TEXT("WBP_ForgeInventory"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        FAssetRegistryModule::AssetCreated(Inventory);
        auto* T=Inventory->WidgetTree.Get();
        auto* C=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),TEXT("InventoryCanvas"));T->RootWidget=C;
        const TCHAR* Buttons[]={TEXT("W_ButtonBrownSquare_1"),TEXT("W_ButtonBrownSquare_249"),TEXT("W_ButtonBrownSquare_356"),TEXT("W_ButtonBrownSquare_526"),TEXT("W_ButtonBrownSquare_678"),TEXT("W_ButtonBrownSquare_838")};
        for(int I=0;I<6;++I)
        {
            auto* Source=Original->WidgetTree->FindWidget(Buttons[I]);if(!Source)return false;
            auto* B=DuplicateObject<UWidget>(Source,T,Buttons[I]);B->Slot=nullptr;
            auto* Scale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),FName(*FString::Printf(TEXT("BackpackButtonScale%d"),I)));
            Scale->SetStretch(EStretch::ScaleToFit);
            auto* Size=T->ConstructWidget<USizeBox>();Size->SetWidthOverride(200);Size->SetHeightOverride(80);
            Size->AddChild(B);Scale->AddChild(Size);Place(C,Scale,I*108,0,104,46);
        }
        auto* Scroll=T->ConstructWidget<UScrollBox>(UScrollBox::StaticClass(),TEXT("InventoryScroll"));Place(C,Scroll,12,56,626,244);
        auto* Grid=T->ConstructWidget<UUniformGridPanel>(UUniformGridPanel::StaticClass(),TEXT("InventoryGrid"));
        Grid->SetSlotPadding(FMargin(1));Scroll->AddChild(Grid);
        auto* SourceText=CastChecked<UTextBlock>(Original->WidgetTree->FindWidget(TEXT("CapacityText")));
        for(int I=0;I<2;++I)
        {
            auto* Text=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),I==0?TEXT("CapacityText"):TEXT("GoldText"));
            auto F=SourceText->GetFont();F.Size=20;Text->SetFont(F);Text->SetColorAndOpacity(FSlateColor(Ivory));
            Place(C,Text,I==0?466:28,310,150,30);
        }
        if(!Save(Inventory))return false;
        auto* Defaults=CastChecked<UUmbraInventoryMenu>(Inventory->GeneratedClass->GetDefaultObject());
        Defaults->bBindInventoryData=true;Defaults->bAllowItemTransfers=true;
        Defaults->ItemTooltipClass=CastChecked<UUmbraInventoryMenu>(Original->GeneratedClass->GetDefaultObject())->ItemTooltipClass;
        FindFProperty<FIntProperty>(Defaults->GetClass(),TEXT("Columns"))->SetPropertyValue_InContainer(Defaults,10);
        FindFProperty<FObjectPropertyBase>(Defaults->GetClass(),TEXT("InventorySlotClass"))->SetObjectPropertyValue_InContainer(Defaults,Cell->GeneratedClass.Get());
        if(!Save(Inventory))return false;
    }
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    BP->ParentClass=UUmbraCharacterMenu::StaticClass();
    auto* T=BP->WidgetTree.Get();auto* Right=CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ForgeInventory")));
    // Keep the existing panel shell, replacing the entire placeholder interior.
    for(auto* W:Right->GetAllChildren())
        if(W->GetFName()!=TEXT("ForgeInventoryFill")&&W->GetFName()!=TEXT("ForgeInventoryFrame"))W->RemoveFromParent();
    const auto Embed=[&](UWidgetBlueprint* Source,const TCHAR* Name,float X,float Y,float W,float H)
    {
        auto* Scale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),FName(*(FString(Name)+TEXT("Scale"))));
        Scale->SetStretch(EStretch::ScaleToFit);Place(Right,Scale,X,Y,W,H);
        Scale->AddChild(T->ConstructWidget<UUserWidget>(Source->GeneratedClass.Get(),Name));
    };
    // Original 1300:1500 equipment presentation remains intact, including its preview settings.
    Embed(Equipment,TEXT("ForgeEquipment"),238,52,426,426.f*1500/1300);
    Embed(Primary,TEXT("ForgePrimaryAttributes"),28,110,188,420);
    auto* Bag=T->ConstructWidget<UUserWidget>(Inventory->GeneratedClass.Get(),TEXT("ForgeBackpack"));Place(Right,Bag,18,606,650,344);
    TArray<UWidget*> Reachable;T->GetAllWidgets(Reachable);TArray<UWidget*> Detached;
    BP->ForEachSourceWidget([&](UWidget* W){if(!Reachable.Contains(W))Detached.Add(W);});
    for(auto* W:Detached)W->Rename(*MakeUniqueObjectName(GetTransientPackage(),W->GetClass(),W->GetFName()).ToString(),GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    BP->WidgetVariableNameToGuidMap.Empty();
    return Save(BP);
}

bool UUmbraSkillEditorLibrary::RefineForgePrimaryAttributes()
{
    using namespace UmbraServiceUI;
    auto* Forge=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"));
    auto* Original=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute"));
    if(!Forge||!Original)return false;
    auto* SourceEntry=CastChecked<UUmbraStatEntry>(Original->WidgetTree->FindWidget(TEXT("StrengthEntry")));
    const auto Create=[](UClass* Parent,const TCHAR* Name)
    {
        const FString Path=FString(TEXT("/Game/UI/Forge/"))+Name;
        auto* BP=CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(Parent,CreatePackage(*Path),Name,BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        FAssetRegistryModule::AssetCreated(BP);return BP;
    };
    auto* Entry=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_ForgePrimaryEntry"));
    if(!Entry)
    {
        Entry=Create(UUmbraStatEntry::StaticClass(),TEXT("WBP_ForgePrimaryEntry"));auto* T=Entry->WidgetTree.Get();
        auto* Size=T->ConstructWidget<USizeBox>();Size->SetWidthOverride(188);Size->SetHeightOverride(44);T->RootWidget=Size;
        auto* C=T->ConstructWidget<UCanvasPanel>();Size->AddChild(C);
        for(int I=0;I<2;++I)
        {
            auto* Text=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),I==0?TEXT("StatNameText"):TEXT("StatValueText"));
            auto F=Text->GetFont();F.FontObject=LoadObject<UFont>(nullptr,TEXT("/Game/Asset/Font/SourceHanSerifSC-Regular_Font"));F.TypefaceFontName=TEXT("Default");F.Size=22;Text->SetFont(F);Text->SetColorAndOpacity(FSlateColor(Ivory));
            if(I)Text->SetJustification(ETextJustify::Right);
            Place(C,Text,I?100:0,4,I?84:100,36);
        }
        if(!Save(Entry))return false;
        auto* Prop=FindFProperty<FObjectPropertyBase>(SourceEntry->GetClass(),TEXT("TooltipClass"));
        Prop->SetObjectPropertyValue_InContainer(Entry->GeneratedClass->GetDefaultObject(),Prop->GetObjectPropertyValue_InContainer(SourceEntry));
        if(!Save(Entry))return false;
    }
    auto* Panel=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_ForgePrimaryAttributes"));
    if(!Panel)
    {
        Panel=Create(UUmbraCharacterStatsPanel::StaticClass(),TEXT("WBP_ForgePrimaryAttributes"));auto* T=Panel->WidgetTree.Get();
        auto* Size=T->ConstructWidget<USizeBox>();Size->SetWidthOverride(188);Size->SetHeightOverride(244);T->RootWidget=Size;
        auto* C=T->ConstructWidget<UCanvasPanel>();Size->AddChild(C);
        const TCHAR* Names[]={TEXT("StrengthEntry"),TEXT("DexterityEntry"),TEXT("IntelligenceEntry"),TEXT("FaithEntry")};
        for(int I=0;I<4;++I)
        {
            auto* W=T->ConstructWidget<UUmbraStatEntry>(Entry->GeneratedClass.Get(),Names[I]);
            auto* Source=Original->WidgetTree->FindWidget(Names[I]);
            for(const TCHAR* Name:{TEXT("Stat"),TEXT("StatName"),TEXT("Description")})
            {auto* P=FindFProperty<FProperty>(UUmbraStatEntry::StaticClass(),Name);P->CopyCompleteValue_InContainer(W,Source);}
            Place(C,W,0,I*64,188,44);
        }
        if(!Save(Panel))return false;
        auto* P=FindFProperty<FProperty>(UUmbraCharacterStatsPanel::StaticClass(),TEXT("StatDisplayData"));
        P->CopyCompleteValue_InContainer(Panel->GeneratedClass->GetDefaultObject(),Original->GeneratedClass->GetDefaultObject());
        if(!Save(Panel))return false;
    }
    auto* Scale=CastChecked<UScaleBox>(Forge->WidgetTree->FindWidget(TEXT("ForgePrimaryAttributesScale")));
    if(Scale->GetContent()->GetClass()==Panel->GeneratedClass.Get())return true;
    auto* Old=Scale->GetContent();Scale->ClearChildren();
    Old->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    Scale->AddChild(Forge->WidgetTree->ConstructWidget<UUserWidget>(Panel->GeneratedClass.Get(),TEXT("ForgePrimaryAttributes")));
    CastChecked<UCanvasPanelSlot>(Scale->Slot)->SetPosition({28,168});CastChecked<UCanvasPanelSlot>(Scale->Slot)->SetSize({188,244});
    Forge->WidgetVariableNameToGuidMap.Empty();return Save(Forge);
}

bool UUmbraSkillEditorLibrary::RefineShopHeavyFrame()
{
    using namespace UmbraServiceUI;
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    if(!BP)return false;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* T=BP->WidgetTree.Get();auto* Layout=CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ReferenceALayout")));
    const auto Rect=[](UWidget* W,float X,float Y,float Width,float Height)
    {auto* S=CastChecked<UCanvasPanelSlot>(W->Slot);S->SetPosition({X,Y});S->SetSize({Width,Height});};
    const auto Frame=[&](const FString& N,float X,float Y,float W,float H,bool Ornate=false)
    {
        auto* I=Cast<UImage>(T->FindWidget(FName(*N)));
        if(!I)I=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*N));
        I->RemoveFromParent();I->SetBrushFromTexture(Texture(Ornate?Classic+TEXT("GUI_elements/big_bar"):Fantasy+TEXT("borders/fg4_borders_simple")));
        auto B=I->GetBrush();B.DrawAs=ESlateBrushDrawType::Box;B.Margin=FMargin(Ornate?(N==TEXT("ShopBottomFrame")?.02f:.11f):.2f);I->SetBrush(B);I->SetColorAndOpacity(FLinearColor::White);
        auto* Scale=Cast<UScaleBox>(T->FindWidget(FName(*(N+TEXT("Scale")))));
        if(!Scale)Scale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),FName(*(N+TEXT("Scale"))));
        Scale->RemoveFromParent();Scale->ClearChildren();Scale->SetStretch(EStretch::ScaleToFit);
        auto* Size=Cast<USizeBox>(T->FindWidget(FName(*(N+TEXT("SourceSize")))));
        if(!Size)Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),FName(*(N+TEXT("SourceSize"))));
        Size->RemoveFromParent();Size->ClearChildren();Size->SetWidthOverride(W*2);Size->SetHeightOverride(H*2);Size->AddChild(I);Scale->AddChild(Size);
        Scale->SetVisibility(ESlateVisibility::HitTestInvisible);Place(Layout,Scale,X,Y,W,H)->SetZOrder(-1);
    };
    // Shared edges have a 2px overlap to eliminate transparent seams in the source artwork.
    Frame(TEXT("PlayerHeader"),0,0,678,216,true);Frame(TEXT("MerchantHeader"),674,0,678,216,true);
    for(const TCHAR* N:{TEXT("PlayerHeaderLeatherFill"),TEXT("MerchantHeaderLeatherFill")})T->FindWidget(N)->SetVisibility(ESlateVisibility::Collapsed);
    Frame(TEXT("GoldRowFrame"),0,212,1352,56);
    Frame(TEXT("PlayerInventoryFrame"),0,266,502,706);Frame(TEXT("MerchantInventoryFrame"),850,266,502,706);
    Frame(TEXT("PlayerOfferFrame"),500,266,178,706);Frame(TEXT("MerchantOfferFrame"),674,266,178,706);
    Frame(TEXT("ShopBottomFrame"),0,970,1352,48,true);
    Frame(TEXT("PlayerOfferDivider"),493,266,14,706,true);Frame(TEXT("MerchantOfferDivider"),845,266,14,706,true);
    Rect(T->FindWidget(TEXT("ConfirmTradeButton")),514,902,324,60);
    auto* ConfirmSlot=CastChecked<UButtonSlot>(T->FindWidget(TEXT("ConfirmTradeButtonLabel"))->Slot);ConfirmSlot->SetPadding(FMargin(8,6));ConfirmSlot->SetHorizontalAlignment(HAlign_Center);ConfirmSlot->SetVerticalAlignment(VAlign_Center);
    Rect(Layout,284,24,1352,1018);
    for(int Side=0;Side<2;++Side)
    {
        Rect(T->FindWidget(Side==0?TEXT("PlayerInventory"):TEXT("MerchantInventory")),Side==0?18:870,284,464,670);
        auto* OfferGrid=T->FindWidget(Side==0?TEXT("PlayerOfferGrid"):TEXT("MerchantOfferGrid"));
        Rect(OfferGrid,Side==0?517:693,276,152,684);OfferGrid->SetRenderTransformPivot({0,0});OfferGrid->SetRenderScale({.90f,.90f});
        Rect(T->FindWidget(Side==0?TEXT("PlayerOfferValue"):TEXT("MerchantOfferValue")),Side==0?544:730,224,72,30);
        Rect(T->FindWidget(Side==0?TEXT("PlayerOfferGoldIcon"):TEXT("MerchantOfferGoldIcon")),Side==0?514:704,228,24,24);
        Rect(T->FindWidget(Side==0?TEXT("PlayerGoldIcon"):TEXT("MerchantGoldIcon")),Side==0?18:870,228,24,24);
        for(int I=0;I<5;++I)
        {
            Rect(T->FindWidget(FName(*FString::Printf(TEXT("%sBackpackFilter%d"),Side==0?TEXT("Player"):TEXT("Merchant"),I))),Side==0?-50:1350,280+I*56,52,52);
            Rect(T->FindWidget(FName(*FString::Printf(TEXT("%sBackpackIcon%d"),Side==0?TEXT("Player"):TEXT("Merchant"),I))),Side==0?-42:1358,288+I*56,36,36);
        }
    }
    Rect(T->FindWidget(TEXT("BarterButton")),654,218,44,44);
    for(int I=0;I<3;++I)Frame(FString::Printf(TEXT("PartyPortraitFrame%d"),I),32+I*136,18,124,180);
    Frame(TEXT("MerchantPortraitFrame"),1196,18,124,180);
    const auto Portrait=[&](const TCHAR* N,const TCHAR* Asset,float X,FBox2f UV)
    {
        auto* I=CastChecked<UImage>(T->FindWidget(N));I->SetBrushFromTexture(Texture(Asset));auto B=I->GetBrush();B.SetUVRegion(UV);I->SetBrush(B);
        Rect(I,X,25,110,166);CastChecked<UCanvasPanelSlot>(I->Slot)->SetZOrder(1);
    };
    Portrait(TEXT("PlayerPortrait"),TEXT("/Game/Asset/ParagonArtwork/T_Greystone"),39,FBox2f(FVector2f(.442f,.085f),FVector2f(.554f,.385f)));
    Portrait(TEXT("MerchantPortrait"),TEXT("/Game/Asset/ParagonArtwork/T_Gideon"),1203,FBox2f(FVector2f(.532f,.0f),FVector2f(.644f,.318f)));
    Rect(T->FindWidget(TEXT("DialoguePanelHeading")),906,92,260,42);
    auto* Cell=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_TradeItemSlot"));
    Cell->GetPackage()->FullyLoad();ResetLoaders(Cell->GetPackage());
    auto* Root=CastChecked<USizeBox>(Cell->WidgetTree->FindWidget(TEXT("SizeBox_Root")));Root->SetWidthOverride(76);Root->SetHeightOverride(76);
    if(!Save(Cell))return false;
    for(const TCHAR* Path:{TEXT("/Game/UI/Shop/WBP_TradePlayerInventory"),TEXT("/Game/UI/Shop/WBP_TradeMerchantInventory")})
    {
        auto* Bag=LoadObject<UWidgetBlueprint>(nullptr,Path);Bag->GetPackage()->FullyLoad();ResetLoaders(Bag->GetPackage());
        Rect(Bag->WidgetTree->FindWidget(TEXT("InventoryScroll")),0,0,464,670);
        Rect(Bag->WidgetTree->FindWidget(TEXT("GoldText")),32,-60,220,30);
        if(!Save(Bag))return false;
    }
    BP->WidgetVariableNameToGuidMap.Empty();return Save(BP);
}





bool UUmbraSkillEditorLibrary::RefineShopPortraitFrames()
{
    auto* Shop=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    auto* Dialogue=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Dialogue/WBP_MerchantDialogue"));
    if(!Shop||!Dialogue)return false;
    Shop->GetPackage()->FullyLoad();ResetLoaders(Shop->GetPackage());
    const TCHAR* Targets[]={TEXT("PartyPortraitFrame0"),TEXT("MerchantPortraitFrame")};
    const TCHAR* Sources[]={TEXT("PlayerPortraitFrame"),TEXT("PortraitFrame")};
    for(int I=0;I<2;++I)
    {
        auto* Target=Cast<UImage>(Shop->WidgetTree->FindWidget(Targets[I]));
        auto* Source=Cast<UImage>(Dialogue->WidgetTree->FindWidget(Sources[I]));
        if(!Target||!Source)return false;
        Target->SetBrush(Source->GetBrush());Target->SetColorAndOpacity(Source->GetColorAndOpacity());
    }
    // These unassigned placeholders have no companion data source in the current prototype.
    for(const TCHAR* Name:{TEXT("PartyPortraitFrame1Scale"),TEXT("PartyPortraitFrame2Scale")})
        if(auto* W=Shop->WidgetTree->FindWidget(Name))W->SetVisibility(ESlateVisibility::Collapsed);
    return UmbraServiceUI::Save(Shop);
}
