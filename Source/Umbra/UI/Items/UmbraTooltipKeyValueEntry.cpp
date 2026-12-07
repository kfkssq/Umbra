#include "UI/Items/UmbraTooltipKeyValueEntry.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Umbra.h"

void UUmbraTooltipKeyValueEntry::SetEntry(const FText& InLabel, const FText& InValue)
{
	Label = InLabel;
	Value = InValue;
	ValueIconAttribute = NAME_None;
	RefreshDisplay();
	BP_EntryChanged(Label, Value);
}

void UUmbraTooltipKeyValueEntry::SetValueIcon(FName AttributeId)
{
	ValueIconAttribute = AttributeId;
	RefreshDisplay();
}

void UUmbraTooltipKeyValueEntry::SetVisibility(ESlateVisibility InVisibility)
{
	Super::SetVisibility(InVisibility == ESlateVisibility::Hidden || InVisibility == ESlateVisibility::Collapsed
		? InVisibility : ESlateVisibility::HitTestInvisible);
}

void UUmbraTooltipKeyValueEntry::RefreshDisplay()
{
	SetIsFocusable(false);
	SetVisibility(ESlateVisibility::HitTestInvisible);
	if (LabelText) { LabelText->SetText(Label); LabelText->SetAutoWrapText(false); }
	if (ValueText) { ValueText->SetText(Value); ValueText->SetAutoWrapText(false); }
	if (ArmorValueIcon) ArmorValueIcon->SetVisibility(ValueIconAttribute == TEXT("Armor")
		? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	if (MagicResistanceValueIcon) MagicResistanceValueIcon->SetVisibility(ValueIconAttribute == TEXT("MagicResistance")
		? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
}

void UUmbraTooltipKeyValueEntry::NativePreConstruct() { Super::NativePreConstruct(); RefreshDisplay(); }
void UUmbraTooltipKeyValueEntry::NativeConstruct()
{
	Super::NativeConstruct();
	if (!LabelText) UE_LOG(LogUmbra, Warning, TEXT("Tooltip key/value entry %s requires LabelText (TextBlock)."), *GetName());
	if (!ValueText) UE_LOG(LogUmbra, Warning, TEXT("Tooltip key/value entry %s requires ValueText (TextBlock)."), *GetName());
	RefreshDisplay();
}
void UUmbraTooltipKeyValueEntry::NativeDestruct()
{
	Super::NativeDestruct();
	Label = FText::GetEmpty();
	Value = FText::GetEmpty();
	ValueIconAttribute = NAME_None;
	RefreshDisplay();
}
