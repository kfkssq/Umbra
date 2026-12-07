#include "UI/Inventory/UmbraInventoryMenu.h"
#include "UmbraPlayerController.h"
#include "Audio/UmbraAudioFunctionLibrary.h"

#include "Components/TextBlock.h"
#include "Components/Button.h"
#include "Components/UniformGridPanel.h"
#include "Components/UniformGridSlot.h"
#include "UI/Inventory/UmbraInventorySlot.h"
#include "Umbra.h"
#include "Player/UmbraPlayerState.h"
#include "GameFramework/PlayerController.h"
#include "Items/UmbraItemDefinition.h"
#include "UI/Items/UmbraTransferFeedback.h"
#include "UI/Items/UmbraItemTooltip.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Async/Async.h"
#include "Blueprint/WidgetLayoutLibrary.h"

void UUmbraInventoryMenu::NativePreConstruct()
{
	Super::NativePreConstruct();
	RefreshCapacityText();
}

void UUmbraInventoryMenu::NativeConstruct()
{
	Super::NativeConstruct();
	const FName Names[] = {TEXT("FilterAll"),TEXT("FilterArmor"),TEXT("FilterWeapons"),TEXT("FilterAccessories"),TEXT("FilterMaterials"),TEXT("FilterOther"),TEXT("SortByValueButton"),TEXT("SortByTypeButton")};
	const FName Functions[] = {GET_FUNCTION_NAME_CHECKED(ThisClass, FilterAll),GET_FUNCTION_NAME_CHECKED(ThisClass, FilterArmor),GET_FUNCTION_NAME_CHECKED(ThisClass, FilterWeapons),GET_FUNCTION_NAME_CHECKED(ThisClass, FilterAccessories),GET_FUNCTION_NAME_CHECKED(ThisClass, FilterMaterials),GET_FUNCTION_NAME_CHECKED(ThisClass, FilterOther),GET_FUNCTION_NAME_CHECKED(ThisClass, SortByValue),GET_FUNCTION_NAME_CHECKED(ThisClass, SortByType)};
	for (int32 I=0;I<8;++I) if (auto* B=Cast<UButton>(GetWidgetFromName(Names[I])))
	{ FScriptDelegate D; D.BindUFunction(this,Functions[I]); B->OnClicked.AddUnique(D); }
	OnVisibilityChanged.AddUniqueDynamic(this, &ThisClass::HandleTooltipVisibility);
	if (!TooltipASCLifecycleHandle.IsValid()) TooltipASCLifecycleHandle = UUmbraAbilitySystemComponent::OnLifecycleChanged.AddUObject(this, &ThisClass::OnTooltipASCLifecycle);
	bObserving = true;
	if (APlayerController* PC = GetOwningPlayer()) PC->OnPossessedPawnChanged.AddUniqueDynamic(this, &ThisClass::HandlePawnChanged);
	if (!LifecycleHandle.IsValid()) LifecycleHandle = UUmbraInventoryComponent::OnLifecycleChanged.AddUObject(this, &ThisClass::OnInventoryLifecycle);
	if (bBindInventoryData) BindInventory(); else InitializeSlots();
}

void UUmbraInventoryMenu::NativeDestruct()
{
	for (const TCHAR* N : {TEXT("FilterAll"),TEXT("FilterArmor"),TEXT("FilterWeapons"),TEXT("FilterAccessories"),TEXT("FilterMaterials"),TEXT("FilterOther"),TEXT("SortByValueButton"),TEXT("SortByTypeButton")})
		if (auto* B=Cast<UButton>(GetWidgetFromName(N))) B->OnClicked.RemoveAll(this);
	bObserving = false;
	if (APlayerController* PC = GetOwningPlayer()) PC->OnPossessedPawnChanged.RemoveDynamic(this, &ThisClass::HandlePawnChanged);
	UUmbraInventoryComponent::OnLifecycleChanged.Remove(LifecycleHandle);
	LifecycleHandle.Reset();
	UnbindInventory();
	if (bBindInventoryData) RefreshInventory();
	UnbindSlots();
	// Retain cells and selection for the same UObject's next Construct.
	ClearHoveredTooltip();
	if (CachedTooltip && CachedTooltip->IsInViewport()) CachedTooltip->RemoveFromParent();
	CachedTooltip = nullptr;
	OnVisibilityChanged.RemoveDynamic(this, &ThisClass::HandleTooltipVisibility);
	UnbindTooltipContext();
	UUmbraAbilitySystemComponent::OnLifecycleChanged.Remove(TooltipASCLifecycleHandle);
	TooltipASCLifecycleHandle.Reset();
	Super::NativeDestruct();
}

void UUmbraInventoryMenu::RefreshCapacityText()
{
	if (GoldText)
	{
		int64 Gold = 0;
		if (bInventoryDataReady) for (const auto& Entry : ViewSnapshot.Items)
			if (Entry.Definition && Entry.Definition->DefinitionId == TEXT("Currency.Gold")) Gold += Entry.GetInstance().Quantity;
		GoldText->SetText(bInventoryDataReady ? FText::AsNumber(Gold)
			: !bBindInventoryData ? FText::AsNumber(PreviewGold) : FText::FromString(TEXT("—")));
	}
	if (!CapacityText) return;
	if (!IsDesignTime() && bBindInventoryData && !bInventoryDataReady)
	{
		CapacityText->SetText(NSLOCTEXT("UmbraInventory", "Unavailable", "—/—"));
		return;
	}
	CapacityText->SetText(FText::Format(NSLOCTEXT("UmbraInventory", "Capacity", "{0}/{1}"),
		FText::AsNumber(bInventoryDataReady ? ViewSnapshot.Items.Num() : 0), FText::AsNumber(GetInventoryCapacity())));
}

int32 UUmbraInventoryMenu::GetInventoryCapacity() const
{
	if (bExternalSnapshot) return bInventoryDataReady ? ViewSnapshot.Capacity : 0;
	return !IsDesignTime() && bBindInventoryData ? (bInventoryDataReady ? ViewSnapshot.Capacity : 0) : FMath::Max(0, InventoryCapacity);
}

void UUmbraInventoryMenu::NotifyPlayerContextChanged()
{
	if (bObserving && bBindInventoryData) { BindInventory(); BindTooltipContext(); RefreshHoveredTooltip(); }
}

void UUmbraInventoryMenu::HandlePawnChanged(APawn*, APawn*) { NotifyPlayerContextChanged(); }

void UUmbraInventoryMenu::OnInventoryLifecycle(UUmbraInventoryComponent* Component)
{
	if (Component && (Component == BoundInventory.Get() || Component->GetOwner() == GetOwningPlayerState<AUmbraPlayerState>())) NotifyPlayerContextChanged();
}

void UUmbraInventoryMenu::BindInventory()
{
	auto* PS = GetOwningPlayerState<AUmbraPlayerState>();
	auto* Component = PS ? PS->FindComponentByClass<UUmbraInventoryComponent>() : nullptr;
	if (Component && !Component->IsRegistered()) Component = nullptr;
	if (BoundInventory.Get() != Component)
	{
		if (SelectionInventory.Get() != Component) SelectedInstanceId.Invalidate();
		SelectionInventory = Component;
		UnbindInventory();
		BoundInventory = Component;
		if (Component) Component->OnInventoryChanged.AddUniqueDynamic(this, &ThisClass::HandleInventoryChanged);
	}
	RefreshInventory();
}

void UUmbraInventoryMenu::UnbindInventory()
{
	ClearHoveredTooltip();
	UnbindTooltipContext();
	if (BoundInventory.IsValid()) BoundInventory->OnInventoryChanged.RemoveDynamic(this, &ThisClass::HandleInventoryChanged);
	BoundInventory.Reset();
}

void UUmbraInventoryMenu::HandleInventoryChanged(const FUmbraInventorySnapshot&) { NotifyPlayerContextChanged(); }

EUmbraInventoryViewState UUmbraInventoryMenu::ValidateSnapshot(const FUmbraInventorySnapshot& Snapshot)
{
	if (!Snapshot.bReady) return EUmbraInventoryViewState::NotReady;
	if (Snapshot.Capacity < 0 || Snapshot.Capacity > 512) return EUmbraInventoryViewState::InvalidSnapshot;
	TSet<int32> Indices;
	TSet<FGuid> Identities;
	for (const auto& Item : Snapshot.Items)
	{
		if (!IsValid(Item.Definition) || !Item.InstanceId.IsValid() || Item.SlotIndex < 0
			|| Item.SlotIndex >= Snapshot.Capacity || Indices.Contains(Item.SlotIndex) || Identities.Contains(Item.InstanceId))
			return EUmbraInventoryViewState::InvalidSnapshot;
		Indices.Add(Item.SlotIndex); Identities.Add(Item.InstanceId);
	}
	return EUmbraInventoryViewState::Ready;
}

void UUmbraInventoryMenu::RefreshInventory()
{
	if (bRefreshing || bApplyingCategoryFilter || bExternalSnapshot) return;
	TGuardValue<bool> Guard(bRefreshing, true);
	ViewSnapshot = bObserving && BoundInventory.IsValid() ? BoundInventory->GetSnapshot() : FUmbraInventorySnapshot();
	InventoryViewState = ValidateSnapshot(ViewSnapshot);
	bInventoryDataReady = InventoryViewState == EUmbraInventoryViewState::Ready;
	// Keep only identity while detached, never stale presentation. A fresh snapshot validates it on reopen.
	if (bObserving && (!bInventoryDataReady || !ViewSnapshot.Items.ContainsByPredicate(
		[this](const auto& Item) { return Item.InstanceId == SelectedInstanceId; }))) SelectedInstanceId.Invalidate();
	InitializeSlots();
	SelectedSlot = nullptr;
	for (UUmbraInventorySlot* Cell : Slots)
	{
		const auto* Entry = bInventoryDataReady ? ViewSnapshot.Items.FindByPredicate([Cell](const auto& Item) { return Item.SlotIndex == Cell->GetSlotIndex(); }) : nullptr;
		if (Entry) Cell->SetItemInstance(Entry->GetInstance()); else Cell->ClearItem();
		Cell->bFromInventorySnapshot = Entry != nullptr;
		const bool bSelect = Entry && Entry->InstanceId == SelectedInstanceId;
		Cell->SetSelected(bSelect);
		if (bSelect) SelectedSlot = Cell;
	}
	BindTooltipContext();
	ApplyCategoryFilter();
	RefreshHoveredTooltip();
	BP_InventoryDataChanged(bInventoryDataReady);
}

void UUmbraInventoryMenu::SortByValue() { SortMode = 1; ApplyCategoryFilter(); }
void UUmbraInventoryMenu::SortByType() { SortMode = 2; ApplyCategoryFilter(); }

void UUmbraInventoryMenu::FilterAll() { SetCategoryFilter(EUmbraItemCategory::Unknown); }
void UUmbraInventoryMenu::FilterArmor() { SetCategoryFilter(EUmbraItemCategory::Armor); }
void UUmbraInventoryMenu::FilterWeapons() { SetCategoryFilter(EUmbraItemCategory::Weapon); }
void UUmbraInventoryMenu::FilterAccessories() { SetCategoryFilter(EUmbraItemCategory::Accessory); }
void UUmbraInventoryMenu::FilterMaterials() { SetCategoryFilter(EUmbraItemCategory::Material); }
void UUmbraInventoryMenu::FilterOther() { SetCategoryFilter(EUmbraItemCategory::Misc); }
void UUmbraInventoryMenu::SetCategoryFilter(EUmbraItemCategory Category)
{
	CategoryFilter = Category;
	ClearHoveredTooltip();
	ApplyCategoryFilter();
}
void UUmbraInventoryMenu::ApplyCategoryFilter()
{
	// Refreshing cell visuals can synchronously invoke UMG/Blueprint callbacks.
	if (bApplyingCategoryFilter) return;
	TGuardValue<bool> FilterGuard(bApplyingCategoryFilter, true);
	ClearHoveredTooltip();
	TArray<UUmbraInventorySlot*> Ordered;
	for (UUmbraInventorySlot* Cell : Slots)
	{
		if (bBindInventoryData || bExternalSnapshot)
		{
			const auto* Entry = ViewSnapshot.Items.FindByPredicate([Cell](const auto& I) { return I.SlotIndex == Cell->GetSlotIndex(); });
			if (Entry && bInventoryDataReady) Cell->SetItemInstance(Entry->GetInstance()); else Cell->ClearItem();
			Cell->bFromInventorySnapshot = Entry && bInventoryDataReady;
		}
		else if (auto* Saved = FilteredPreviewItems.Find(Cell->GetSlotIndex()))
		{
			Cell->CurrentItem = *Saved; Cell->RefreshVisual();
		}
		const bool bMatch = !Cell->HasItem() || CategoryFilter == EUmbraItemCategory::Unknown || Cell->CurrentItem.Category == CategoryFilter;
		if (!bMatch)
		{
			if (!bBindInventoryData) FilteredPreviewItems.Add(Cell->GetSlotIndex(), Cell->CurrentItem);
			Cell->ClearItem();
			if (Cell == SelectedSlot) { Cell->SetSelected(false); SelectedSlot = nullptr; SelectedInstanceId.Invalidate(); }
		}
		else FilteredPreviewItems.Remove(Cell->GetSlotIndex());
		// Filtered occupied cells are placeholders, never free transfer destinations.
		Cell->SetIsEnabled(bMatch);
		Cell->SetVisibility(ESlateVisibility::Visible);
		Ordered.Add(Cell);
	}
	const auto TypeOrder = [](EUmbraItemCategory Type)
	{
		switch (Type) {
		case EUmbraItemCategory::Armor: return 0;
		case EUmbraItemCategory::Weapon: return 1;
		case EUmbraItemCategory::Accessory: return 2;
		case EUmbraItemCategory::Material: return 3;
		default: return 4;
		}
	};
	if (SortMode || CategoryFilter != EUmbraItemCategory::Unknown)
		Ordered.StableSort([this, &TypeOrder](const UUmbraInventorySlot& A, const UUmbraInventorySlot& B)
		{
			if (A.HasItem() != B.HasItem()) return A.HasItem();
			if (!A.HasItem()) return A.GetIsEnabled() && !B.GetIsEnabled();
			const auto& X = A.CurrentItem; const auto& Y = B.CurrentItem;
			if (X.bIsCurrency != Y.bIsCurrency) return X.bIsCurrency;
			if (SortMode == 2 && CategoryFilter == EUmbraItemCategory::Unknown && X.Category != Y.Category)
				return TypeOrder(X.Category) < TypeOrder(Y.Category);
			return X.GoldValue > Y.GoldValue;
		});
	for (int32 I = 0; I < Ordered.Num(); ++I)
		if (auto* Grid = Cast<UUniformGridSlot>(Ordered[I]->Slot))
		{ Grid->SetRow(I / FMath::Max(1, Columns)); Grid->SetColumn(I % FMath::Max(1, Columns)); }
	const TCHAR* Names[] = {TEXT("FilterAll"),TEXT("FilterArmor"),TEXT("FilterWeapons"),TEXT("FilterAccessories"),TEXT("FilterMaterials"),TEXT("FilterOther")};
	const EUmbraItemCategory Types[] = {EUmbraItemCategory::Unknown,EUmbraItemCategory::Armor,EUmbraItemCategory::Weapon,EUmbraItemCategory::Accessory,EUmbraItemCategory::Material,EUmbraItemCategory::Misc};
	for(int32 I=0;I<6;++I) if(auto* B=Cast<UButton>(GetWidgetFromName(Names[I]))) B->SetColorAndOpacity(Types[I]==CategoryFilter ? FLinearColor(1.f,.78f,.36f) : FLinearColor::White);
}

void UUmbraInventoryMenu::UnbindSlots()
{
	ClearHoveredTooltip();
	for (UUmbraInventorySlot* Cell : Slots)
	{
		if (!Cell) continue;
		Cell->OnSelectionRequested.RemoveDynamic(this, &ThisClass::HandleSelection);
		Cell->OnEquipRequested.RemoveDynamic(this, &ThisClass::HandleEquip);
		Cell->OnTooltipHoverChanged.RemoveAll(this);
		Cell->SetToolTip(nullptr);
		Cell->InteractionMenu.Reset();
	}
}

void UUmbraInventoryMenu::ClearSlots()
{
	UnbindSlots();
	for (UUmbraInventorySlot* Cell : Slots)
	{
		if (!Cell) continue;
		Cell->SetSelected(false);
		Cell->RemoveFromParent();
	}
	Slots.Reset();
	SelectedSlot = nullptr;
	BuiltSlotClass = nullptr;
	BuiltColumns = 0;
}

void UUmbraInventoryMenu::InitializeSlots()
{
	RefreshCapacityText();
	if (IsDesignTime()) return;
	if (!InventoryGrid || !InventorySlotClass || InventorySlotClass->HasAnyClassFlags(CLASS_Abstract))
	{
		ClearSlots();
		UE_LOG(LogUmbra, Warning, TEXT("Inventory %s needs InventoryGrid and a concrete InventorySlotClass in Class Defaults."), *GetName());
		return;
	}

	const int32 Capacity = GetInventoryCapacity();
	const int32 SafeColumns = FMath::Max(1, Columns);
	bool bMatches = BuiltSlotClass == InventorySlotClass && BuiltColumns == SafeColumns
		&& Slots.Num() == Capacity && InventoryGrid->GetChildrenCount() == Capacity;
	for (int32 Index = 0; bMatches && Index < Slots.Num(); ++Index)
	{
		bMatches = Slots[Index] && InventoryGrid->GetChildAt(Index) == Slots[Index];
	}
	if (!bMatches)
	{
		ClearSlots();
		// This panel is exclusively generated. Designer must not contain placeholder cells.
		InventoryGrid->ClearChildren();
		for (int32 Index = 0; Index < Capacity; ++Index)
		{
			UUmbraInventorySlot* Cell = CreateWidget<UUmbraInventorySlot>(this, InventorySlotClass);
			if (!Cell)
			{
				ClearSlots();
				UE_LOG(LogUmbra, Warning, TEXT("Inventory %s failed to create slot %d."), *GetName(), Index);
				return;
			}
			Cell->SlotIndex = Index;
			// An interactive cell must receive mouse events even if a WBP kept UUserWidget's default.
			Cell->SetVisibility(ESlateVisibility::Visible);
			UUniformGridSlot* GridSlot = InventoryGrid->AddChildToUniformGrid(Cell, Index / SafeColumns, Index % SafeColumns);
			GridSlot->SetHorizontalAlignment(HAlign_Center);
			GridSlot->SetVerticalAlignment(VAlign_Center);
			Slots.Add(Cell);
		}
		BuiltSlotClass = InventorySlotClass;
		BuiltColumns = SafeColumns;
	}
	for (UUmbraInventorySlot* Cell : Slots)
	{
		Cell->InteractionMenu = this;
		Cell->OnSelectionRequested.AddUniqueDynamic(this, &ThisClass::HandleSelection);
		Cell->OnEquipRequested.AddUniqueDynamic(this, &ThisClass::HandleEquip);
		Cell->OnTooltipHoverChanged.RemoveAll(this);
		Cell->OnTooltipHoverChanged.AddUObject(this, &ThisClass::HandleTooltipHover);
	}
}

void UUmbraInventoryMenu::HandleSelection(UUmbraInventorySlot* RequestedSlot)
{
	if (!RequestedSlot || !Slots.Contains(RequestedSlot) || SelectedSlot == RequestedSlot) return;
	if (SelectedSlot) SelectedSlot->SetSelected(false);
	SelectedSlot = RequestedSlot;
	SelectedInstanceId = RequestedSlot->GetItemDisplay().InstanceId;
	SelectedSlot->SetSelected(true);
	UUmbraAudioFunctionLibrary::PlayUI(GetOwningPlayer(), EUmbraAudioEvent::InventorySelected,
		RequestedSlot->GetItemDisplay().AudioContext);
}

int32 UUmbraInventoryMenu::GetSelectedSlotIndex() const
{
	return SelectedSlot ? SelectedSlot->GetSlotIndex() : INDEX_NONE;
}

UUmbraInventorySlot* UUmbraInventoryMenu::GetInventorySlot(int32 Index) const
{
	return Slots.IsValidIndex(Index) ? Slots[Index].Get() : nullptr;
}

void UUmbraInventoryMenu::HandleEquip(UUmbraInventorySlot* RequestedSlot)
{
	if (RequestedSlot && Slots.Contains(RequestedSlot) && RequestedSlot->HasItem())
		RequestEquipItem(RequestedSlot->GetItemDisplay().InstanceId);
}

EUmbraTransferResult UUmbraInventoryMenu::FinishEquip(EUmbraTransferResult Result, FGuid InstanceId)
{
	LastEquipResult = Result;
	LastEquipMessage = UmbraTransferFeedback::Message(Result);
	if (Result == EUmbraTransferResult::Pending) return Result;
	// Results are final here; snapshots during removal/rollback must never emit success sounds.
	FUmbraAudioContext AudioContext;
	if (const auto* State = GetOwningPlayerState<AUmbraPlayerState>())
		if (const auto* Equipment = State->GetEquipmentComponent())
			for (const auto& Item : Equipment->GetSnapshot().Items)
				if (Item.InstanceId == InstanceId) { AudioContext = FUmbraAudioContext::FromInstance(Item.GetInstance()); break; }
	UUmbraAudioFunctionLibrary::PlayUI(GetOwningPlayer(), Result == EUmbraTransferResult::Success
		? EUmbraAudioEvent::EquipSuccess : EUmbraAudioEvent::EquipFailed, AudioContext);
	if (Result == EUmbraTransferResult::Success)
		UUmbraAudioFunctionLibrary::PlayUI(GetOwningPlayer(), EUmbraAudioEvent::InventoryTransfer, AudioContext);
	BP_EquipFinished(Result, InstanceId, LastEquipMessage);
	return Result;
}

EUmbraTransferResult UUmbraInventoryMenu::RequestEquipItem(FGuid InstanceId)
{
	return FinishEquip(TryEquip(InstanceId, nullptr), InstanceId);
}

EUmbraTransferResult UUmbraInventoryMenu::RequestEquipInSlot(FGuid InstanceId, EUmbraEquipmentSlot TargetSlot)
{
	return FinishEquip(TryEquip(InstanceId, &TargetSlot), InstanceId);
}

EUmbraTransferResult UUmbraInventoryMenu::TryEquip(FGuid InstanceId, const EUmbraEquipmentSlot* ExplicitSlot)
{
	if (!bAllowItemTransfers) return EUmbraTransferResult::NotReady;
	auto* PS = GetOwningPlayerState<AUmbraPlayerState>();
	if (!bObserving || !bBindInventoryData || !bInventoryDataReady || !PS || !BoundInventory.IsValid()
		|| BoundInventory->GetOwner() != PS) return EUmbraTransferResult::NotReady;
	if (!InstanceId.IsValid()) return EUmbraTransferResult::InvalidIdentity;
	const auto Inventory = BoundInventory->GetSnapshot();
	if (ValidateSnapshot(Inventory) != EUmbraInventoryViewState::Ready) return EUmbraTransferResult::NotReady;
	const auto* Item = Inventory.Items.FindByPredicate([InstanceId](const auto& Entry) { return Entry.InstanceId == InstanceId; });
	if (!Item) return EUmbraTransferResult::NotFound;
	auto* Equipment = PS->GetEquipmentComponent();
	if (!Equipment || !Equipment->IsRegistered() || (PS->HasAuthority() ? !Equipment->IsReadyForCombat() : !Equipment->GetSnapshot().bValid)) return EUmbraTransferResult::NotReady;
	auto SendEquip = [&](EUmbraEquipmentSlot Destination)
	{
		if (PS->HasAuthority()) return PS->EquipFromInventory(Destination, InstanceId);
		auto* Controller = Cast<AUmbraPlayerController>(GetOwningPlayer());
		if (!Controller) return EUmbraTransferResult::NotReady;
		TWeakObjectPtr<UUmbraInventoryMenu> Weak(this);
		return Controller->SubmitItemTransfer(EUmbraItemTransferOperation::Equip, InstanceId, Destination, INDEX_NONE,
			[Weak](const FUmbraItemTransferResponse& Response)
			{
				if (!Weak.IsValid()) return;
				Weak->LastEquipResult = Response.Result;
				Weak->LastEquipMessage = UmbraTransferFeedback::Message(Response.Result);
				Weak->BP_EquipFinished(Response.Result, Response.Request.InstanceId, Weak->LastEquipMessage);
			});
	};
	TArray<EUmbraEquipmentSlot> Allowed;
	for (const auto Candidate : Item->Definition->GetAllowedEquipmentSlots())
	{
		if (!IsUmbraEquipmentSlotActive(Candidate)) return EUmbraTransferResult::InvalidSlot;
		Allowed.AddUnique(Candidate);
	}
	if (Allowed.IsEmpty()) return EUmbraTransferResult::InvalidSlot;
	if (ExplicitSlot)
	{
		if (!Allowed.Contains(*ExplicitSlot)) return EUmbraTransferResult::InvalidSlot;
		return SendEquip(*ExplicitSlot);
	}
	if (Allowed.Num() == 1) return SendEquip(Allowed[0]);
	const auto Equipped = Equipment->GetSnapshot();
	Allowed.RemoveAll([&Equipped](EUmbraEquipmentSlot Candidate)
	{
		return Equipped.Items.ContainsByPredicate([Candidate](const auto& Entry) { return Entry.Slot == Candidate; });
	});
	if (Allowed.IsEmpty()) return EUmbraTransferResult::SlotOccupied;
	if (Allowed.Num() > 1) return EUmbraTransferResult::SlotSelectionRequired;
	return SendEquip(Allowed[0]);
}

void UUmbraInventoryMenu::SetExternalSnapshot(const FUmbraInventorySnapshot& Snapshot)
{
    if (bApplyingCategoryFilter) return;
    bExternalSnapshot = true; bBindInventoryData = false; bAllowItemTransfers = false;
    UnbindInventory(); ViewSnapshot = Snapshot; FilteredPreviewItems.Reset();
    InventoryViewState = ValidateSnapshot(ViewSnapshot); bInventoryDataReady = InventoryViewState == EUmbraInventoryViewState::Ready;
    InitializeSlots(); ApplyCategoryFilter(); RefreshCapacityText();
}
