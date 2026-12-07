#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameplayEffectTypes.h"
#include "UI/Combat/UmbraCombatStatData.h"
#include "UmbraStatTestingComponent.generated.h"

class AUmbraPlayerState;
DECLARE_MULTICAST_DELEGATE(FUmbraStatTestChanged);

/** Session-only, standalone development adjustments. Never edits equipment or growth bases. */
UCLASS()
class UMBRA_API UUmbraStatTestingComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    static bool IsAvailable(const AUmbraPlayerState* Player);
    static UUmbraStatTestingComponent* FindOrAdd(AUmbraPlayerState* Player);
    static float Step(EUmbraCombatStat Stat);
    static FText Hint(EUmbraCombatStat Stat);
    UFUNCTION(BlueprintCallable) bool Adjust(EUmbraCombatStat Stat,int32 Steps);
    UFUNCTION(BlueprintCallable) void ResetTests();
    UFUNCTION(BlueprintPure) float GetAdjustment(EUmbraCombatStat Stat) const { return Amounts.FindRef(Stat); }
    bool CanAdjust(EUmbraCombatStat Stat,int32 Direction) const;
    FUmbraStatTestChanged OnChanged;
private:
    float NextAmount(EUmbraCombatStat Stat,int32 Steps) const;
    TMap<EUmbraCombatStat,float> Amounts;
    TMap<EUmbraCombatStat,FActiveGameplayEffectHandle> Handles;
    TArray<FActiveGameplayEffectHandle> AttributeHandles;
};
