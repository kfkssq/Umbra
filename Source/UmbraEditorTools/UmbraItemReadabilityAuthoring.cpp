#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/TextBlock.h"
#include "Components/SizeBox.h"
#include "Components/OverlaySlot.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/Border.h"
#include "Components/BorderSlot.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/ScaleBox.h"
#include "Components/ScaleBoxSlot.h"
#include "Components/Overlay.h"
#include "Components/Image.h"
#include "Components/HorizontalBox.h"
#include "Engine/Texture2D.h"
#include "Inventory/UmbraInventoryComponent.h"
bool UUmbraSkillEditorLibrary::AddItemReadabilityFixture(UUmbraInventoryComponent* Inventory, UUmbraItemDefinition* Definition, int32 Quantity)
{
 if(!Inventory || !Inventory->GetWorld() || Inventory->GetWorld()->WorldType != EWorldType::PIE)return false;
 FUmbraItemInstance Instance;
 if(!Definition || Definition->GenerationProfile)return false;
 Instance.Definition=Definition;Instance.InstanceId=FGuid::NewGuid();
 if(!Instance.UpgradeLegacy())return false;
 Instance.Quantity=Quantity;
 return Inventory->AddInstance(Instance)==EUmbraInventoryResult::Success;
}
namespace UmbraServiceUI { bool Save(UWidgetBlueprint* BP); }
bool UUmbraSkillEditorLibrary::ConfigureArmorTooltipIcons()
{
 auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Tooltip/WBP_TooltipKeyValueEntry"));
 auto* Armor=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/Icons/8statsicons/breastplate"));
 auto* Magic=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/Icons/8statsicons/magic-shield"));
 if(!BP || !Armor || !Magic)return false;
 auto* T=BP->WidgetTree.Get();auto* Value=Cast<UTextBlock>(T->FindWidget(TEXT("ValueText")));
 auto* Row=Value?Cast<UHorizontalBox>(Value->GetParent()):nullptr;
 if(!Row)return false;
 BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
 // Re-add the value last so both optional symbols sit immediately before the number.
 const auto OldPadding=CastChecked<UHorizontalBoxSlot>(Value->Slot)->GetPadding();
 Value->RemoveFromParent();
 const TCHAR* Names[]={TEXT("ArmorValueIcon"),TEXT("MagicResistanceValueIcon")};
 UTexture2D* Textures[]={Armor,Magic};
 for(int32 I=0;I<2;++I)
 {
  auto* Icon=Cast<UImage>(T->FindWidget(Names[I]));
  if(!Icon)Icon=T->ConstructWidget<UImage>(UImage::StaticClass(),Names[I]);
  Icon->RemoveFromParent();Icon->SetBrushFromTexture(Textures[I]);Icon->SetDesiredSizeOverride(FVector2D(36,36));
  Icon->SetVisibility(ESlateVisibility::Collapsed);
  auto* Slot=Row->AddChildToHorizontalBox(Icon);Slot->SetSize(FSlateChildSize(ESlateSizeRule::Automatic));
  Slot->SetVerticalAlignment(VAlign_Center);Slot->SetPadding(FMargin(14,0,0,0));
 }
 auto* Slot=Row->AddChildToHorizontalBox(Value);Slot->SetSize(FSlateChildSize(ESlateSizeRule::Automatic));
 Slot->SetVerticalAlignment(VAlign_Center);Slot->SetPadding(OldPadding);
 return UmbraServiceUI::Save(BP);
}
bool UUmbraSkillEditorLibrary::RefineItemReadabilityUI()
{
 auto* Tip=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Tooltip/WBP_ItemTooltip"));
 if(!Tip)return false;
 auto Font=CastChecked<UTextBlock>(Tip->WidgetTree->FindWidget(TEXT("ItemName")))->GetFont();
 for(const TCHAR* Path:{TEXT("/Game/UI/CharacterMenu/InventoryMenu/WBP_InventorySlot"),TEXT("/Game/UI/Shop/WBP_TradeItemSlot"),TEXT("/Game/UI/Forge/WBP_ForgeInventorySlot")})
 {
  auto* BP=LoadObject<UWidgetBlueprint>(nullptr,Path);if(!BP)return false;
  BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
  auto* Count=CastChecked<UTextBlock>(BP->WidgetTree->FindWidget(TEXT("StackCountText")));
  const float Width=CastChecked<USizeBox>(BP->WidgetTree->FindWidget(TEXT("SizeBox_Root")))->GetWidthOverride();
  auto F=Font;F.Size=Width>=100?38:18;F.OutlineSettings.OutlineSize=Width>=100?3:2;F.OutlineSettings.OutlineColor=FLinearColor::Black;F.SkewAmount=0;
  Count->SetFont(F);Count->SetColorAndOpacity(FSlateColor(FLinearColor(1,.96,.85)));Count->SetShadowColorAndOpacity(FLinearColor::Black);Count->SetShadowOffset(FVector2D(1,1));
  Count->SetJustification(ETextJustify::Right);
  if(!BP->WidgetTree->FindWidget(TEXT("StackCountFit")))
  {
   auto* Overlay=CastChecked<UOverlay>(Count->GetParent());Count->RemoveFromParent();
   auto* Size=BP->WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("StackCountFit"));Size->SetWidthOverride(Width*.82f);Size->SetHeightOverride(Width*.42f);
   auto* Slot=Overlay->AddChildToOverlay(Size);Slot->SetHorizontalAlignment(HAlign_Right);Slot->SetVerticalAlignment(VAlign_Bottom);Slot->SetPadding(FMargin(Width*.09f,Width*.06f));
   auto* Fit=BP->WidgetTree->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("StackCountScale"));Fit->SetStretch(EStretch::ScaleToFit);Fit->SetStretchDirection(EStretchDirection::DownOnly);Size->AddChild(Fit);
   auto* TextSlot=CastChecked<UScaleBoxSlot>(Fit->AddChild(Count));TextSlot->SetHorizontalAlignment(HAlign_Right);TextSlot->SetVerticalAlignment(VAlign_Bottom);
  }
  if(auto* CountFit=Cast<USizeBox>(BP->WidgetTree->FindWidget(TEXT("StackCountFit"))))CountFit->SetHeightOverride(Width*.42f);
  if(!UmbraServiceUI::Save(BP))return false;
 }
 Tip->GetPackage()->FullyLoad();ResetLoaders(Tip->GetPackage());auto* T=Tip->WidgetTree.Get();
 auto* Main=CastChecked<USizeBox>(T->FindWidget(TEXT("MainSizeBox")));Main->ClearHeightOverride();Main->SetWidthOverride(650);
 CastChecked<USizeBox>(T->FindWidget(TEXT("SizeBox_0")))->SetWidthOverride(520);
 // Fixed authoring scale reports its scaled desired height, unlike ScaleToFit's unscaled prepass.
 auto* TooltipScale=CastChecked<UScaleBox>(T->FindWidget(TEXT("ScaleBox_0")));
 TooltipScale->SetStretch(EStretch::UserSpecified);TooltipScale->SetUserSpecifiedScale(.8f);
 auto* Title=CastChecked<USizeBox>(T->FindWidget(TEXT("SizeBox_1")));Title->ClearWidthOverride();Title->ClearHeightOverride();Title->SetMinDesiredHeight(80);
 CastChecked<UVerticalBoxSlot>(T->FindWidget(TEXT("VerticalBox_1"))->Slot)->SetSize(FSlateChildSize(ESlateSizeRule::Automatic));
 CastChecked<UBorder>(T->FindWidget(TEXT("Border_1")))->SetClipping(EWidgetClipping::ClipToBounds);
 CastChecked<UBorder>(T->FindWidget(TEXT("Border_1")))->SetHorizontalAlignment(HAlign_Fill);
 CastChecked<UBorderSlot>(T->FindWidget(TEXT("VerticalBox_0"))->Slot)->SetHorizontalAlignment(HAlign_Fill);
 T->ForEachWidget([](UWidget* W){if(auto* Text=Cast<UTextBlock>(W)){Text->SetAutoWrapText(false);Text->SetWrapTextAt(0);Text->SetWrappingPolicy(ETextWrappingPolicy::AllowPerCharacterWrapping);Text->SetClipping(EWidgetClipping::ClipToBounds);}});
 auto* Name=CastChecked<UTextBlock>(T->FindWidget(TEXT("ItemName")));Name->SetAutoWrapText(true);Name->SetWrapTextAt(584);CastChecked<UOverlaySlot>(Name->Slot)->SetPadding(FMargin(18,10));
 // 650-wide panel minus 15 border padding and 20 body padding on each side.
 for(const TCHAR* N:{TEXT("FlavorTextBlock"),TEXT("ScalingNote"),TEXT("PenaltyText")})if(auto* Text=Cast<UTextBlock>(T->FindWidget(N))){Text->SetAutoWrapText(true);Text->SetWrapTextAt(580);auto F=Text->GetFont();F.SkewAmount=0;Text->SetFont(F);}
 CastChecked<UTextBlock>(T->FindWidget(TEXT("ItemValueText")))->SetToolTipText(FText::FromString(TEXT("价值（金币；金币堆显示总数量）")));
 CastChecked<UTextBlock>(T->FindWidget(TEXT("ItemValueText")))->SetAutoWrapText(false);
 if(!UmbraServiceUI::Save(Tip))return false;
 for(const TCHAR* Path:{TEXT("/Game/UI/Tooltip/WBP_TooltipStatEntry"),TEXT("/Game/UI/Tooltip/WBP_TooltipDamageEntry"),TEXT("/Game/UI/Tooltip/WBP_TooltipKeyValueEntry"),TEXT("/Game/UI/Tooltip/WBP_TooltipAffixEntry"),TEXT("/Game/UI/Tooltip/WBP_TooltipScalingEntry")})
 {
  auto* BP=LoadObject<UWidgetBlueprint>(nullptr,Path);if(!BP)return false;BP->GetPackage()->FullyLoad();ResetLoaders(BP->GetPackage());
  BP->WidgetTree->ForEachWidget([](UWidget* W){if(auto* Text=Cast<UTextBlock>(W)){Text->SetAutoWrapText(false);Text->SetWrapTextAt(0);Text->SetWrappingPolicy(ETextWrappingPolicy::AllowPerCharacterWrapping);Text->SetClipping(EWidgetClipping::ClipToBounds);}});
  BP->WidgetTree->ForEachWidget([](UWidget* W)
  {
   if(auto* Size=Cast<USizeBox>(W)){Size->ClearWidthOverride();Size->ClearHeightOverride();}
   if(auto* Text=Cast<UTextBlock>(W))if(auto* Slot=Cast<UHorizontalBoxSlot>(Text->Slot))
   {
    const bool bValue=Text->GetFName()==TEXT("AffixValue")||Text->GetFName()==TEXT("AffixRange")||Text->GetFName()==TEXT("ValueText")||Text->GetFName()==TEXT("GradeText");
    Slot->SetSize(FSlateChildSize(bValue?ESlateSizeRule::Automatic:ESlateSizeRule::Fill));
    if(bValue)Slot->SetPadding(FMargin(14,0,0,0));
   }
  });
  if(!UmbraServiceUI::Save(BP))return false;
 }
 return true;
}


