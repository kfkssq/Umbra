// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "AbilitySystemComponent.h"
#include "GameplayTagContainer.h"
#include "TimerManager.h"
#include "Skills/UmbraSkillDamage.h"
#include "UmbraAbilitySystemComponent.generated.h"

class UGameplayEffect;
struct FUmbraDebugInitialAttributes;
class UUmbraAbilitySystemComponent;
DECLARE_MULTICAST_DELEGATE_TwoParams(FUmbraAbilitySystemLifecycle, UUmbraAbilitySystemComponent*, bool);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FUmbraLuckyHit, AActor*, Target, float, SettledLoss);

/** Presentation snapshot of the authoritative shield timer, not a second gameplay timer. */
USTRUCT()
struct FUmbraGuardPresentationTime
{
    GENERATED_BODY()
    UPROPERTY() TObjectPtr<const class UUmbraSweepDefinition> Definition;
    UPROPERTY() float Duration = 0.f;
    UPROPERTY() float InitialShield = 0.f;
    UPROPERTY() double EndsAt = 0.;
};

/** Ability system component shared by Umbra player ability owners. */
UCLASS()
class UMBRA_API UUmbraAbilitySystemComponent : public UAbilitySystemComponent
{
	GENERATED_BODY()

public:
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
    bool ReadSkillEffectTime(const class UUmbraSweepDefinition* Definition, float& Remaining, float& Duration) const;
    float GetGuardInitialShield() const { return GuardPresentationTime.InitialShield; }
    float GetGuardRemainingTime() const;
    /** Authority only; one event per settled direct hit, independent of critical strikes. */
    UPROPERTY(BlueprintAssignable, Category="Combat") FUmbraLuckyHit OnLuckyHit;
    void NotifyLuckyHit(AActor* Target, float SettledLoss);
    float GetHastedCooldown(float BaseSeconds) const;
    float ScaleActiveHealing(float BaseAmount) const;
private:
    void StartSecondaryRecovery();
    void StopSecondaryRecovery();
    void PulseSecondaryRecovery();
    FTimerHandle SecondaryRecoveryTimer;
    double LastSecondaryRecoveryTime = 0.;
public:
    void TrackFocusVisual(FActiveGameplayEffectHandle Handle, const class UUmbraSweepDefinition* Definition, const FUmbraSkillDamageSnapshot& School = {});
    bool ReadFocusEnchantment(EUmbraWeaponDamageType& Element, float& Coefficient, float* Base = nullptr) const;
    bool ReadFocusStatusPayload(FUmbraSkillDamageSnapshot& Out, const class UUmbraSweepDefinition*& Definition) const;
    void ClearFocusVisual();
    const class UUmbraSweepDefinition* GetActiveFocusDefinition() const;
    class AUmbraFocusVisual* GetActiveFocusVisual() const;
private:
    void HandleFocusRemoved(const FGameplayEffectRemovalInfo& Info);
    FActiveGameplayEffectHandle FocusVisualEffect;
    FUmbraSkillDamageSnapshot FocusSchool;
    float FocusAPCoefficient=0.f;
    float FocusBase=0.f;
    FActiveGameplayEffectHandle GuardStatsEffect;
    bool bGuardFire=false;
    TWeakObjectPtr<class UNiagaraComponent> GuardOrbitVisual;
    TWeakObjectPtr<class UNiagaraComponent> GuardShellVisual;
    FDelegateHandle FocusRemovedDelegate;
    UPROPERTY(Transient) TObjectPtr<class AUmbraFocusVisual> FocusVisual;
public:
    void GrantGuardShield(const class UUmbraSweepDefinition* Definition, float Level = 1.f, const FUmbraSkillDamageSnapshot& School = {});
    void ClearGuardShield();
    void NotifyGuardAbsorbed(bool bBroken);
    UFUNCTION(NetMulticast, Unreliable)
    void MulticastSkillAccent(const class UUmbraSweepDefinition* Definition, class USoundBase* Sound, float VolumeScale = 1.f);
private:
    void ExpireGuardShield();
    double LastShieldSoundTime = -100.;
    UPROPERTY(Transient) TObjectPtr<const class UUmbraSweepDefinition> FocusAudioDefinition;
    TMap<FName, TWeakObjectPtr<class UAudioComponent>> SkillCastSounds;
    void PlaySkillCastSound(const class UUmbraSweepDefinition* Definition, class USoundBase* Sound);
public:
private:
    UPROPERTY(Transient) TObjectPtr<const class UUmbraSweepDefinition> GuardShieldDefinition;
    FTimerHandle GuardShieldTimer;
    UPROPERTY(Replicated) FUmbraGuardPresentationTime GuardPresentationTime;
public:
	UUmbraAbilitySystemComponent();
    bool IsLeapSkillActive() const;
    /** 3: teleport material timeline, 1: hidden/ascent, 2: visible/apex roar, 0: restore. */
    UFUNCTION(NetMulticast, Reliable) void MulticastRecoveryPhase(const class UUmbraSweepDefinition* Definition, uint8 Phase, FVector Ground, bool bFireSchool = false);


	/** Native lifecycle notification for observers; never initializes attributes. */
	static FUmbraAbilitySystemLifecycle OnLifecycleChanged;
	bool IsActorInfoReady() const { return bActorInfoReady; }
	virtual void InitAbilityActorInfo(AActor* InOwnerActor, AActor* InAvatarActor) override;
	virtual void ClearActorInfo() override;
	virtual void OnUnregister() override;

	/** Authority-only, once per ASC lifetime; call after InitAbilityActorInfo. */
	void InitializeAttributes(TSubclassOf<UGameplayEffect> InitialEffect, const FUmbraDebugInitialAttributes* DebugAttributes = nullptr);

	void AbilityInputTagPressed(const FGameplayTag& InputTag);
	void AbilityInputTagReleased(const FGameplayTag& InputTag);
	void ProcessAbilityInput(float DeltaTime);
	void ClearAbilityInput();
    /** Recall bypasses cooldown/attack occupancy; new summons still use normal GAS activation checks. */
    UFUNCTION(Server, Reliable) void ServerToggleOrbitSword(FGameplayAbilitySpecHandle Handle);
	bool ActivateTargetedLeap(FGameplayAbilitySpecHandle Handle, const FVector& Ground, FText& Reason, AActor* AimActor = nullptr);
	bool ConsumeTargetedLeap(FGameplayAbilitySpecHandle Handle, FVector& Ground);
    AActor* GetPendingSkillAimActor(FGameplayAbilitySpecHandle Handle) const;
	/** Cosmetic multicast only; authoritative hit detection never depends on particle completion. */
	UFUNCTION(NetMulticast, Unreliable)
	void MulticastSkillPresentation(const class UUmbraSweepDefinition* Definition, FVector Location, FRotator Rotation, bool bFireSchool = false);
    UFUNCTION(NetMulticast, Unreliable)
    void MulticastStormHit(const class UUmbraSweepDefinition* Definition, FVector Location, FRotator Rotation, bool bFireSchool = false);
    /** Asset comes from the same cast snapshot that generated the elemental component. */
    UFUNCTION(NetMulticast, Unreliable)
    void MulticastEnchantmentImpact(class UNiagaraSystem* Effect, FVector Location);
	/** Reliable start/stop pair: looping particles must not survive an interrupted ability. */
	UFUNCTION(NetMulticast, Reliable)
	void MulticastSkillActiveEffect(const class UUmbraSweepDefinition* Definition, bool bStart, bool bCancelled = false, bool bFireSchool = false, int32 GuardSchool = -1);

	/** Bounded planar aiming, delivered before GAS activation on this ASC's reliable channel. */
	UFUNCTION(Server, Reliable) void ServerReceiveSkillAim(FVector_NetQuantizeNormal Direction);

	/** Shares the owning player's target/queued combo before GAS activation on the same ASC channel. */
	UFUNCTION(Server, Reliable)
	void ServerReceivePrimaryAttackIntent(AActor* Target, bool bCombo, bool bContinueAttacking);

	/** Stops server-side automatic continuation without cancelling the current strike. */
	UFUNCTION(Server, Reliable)
	void ServerCancelPrimaryAttackContinuation();

	/** Sends the same phase-aware movement-cancel request to predicted and authoritative abilities. */
	void RequestPrimaryAttackMovementCancellation();

	/** Server validates the current attack phase before cancelling or deferring movement. */
	UFUNCTION(Server, Reliable)
	void ServerRequestPrimaryAttackMovementCancellation();

	/** Starts one strike's transient identity without consuming its interval until the first hit window. */
	uint32 BeginPrimaryAttackInstance(float EffectivePeriodSeconds);
	/** Commits the strike-start-based interval when the first hit window proves that the strike was issued. */
	bool CommitPrimaryAttackInterval(uint32 AttackInstanceId);
	/** Invalidates callbacks/notifies for one ended strike while preserving any committed interval. */
	void EndPrimaryAttackInstance(uint32 AttackInstanceId);
	uint32 GetActivePrimaryAttackInstanceId() const { return ActivePrimaryAttackInstanceId; }
	bool IsPrimaryAttackIntervalReady() const;
	float GetPrimaryAttackIntervalRemaining() const;
	/** Records this ASC's basic-attack GE damage at authoritative settlement, capped by pre-hit Health. */
	void RecordPrimaryAttackSettledDamage(float SettledDamage, const AActor* Target);
	bool IsPrimaryAttackDamageMeasurementActive() const { return bPrimaryAttackDamageMeasurementActive; }

private:
    void UpdateRecoveryTeleport();
    bool bRecoveryFire=false;
    UPROPERTY(Transient) TObjectPtr<const class UUmbraSweepDefinition> RecoveryTeleportDefinition;
    UPROPERTY(Transient) TArray<TObjectPtr<class UMaterialInterface>> RecoveryOriginalMaterials;
    FTimerHandle RecoveryTeleportTimer;
    FTimerHandle RecoveryLaunchAudioTimer;
    TWeakObjectPtr<class UAudioComponent> RecoveryLaunchAudio;
    TWeakObjectPtr<class AUmbraPullGroundVisual> RecoveryPullGroundVisual;
    TWeakObjectPtr<class UAudioComponent> RecoveryDescentAudio;
    double RecoveryTeleportStart = 0;
    FVector RecoveryTeleportGround;
    UPROPERTY(Transient) TObjectPtr<class UDecalComponent> RecoveryLandingIndicator;
    bool bRecoveryMaterialsApplied = false;
    float RecoveryOriginalBoundsScale = 1.f;
    bool bRecoveryOriginalCastShadow = true;
    bool bRecoveryAscentSpawned = false;
    UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> RecoveryPillar;
    TWeakObjectPtr<class USceneComponent> RecoveryCameraParent;
    FTransform RecoveryCameraRelative;
    FVector RecoveryCameraGround = FVector::ZeroVector;
    bool bRecoveryPresentationActive = false;
    bool bRecoveryMeshWasHidden = false;
	TMap<FGameplayAbilitySpecHandle, FVector> PendingLeapTargets;
    TMap<FGameplayAbilitySpecHandle, TWeakObjectPtr<AActor>> PendingSkillAimActors;
	TMap<FName, TWeakObjectPtr<class UParticleSystemComponent>> SkillActiveEffects;
	TMap<FName, TWeakObjectPtr<class UNiagaraComponent>> SkillActiveNiagara;
	TMap<FName, TWeakObjectPtr<class UAudioComponent>> SkillActiveSounds;
	TWeakObjectPtr<class UAudioComponent> SkillVoice;
	FName SkillVoiceOwner;
	void PlaySkillVoice(const class UUmbraSweepDefinition* Definition, class USoundBase* Sound);
	void StopSkillAudio();
	void HandleSkillAudioDeath(FGameplayTag Tag, int32 Count);
	FDelegateHandle SkillAudioDeathHandle;
	friend class FUmbraCombatMaintenanceTest;
	void UnbindMoveSpeed();
	void ApplyMoveSpeed();
	void HandleMoveSpeedChanged(const FOnAttributeChangeData& Data);
	void StartPrimaryAttackDamageMeasurement(float DurationSeconds);
	void FinishPrimaryAttackDamageMeasurement(bool bAborted = false);
	FDelegateHandle MoveSpeedHandle;
	FDelegateHandle MoveSpeedBonusHandle;

	bool bActorInfoReady = false;
	bool bAttributesInitialized = false;
	uint32 PrimaryAttackInstanceSerial = 0;
	uint32 ActivePrimaryAttackInstanceId = 0;
	double ActivePrimaryAttackStartTime = 0.0;
	float ActivePrimaryAttackPeriod = 0.f;
	double NextPrimaryAttackAllowedTime = 0.0;
	FTimerHandle PrimaryAttackDamageMeasurementTimer;
	FString PrimaryAttackDamageMeasurementAvatar;
	double PrimaryAttackDamageMeasurementStart = 0.0;
	double PrimaryAttackDamageMeasurementEnd = 0.0;
	double PrimaryAttackDamageMeasurementTotal = 0.0;
	float PrimaryAttackDamageMeasurementDuration = 0.f;
	int32 PrimaryAttackDamageMeasurementStarts = 0;
	int32 PrimaryAttackDamageMeasurementHits = 0;
	bool bPrimaryAttackDamageMeasurementActive = false;

	TArray<FGameplayAbilitySpecHandle> InputPressedSpecHandles;
	TArray<FGameplayAbilitySpecHandle> InputReleasedSpecHandles;
	TArray<FGameplayAbilitySpecHandle> InputHeldSpecHandles;
};
