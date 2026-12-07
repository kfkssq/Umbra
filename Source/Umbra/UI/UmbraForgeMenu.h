#pragma once
#include "CoreMinimal.h"
#include "UI/UmbraCharacterMenu.h"
#include "UI/UmbraForgeAffixRow.h"
#include "UI/Items/UmbraItemSlotVisual.h"
#include "Items/UmbraUpgradeRules.h"
#include "UmbraForgeMenu.generated.h"

/** Presentation navigation only; crafting transactions remain outside this widget. */
UCLASS(Blueprintable, meta=(DisableNativeTick))
class UMBRA_API UUmbraForgeMenu : public UUmbraCharacterMenu
{
    GENERATED_BODY()
public:
    void InitializeForge(class AUmbraServiceActor* Service);
    void ReceiveUpgrade(FGuid Session, EUmbraUpgradeResult Result);
    UFUNCTION(BlueprintCallable, Category="Forge") void UpgradeSelected();
    UFUNCTION(BlueprintCallable, Category="Forge UI") void ShowMasterworking();
    UFUNCTION(BlueprintCallable, Category="Forge UI") void ShowTempering();
    UFUNCTION(BlueprintCallable, Category="Forge UI") void ToggleDetails();
    UFUNCTION(BlueprintCallable, Category="Forge UI") void CloseDetails();
    /** Only accepts the selected live instance. Call after the rules service supplies a preview or settled result. */
    UFUNCTION(BlueprintCallable, Category="Forge UI") bool ShowAffixComparison(bool bTempering, FGuid ExpectedInstance,
        const TArray<FUmbraForgeAffixChange>& Changes, FText Status, bool bResult);
protected:
    virtual void NativePreConstruct() override;
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UButton> MasterworkingButton;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UButton> TemperingButton;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UButton> AttributesButton;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UButton> CloseAttributesButton;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UWidgetSwitcher> ForgePageSwitcher;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UCanvasPanel> SecondaryAttributesDrawer;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> ForgeCharacterName;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> ForgeCharacterLevel;
    /** Optional authored character name; empty uses owning PlayerState name. */
    UPROPERTY(EditDefaultsOnly, Category="Forge UI") FText CharacterNameOverride;
    UPROPERTY(EditDefaultsOnly, Category="Forge UI") TSubclassOf<UUmbraForgeAffixRow> AffixRowClass;
    /** Forge-only instance height. Width and therefore the original equipment scale stay unchanged. */
    UPROPERTY(EditDefaultsOnly, Category="Forge UI", meta=(ClampMin="1500")) float EquipmentLayoutHeight = 1763.8498f;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UUmbraInventoryMenu> ForgeBackpack;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UUserWidget> ForgeEquipment;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UScrollBox> MasterworkAffixList;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UScrollBox> TemperAffixList;
private:
    void RefreshSelectedItem();
    void SetRows(bool bTempering, const TArray<FUmbraForgeAffixChange>& Rows);
    UPROPERTY(Transient) FUmbraItemSlotVisual MasterworkVisual;
    UPROPERTY(Transient) FUmbraItemSlotVisual TemperVisual;
    FGuid SelectedInstance;
    FGuid ForgeSession;
    TWeakObjectPtr<class AUmbraServiceActor> ForgeService;
    FUmbraUpgradeQuote CurrentQuote;
    bool bUpgradePending = false;
    void RefreshUpgrade(const FUmbraInventorySnapshot& Snapshot);
    FString SelectedFingerprint;
    void SelectPage(int32 Index);
    void RefreshIdentity();
    FTimerHandle IdentityTimer;
};
