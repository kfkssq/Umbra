#pragma once
#include "CoreMinimal.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "UmbraUpgradeRules.generated.h"

UENUM(BlueprintType)
enum class EUmbraUpgradeResult : uint8 { Ready, Success, InvalidItem, MaximumLevel, InsufficientMaterials, Stale, InvalidContext, InvalidConfiguration };

USTRUCT(BlueprintType)
struct FUmbraUpgradeQuote
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) EUmbraUpgradeResult Result = EUmbraUpgradeResult::InvalidItem;
    UPROPERTY(BlueprintReadOnly) FGuid InstanceId;
    UPROPERTY(BlueprintReadOnly) int32 Revision = 0;
    UPROPERTY(BlueprintReadOnly) int32 TargetLevel = 0;
    UPROPERTY(BlueprintReadOnly) TObjectPtr<UUmbraItemDefinition> Material;
    UPROPERTY(BlueprintReadOnly) int32 MaterialRequired = 0;
    UPROPERTY(BlueprintReadOnly) int64 MaterialOwned = 0;
    UPROPERTY(BlueprintReadOnly) int32 GoldRequired = 0;
    UPROPERTY(BlueprintReadOnly) int64 GoldOwned = 0;
};

/** One upgrade multiplier, evaluated from immutable +0 values. Costs are server-owned Game config. */
UCLASS(Config=Game, DefaultConfig)
class UMBRA_API UUmbraUpgradeRules : public UObject
{
    GENERATED_BODY()
public:
    UUmbraUpgradeRules();
    static constexpr int32 MaximumLevel = 25;
    UPROPERTY(Config, EditAnywhere, Category="Upgrade") float IncreasePerLevel = .04f;
    /** Stone grades 1..8 followed by Ancient Dragon. No rarity-dependent alternate progression. */
    UPROPERTY(Config, EditAnywhere, Category="Costs") TArray<TSoftObjectPtr<UUmbraItemDefinition>> Materials;
    UPROPERTY(Config, EditAnywhere, Category="Costs") TArray<int32> StoneQuantities = {2,4,6};
    UPROPERTY(Config, EditAnywhere, Category="Costs") int32 FinalStoneQuantity = 1;
    UPROPERTY(Config, EditAnywhere, Category="Costs") int32 GoldPerTargetLevel = 100;
    float Multiplier(int32 Level) const;
    static bool Eligible(const FUmbraItemInstance& Item);
    static bool Scales(EUmbraEquipmentAffixStat Stat);
    static float ScaleDamage(const FUmbraDamageBonus& Bonus, float Value, float Factor);
    static float ScaleRoll(const FUmbraAffixIdentity& Affix, float Value, float Factor);
    UFUNCTION(BlueprintPure, Category="Forge") static FUmbraUpgradeQuote Quote(const FUmbraInventorySnapshot& Inventory, FGuid InstanceId);
    static EUmbraUpgradeResult Commit(UUmbraInventoryComponent* Inventory, FGuid InstanceId, int32 ExpectedRevision);
    UFUNCTION(BlueprintPure, Category="Forge") static FText Message(EUmbraUpgradeResult Result);
};
