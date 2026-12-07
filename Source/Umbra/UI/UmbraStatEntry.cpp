#include "UI/UmbraStatEntry.h"
#include "UI/UmbraStatTooltip.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Engine/Texture2D.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "Components/Button.h"

void UUmbraStatEntry::NativePreConstruct()
{
	Super::NativePreConstruct();
	RefreshDisplay();
}

void UUmbraStatEntry::NativeConstruct()
{
	Super::NativeConstruct();
	if (AllocateButton) AllocateButton->OnClicked.AddUniqueDynamic(this, &ThisClass::AllocatePoint);
	if (DeallocateButton) DeallocateButton->OnClicked.AddUniqueDynamic(this, &ThisClass::DeallocatePoint);
	if (Stat >= EUmbraCharacterStat::Strength && Stat <= EUmbraCharacterStat::Faith) SetVisibility(ESlateVisibility::Visible);
	if (TooltipClass && GetOwningPlayer())
	{
		if (!IsValid(StatTooltip) || StatTooltip->GetClass() != TooltipClass.Get())
		{
			StatTooltip = CreateWidget<UUmbraStatTooltip>(GetOwningPlayer(), TooltipClass);
		}
		if (IsValid(StatTooltip))
		{
			StatTooltip->SetContent(StatName, Description);
			SetToolTip(StatTooltip);
		}
	}
}

void UUmbraStatEntry::NativeDestruct()
{
	if (AllocateButton) AllocateButton->OnClicked.RemoveDynamic(this, &ThisClass::AllocatePoint);
	if (DeallocateButton) DeallocateButton->OnClicked.RemoveDynamic(this, &ThisClass::DeallocatePoint);
	SetToolTip(nullptr);
	StatTooltip = nullptr;
	Super::NativeDestruct();
}

void UUmbraStatEntry::AllocatePoint()
{ ChangePoints(1); }
void UUmbraStatEntry::DeallocatePoint()
{ ChangePoints(-1); }
void UUmbraStatEntry::ChangePoints(int32 Direction)
{
 if (Stat < EUmbraCharacterStat::Strength || Stat > EUmbraCharacterStat::Faith) return;
 if (auto* State = GetOwningPlayerState<AUmbraPlayerState>())
 {
  const auto Attribute=EUmbraPrimaryAttribute(int32(Stat)-int32(EUmbraCharacterStat::Strength));
  if(Direction>0)State->GetProgressionComponent()->AllocatePrimary(Attribute,1);
  else State->GetProgressionComponent()->RefundPrimary(Attribute,1);
 }
}

void UUmbraStatEntry::RefreshAdjustmentButtons()
{
 const bool Primary=Stat>=EUmbraCharacterStat::Strength&&Stat<=EUmbraCharacterStat::Faith;
 const auto* State=GetOwningPlayerState<AUmbraPlayerState>();
 const auto* P=State?State->GetProgressionComponent():nullptr;
 const int32 Index=int32(Stat)-int32(EUmbraCharacterStat::Strength);
 if(AdjustmentControls)AdjustmentControls->SetVisibility(Primary?ESlateVisibility::SelfHitTestInvisible:ESlateVisibility::Collapsed);
 if(AllocateButton){AllocateButton->SetVisibility(Primary?ESlateVisibility::Visible:ESlateVisibility::Collapsed);AllocateButton->SetIsEnabled(Primary&&P&&P->PrimaryPoints>0);}
 if(DeallocateButton){DeallocateButton->SetVisibility(Primary?ESlateVisibility::Visible:ESlateVisibility::Collapsed);DeallocateButton->SetIsEnabled(Primary&&P&&P->AllocatedPrimaries.IsValidIndex(Index)&&P->AllocatedPrimaries[Index]>0);}
}

void UUmbraStatEntry::NativeOnMouseEnter(const FGeometry& Geometry, const FPointerEvent& Event)
{
	RefreshDisplay();
	Super::NativeOnMouseEnter(Geometry, Event);
}

void UUmbraStatEntry::SetDisplayValue(const FText& Value)
{
	DisplayValue = Value;
	RefreshDisplay();
}

void UUmbraStatEntry::SetStatDisplay(UTexture2D* Icon, const FText& DisplayName, const FText& Value)
{
	DisplayIcon = Icon;
	bHasDisplayIcon = true;
	StatName = DisplayName;
	SetDisplayValue(Value);
}

void UUmbraStatEntry::RefreshDisplay()
{
	// Legacy HUD entries keep their Designer brushes unless the parent supplies an icon.
	if (StatIcon && bHasDisplayIcon)
	{
		StatIcon->SetBrushFromTexture(DisplayIcon);
		StatIcon->SetVisibility(DisplayIcon ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
	}
	if (StatNameText) StatNameText->SetText(StatName);
	const FText Value = DisplayValue.IsEmpty() ? FText::FromString(TEXT("—")) : DisplayValue;
	if (StatValueText) StatValueText->SetText(Value);
	RefreshAdjustmentButtons();
	if (StatTooltip) StatTooltip->SetContent(StatName, Description);
	if (Stat >= EUmbraCharacterStat::Strength && Stat <= EUmbraCharacterStat::Faith)
		if (const auto* State = GetOwningPlayerState<AUmbraPlayerState>())
		{
			const int32 Points = State->GetProgressionComponent()->PrimaryPoints;
			if (AllocateButton) AllocateButton->SetIsEnabled(Points > 0);
			if (StatTooltip) StatTooltip->SetContent(StatName, FText::Format(NSLOCTEXT("Progression", "AllocateHint", "{0}\n剩余主属性点：{1}。点击加号分配 1 点。"), Description, FText::AsNumber(Points)));
		}
	BP_ApplyValue(Value);
}
