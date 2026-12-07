// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "AbilitySystemInterface.h"
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameplayTagContainer.h"
#include "UmbraPlayerCharacter.generated.h"

class UCameraComponent;
class UAnimSequence;
struct FOnAttributeChangeData;
class UUmbraAudioComponent;
class UInputAction;
class USpringArmComponent;
class UAbilitySystemComponent;
struct FInputActionValue;

/** Enhanced Input action associated with a GAS input tag. */
USTRUCT(BlueprintType)
struct FUmbraTaggedInputAction
{
	GENERATED_BODY()

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> InputAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input", meta = (Categories = "Input"))
	FGameplayTag InputTag;
};

/**
 * Minimal top-down player character for the Umbra prototype.
 * Asset references and presentation are configured by a derived Blueprint.
 */
UCLASS()
class UMBRA_API AUmbraPlayerCharacter : public ACharacter, public IAbilitySystemInterface
{
	GENERATED_BODY()

public:
	AUmbraPlayerCharacter();
	UFUNCTION(BlueprintPure, Category = "Combat|Death")
	bool IsDead() const { return bIsDead; }
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Audio") TObjectPtr<UUmbraAudioComponent> AudioEvents;
	virtual void Tick(float DeltaSeconds) override;
	virtual void PossessedBy(AController* NewController) override;
	virtual void OnRep_PlayerState() override;
	virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;

	/** Applies movement input toward a world-space location. */
	void MoveTowardWorldLocation(const FVector& WorldLocation);

	/** Per-hero opt-in for coasting to a ground-click target with separate braking friction. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement|Auto Move")
	bool bUsePredictiveAutoMoveBraking = false;

	/** Gives one attack instance exclusive stationary-facing ownership. */
	void BeginPrimaryAttackFacing(uint32 AttackInstanceId, const FVector& WorldLocation, float WindupSeconds = 0.f);
    /** Opt-in only: finish the turn within the captured windup; zero preserves existing heroes. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Animation|Attack", meta=(ClampMin="0", Units="s"))
    float PrimaryAttackTurnDuration = 0.f;

	/** Returns facing to CharacterMovement without changing the actor's current rotation. */
	void EndPrimaryAttackFacing(uint32 AttackInstanceId);
    void BeginMobileCastFacing(const FVector& Point, AActor* Target = nullptr);
    // A completed volley can enter the next draw during the authored hold window.
    double BowReadyUntil = 0.;
    double WaveReadyUntil = 0.;
    UFUNCTION(BlueprintPure, Category="Animation") bool IsMobileWavePresentation() const;
    UFUNCTION(BlueprintPure, Category="Animation") bool IsCoreBowPresentation() const;
    UFUNCTION(BlueprintPure, Category="Animation") float GetBowMovementDirection() const { return BowMovementDirection; }
    float BowMovementDirection = 0.f;
    void EndMobileCastFacing();
    FVector GetMobileCastFacingPoint() const { return MobileCastFacingPoint; }

	/** Maximum two-dimensional distance at which a basic attack may begin. */
	float GetPrimaryAttackRange() const;
	bool IsTargetInPrimaryAttackRange(const AActor* TargetActor, float ExtraTolerance = 0.f) const;

	/**
	 * Play-rate scale for start/stop locomotion clips, derived from the GAS-driven MaxWalkSpeed.
	 * Anim Blueprints should read this value instead of duplicating the MoveSpeed attribute.
	 */
	UFUNCTION(BlueprintPure, Category = "Animation|Locomotion")
	float GetLocomotionAnimationPlayRate() const;
	UFUNCTION(BlueprintPure, Category="Animation|Locomotion") float GetCastMovementDirection() const;
	UFUNCTION(BlueprintPure, Category="Animation|Locomotion") float GetCastMovementPlayRate() const;
	UFUNCTION(BlueprintPure, Category="Animation|Locomotion") bool UseDirectionalCastLocomotion() const;

	/** Returns the movement-facing yaw rate for a given MoveSpeed without changing the character. */
	UFUNCTION(BlueprintPure, Category = "Movement|Rotation")
	float CalculateMovementYawRate(float MoveSpeed) const;

	/** Called by the ASC's MoveSpeed delegate; does not take over attack-facing ownership. */
	void ApplyMoveSpeedDrivenYawRate(float MoveSpeed);

	/** Requests the existing GAS basic-attack ability against the selected target. */
	bool TryActivatePrimaryAttack(AActor* TargetActor, bool bContinueAttacking = false);
	/** Authority-side target validation for the owned ASC's attack intent RPC. */
	void ReceivePrimaryAttackIntent(AActor* TargetActor, bool bCombo, bool bContinueAttacking);
	void StopPrimaryAttackContinuation();
	bool ShouldContinuePrimaryAttack() const { return bContinuePrimaryAttack; }

	/** Target consumed by the active basic-attack ability for facing. */
	AActor* GetPrimaryAttackTarget() const { return PrimaryAttackTarget.Get(); }
	void ClearPrimaryAttackTarget() { PrimaryAttackTarget.Reset(); }

	/** Whether movement input is accepted. False while the initial spawn animation is playing. */
	UFUNCTION(BlueprintPure, Category = "Movement")
	bool IsMovementEnabled() const { return bMovementEnabled; }

	/** Backward-compatible animation hook. Movement now starts enabled, so this normally has no work to do. */
	UFUNCTION(BlueprintCallable, Category = "Animation|Spawn")
	void FinishSpawnAnimation();

	/** Returns the fixed top-down camera boom. */
	USpringArmComponent* GetCameraBoom() const { return CameraBoom; }

	/** Returns the top-down camera. */
	UCameraComponent* GetTopDownCamera() const { return TopDownCamera; }

protected:
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	/** Blueprint-selected full-body sequence; plays once and holds its final pose. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation|Death")
	TObjectPtr<UAnimSequence> DeathAnimation;

	UFUNCTION(BlueprintImplementableEvent, Category = "Combat|Death")
	void OnDeathStarted();

	virtual void BeginPlay() override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

	/** Two-dimensional movement action configured by the derived Blueprint. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> MoveAction;

	/** Ability input actions forwarded to the ASC by gameplay tag. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input|Abilities")
	TArray<FUmbraTaggedInputAction> AbilityInputActions;

	/** Maximum two-dimensional distance to the selected target before attacking. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Combat|Basic Attack", meta = (ClampMin = "0.0", UIMin = "0.0"))
	float PrimaryAttackRange = 200.0f;
    /** Ranged characters seek a clear firing line instead of firing repeatedly through cover. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Combat|Basic Attack") bool bRequirePrimaryAttackSight = false;

	/** MaxWalkSpeed at which locomotion start/stop animations play at their authored 1x rate. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation|Locomotion",
		meta = (ClampMin = "1.0", UIMin = "1.0", Units = "cm/s",
			ToolTip = "Set this to the movement speed for which the locomotion clips were authored."))
	float LocomotionAnimationReferenceSpeed = 500.f;

    /** Optional core-bow cycle calibration in cm/s: forward, sideways, backward. Zero keeps legacy pacing. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Animation|Locomotion")
    FVector BowLocomotionReferenceSpeeds = FVector::ZeroVector;

	/** Lower safety bound applied to the Anim Blueprint locomotion play-rate output. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation|Locomotion",
		meta = (ClampMin = "0.05", ClampMax = "10.0", UIMin = "0.1", UIMax = "2.0", Units = "x"))
	float MinLocomotionAnimationPlayRate = 0.25f;

	/** Upper safety bound applied to the Anim Blueprint locomotion play-rate output. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation|Locomotion",
		meta = (ClampMin = "0.05", ClampMax = "10.0", UIMin = "1.0", UIMax = "5.0", Units = "x"))
	float MaxLocomotionAnimationPlayRate = 3.f;

	/** CharacterMovement yaw rate at LocomotionAnimationReferenceSpeed. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Movement|Rotation",
		meta = (ClampMin = "0.0", UIMin = "0.0", Units = "deg/s",
			ToolTip = "Yaw turn rate at the shared locomotion reference speed; higher MoveSpeed scales it proportionally."))
	float BaseMovementYawRate = 600.f;

	/** Safety ceiling for speed-driven CharacterMovement yaw rotation. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Movement|Rotation",
		meta = (ClampMin = "0.0", UIMin = "0.0", Units = "deg/s",
			ToolTip = "Maximum CharacterMovement RotationRate.Yaw after MoveSpeed scaling."))
	float MaxMovementYawRate = 1800.f;

private:
	void HandleHealthChanged(const FOnAttributeChangeData& ChangeData);
	void ApplyDeathState();
	void ApplyDeathAbilityState();
	UFUNCTION()
	void OnRep_IsDead();
	UPROPERTY(ReplicatedUsing = OnRep_IsDead)
	bool bIsDead = false;
	bool bDeathStateApplied = false;
	TWeakObjectPtr<UAbilitySystemComponent> BoundHealthASC;
	FDelegateHandle HealthChangedHandle;
	void Move(const FInputActionValue& Value);
	void AbilityInputTagPressed(FGameplayTag InputTag);
	void AbilityInputTagReleased(FGameplayTag InputTag);
	void InitializeAbilitySystem();

	uint32 PrimaryAttackFacingInstanceId = 0;
    float AttackTurnStartYaw = 0.f;
    float AttackTurnTargetYaw = 0.f;
    float AttackTurnElapsed = 0.f;
    float AttackTurnDuration = 0.f;
    UPROPERTY(Replicated) bool bMobileCastFacing = false;
    UPROPERTY(Replicated) TObjectPtr<AActor> MobileCastFacingActor;
    UPROPERTY(Replicated) FVector MobileCastFacingPoint = FVector::ZeroVector;
	bool bMovementEnabled = true;
	bool bContinuePrimaryAttack = false;
	TWeakObjectPtr<AActor> PrimaryAttackTarget;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UCameraComponent> TopDownCamera;
};
