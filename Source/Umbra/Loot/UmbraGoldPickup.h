#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Items/UmbraItemInstance.h"
#include "UmbraGoldPickup.generated.h"

/** Currency world entity; successful collection transfers its persistent identity to inventory. */
UCLASS(Config=Game)
class UMBRA_API AUmbraGoldPickup : public AActor
{
	GENERATED_BODY()
public:
	AUmbraGoldPickup();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Gold") TObjectPtr<class UStaticMeshComponent> Mesh;
	UPROPERTY(EditDefaultsOnly, Config, Category="Gold") TSoftObjectPtr<class UUmbraItemDefinition> CurrencyDefinition;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Gold", meta=(ClampMin="25", ClampMax="500")) float PickupRadius = 180.f;
	/** Seconds after spawning before remote collection; C++ -> config -> Blueprint defaults. */
	UPROPERTY(EditDefaultsOnly, Config, BlueprintReadOnly, Category="Gold", meta=(ClampMin="0.6", Units="s")) float AutoCollectDelay = 5.f;
	/** Set before FinishSpawning; only the reward recipient receives remote collection. */
	UPROPERTY(Transient) TWeakObjectPtr<class AUmbraPlayerState> AutoCollectRecipient;
	UPROPERTY(Replicated, BlueprintReadOnly, Category="Gold") int32 Amount = 1;
	/** Presentation tuning: native defaults -> Game config -> Blueprint defaults. */
	UPROPERTY(EditDefaultsOnly, Config, Category="Gold|Presentation", meta=(ClampMin="0", Units="cm")) float DropHeight = 90.f;
	UPROPERTY(EditDefaultsOnly, Config, Category="Gold|Presentation", meta=(ClampMin="0.1", ClampMax="2", Units="s")) float DropDuration = 0.55f;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	/** Trusted authority transfer; keeps the same item and quantity on failure. */
	bool TryCollect(class AUmbraPlayerState* PlayerState);
protected:
	virtual void BeginPlay() override;
private:
	bool bCollecting = false;
	float Age = 0.f;
	FVector RestOffset = FVector::ZeroVector;
	FRotator RestRotation = FRotator::ZeroRotator;
	bool bLandingPlayed = false;
	UPROPERTY(Replicated) float SpawnServerTime = 0.f;
	UPROPERTY(Transient) FUmbraItemInstance CurrencyInstance;
};
