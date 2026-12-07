#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "UmbraTradeRules.generated.h"

USTRUCT(BlueprintType)
struct FUmbraTradeLine
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadWrite) FGuid InstanceId;
    UPROPERTY(BlueprintReadWrite) int32 Quantity = 1;
};

UENUM(BlueprintType)
enum class EUmbraTradeResult : uint8 { Success, Ready, InvalidContext, Stale, InvalidOffer, Unbalanced, InsufficientGold, Full, Pending };

/** Quotes contain identities and quantities only. Prices and settlement are server-owned. */
UCLASS()
class UMBRA_API UUmbraTradeRules : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    static bool IsGold(const FUmbraItemInstance& Item);
    static bool Value(const FUmbraInventorySnapshot& Stock, const TArray<FUmbraTradeLine>& Lines, int64& Total);
    static EUmbraTradeResult Balance(const FUmbraInventorySnapshot& Player, const FUmbraInventorySnapshot& Merchant,
        TArray<FUmbraTradeLine>& PlayerOffer, TArray<FUmbraTradeLine>& MerchantOffer);
    static EUmbraTradeResult Commit(UUmbraInventoryComponent* Player, UUmbraInventoryComponent* Merchant,
        int32 PlayerRevision, int32 MerchantRevision, const TArray<FUmbraTradeLine>& PlayerOffer, const TArray<FUmbraTradeLine>& MerchantOffer);
    static FText Message(EUmbraTradeResult Result);
};
