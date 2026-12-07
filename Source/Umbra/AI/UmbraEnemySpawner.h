#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UmbraEnemySpawner.generated.h"
class AUmbraARPGEnemyCharacter;
class UUmbraEnemyDefinition;

/** One-shot seeded encounter, authoritative only. Does not create inventory or respawn loops. */
UCLASS()
class UMBRA_API AUmbraEnemySpawner : public AActor
{
    GENERATED_BODY()
public:
    AUmbraEnemySpawner();
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Encounter") TSubclassOf<AUmbraARPGEnemyCharacter> EnemyClass;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Encounter") TArray<TObjectPtr<UUmbraEnemyDefinition>> Definitions;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Encounter",meta=(ClampMin="1",ClampMax="64")) int32 Count=6;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Encounter") int32 Seed=1337;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Encounter",meta=(ClampMin="100",Units="cm")) float Radius=650.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Encounter") bool bSpawnOnBeginPlay=true;
    UPROPERTY(BlueprintReadOnly,Category="Encounter") int32 SpawnedCount=0;
    UFUNCTION(BlueprintCallable,BlueprintAuthorityOnly,Category="Encounter") int32 SpawnEncounter();
protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(EEndPlayReason::Type Reason) override;
private:
    void TrySpawn();
    FTimerHandle RetryTimer;
    int32 Attempts=0;
    bool bSpawned=false;
};
