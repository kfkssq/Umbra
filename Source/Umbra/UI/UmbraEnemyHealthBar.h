#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Characters/UmbraDefenseTypes.h"
#include "UmbraEnemyHealthBar.generated.h"
class AUmbraEnemyCharacter;
class UUmbraAbilitySystemComponent;
struct FOnAttributeChangeData;

/** Read-only presentation state produced from the enemy's replicated GAS attributes. */
USTRUCT(BlueprintType)
struct UMBRA_API FUmbraEnemyHealthBarViewState
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Enemy Health Bar")
	float Health = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Enemy Health Bar")
	float MaxHealth = 0.f;

	/** Safe Health / MaxHealth ratio in the [0, 1] range. */
	UPROPERTY(BlueprintReadOnly, Category = "Enemy Health Bar")
	float HealthNormalized = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Enemy Health Bar")
	bool bVisible = false;

	UPROPERTY(BlueprintReadOnly, Category = "Enemy Health Bar")
	bool bBurning = false;
    UPROPERTY(BlueprintReadOnly, Category="Enemy Health Bar") bool bFrozen = false;
    UPROPERTY(BlueprintReadOnly, Category="Enemy Health Bar") bool bPoisoned = false;
    UPROPERTY(BlueprintReadOnly) float Toughness = 0.f;
    UPROPERTY(BlueprintReadOnly) float MaxToughness = 0.f;
    UPROPERTY(BlueprintReadOnly) float ToughnessLayerNormalized = 0.f;
    UPROPERTY(BlueprintReadOnly) int32 ToughnessLayersRemaining = 0;
    UPROPERTY(BlueprintReadOnly) float PhysicalResilience = 0.f;
    UPROPERTY(BlueprintReadOnly) float MaxPhysicalResilience = 0.f;
    UPROPERTY(BlueprintReadOnly) float PhysicalNormalized = 0.f;
    UPROPERTY(BlueprintReadOnly) float MagicalTolerance = 0.f;
    UPROPERTY(BlueprintReadOnly) float MaxMagicalTolerance = 0.f;
    UPROPERTY(BlueprintReadOnly) float MagicalNormalized = 0.f;
    UPROPERTY(BlueprintReadOnly) EUmbraDefensePhase PhysicalPhase = EUmbraDefensePhase::Guarded;
    UPROPERTY(BlueprintReadOnly) EUmbraDefensePhase MagicalPhase = EUmbraDefensePhase::Guarded;
};

/** Observes replicated GAS attributes and sends widget-agnostic state to Blueprint presentation. */
UCLASS(Abstract, Blueprintable, meta = (DisableNativeTick))
class UMBRA_API UUmbraEnemyHealthBar : public UUserWidget
{
	GENERATED_BODY()
public:
	void SetEnemy(AUmbraEnemyCharacter* Enemy);
	void Shutdown();
protected:
	AUmbraEnemyCharacter* GetObservedEnemy() const { return Enemy.Get(); }
	virtual void ApplyNativeViewState(const FUmbraEnemyHealthBarViewState& State) {}
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;

	/** Implement in the WBP to update any native, material-driven, or composite health-bar control. */
	UFUNCTION(BlueprintImplementableEvent, Category = "Enemy Health Bar", meta = (DisplayName = "Apply Enemy Health Bar State"))
	void BP_ApplyViewState(const FUmbraEnemyHealthBarViewState& State);
private:
	void Bind();
	void UnbindASC();
	void Refresh();
	void OnBurningChanged(const struct FGameplayTag Tag, int32 Count);
	FDelegateHandle BurningHandle;
    FDelegateHandle FrozenHandle;
    FDelegateHandle PoisonedHandle;
	void OnAttributeChanged(const FOnAttributeChangeData& Data);
	void OnLifecycle(UUmbraAbilitySystemComponent* ASC, bool bReady);
	UFUNCTION()
	void OnEnemyEndPlay(AActor* Actor, EEndPlayReason::Type Reason);
	TWeakObjectPtr<AUmbraEnemyCharacter> Enemy;
	TWeakObjectPtr<UUmbraAbilitySystemComponent> BoundASC;
	TArray<FDelegateHandle> DefenseAttributeHandles;
	FDelegateHandle DefensePhaseHandle;
	FDelegateHandle HealthHandle;
	FDelegateHandle MaxHealthHandle;
	FDelegateHandle LifecycleHandle;
    FTimerHandle PresentationTimer;
};
