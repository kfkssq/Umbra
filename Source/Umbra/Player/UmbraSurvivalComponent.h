#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "UmbraSurvivalComponent.generated.h"

/** PlayerState-owned charges. Only authority mutates; HUD reads the replicated count. */
UCLASS(ClassGroup=(Umbra), meta=(BlueprintSpawnableComponent))
class UMBRA_API UUmbraSurvivalComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UUmbraSurvivalComponent();
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Potion", meta=(ClampMin="1",ClampMax="20")) int32 PotionCapacity=4;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Potion", meta=(ClampMin="0.01",ClampMax="1")) float PotionHealFraction=.35f;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Potion", meta=(ClampMin="1",Units="s")) float PotionRefillSeconds=30.f;
    UPROPERTY(Replicated, BlueprintReadOnly, Category="Potion") int32 PotionCharges=4;
    UFUNCTION(BlueprintPure) bool CanDrink() const;
    bool Drink();
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly) bool CollectPotion();
    UPROPERTY(EditDefaultsOnly, Category="Potion|Presentation") TObjectPtr<class USoundBase> DrinkSound;
    UPROPERTY(EditDefaultsOnly, Category="Potion|Presentation") TObjectPtr<class USoundBase> PickupSound;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") TObjectPtr<class UNiagaraSystem> FireDashEffect;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") TObjectPtr<class UNiagaraSystem> FireBlinkEffect;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") TObjectPtr<class USoundBase> FireDashSound;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") TObjectPtr<class UAnimMontage> DashMontage;
    /** Authored montage plays at its own rate and finishes its recovery after movement ends. */
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") bool bUseAuthoredDashTiming=false;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") TObjectPtr<class USoundBase> DashSound;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") TObjectPtr<class USoundBase> DashLandingSound;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation", meta=(ClampMin="0.1",ClampMax="1")) float FireEffectScale=.42f;
    UPROPERTY(EditDefaultsOnly, Category="Dash|Presentation") TSubclassOf<class AUmbraSurvivalVisual> DustVisualClass;
    UPROPERTY(EditDefaultsOnly, Category="Potion|Presentation") TSubclassOf<class AUmbraSurvivalVisual> DrinkVisualClass;
    UPROPERTY(EditDefaultsOnly, Category="Potion|Presentation") TSubclassOf<class AUmbraSurvivalVisual> PickupVisualClass;
    UFUNCTION(NetMulticast, Reliable) void MulticastDash(class ACharacter* Character, bool bStart, bool bFire, float Duration=.32f, bool bInterrupted=false);
    UFUNCTION(NetMulticast, Unreliable) void MulticastPotion(class APawn* Pawn, bool bDrink);
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    void Refill();
    void EnsureRefillTimer();
    FTimerHandle RefillTimer;
    FTimerHandle DustTimer;
    TWeakObjectPtr<class ACharacter> VisualCharacter;
    void SpawnDashDust();
    bool bDrinking=false;
    UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> DashFX;
};
