#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Button.h"
#include "Components/ButtonSlot.h"
#include "Components/SizeBox.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Engine/Texture2D.h"

bool UUmbraSkillEditorLibrary::ConfigureStatAdjustmentUI()
{
 auto* Main=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry"));
 auto* Combat=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatStatEntry"));
 auto* Page=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatInfo"));
 auto* Plus=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/icons/gold/fg4_iconsGold_plus"));
 auto* Minus=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/icons/gold/fg4_iconsGold_minus"));
 if(!Main||!Combat||!Page||!Plus||!Minus)return false;
 auto* Existing=Cast<UButton>(Main->WidgetTree->FindWidget(TEXT("AllocateButton")));if(!Existing)return false;
 const auto Style=Existing->GetStyle();
 auto Font=CastChecked<UTextBlock>(Main->WidgetTree->FindWidget(TEXT("StatNameText")))->GetFont();
 const auto AddButton=[&](UWidgetTree* T,UHorizontalBox* Group,bool Add)
 {
  const FName SizeName=Add?TEXT("AllocateSize"):TEXT("DeallocateSize");
  auto* Size=Cast<USizeBox>(T->FindWidget(SizeName));
  if(!Size)
  {
   Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),SizeName);Size->SetWidthOverride(76);Size->SetHeightOverride(76);
   auto* B=T->ConstructWidget<UButton>(UButton::StaticClass(),Add?TEXT("AllocateButton"):TEXT("DeallocateButton"));B->SetStyle(Style);Size->AddChild(B);
   auto* IconSize=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),Add?TEXT("AllocateIconSize"):TEXT("DeallocateIconSize"));IconSize->SetWidthOverride(52);IconSize->SetHeightOverride(52);
   auto* Icon=T->ConstructWidget<UImage>(UImage::StaticClass(),Add?TEXT("AllocateIcon"):TEXT("DeallocateIcon"));Icon->SetBrushFromTexture(Add?Plus:Minus);Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
   IconSize->AddChild(Icon);B->AddChild(IconSize);
   auto* S=CastChecked<UButtonSlot>(IconSize->Slot);S->SetHorizontalAlignment(HAlign_Center);S->SetVerticalAlignment(VAlign_Center);S->SetPadding(FMargin(0));
  }
  Size->RemoveFromParent();auto* Slot=Group->AddChildToHorizontalBox(Size);Slot->SetVerticalAlignment(VAlign_Center);Slot->SetPadding(Add?FMargin(8,0,0,0):FMargin(0));
 };
 for(auto* BP:{Main,Combat})
 {
  auto* T=BP->WidgetTree.Get();
  if(!T->FindWidget(TEXT("AdjustmentControls")))
  {
   UWidget* Value=T->FindWidget(TEXT("StatValueText"));UHorizontalBox* Row=nullptr;
   for(auto* P=Value?Value->GetParent():nullptr;P;P=P->GetParent())if((Row=Cast<UHorizontalBox>(P)))break;
   if(!Row)return false;
   auto* Group=T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(),TEXT("AdjustmentControls"));
   AddButton(T,Group,false);AddButton(T,Group,true);
   auto* Slot=Row->AddChildToHorizontalBox(Group);Slot->SetVerticalAlignment(VAlign_Center);Slot->SetPadding(FMargin(12,0,16,0));
  }
  if(!SaveAuthoredWidget(BP))return false;
 }
 auto* T=Page->WidgetTree.Get();
 if(!T->FindWidget(TEXT("StatTestControls")))
 {
  auto* Rows=T->FindWidget(TEXT("AttackRows"));auto* Parent=Rows?Cast<UVerticalBox>(Rows->GetParent()):nullptr;if(!Parent)return false;
  auto* Bar=T->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(),TEXT("StatTestControls"));
  auto* Label=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("StatTestLabel"));Label->SetText(FText::FromString(TEXT("测试调整")));auto F=Font;F.Size=30;Label->SetFont(F);
  auto* LS=Bar->AddChildToHorizontalBox(Label);LS->SetVerticalAlignment(VAlign_Center);LS->SetPadding(FMargin(0,0,20,0));
  auto* Size=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("ResetStatTestsSize"));Size->SetWidthOverride(200);Size->SetHeightOverride(64);
  auto* Button=T->ConstructWidget<UButton>(UButton::StaticClass(),TEXT("ResetStatTestsButton"));Button->SetStyle(Style);Size->AddChild(Button);
  auto* Text=T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("ResetStatTestsText"));F.Size=28;Text->SetFont(F);Text->SetText(FText::FromString(TEXT("重置测试")));Text->SetVisibility(ESlateVisibility::HitTestInvisible);Button->AddChild(Text);
  auto* BS=CastChecked<UButtonSlot>(Text->Slot);BS->SetHorizontalAlignment(HAlign_Center);BS->SetVerticalAlignment(VAlign_Center);BS->SetPadding(FMargin(0));
  Bar->AddChildToHorizontalBox(Size)->SetVerticalAlignment(VAlign_Center);
  auto* Slot=CastChecked<UVerticalBoxSlot>(Parent->InsertChildAt(0,Bar));Slot->SetHorizontalAlignment(HAlign_Right);Slot->SetPadding(FMargin(20,12,20,16));
 }
 return SaveAuthoredWidget(Page);
}
