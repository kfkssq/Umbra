#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameplayEffect.h"
#include "Items/UmbraItemInstance.h"
#include "UmbraDungeonDemo.generated.h"

class AUmbraEnemyCharacter;
class AUmbraWorldItem;
class AUmbraPotionPickup;
class UAbilitySystemComponent;

USTRUCT(BlueprintType)
struct FUmbraDungeonEncounter
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Title;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Center = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(Units="cm")) float TriggerRadius = 1100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<TSubclassOf<AUmbraEnemyCharacter>> Enemies;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="1",ClampMax="6")) int32 Waves = 1;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bOptional = false;
};

UENUM(BlueprintType)
enum class EUmbraDungeonProp : uint8 { Shrine, Chest, Supply, Exit };

USTRUCT(BlueprintType)
struct FUmbraDungeonInteraction
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FString Title;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector Location = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) EUmbraDungeonProp Kind = EUmbraDungeonProp::Chest;
    /** -1 means available immediately; otherwise this encounter must be cleared. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 RequiredEncounter = -1;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TObjectPtr<UUmbraItemDefinition> Reward;
    /** Optional map-authored lid; moves only after a reward was successfully created. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite) TObjectPtr<AActor> RewardLid;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FTransform OpenedLidTransform = FTransform::Identity;
};

/** Single-player prototype orchestration; combat, loot transfer and healing keep their existing owners. */
UCLASS()
class UMBRA_API AUmbraDungeonDemo : public AActor
{
    GENERATED_BODY()
public:
    AUmbraDungeonDemo();
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Demo") TArray<FUmbraDungeonEncounter> Encounters;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Demo") TArray<FUmbraDungeonInteraction> Interactions;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Demo") TSubclassOf<AUmbraWorldItem> WorldItemClass;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Demo") TSubclassOf<AUmbraPotionPickup> PotionClass;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Demo", meta=(Units="cm",ClampMin="100",ClampMax="400")) float InteractionRange = 250.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Demo", meta=(Units="s",ClampMin="1",ClampMax="300")) float ShrineDuration = 60.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Demo", meta=(ClampMin="0",ClampMax="100")) float ShrineArmor = 20.f;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Demo") TArray<int32> ClearedEncounters;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Demo") TArray<int32> UsedInteractions;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Demo") bool bCompleted = false;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Demo") float CompletionSeconds = 0.f;
    UFUNCTION(BlueprintCallable, Category="Demo") bool Interact(APawn* Player);
    virtual void Tick(float DeltaSeconds) override;
protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(EEndPlayReason::Type Reason) override;
private:
    struct FRun { bool Started=false; int32 Wave=0; int32 Spawned=0; TArray<TWeakObjectPtr<AUmbraEnemyCharacter>> Living; };
    TArray<FRun> Runs;
    UPROPERTY(Transient) TArray<FUmbraItemInstance> RewardInstances;
    TWeakObjectPtr<UAbilitySystemComponent> ShrineASC;
    FActiveGameplayEffectHandle ShrineHandle;
    int32 OldCooldownSetting=0;
    float StartTime=0.f;
    bool bRestarting=false;
    int32 NearestInteraction(const APawn* Player) const;
    bool IsUnlocked(int32 Index) const;
    void ClearShrine();
};

UCLASS()
class UMBRA_API UUmbraDungeonShrineEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraDungeonShrineEffect();
};

