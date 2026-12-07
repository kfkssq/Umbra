#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "GameplayAbilitySpecHandle.h"
#include "GameplayTagContainer.h"
#include "UmbraSkillTargetingComponent.generated.h"
class UUmbraSweepDefinition;
class UUmbraSweepAbility;
class ACharacter;
class UDecalComponent;
class UMaterialInstanceDynamic;

/** Local aim presentation; confirmation is revalidated on the owning controller's server. */
UCLASS(ClassGroup=(Skills))
class UMBRA_API UUmbraSkillTargetingComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UUmbraSkillTargetingComponent();
    void BeginRecoveryAim(UUmbraSweepAbility* Ability, FGameplayAbilitySpecHandle Handle, const UUmbraSweepDefinition* Data);
    void EndRecoveryAim(FGameplayAbilitySpecHandle Handle);
    static bool EvaluateRecoveryTarget(ACharacter* Character, const UUmbraSweepDefinition* Data,
        const FVector& Requested, FVector& Ground, FText& Reason, bool bProjectPreview = false);
    bool HandleSkillInput(FGameplayTag Tag);
    UFUNCTION(BlueprintPure) bool IsWaveAttackMode() const;
    bool IsPrimaryModeFor(const UUmbraSweepDefinition* Data) const { return Data && FindWaveAttackDefinition()==Data; }
    bool IsPrimaryModeInput(FGameplayTag Input) const { return PrimaryModeInput.IsValid() && PrimaryModeInput==Input; }
    float GetWaveAttackRange() const;
    bool TryWavePrimaryAttack(AActor* Target = nullptr);
    bool IsCoreBowMode() const;
    bool IsMobilePrimaryMode() const;
    bool HasActiveMobilePrimaryCast() const;
    UFUNCTION(Server, Reliable) void ServerCancelMobilePrimaryCast();
    bool HasActiveCoreBowCast() const;
    UFUNCTION(Server, Reliable) void ServerCancelCoreBowCast();
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    bool HandlePointerKey(FKey Key, EInputEvent Event);
    UFUNCTION(BlueprintCallable) void CancelTargeting();
    /** Clear aim and controller-owned attack mode before replacing the local avatar. */
    void ResetForCharacterSwitch();
    UFUNCTION(BlueprintCallable) void ConfirmTargeting();
    UFUNCTION(BlueprintPure) bool IsTargeting() const { return Definition != nullptr; }
    UPROPERTY(BlueprintReadOnly) FVector AimLocation;
    UPROPERTY(BlueprintReadOnly) bool bValidTarget = false;
    UPROPERTY(BlueprintReadOnly) FText TargetStatus;
    /** Also used by authority at confirmation and takeoff. bClamp only for local cursor selection. */
    static bool EvaluateTarget(ACharacter* Character, const UUmbraSweepDefinition* Data, const FVector& Requested,
        bool bClamp, FVector& Ground, FText& Reason);
    /** Shared ground projection for composite preview and authoritative impact. Ignores pawns. */
    static bool ResolveLeapImpactGround(ACharacter* Character, const UUmbraSweepDefinition* Data,
        const FVector& Landing, const FVector& Facing, FVector& Impact);
    UFUNCTION(BlueprintCallable) bool UpdateTargetLocation(FVector Requested);
    virtual void TickComponent(float Delta, ELevelTick Tick, FActorComponentTickFunction* Function) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    UFUNCTION(Client, Reliable) void ClientBeginRecoveryAim(FGameplayAbilitySpecHandle Handle, const UUmbraSweepDefinition* Data, uint32 Token);
    UFUNCTION(Client, Reliable) void ClientEndRecoveryAim(uint32 Token);
    UFUNCTION(Server, Reliable) void ServerConfirmRecovery(FVector_NetQuantize Location, uint32 Request, uint32 Token);
    UFUNCTION(Server, Reliable) void ServerCancelRecovery(uint32 Token);
    TWeakObjectPtr<UUmbraSweepAbility> RecoveryAbility;
    FGameplayAbilitySpecHandle RecoveryHandle;
    uint32 RecoveryTokenSerial = 0;
    uint32 ServerRecoveryToken = 0;
    uint32 LocalRecoveryToken = 0;
    bool bRecoveryAim = false;
    UFUNCTION(Server, Reliable) void ServerConfirm(FGameplayAbilitySpecHandle Handle, FVector_NetQuantize Location, uint32 Request, AActor* Target);
    UFUNCTION(Client, Reliable) void ClientConfirmResult(uint32 Request, bool bAccepted, const FText& Reason);
    bool IsPointerOverUI() const;
    UUmbraSweepDefinition* FindWaveAttackDefinition(FGameplayAbilitySpecHandle* Handle = nullptr) const;
    UFUNCTION(Server, Reliable) void ServerSetWaveAttackMode(FGameplayTag Input);
    UFUNCTION(Client, Reliable) void ClientWaveAttackMode(FGameplayTag Input);
    UFUNCTION() void OnRep_WaveAttackMode();
    UPROPERTY(ReplicatedUsing=OnRep_WaveAttackMode) FGameplayTag PrimaryModeInput;
    bool UpdateCursorTarget();
    void UpdateIndicators();
    void UpdateProjectilePrediction();
    UPROPERTY(Transient) TObjectPtr<AActor> PredictionActor;
    UPROPERTY(Transient) TArray<TObjectPtr<UDecalComponent>> SidePredictionDecals;
    UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> SidePredictionMaterials;
    UPROPERTY(Transient) TObjectPtr<UDecalComponent> PredictionDecal;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> PredictionMaterial;
    UPROPERTY(Transient) TObjectPtr<UUmbraSweepDefinition> PredictionDefinition;
    FVector PredictionForward = FVector::ForwardVector;
    FVector PredictionAimPoint = FVector::ZeroVector;
    double PredictionLockUntil = 0.;
    UPROPERTY(Transient) TObjectPtr<UUmbraSweepDefinition> Definition;
    UPROPERTY(Transient) TObjectPtr<AActor> IndicatorActor;
    UPROPERTY(Transient) TObjectPtr<UDecalComponent> RangeDecal;
    UPROPERTY(Transient) TObjectPtr<UDecalComponent> ImpactDecal;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> RangeMaterial;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> ImpactMaterial;
    UPROPERTY(Transient) TObjectPtr<class UUmbraTargetingPrompt> Prompt;
    FGameplayAbilitySpecHandle SpecHandle;
    TWeakObjectPtr<APawn> AimingPawn;
    TSet<FKey> ConsumedKeys;
    uint32 Serial = 0;
    bool bPending = false;
    TWeakObjectPtr<AActor> PrimaryAimActor;
};
