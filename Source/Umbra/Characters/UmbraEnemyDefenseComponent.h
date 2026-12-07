#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Characters/UmbraDefenseTypes.h"
#include "UmbraEnemyDefenseComponent.generated.h"

class UAbilitySystemComponent;
struct FGameplayEffectSpec;
DECLARE_MULTICAST_DELEGATE(FUmbraDefenseChanged);

/** Authority initializes enemy absorption capacity; replicated GAS owns remaining damage points. */
UCLASS(ClassGroup=(Umbra), meta=(BlueprintSpawnableComponent))
class UMBRA_API UUmbraEnemyDefenseComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	UUmbraEnemyDefenseComponent();
    /** One layer equals this fraction of spawn/reset MaxHealth. Zero layers disables absorption. */
    UPROPERTY(EditDefaultsOnly, Category="Defense|Toughness", meta=(ClampMin="0", ClampMax="16")) int32 ToughnessLayers = 1;
    UPROPERTY(EditDefaultsOnly, Category="Defense|Toughness", meta=(ClampMin="0.01", ClampMax="100")) float ToughnessLifePerLayer = 1.f;
    float AbsorbDamage(float PostMitigationDamage);
    // Kept only for loading old assets; hit-count capacity and timed recovery are retired.
    UPROPERTY() int32 PhysicalHitCapacity = 4;
    UPROPERTY() int32 MagicalHitCapacity = 4;
    UPROPERTY() float PhysicalBreakDuration = 2.f;
    UPROPERTY() float MagicalBreakDuration = 3.f;
    UPROPERTY() float RecoveryDuration = 5.f;
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Phase, Category="Defense") EUmbraDefensePhase PhysicalPhase = EUmbraDefensePhase::Guarded;
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Phase, Category="Defense") EUmbraDefensePhase MagicalPhase = EUmbraDefensePhase::Guarded;
	void Initialize(UAbilitySystemComponent* InASC);
	void ResetDefenses();
	void Stop();
	FUmbraDefenseChanged OnChanged;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
private:
	UFUNCTION() void OnRep_Phase();
	TWeakObjectPtr<UAbilitySystemComponent> ASC;
};
