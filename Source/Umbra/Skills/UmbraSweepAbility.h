#pragma once

#include "CoreMinimal.h"
#include "AbilitySystem/UmbraGameplayAbility.h"
#include "GameplayEffect.h"
#include "Skills/UmbraSkillDamage.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "UmbraSweepAbility.generated.h"

class UUmbraSweepDefinition;
class UAbilityTask_PlayMontageAndWait;
class UAbilityTask_ApplyRootMotionJumpForce;

UCLASS()
class UMBRA_API UUmbraSwordStormEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraSwordStormEffect();
};

UCLASS()
class UMBRA_API UUmbraMobileCastEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraMobileCastEffect();
};

UCLASS()
class UMBRA_API UUmbraSkillCostEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraSkillCostEffect();
};

UCLASS()
class UMBRA_API UUmbraSkillCooldownEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraSkillCooldownEffect();
};

UCLASS()
class UMBRA_API UUmbraSkillGuardEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraSkillGuardEffect();
};

UCLASS()
class UMBRA_API UUmbraSkillFocusEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraSkillFocusEffect();
};

UCLASS()
class UMBRA_API UUmbraSkillHealEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraSkillHealEffect();
};

/** Data-driven melee skill executor. The legacy class name preserves existing asset references. */
UCLASS()
class UMBRA_API UUmbraSweepAbility : public UUmbraGameplayAbility
{
    GENERATED_BODY()
public:
    UUmbraSweepAbility();
    bool ConfirmRecoveryTarget(const FVector& Requested, FText& Reason);
    void CancelRecoveryTarget();
    virtual void InputPressed(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo, const FGameplayAbilityActivationInfo ActivationInfo) override;
    virtual void InputReleased(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
        const FGameplayAbilityActivationInfo ActivationInfo) override;
    virtual bool CanActivateAbility(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
        const FGameplayTagContainer* SourceTags=nullptr, const FGameplayTagContainer* TargetTags=nullptr,
        FGameplayTagContainer* OptionalRelevantTags=nullptr) const override;
    virtual bool CheckCost(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo, FGameplayTagContainer* Tags=nullptr) const override;
    virtual bool CheckCooldown(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo, FGameplayTagContainer* Tags=nullptr) const override;
    virtual void ApplyCost(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo, FGameplayAbilityActivationInfo ActivationInfo) const override;
    virtual void ApplyCooldown(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo, FGameplayAbilityActivationInfo ActivationInfo) const override;
    virtual void ActivateAbility(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
        FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;
    virtual void EndAbility(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
        FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;
private:
    const UUmbraSweepDefinition* FindDefinition(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo) const;
    void Strike();
    void FinishWindup();
    void ReleaseSpeedScaledProjectile();
    FVector CastPhaseDurations = FVector::ZeroVector;
    void DamagePulse();
    void LaunchProjectile();
    void ReleaseBowArrow();
    TWeakObjectPtr<AActor> BowAimActor;
    bool bBowActorTargeted = false;
    void AdvanceBowPhase();
    void StartBowPhase(int32 Phase);
    int32 BowPhase = 0;
    double BowPhaseDeadline = 0.;
    bool bAdvancingBowPhases = false;
    float BowDrawDuration = 0.f;
    float BowReleaseDuration = 0.f;
    float BowRecoverDuration = 0.f;
    bool bBowMovementPending = false;
    bool bBowCooldownCommitted = false;
    int32 BowArrowsReleased = 0;
    int32 BowCastArrowCount = 1;
    float BowCastSpeed = 1.f;
    float BowCastInterval = .4f;
    double BowFirstReleaseTime = 0.;
    bool bBowMontageEnded = false;
    FUmbraDamageRequest BowCastRequest{EUmbraDamageSource::Skill};
    void BeginGuard();
    void BeginSkyRecovery();
    void BeginRecoveryPull();
    void UpdateRecoveryPull();
    FTimerHandle RecoveryPullTimer;
    FVector RecoveryPullCenter;
    float RecoveryPullEndsAt=0;
    TArray<TWeakObjectPtr<class UUmbraEnemyControlComponent>> RecoveryPulledEnemies;
    void AwaitRecoveryTarget();
    void DescendSkyRecovery();
    UFUNCTION() void SkyRecoveryLanded(const FHitResult& Hit);
    bool CheckSkyRecoveryPath(FVector Start, FVector End) const;
    FVector SkyRecoveryGround;
    FVector SkyRecoveryReturn;
    FVector SkyRecoveryLanding;
    bool bWaitingRecoveryTarget = false;
    bool bSkyRecoveryStarted = false;
    bool bSkyRecoveryTeleported = false;

    UFUNCTION() void Landed();
    UFUNCTION() void TargetLeapArrived();
    UFUNCTION() void TargetLeapLanded(const FHitResult& Hit);
    UPROPERTY() TObjectPtr<class UAbilityTask_ApplyRootMotionMoveToForce> TargetLeapTask;
    FVector ConfirmedGround;
    FVector LeapImpactGround;
    UPROPERTY() TObjectPtr<class UCurveVector> RuntimeLeapCurve;
    void IgnoreLeapPawnCollision();
    void RestoreLeapPawnCollision();
    bool bLeapCollisionIgnored = false;
    ECollisionResponse SavedCapsulePawnResponse = ECR_Block;
    ECollisionResponse SavedMeshPawnResponse = ECR_Block;
    TArray<TWeakObjectPtr<AActor>> IgnoredLeapPawns;
    UFUNCTION() void MontageCompleted();
    UFUNCTION() void Complete();
    UFUNCTION() void Interrupt();
    UFUNCTION() void MovementRequested(FGameplayEventData Event);
    UPROPERTY() TObjectPtr<const UUmbraSweepDefinition> ActiveDefinition;
    UPROPERTY() FUmbraSkillDamageSnapshot CastDamage;
    UPROPERTY() TObjectPtr<UAbilityTask_PlayMontageAndWait> MontageTask;
    UPROPERTY() TObjectPtr<UAbilityTask_ApplyRootMotionJumpForce> LeapTask;
    FVector Origin;
    FVector Forward;
    FTimerHandle StrikeTimer;
    FTimerHandle WindupTimer;
    FTimerHandle FinishTimer;
    FActiveGameplayEffectHandle GuardHandle;
    FActiveGameplayEffectHandle LeapArmorHandle;
    FActiveGameplayEffectHandle StormHandle;
    UPROPERTY() TObjectPtr<class AUmbraOrbitSword> OrbitSword;
    bool bOrbitInputReleased = false;
    int32 PulsesRemaining = 0;
    bool bLanded = false;
    double ActivationStartTime = 0.;
    bool bStruck = false;
    bool bEnding = false;
    bool bExecuteMovement = false;
    bool bRestoreCastOrientation = false;
    bool bPreviousOrientToMovement = true;
    bool bChannelReleased = false;
};
