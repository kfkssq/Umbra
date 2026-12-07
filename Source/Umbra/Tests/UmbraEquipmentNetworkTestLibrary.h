#pragma once
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Inventory/UmbraItemTransferRequest.h"
#include "UmbraEquipmentNetworkTestLibrary.generated.h"
class AUmbraPlayerState;
class AUmbraPlayerController;
class AUmbraEnemyCharacter;
class UWidget;
class UUmbraEquipmentSlotWidget;
class UUmbraItemDefinition;

/** Read-only PIE evidence for the actual replicated GE context, not a reconstructed client roll. */
UCLASS()
class UUmbraEquipmentNetworkTestLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** PIE fixture: equips an isolated instance through the real authoritative equipment path. */
	UFUNCTION(BlueprintCallable, meta=(DevelopmentOnly)) static bool EquipScalingTestInstance(AUmbraPlayerState* State, UUmbraItemDefinition* Definition, EUmbraEquipmentSlot Slot, int32 UpgradeLevel);
	/** Editor migration bridge: hidden legacy enum keys cannot be read by Python. */
	UFUNCTION(BlueprintCallable, meta=(DevelopmentOnly)) static bool MigrateRetiredFeetWidget(UUmbraEquipmentSlotWidget* Widget);
	/** Editor-only inspection bridge for authoring existing WBP widget templates through Python. */
	UFUNCTION(BlueprintCallable, meta=(DevelopmentOnly)) static TArray<UWidget*> GetBlueprintWidgets(UObject* Blueprint);
	/** Test driver: uses the real health-death delegate and enemy loot path. */
	UFUNCTION(BlueprintCallable, meta=(DevelopmentOnly)) static bool KillEnemyForLootTest(AUmbraEnemyCharacter* Enemy);
	UFUNCTION(BlueprintCallable, meta=(DevelopmentOnly)) static AUmbraEnemyCharacter* SpawnEnemyForLootTest(AUmbraEnemyCharacter* Template);
	UFUNCTION(BlueprintPure, meta=(DevelopmentOnly)) static int32 CountDamageSnapshots(AUmbraPlayerState* State);
	/** Editor-only reflected settings adapter; returns prior mode/count/process values for restoration. */
	UFUNCTION(BlueprintCallable, meta=(DevelopmentOnly)) static TArray<int32> ConfigurePlaySettings(int32 Mode, int32 Clients, bool bSingleProcess);
	UFUNCTION(BlueprintCallable, meta=(DevelopmentOnly)) static EUmbraTransferResult SubmitRemoteRequest(AUmbraPlayerController* Controller, EUmbraItemTransferOperation Operation, FGuid Id, EUmbraEquipmentSlot Slot, int32 Cell);
};
