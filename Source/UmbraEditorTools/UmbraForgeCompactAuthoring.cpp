#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/ScrollBox.h"
#include "Components/ProgressBar.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "UI/UmbraHeroInfo.h"
#include "Engine/Texture2D.h"
namespace UmbraServiceUI {bool Save(UWidgetBlueprint*);UCanvasPanelSlot* Place(UCanvasPanel*,UWidget*,float,float,float,float);}

bool UUmbraSkillEditorLibrary::CompactForgePresentation()
{
    using namespace UmbraServiceUI;
    auto Load=[](const TCHAR* Path){auto* BP=LoadObject<UWidgetBlueprint>(nullptr,Path);if(BP){BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());}return BP;};
    auto* Forge=Load(TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"));
    auto* Hero=Load(TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo"));
    auto* Row=Load(TEXT("/Game/UI/Forge/WBP_ForgeAffixRow"));
    auto* Bag=Load(TEXT("/Game/UI/Forge/WBP_ForgeInventory"));
    auto* Primary=Load(TEXT("/Game/UI/Forge/WBP_ForgePrimaryEntry"));
    if(!Forge||!Hero||!Row||!Bag||!Primary)return false;
    auto* T=Forge->WidgetTree.Get();
    if(T->FindWidget(TEXT("ForgeHeroInfo")))
    {
        auto* Identity=Load(TEXT("/Game/UI/Forge/WBP_ForgeHeroInfo"));if(!Identity)return false;
        auto* IT=Identity->WidgetTree.Get();
        if(!IT->FindWidget(TEXT("CharacterNameFit")))
        {
            auto* Name=CastChecked<UTextBlock>(IT->FindWidget(TEXT("CharacterNameText")));
            auto* Parent=CastChecked<UCanvasPanel>(Name->GetParent());Name->RemoveFromParent();
            Name->SetClipping(EWidgetClipping::Inherit);Name->SetTextOverflowPolicy(ETextOverflowPolicy::Clip);
            auto* Fit=IT->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("CharacterNameFit"));
            Fit->SetStretch(EStretch::ScaleToFit);Fit->SetStretchDirection(EStretchDirection::DownOnly);Fit->AddChild(Name);Place(Parent,Fit,4,108,180,32);
            if(!Save(Identity))return false;
        }
        const TCHAR* Names[]={TEXT("FilterAll"),TEXT("FilterArmor"),TEXT("FilterWeapons"),TEXT("FilterAccessories"),TEXT("FilterMaterials"),TEXT("FilterOther")};
        for(int I=0;I<6;++I)
        {
            auto* Button=Bag->WidgetTree->FindWidget(Names[I]);auto* S=CastChecked<UCanvasPanelSlot>(Button->Slot);S->SetPosition({4.+I*108.,7});S->SetSize({96,32});
            auto* Text=CastChecked<UTextBlock>(Bag->WidgetTree->FindWidget(FName(*(FString(Names[I])+TEXT("Label")))));
            auto F=Text->GetFont();F.Size=14;Text->SetFont(F);
        }
        return Save(Bag);
    }
    auto Font=CastChecked<UTextBlock>(Hero->WidgetTree->FindWidget(TEXT("CharacterNameText")))->GetFont();
    auto FontSize=[&](UTextBlock* Text,int32 Size){auto F=Font;F.Size=Size;Text->SetFont(F);Text->SetTextOverflowPolicy(ETextOverflowPolicy::Ellipsis);};
    auto Rect=[](UWidgetTree* Tree,const TCHAR* Name,float X,float Y,float W,float H){auto* S=CastChecked<UCanvasPanelSlot>(Tree->FindWidget(Name)->Slot);S->SetPosition({X,Y});S->SetSize({W,H});};
    // Reuse identity data binding and every source brush, while adapting the compact side column.
    auto* Identity=Load(TEXT("/Game/UI/Forge/WBP_ForgeHeroInfo"));
    if(!Identity)
    {
        Identity=CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraHeroInfo::StaticClass(),CreatePackage(TEXT("/Game/UI/Forge/WBP_ForgeHeroInfo")),TEXT("WBP_ForgeHeroInfo"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
        Identity->WidgetTree->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
        Identity->WidgetTree=DuplicateObject<UWidgetTree>(Hero->WidgetTree,Identity,TEXT("WidgetTree"));
    }
    auto* IT=Identity->WidgetTree.Get();auto* Root=CastChecked<USizeBox>(IT->RootWidget);Root->SetWidthOverride(188);Root->SetHeightOverride(238);
    Rect(IT,TEXT("CharacterPortrait"),64,10,60,88);Rect(IT,TEXT("CharacterPortraitFrame"),60,6,68,96);
    const TCHAR* TextNames[]={TEXT("CharacterNameText"),TEXT("CharacterClassText"),TEXT("CharacterLevelText"),TEXT("CharacterExperienceText")};
    const int Sizes[]={21,15,14,12};const int Ys[]={108,142,168,194};
    for(int I=0;I<4;++I){auto* Text=CastChecked<UTextBlock>(IT->FindWidget(TextNames[I]));FontSize(Text,Sizes[I]);Text->SetClipping(EWidgetClipping::ClipToBounds);Rect(IT,TextNames[I],4,Ys[I],180,I==0?32:24);}
    Rect(IT,TEXT("CharacterExperienceBar"),22,222,144,4);IT->FindWidget(TEXT("IdentityDivider"))->SetVisibility(ESlateVisibility::Collapsed);
    if(!Save(Identity))return false;
    auto* Right=CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ForgeInventory")));
    Place(Right,T->ConstructWidget<UUserWidget>(Identity->GeneratedClass.Get(),TEXT("ForgeHeroInfo")),28,30,188,238);
    T->FindWidget(TEXT("ForgeCharacterName"))->SetVisibility(ESlateVisibility::Collapsed);T->FindWidget(TEXT("ForgeCharacterLevel"))->SetVisibility(ESlateVisibility::Collapsed);
    Rect(T,TEXT("AttributesButton"),52,286,140,36);Rect(T,TEXT("ForgePrimaryAttributesScale"),28,350,188,244);
    auto* Frame=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("ForgeEquipmentFrame"));
    Frame->SetBrush(CastChecked<UImage>(T->FindWidget(TEXT("MasterworkComparisonFrame")))->GetBrush());Frame->SetVisibility(ESlateVisibility::HitTestInvisible);
    Place(Right,Frame,238,20,426,578)->SetZOrder(-1);
    TArray<UWidget*> Widgets;T->GetAllWidgets(Widgets);
    for(auto* W:Widgets)if(auto* Text=Cast<UTextBlock>(W))FontSize(Text,14);
    FontSize(CastChecked<UTextBlock>(T->FindWidget(TEXT("ForgeWorkbenchHeading"))),20);
    Rect(T,TEXT("MasterworkingButton"),144,90,180,36);Rect(T,TEXT("TemperingButton"),360,90,180,36);
    for(const TCHAR* P:{TEXT("Masterwork"),TEXT("Temper")})
    {
        const FString Prefix=P;
        FontSize(CastChecked<UTextBlock>(T->FindWidget(FName(*(Prefix+TEXT("ItemTitle"))))),18);
        auto* List=CastChecked<UScrollBox>(T->FindWidget(FName(*(Prefix+TEXT("AffixList")))));
        List->SetScrollBarVisibility(ESlateVisibility::Collapsed);List->SetConsumeMouseWheel(EConsumeMouseWheel::Never);List->SetAllowOverscroll(false);
        Rect(T,*(Prefix+TEXT("BeforeHeading")),324,299,92,25);Rect(T,*(Prefix+TEXT("AfterHeading")),462,299,110,25);
        Rect(T,Prefix==TEXT("Masterwork")?TEXT("UpgradeButton"):TEXT("TemperButton"),232,734,180,40);
        for(int I=0;I<4;++I)T->FindWidget(FName(*(Prefix+FString::Printf(TEXT("CostFrame%d"),I))))->SetVisibility(ESlateVisibility::Collapsed);
    }
    // Four fixed-height rows fit without scrolling; long labels retain their full tooltip.
    auto* RT=Row->WidgetTree.Get();TArray<UWidget*> Old;RT->GetAllWidgets(Old);
    TArray<UWidget*> Keep;for(const TCHAR* Name:{TEXT("AffixLabel"),TEXT("BeforeValue"),TEXT("ChangeMarker"),TEXT("AfterValue")}){auto* W=RT->FindWidget(Name);W->RemoveFromParent();Keep.Add(W);}
    for(auto* W:Old)if(!Keep.Contains(W))W->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    auto* Size=RT->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("CompactAffixRow"));Size->SetWidthOverride(512);Size->SetHeightOverride(48);RT->RootWidget=Size;
    auto* Canvas=RT->ConstructWidget<UCanvasPanel>();Size->AddChild(Canvas);
    const float Xs[]={0,258,350,396};const float Ws[]={246,88,40,116};
    for(int I=0;I<4;++I){auto* Text=CastChecked<UTextBlock>(Keep[I]);FontSize(Text,14);Text->SetAutoWrapText(false);Text->SetClipping(EWidgetClipping::ClipToBounds);Place(Canvas,Text,Xs[I],10,Ws[I],28);}
    Forge->ForEachSourceWidget([Forge](UWidget* W){if(!Forge->WidgetVariableNameToGuidMap.Contains(W->GetFName()))Forge->OnVariableAdded(W->GetFName());});
    Row->WidgetVariableNameToGuidMap.Empty();if(!Save(Row))return false;
    Widgets.Reset();Primary->WidgetTree->GetAllWidgets(Widgets);for(auto* W:Widgets)if(auto* Text=Cast<UTextBlock>(W))FontSize(Text,16);
    if(!Save(Primary))return false;
    auto* BT=Bag->WidgetTree.Get();auto* Footer=CastChecked<UImage>(BT->FindWidget(TEXT("InventoryFooterFrame")));
    Footer->SetBrushFromTexture(LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_tooltip")));
    auto Brush=Footer->GetBrush();Brush.DrawAs=ESlateBrushDrawType::Box;Brush.Margin=FMargin(.2f);Footer->SetBrush(Brush);Footer->SetColorAndOpacity(FLinearColor::White);
    Rect(BT,TEXT("InventoryFooterFrame"),0,302,650,42);
    Rect(BT,TEXT("InventoryGoldIcon"),20,311,24,24);Rect(BT,TEXT("GoldText"),54,312,240,24);
    Rect(BT,TEXT("InventoryCapacityLabel"),388,312,64,24);Rect(BT,TEXT("CapacityText"),454,312,174,24);
    for(const TCHAR* Name:{TEXT("GoldText"),TEXT("InventoryCapacityLabel"),TEXT("CapacityText")}){auto* Text=CastChecked<UTextBlock>(BT->FindWidget(Name));FontSize(Text,14);Text->SetClipping(EWidgetClipping::ClipToBounds);}
    if(!Save(Bag))return false;
    Forge->WidgetVariableNameToGuidMap.Empty();if(!Save(Forge))return false;
    return CompactForgePresentation();
}
