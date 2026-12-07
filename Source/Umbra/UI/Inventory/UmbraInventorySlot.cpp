#include "UI/Inventory/UmbraInventorySlot.h"
#include "UI/UmbraTradeMenu.h"
#include "UI/Items/UmbraItemDragDropOperation.h"

#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "InputCoreTypes.h"
#include "Items/UmbraItemInstance.h"

void UUmbraInventorySlot::SetItemInstance(const FUmbraItemInstance& Instance)
{
	bFromInventorySnapshot = false;
	CurrentItem = FUmbraEquipmentItemDisplay::FromInstance(Instance);
	RefreshVisual();
	if (bHovered) OnTooltipHoverChanged.Broadcast(this, true);
}

void UUmbraInventorySlot::SetItemDefinition(UUmbraItemDefinition* Definition, FGuid InstanceId)
{
	bFromInventorySnapshot = false;
	CurrentItem = FUmbraEquipmentItemDisplay::FromDefinition(Definition, InstanceId);
	RefreshVisual();
	if (bHovered) OnTooltipHoverChanged.Broadcast(this, true);
}

void UUmbraInventorySlot::ClearItem()
{
	bFromInventorySnapshot = false;
	CurrentItem = FUmbraEquipmentItemDisplay();
	RefreshVisual();
	if (bHovered) OnTooltipHoverChanged.Broadcast(this, true);
}

void UUmbraInventorySlot::RequestSelection()
{
	OnSelectionRequested.Broadcast(this);
}

void UUmbraInventorySlot::RequestEquip()
{
	if (TradeMenu.IsValid()) { TradeMenu->ToggleCell(this); return; }
	if (HasItem()) OnEquipRequested.Broadcast(this);
}

FReply UUmbraInventorySlot::NativeOnMouseButtonDoubleClick(const FGeometry& Geometry, const FPointerEvent& Event)
{
	if (Event.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		RequestSelection();
		RequestEquip();
		return FReply::Handled();
	}
	return Super::NativeOnMouseButtonDoubleClick(Geometry, Event);
}

void UUmbraInventorySlot::SetSelected(bool bInSelected)
{
	bSelected = bInSelected;
	RefreshVisual();
}

void UUmbraInventorySlot::RefreshVisual()
{
	ItemVisual.CaptureDefaults(SlotBackground, RarityFrame);
	if (HighlightFrame) HighlightFrame->SetVisibility(ShouldHighlight()
		? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	BP_RefreshVisual(ShouldHighlight());
	ItemVisual.Apply(CurrentItem, ItemIcon, SlotBackground, RarityFrame);
	if (StackCountText)
	{
		StackCountText->SetText(CurrentItem.bShowQuantity ? FText::AsNumber(CurrentItem.Quantity) : FText::GetEmpty());
		StackCountText->SetVisibility(CurrentItem.bShowQuantity ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}
	if (EquippedMarker) EquippedMarker->SetVisibility(ESlateVisibility::Collapsed);
}

void UUmbraInventorySlot::NativePreConstruct()
{
	Super::NativePreConstruct();
	RefreshVisual();
}

void UUmbraInventorySlot::NativeConstruct()
{
	Super::NativeConstruct();
	bHovered = false;
	RefreshVisual();
	OnTooltipHoverChanged.Broadcast(this, false);
	SetToolTip(nullptr);
}

void UUmbraInventorySlot::NativeDestruct()
{
	bHovered = false;
	RefreshVisual();
	OnTooltipHoverChanged.Broadcast(this, false);
	SetToolTip(nullptr);
	Super::NativeDestruct();
}

void UUmbraInventorySlot::NativeOnMouseEnter(const FGeometry& Geometry, const FPointerEvent& Event)
{
	Super::NativeOnMouseEnter(Geometry, Event);
	bHovered = true;
	RefreshVisual();
	OnTooltipHoverChanged.Broadcast(this, true);
}

void UUmbraInventorySlot::NativeOnMouseLeave(const FPointerEvent& Event)
{
	Super::NativeOnMouseLeave(Event);
	bHovered = false;
	RefreshVisual();
	OnTooltipHoverChanged.Broadcast(this, false);
	SetToolTip(nullptr);
}

FReply UUmbraInventorySlot::NativeOnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event)
{
	if (Event.GetEffectingButton() == EKeys::LeftMouseButton)
	{
		RequestSelection();
		return HasItem() ? FReply::Handled().DetectDrag(TakeWidget(), EKeys::LeftMouseButton) : FReply::Handled();
	}
	return Super::NativeOnMouseButtonDown(Geometry, Event);
}

void UUmbraInventorySlot::NativeOnDragDetected(const FGeometry& Geometry, const FPointerEvent& Event, UDragDropOperation*& Operation)
{
 if (TradeMenu.IsValid()) { Operation = UUmbraTradeDragOperation::Begin(this); return; }
 Operation = UUmbraItemDragDropOperation::Begin(this);
}

bool UUmbraInventorySlot::NativeOnDrop(const FGeometry& Geometry, const FDragDropEvent& Event, UDragDropOperation* Operation)
{
 if (auto* Trade = Cast<UUmbraTradeDragOperation>(Operation)) return Trade->Drop(this);
 if (auto* Drag = Cast<UUmbraItemDragDropOperation>(Operation)) return Drag->DropOn(this);
 return Super::NativeOnDrop(Geometry, Event, Operation);
}
