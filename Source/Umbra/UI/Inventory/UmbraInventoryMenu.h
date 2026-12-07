#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "Player/UmbraPlayerState.h"
#include "UI/Equipment/UmbraEquipmentTypes.h"
#include "UmbraInventoryMenu.generated.h"

class UUmbraItemTooltip;
class UUmbraAbilitySystemComponent;
struct FOnAttributeChangeData;

class UTextBlock;
class UUniformGridPanel;
class UUmbraInventorySlot;

UENUM(BlueprintType)
enum class EUmbraInventoryViewState : uint8 { NotReady, Ready, InvalidSnapshot };

/** Projects the owning player's inventory; Blueprint supplies layout and assets. */
UCLASS(Blueprintable, meta = (DisableNativeTick))
class UMBRA_API UUmbraInventoryMenu : public UUserWidget
{
	GENERATED_BODY()
	friend class UUmbraItemDragDropOperation;
public:
	/** Service-owned immutable projection; cannot use equip/storage transfer paths. */
	void SetExternalSnapshot(const FUmbraInventorySnapshot& Snapshot);
	/** Presentation ordering preserves authoritative cell identity for transfers. */
	UFUNCTION(BlueprintCallable, Category="Inventory") void SortByValue();
	UFUNCTION(BlueprintCallable, Category="Inventory") void SortByType();
	/** Unknown means all; filtering never changes physical inventory indices. */
	UFUNCTION(BlueprintCallable, Category="Inventory") void SetCategoryFilter(EUmbraItemCategory Category);
	UPROPERTY(Transient, BlueprintReadOnly, Category="Inventory") EUmbraItemCategory CategoryFilter = EUmbraItemCategory::Unknown;
	/** Shared WBP_ItemTooltip, configured in the menu's Class Defaults. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Item Tooltip") TSubclassOf<UUmbraItemTooltip> ItemTooltipClass;
	/** CharacterMenu supplies effective ancestor/page visibility. */
	void SetPageActive(bool bActive);
	UFUNCTION(BlueprintCallable, Category = "Inventory|Interaction") EUmbraTransferResult RequestEquipItem(FGuid InstanceId);
	/** Explicit choice after SlotSelectionRequired; ownership and AllowedSlots are revalidated. */
	UFUNCTION(BlueprintCallable, Category = "Inventory|Interaction") EUmbraTransferResult RequestEquipInSlot(FGuid InstanceId, EUmbraEquipmentSlot TargetSlot);
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Inventory|Interaction") FText LastEquipMessage;
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Inventory|Interaction") EUmbraTransferResult LastEquipResult = EUmbraTransferResult::NotReady;
	UFUNCTION(BlueprintImplementableEvent, Category = "Inventory|Interaction") void BP_EquipFinished(EUmbraTransferResult Result, FGuid InstanceId, const FText& Message);
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Inventory|Data") bool bBindInventoryData = true;
	/** Display-only gold when live binding is disabled; never grants currency. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Inventory|Preview", meta=(ClampMin="0")) int64 PreviewGold = 0;
	/** Read-only service views still select/inspect items, but cannot equip, move or drag storage. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Inventory|Interaction") bool bAllowItemTransfers = true;
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Inventory|Data") bool bInventoryDataReady = false;
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Inventory|Data") EUmbraInventoryViewState InventoryViewState = EUmbraInventoryViewState::NotReady;
	static EUmbraInventoryViewState ValidateSnapshot(const FUmbraInventorySnapshot& Snapshot);
	UFUNCTION(BlueprintCallable, Category = "Inventory|Data") void NotifyPlayerContextChanged();
	/** Idempotent across Construct calls; rebuilds only when configuration/tree differs. */
	UFUNCTION(BlueprintCallable, Category = "Inventory")
	void InitializeSlots();
	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 GetInventoryCapacity() const;
	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 GetGeneratedSlotCount() const { return Slots.Num(); }
	UFUNCTION(BlueprintPure, Category = "Inventory")
	int32 GetSelectedSlotIndex() const;
	UFUNCTION(BlueprintPure, Category = "Inventory")
	UUmbraInventorySlot* GetInventorySlot(int32 Index) const;

protected:
	UFUNCTION(BlueprintImplementableEvent, Category = "Inventory|Data") void BP_InventoryDataChanged(bool bReady);
	virtual void NativePreConstruct() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;

	/** Designer/standalone preview only. Live capacity comes from the InventoryComponent. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Inventory", meta = (ClampMin = "0", UIMin = "0"))
	int32 InventoryCapacity = 40;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Inventory", meta = (ClampMin = "1", UIMin = "1"))
	int32 Columns = 8;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Inventory")
	TSubclassOf<UUmbraInventorySlot> InventorySlotClass;
	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	TObjectPtr<UUniformGridPanel> InventoryGrid;
	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	TObjectPtr<UTextBlock> CapacityText;
	/** Optional currency summary; derived from the same inventory snapshot, never a separate balance. */
	UPROPERTY(BlueprintReadOnly, meta = (BindWidgetOptional)) TObjectPtr<UTextBlock> GoldText;

private:
	void ApplyCategoryFilter();
	uint8 SortMode = 0;
	bool bApplyingCategoryFilter = false;
	bool bExternalSnapshot = false;
	UPROPERTY(Transient) TMap<int32, FUmbraEquipmentItemDisplay> FilteredPreviewItems;
	UFUNCTION() void FilterAll();
	UFUNCTION() void FilterArmor();
	UFUNCTION() void FilterWeapons();
	UFUNCTION() void FilterAccessories();
	UFUNCTION() void FilterMaterials();
	UFUNCTION() void FilterOther();
	void HandleTooltipHover(UUmbraInventorySlot* Slot, bool bHovered);
	void RefreshHoveredTooltip();
	void ClearHoveredTooltip(bool bForgetHover = true);
	void BindTooltipContext();
	void UnbindTooltipContext();
	void QueueTooltipRefresh();
	UFUNCTION() void HandleTooltipVisibility(ESlateVisibility InVisibility);
	void OnTooltipPrimaryChanged(const FOnAttributeChangeData& Change);
	void OnTooltipASCLifecycle(UUmbraAbilitySystemComponent* ASC, bool bReady);
	UFUNCTION() void OnTooltipEquipmentChanged(const FUmbraEquipmentSnapshot& Snapshot);
	UPROPERTY(Transient) TObjectPtr<UUmbraItemTooltip> CachedTooltip;
	TWeakObjectPtr<UUmbraInventorySlot> HoveredTooltipSlot;
	TWeakObjectPtr<UUmbraAbilitySystemComponent> TooltipASC;
	TWeakObjectPtr<UUmbraEquipmentComponent> TooltipEquipment;
	FDelegateHandle TooltipASCLifecycleHandle;
	TArray<FDelegateHandle> TooltipAttributeHandles;
	bool bTooltipRefreshQueued = false;
	bool bPageActive = true;
	EUmbraTransferResult TryEquip(FGuid InstanceId, const EUmbraEquipmentSlot* ExplicitSlot);
	EUmbraTransferResult FinishEquip(EUmbraTransferResult Result, FGuid InstanceId);
	UFUNCTION() void HandleEquip(UUmbraInventorySlot* RequestedSlot);
	void BindInventory();
	void UnbindInventory();
	void RefreshInventory();
	void OnInventoryLifecycle(UUmbraInventoryComponent* Component);
	UFUNCTION() void HandleInventoryChanged(const FUmbraInventorySnapshot& Snapshot);
	UFUNCTION() void HandlePawnChanged(APawn* OldPawn, APawn* NewPawn);
	UPROPERTY(Transient) FUmbraInventorySnapshot ViewSnapshot;
	TWeakObjectPtr<UUmbraInventoryComponent> BoundInventory;
	FDelegateHandle LifecycleHandle;
	bool bObserving = false;
	bool bRefreshing = false;
	void RefreshCapacityText();
	void UnbindSlots();
	void ClearSlots();
	UFUNCTION()
	void HandleSelection(UUmbraInventorySlot* RequestedSlot);
	UPROPERTY(Transient)
	TArray<TObjectPtr<UUmbraInventorySlot>> Slots;
	UPROPERTY(Transient)
	TObjectPtr<UUmbraInventorySlot> SelectedSlot;
	FGuid SelectedInstanceId;
	TWeakObjectPtr<UUmbraInventoryComponent> SelectionInventory;
	UPROPERTY(Transient)
	TSubclassOf<UUmbraInventorySlot> BuiltSlotClass;
	int32 BuiltColumns = 0;
};
