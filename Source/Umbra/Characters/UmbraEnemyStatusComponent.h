#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameplayTagContainer.h"
#include "UmbraEnemyStatusComponent.generated.h"

class UAbilitySystemComponent;
class UNiagaraSystem;
class UNiagaraComponent;
struct FGameplayEffectSpec;
struct FUmbraDamageRequest;
struct FUmbraPoisonFireChain;

/** Cosmetic attachment; GAS remains the sole owner of status lifetime. */
USTRUCT(BlueprintType)
struct FUmbraBurningAttachment
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere) TObjectPtr<UNiagaraSystem> System;
    UPROPERTY(EditAnywhere) FName Bone;
    UPROPERTY(EditAnywhere) FVector Scale = FVector::OneVector;
    /** World-up offset in cm, applied at creation and then follows the bone. */
    UPROPERTY(EditAnywhere) float HeightOffset = 0.f;
    /** Horizontal camera-facing offset in cm, sampled once to avoid per-frame work. */
    UPROPERTY(EditAnywhere) float SurfaceOffset = 0.f;
};

/** Enemy status lifetime is owned by GAS; this component supplies tuning and presentation. */
UCLASS(ClassGroup=(Combat))
class UMBRA_API UUmbraEnemyStatusComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UUmbraEnemyStatusComponent();
    void Initialize(UAbilitySystemComponent* InASC);
    void ReceiveSettledHit(const FGameplayEffectSpec& Spec, bool bPoisonedBeforeHit = false, float HealthDamage = 0.f,
        bool bFrozenBeforeHit = false, bool bBurningBeforeHit = false);
    uint32 GetThermalRemovalCount() const { return ThermalRemovalCount; }
    /** Seconds; skill-authored periodic payloads retain their own interval. */
    UPROPERTY(EditDefaultsOnly, Category="Status", meta=(ClampMin="0.01")) float StatusDamageInterval = 1.f;
    UPROPERTY(EditDefaultsOnly, Category="Status", meta=(ClampMin="0")) float ThermalStunDuration = 1.f;
    void ClearStatuses();
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    /** Seconds. Enemy Blueprint defaults override these prototype values; zero disables application. */
    UPROPERTY(EditDefaultsOnly, Category="Status", meta=(ClampMin="0", Units="s")) float FrozenDuration = 5.f;
    UPROPERTY(EditDefaultsOnly, Category="Status", meta=(ClampMin="0", Units="s")) float BurningDuration = 7.5f;
    UPROPERTY(EditDefaultsOnly, Category="Status", meta=(ClampMin="0", Units="s")) float PoisonedDuration = 10.f;
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TObjectPtr<UNiagaraSystem> FrozenEffect;
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TObjectPtr<UNiagaraSystem> BurningEffect;
    /** When configured, replaces the legacy single BurningEffect. BP owns all assets/tuning. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TArray<FUmbraBurningAttachment> BurningAttachments;
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TObjectPtr<UNiagaraSystem> PoisonedEffect;
    /** Both set: use the approved baked card instead of the legacy fluid system. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation|Baked Poison") TObjectPtr<class UStaticMesh> PoisonedBakedMesh;
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation|Baked Poison") TObjectPtr<class UMaterialInterface> PoisonedBakedMaterial;
    /** World-space card width in cm; the authored plane is 100cm wide. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation|Baked Poison", meta=(ClampMin="1", Units="cm")) float PoisonedBakedSize = 260.f;
    /** Opt-in approved poison composition; empty retains legacy attachment settings. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TMap<FName, float> PoisonedEffectParameters;
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation", meta=(ClampMin="0", Units="s")) float PoisonedFadeIn = .8f;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    /** Centimeters relative to the capsule origin; scale is relative to the owner. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") FVector EffectOffset = FVector::ZeroVector;
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") FVector EffectScale = FVector::OneVector;
    /** Serialized migration compatibility only; runtime uses PoisonFireDamageMultiplier. */
    UPROPERTY() float PoisonFireDamage = 35.f;
    /** Fraction of the triggering skill's resolved elemental base + cast AP contribution. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire", meta=(ClampMin="0")) float PoisonFireDamageMultiplier = .5f;
    /** Review opt-in; leave disabled on production BPs until motion/range approval. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire|Chain") bool bEnablePoisonFireChain = false;
    /** Main flame's measured horizontal radius divided by User.EXP_Size; excludes sparks. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire|Chain", meta=(ClampMin="0.01")) float PoisonFireVisualRadiusRatio = .5f;
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire|Chain", meta=(ClampMin="0.01", Units="s")) float PoisonFireChainDelay = .12f;
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire|Chain", meta=(ClampMin="0", Units="cm/s")) float PoisonFirePushSpeed = 150.f;
    /** Approved short launch; recovery timing comes from the enemy recovery profile. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire", meta=(ClampMin="0", Units="cm/s")) float PoisonFireLaunchSpeed = 300.f;
    float GetPoisonFireEffectiveRadius() const;
    /** Centimeters, actor-center sphere; each living enemy once, including the ignited enemy. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire", meta=(ClampMin="0")) float PoisonFireRadius = 220.f;
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire", meta=(ClampMin="0")) float PoisonFireMinimumInterval = .15f;
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire") TObjectPtr<class UUmbraDamageRules> PoisonFireDamageRules;
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire") TObjectPtr<UNiagaraSystem> PoisonFireEffect;
    /** Cosmetic overrides, applied before activation; never derived from damage radius. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire") TMap<FName, float> PoisonFireEffectParameters;
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire") FVector PoisonFireEffectScale = FVector::OneVector;
    /** Seconds; bounds systems whose emitters finish but whose system stays active. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire", meta=(ClampMin="0.1")) float PoisonFireEffectLifetime = 2.f;
    /** Diagnostic count of committed reactions; no damage is calculated by presentation. */
    uint32 GetPoisonFireCount() const { return PoisonFireCount; }
    /** Project-authored cosmetic classes. They never own movement, duration, or damage. */
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TSubclassOf<class AUmbraElementalVisual> FrozenPresentationClass;
    UPROPERTY(EditDefaultsOnly, Category="Status|Poison Fire") TSubclassOf<class AUmbraElementalVisual> PoisonFirePresentationClass;
private:
    bool StartPoisonFireChain(const FUmbraDamageRequest& Damage, UAbilitySystemComponent* Source);
    bool ReservePoisonFireChainNode(const TSharedRef<FUmbraPoisonFireChain>& Chain);
    static void ResolvePoisonFireChainNode(TSharedRef<FUmbraPoisonFireChain> Chain, TWeakObjectPtr<UUmbraEnemyStatusComponent> Node);
    uint32 ThermalRemovalCount = 0;
    UPROPERTY(Transient) TObjectPtr<class AUmbraElementalVisual> FrozenPresentation;
    bool TryPoisonFireReaction(const FGameplayEffectSpec& Spec, bool bFireOnPoison, bool bPoisonOnFire, float HealthDamage);
    UFUNCTION(NetMulticast, Unreliable) void MulticastPoisonFirePresentation(FVector Origin, float Radius);
    double LastPoisonFireTime = -1.e30;
    uint64 LastPoisonFireFrame = MAX_uint64;
    uint32 PoisonFireCount = 0;
    void OnStatusChanged(FGameplayTag Tag, int32 Count);
    void RefreshPresentation();
    TWeakObjectPtr<UAbilitySystemComponent> ASC;
    TArray<FDelegateHandle> TagHandles;
    UPROPERTY(Transient) TArray<TObjectPtr<UNiagaraComponent>> Effects;
    UPROPERTY(Transient) TArray<TObjectPtr<UNiagaraComponent>> BurningParts;
    UPROPERTY(Transient) TObjectPtr<class UStaticMeshComponent> PoisonedBakedVisual;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> PoisonedBakedMID;
    void RefreshBakedPoison(bool bActive);
    void TickBakedPoison(float DeltaTime);
    void ClearBurningPresentation();
    bool bBurningPresentationStarted = false;
    float PoisonedPresentationAge = 0.f;
    bool bFrozen = false;
    bool bWasAnimationPaused = false;
    uint8 PreviousMovementMode = 0;
    uint8 PreviousCustomMode = 0;
};
