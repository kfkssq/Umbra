#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Blueprint/DragDropOperation.h"
#include "Inventory/UmbraTradeRules.h"
#include "UmbraTradeMenu.generated.h"

class AUmbraServiceActor;
class UUmbraInventoryMenu;
class UUmbraInventorySlot;
class UUmbraItemTooltip;

UCLASS()
class UMBRA_API UUmbraTradeMenu : public UUserWidget
{
    GENERATED_BODY()
public:
    void InitializeMerchant(AUmbraServiceActor* Merchant);
    void ReceiveStock(FGuid Session, EUmbraTradeResult Result, const FUmbraInventorySnapshot& Player, const FUmbraInventorySnapshot& Merchant);
    UFUNCTION(BlueprintCallable, Category="Trade") bool SetOffer(bool bMerchant, FGuid Id, int32 Quantity);
    UFUNCTION(BlueprintCallable, Category="Trade") void BalanceOffers();
    UFUNCTION(BlueprintCallable, Category="Trade") void ConfirmTrade();
    UFUNCTION(BlueprintPure, Category="Trade") FUmbraInventorySnapshot GetMerchantStock() const { return MerchantStock; }
    UFUNCTION(BlueprintPure, Category="Trade") int64 GetOfferValue(bool bMerchant) const;
    UPROPERTY(BlueprintReadOnly, Transient, Category="Trade") EUmbraTradeResult LastResult = EUmbraTradeResult::Pending;
    UPROPERTY(EditDefaultsOnly, Category="Trade") TSubclassOf<UUmbraItemTooltip> ItemTooltipClass;
    UPROPERTY(BlueprintReadOnly, Transient, Category="Trade") TArray<FUmbraTradeLine> PlayerOffer;
    UPROPERTY(BlueprintReadOnly, Transient, Category="Trade") TArray<FUmbraTradeLine> MerchantOffer;
    bool MoveCell(UUmbraInventorySlot* Source, UUmbraInventorySlot* Target);
    void ToggleCell(UUmbraInventorySlot* Cell);
    bool CanInteract() const;
    bool IsTradePending() const { return bPending || bAwaitingTradeResult; }
protected:
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
private:
    void Refresh();
    void SetStatus(EUmbraTradeResult Result);
    void HandleHover(UUmbraInventorySlot* Cell, bool bHovered);
    UFUNCTION() void PlayerChanged(const FUmbraInventorySnapshot& Snapshot);
    UPROPERTY(Transient) TObjectPtr<AUmbraServiceActor> Service;
    UPROPERTY(Transient) TObjectPtr<UUmbraInventoryComponent> BoundPlayerInventory;
    UPROPERTY(Transient) FUmbraInventorySnapshot PlayerStock;
    UPROPERTY(Transient) FUmbraInventorySnapshot MerchantStock;
    UPROPERTY(Transient) TObjectPtr<UUmbraItemTooltip> Tooltip;
    UPROPERTY(Transient) FSlateBrush AuthoredPlayerPortraitBrush;
    bool bCachedPlayerPortraitBrush = false;
    FGuid SessionId;
    bool bPending = true;
    bool bAwaitingTradeResult = false;
    bool bRefreshingTrade = false;
};

UCLASS()
class UMBRA_API UUmbraTradeDragOperation : public UDragDropOperation
{
    GENERATED_BODY()
public:
    TWeakObjectPtr<UUmbraInventorySlot> Source;
    FGuid Identity;
    bool bConsumed = false;
    static UUmbraTradeDragOperation* Begin(UUmbraInventorySlot* Cell);
    bool Drop(UUmbraInventorySlot* Target);
};
