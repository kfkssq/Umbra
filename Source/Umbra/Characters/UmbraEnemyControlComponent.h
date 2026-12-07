#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Characters/UmbraEnemyReactionTypes.h"
#include "UmbraEnemyControlComponent.generated.h"
class UAnimMontage;
class UAnimSequenceBase;
class UAnimSequence;
class UUmbraEnemyRecoveryProfile;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UDecalComponent;
UENUM(BlueprintType)
enum class EUmbraEnemyControlState : uint8 { None, Pulled, Staggered, Airborne, Knockback, FallingDown, Landing, Downed, GettingUp, Stunned };

UENUM()
enum class EUmbraEnemyHitDirection : uint8 { Front, Back, Left, Right };

USTRUCT()
struct FUmbraEnemyControlFrame
{
    GENERATED_BODY()
    UPROPERTY() EUmbraEnemyControlState State = EUmbraEnemyControlState::None;
    UPROPERTY() float StartedAt = 0.f;
    UPROPERTY() float Duration = 0.f;
    UPROPERTY() uint32 Revision = 0;
    /** Incoming side, captured before movement; replicated so clients select the same pose. */
    UPROPERTY() EUmbraEnemyHitDirection HitDirection = EUmbraEnemyHitDirection::Front;
};

/** Server movement/control with replicated presentation; never changes health or death state. */
UCLASS(ClassGroup=(Combat))
class UMBRA_API UUmbraEnemyControlComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UUmbraEnemyControlComponent();
    /** Opt-in: settled hits own reactions; ordinary hit montages must not interrupt attacks. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Control|Poise") bool bUsePoiseReactions=false;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Control|Poise",meta=(ClampMin="0",Units="s")) float HitReactionCooldown=.65f;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Control|Poise",meta=(ClampMin="0",Units="cm/s")) float BrokenPoiseKnockbackSpeed=500.f;
    bool CanReceivePoiseReaction() const;
    void ReceivePoiseHit(FVector Origin);
    /** Explosion upgrades light recoil; never restarts airborne/downed recovery. */
    void ReceiveExplosionLaunch(FVector Velocity);
    bool OwnsControlChain(const AActor* Source,const FGuid& CastId) const;
    bool ApplyHitReaction(const FUmbraHitReactionConfig& Config,AActor* Source,FVector Origin,FVector Facing,const FGuid& CastId);
    bool Pull(AActor* Source,FVector Center,float Duration,float Speed,float StopRadius,float Acceleration,bool bMatchRemainingTime=false);
    /** Opt-in smooth braking; authored enemy defaults select supported gaits. */
    UPROPERTY(EditAnywhere, Category="Control|Pull") bool bSmoothPull=false;
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Pull") TObjectPtr<UMaterialInterface> PullIndicatorMaterial;
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Pull",meta=(ClampMin="1",Units="cm")) float PullIndicatorRadius=45.f;
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Pull",meta=(ClampMin="0",Units="s")) float PullIndicatorFadeDuration=.2f;
    FVector GetPullVisualVelocity() const { return PullVisualVelocity; }
    void Stagger(float Duration);
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Control") void Stun(float Duration);
    /** Optional same-skeleton loop. Unassigned until visual review approves the candidate. */
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UAnimSequence> StunAnimation;
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Control") void Launch(FVector Velocity, bool bInterruptGroundRecovery = false);
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Control") void Knockdown(float HoldDuration = -1.f);
    UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Control") void Knockback(FVector Velocity);
    void CancelPull(AActor* Source);
    void ClearForFreeze();
    void ClearForDeath() { ClearControl(); }
    UFUNCTION(BlueprintPure) bool IsControlled() const { return State!=EUmbraEnemyControlState::None; }
    UPROPERTY(BlueprintReadOnly) EUmbraEnemyControlState State=EUmbraEnemyControlState::None;
    /** Null preserves the legacy enemy response. Profile defaults are overridden by explicit skill requests, then clamped. */
    UPROPERTY(EditDefaultsOnly,BlueprintReadOnly,Category="Presentation") TObjectPtr<UUmbraEnemyRecoveryProfile> RecoveryProfile;
    UAnimSequence* GetControlAnimation() const;
    float GetControlAnimationTime() const;
    bool ShouldPreserveDeathPose() const;
    /** Existing same-skeleton hit reaction; additive sequences play through the enemy ABP slot. */
    UPROPERTY(EditDefaultsOnly,Category="Presentation") TObjectPtr<UAnimSequenceBase> StaggerAnimation;
    virtual void TickComponent(float Delta,ELevelTick Tick,FActorComponentTickFunction* Function) override;
    virtual void EndPlay(EEndPlayReason::Type Reason) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Props) const override;
private:
    bool BeginControl(EUmbraEnemyControlState NewState,float Duration);
    void ClearControl();
    UFUNCTION() void OnRep_State();
    UPROPERTY(ReplicatedUsing=OnRep_State) FUmbraEnemyControlFrame ControlFrame;
    void SetPhase(EUmbraEnemyControlState NewState, float Duration);
    bool HasRecovery() const;
    UAnimSequence* GetKnockbackAnimation() const;
    float ServerTime() const;
    float ClipDuration(UAnimSequence* Clip) const;
    void UpdatePose(float Delta);
    void UpdatePullIndicator(float Delta);
    void DestroyPullIndicator();
    UPROPERTY(Transient) TObjectPtr<UDecalComponent> PullIndicator;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> PullIndicatorMID;
    float PullIndicatorStrength=0.f;
    UPROPERTY(Transient) TObjectPtr<UAnimMontage> StaggerMontage;
    TWeakObjectPtr<AActor> PullSource;
    FVector PullCenter;
    FVector PullVisualVelocity=FVector::ZeroVector;
    float PullSpeed=0,PullStopRadius=0,PullAcceleration=0,PullVelocity=0,PullStartDistance=1,Remaining=0,PoseAge=0;
    bool bPullMatchRemainingTime=false;
    bool bOwnsStun=false;
    FVector KnockbackVelocity=FVector::ZeroVector;
    float FloorHold=0.f;
    bool bWasFalling=false;
    bool bRecoveryFrozen=false;
    double NextPoiseReaction=0.;
    FGuid ControlCastId;
    TWeakObjectPtr<AActor> ControlSource;
};

