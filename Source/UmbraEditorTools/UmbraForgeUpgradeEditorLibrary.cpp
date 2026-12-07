#include "UmbraForgeUpgradeEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/ScaleBox.h"
#include "Components/ScaleBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/ScrollBox.h"
#include "Components/Button.h"
#include "UI/Items/UmbraTooltipKeyValueEntry.h"
#include "Items/UmbraItemGeneration.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "Engine/World.h"
namespace UmbraServiceUI { bool Save(UWidgetBlueprint*); UCanvasPanelSlot* Place(UCanvasPanel*,UWidget*,float,float,float,float); }

bool UUmbraForgeUpgradeEditorLibrary::Configure()
{
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_WeaponUpgrade"));
    if(!BP || !BP->WidgetTree)return false;
    BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
    auto* T=BP->WidgetTree.Get();auto* Rank=Cast<UTextBlock>(T->FindWidget(TEXT("UpgradeRankPreview")));
    auto* Cost=Cast<UCanvasPanel>(T->FindWidget(TEXT("MasterworkCostSlot0")));
    if(!Rank || !Cost)return false;
    Rank->SetVisibility(ESlateVisibility::HitTestInvisible);
    auto Font=Rank->GetFont();Font.Size=14;Rank->SetFont(Font);Rank->SetAutoWrapText(false);
    Rank->SetClipping(EWidgetClipping::ClipToBounds);
    auto* Slot=CastChecked<UCanvasPanelSlot>(Rank->Slot);Slot->SetPosition({42,226});Slot->SetSize({560,24});
    auto* Status=T->FindWidget(TEXT("MasterworkComparisonStatus"));
    auto* Panel=Status?Cast<UCanvasPanel>(Status->GetParent()):nullptr;
    if(!Panel)return false;
    auto* Tip=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Tooltip/WBP_TooltipKeyValueEntry"));
    auto* Affix=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Forge/WBP_ForgeAffixRow"));
    if(!Tip || !Affix)return false;
    Affix->GetPackage()->FullyLoad();ResetLoaders(Affix->GetPackage());
    const auto Style=[&](UTextBlock* Text,int32 Size)
    {
        auto F=CastChecked<UTextBlock>(Tip->WidgetTree->FindWidget(TEXT("LabelText")))->GetFont();F.Size=Size;
        Text->SetFont(F);Text->SetAutoWrapText(false);Text->SetClipping(EWidgetClipping::ClipToBounds);
    };
    const auto Rect=[](UWidget* W,float X,float Y,float Width,float Height)
    {auto* S=CastChecked<UCanvasPanelSlot>(W->Slot);S->SetPosition({X,Y});S->SetSize({Width,Height});};
    const TCHAR* Names[]={TEXT("MasterworkPrimaryDamage"),TEXT("MasterworkPrimaryArmor"),TEXT("MasterworkPrimaryResistance")};
    for(int32 I=0;I<3;++I)
    {
        const FString Prefix=Names[I];
        if(auto* Legacy=T->FindWidget(FName(*(Prefix+TEXT("Scale")))))Legacy->SetVisibility(ESlateVisibility::Collapsed);
        auto* Row=Cast<UCanvasPanel>(T->FindWidget(FName(*(Prefix+TEXT("Table")))));
        if(!Row){Row=T->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(),FName(*(Prefix+TEXT("Table"))));UmbraServiceUI::Place(Panel,Row,66,I==2?330:296,512,34);}
        for(int32 Column=0;Column<3;++Column)
        {
            const FString Name=Prefix+(Column==0?TEXT("Label"):Column==1?TEXT("Before"):TEXT("After"));
            auto* Text=Cast<UTextBlock>(T->FindWidget(FName(*Name)));
            if(!Text){Text=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*Name));UmbraServiceUI::Place(Row,Text,0,0,1,1);}
            Style(Text,17);Text->SetColorAndOpacity(Rank->GetColorAndOpacity());
            Text->SetJustification(Column?ETextJustify::Right:ETextJustify::Left);
            Rect(Text,Column==0?(I?30:0):Column==1?224:368,5,Column==0?(I?186:216):144,26);
        }
        if(I)
        {
            auto* Icon=Cast<UImage>(T->FindWidget(FName(*(Prefix+TEXT("Icon")))));
            if(!Icon){Icon=T->ConstructWidget<UImage>(UImage::StaticClass(),FName(*(Prefix+TEXT("Icon"))));UmbraServiceUI::Place(Row,Icon,0,6,22,22);}
            Icon->SetBrush(CastChecked<UImage>(Tip->WidgetTree->FindWidget(I==1?TEXT("ArmorValueIcon"):TEXT("MagicResistanceValueIcon")))->GetBrush());
        }
        Row->SetVisibility(ESlateVisibility::Collapsed);
    }
    auto* RT=Affix->WidgetTree.Get();CastChecked<USizeBox>(RT->RootWidget)->SetHeightOverride(36);
    const TCHAR* Columns[]={TEXT("AffixLabel"),TEXT("BeforeValue"),TEXT("AfterValue")};
    for(int32 I=0;I<3;++I){auto* Text=CastChecked<UTextBlock>(RT->FindWidget(Columns[I]));Style(Text,16);Text->SetJustification(I?ETextJustify::Right:ETextJustify::Left);Rect(Text,I==0?0:I==1?224:368,5,I?144:216,26);}
    RT->FindWidget(TEXT("ChangeMarker"))->SetVisibility(ESlateVisibility::Collapsed);
    if(!UmbraServiceUI::Save(Affix))return false;
    for(const TCHAR* P:{TEXT("Masterwork"),TEXT("Temper")})
    {
        const FString Prefix=P;
        Style(CastChecked<UTextBlock>(T->FindWidget(FName(*(Prefix+TEXT("ItemTitle"))))),20);
        Style(CastChecked<UTextBlock>(T->FindWidget(FName(*(Prefix+TEXT("CostHeading"))))),16);
        for(int32 I=0;I<2;++I){auto* Heading=CastChecked<UTextBlock>(T->FindWidget(FName(*(Prefix+(I?TEXT("AfterHeading"):TEXT("BeforeHeading"))))));Style(Heading,14);Heading->SetJustification(ETextJustify::Right);Rect(Heading,I?434:290,268,144,26);}
        auto* List=CastChecked<UScrollBox>(T->FindWidget(FName(*(Prefix+TEXT("AffixList")))));Rect(List,66,374,512,154);List->SetScrollBarVisibility(ESlateVisibility::Collapsed);List->SetAllowOverscroll(false);
        Rect(T->FindWidget(FName(*(Prefix+TEXT("ComparisonStatus")))),66,300,512,60);
        for(int32 I=0;I<4;++I)if(auto* Text=Cast<UTextBlock>(T->FindWidget(FName(*(Prefix+FString::Printf(TEXT("CostQuantity%d"),I))))))Style(Text,14);
    }
    for(const TCHAR* Name:{TEXT("MasterworkingButton"),TEXT("TemperingButton"),TEXT("UpgradeButton"),TEXT("TemperButton")})
        if(auto* Button=Cast<UButton>(T->FindWidget(Name)))if(auto* Text=Cast<UTextBlock>(Button->GetChildAt(0)))Style(Text,16);
    if(!T->FindWidget(TEXT("MasterworkMaterialIcon")))
    {
        auto* Icon=T->ConstructWidget<UImage>(UImage::StaticClass(),TEXT("MasterworkMaterialIcon"));
        UmbraServiceUI::Place(Cost,Icon,8,8,48,48)->SetZOrder(2);
        BP->OnVariableAdded(Icon->GetFName());
    }
    for(int32 I:{1,2})
    {
        if(auto* W=T->FindWidget(FName(*FString::Printf(TEXT("MasterworkCostSlot%d"),I))))W->SetVisibility(ESlateVisibility::Collapsed);
        if(auto* W=T->FindWidget(FName(*FString::Printf(TEXT("MasterworkCostQuantity%d"),I))))W->SetVisibility(ESlateVisibility::Collapsed);
    }
    return UmbraServiceUI::Save(BP);
}

FGuid UUmbraForgeUpgradeEditorLibrary::GrantFixture(UUmbraInventoryComponent* Inventory, UUmbraItemDefinition* Definition, int32 Quantity, int32 Upgrade)
{
    if(!Inventory || !Definition || !Inventory->GetWorld() || Inventory->GetWorld()->WorldType!=EWorldType::PIE)return {};
    FUmbraItemInstance Item;FString Error;FUmbraGenerationContext Context;Context.SourceLevel=1;
    const auto Id=FGuid::NewGuid();
    Item.Definition=Definition;Item.InstanceId=Id;
    const bool Created=Definition->GenerationProfile?UmbraItemGeneration::Generate(Inventory->GetOwner(),Definition,Context,12345,Id,Item,Error):Item.UpgradeLegacy();
    if(!Created)return {};
    Item.Quantity=Quantity;Item.UpgradeLevel=Upgrade;
    return Inventory->AddInstance(Item)==EUmbraInventoryResult::Success?Id:FGuid();
}
