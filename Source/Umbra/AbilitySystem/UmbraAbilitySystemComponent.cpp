// Copyright Epic Games, Inc. All Rights Reserved.

#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "GameFramework/SpringArmComponent.h"
#include "Particles/ParticleSystemComponent.h"
#include "NiagaraComponent.h"
#include "UI/UmbraSchoolStyle.h"
#include "NiagaraFunctionLibrary.h"

#include "AbilitySystem/UmbraGameplayAbility.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "GameplayEffect.h"
#include "AbilitySystem/UmbraDebugInitialAttributes.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerState.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "HAL/IConsoleManager.h"
#include "TimerManager.h"
#include "Umbra.h"
#include "UmbraPlayerController.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraOrbitSword.h"
#include "Skills/UmbraFocusVisual.h"
#include "Skills/UmbraSweepAbility.h"
#include "Skills/UmbraRecoveryLavaAudio.h"
#include "Skills/UmbraPullGroundVisual.h"
#include "EngineUtils.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Skills/UmbraDirectionalSkillEffect.h"
#include "Kismet/GameplayStatics.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundBase.h"
#include "Components/DecalComponent.h"
#include "Components/CapsuleComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/GameStateBase.h"
#include "Net/UnrealNetwork.h"

void UUmbraAbilitySystemComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME_CONDITION(UUmbraAbilitySystemComponent,GuardPresentationTime,COND_OwnerOnly);
}

float UUmbraAbilitySystemComponent::GetGuardRemainingTime() const
{
    if (!GuardPresentationTime.Definition || !GetWorld() || GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()) <= 0.f) return 0.f;
    const auto* GS = GetWorld()->GetGameState();
    const double Now = GS ? GS->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
    return FMath::Clamp(float(GuardPresentationTime.EndsAt - Now), 0.f, GuardPresentationTime.Duration);
}

bool UUmbraAbilitySystemComponent::ReadSkillEffectTime(const UUmbraSweepDefinition* Definition,float& Remaining,float& Duration) const
{
    Remaining=Duration=0.f;
    if(!Definition||!GetWorld())return false;
    if(Definition->Execution==EUmbraSkillExecution::Guard)
    {
        if(GuardPresentationTime.Definition!=Definition||GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute())<=0.f)return false;
        const auto* GS=GetWorld()->GetGameState();
        const double Now=GS?GS->GetServerWorldTimeSeconds():GetWorld()->GetTimeSeconds();
        Duration=GuardPresentationTime.Duration;
        Remaining=FMath::Clamp(float(GuardPresentationTime.EndsAt-Now),0.f,Duration);
    }
    else if(Definition->Execution==EUmbraSkillExecution::BattleFocus)
    {
        for(const auto Handle:GetActiveEffects(FGameplayEffectQuery()))
        {
            const auto* Effect=GetActiveGameplayEffect(Handle);
            if(!Effect||Effect->bIsInhibited||!Effect->Spec.Def->IsA<UUmbraSkillFocusEffect>())continue;
            if(Effect->Spec.GetContext().GetSourceObject()!=Definition)continue;
            const float Time=Effect->GetTimeRemaining(GetWorld()->GetTimeSeconds());
            if(Time>Remaining){Remaining=Time;Duration=Effect->GetDuration();}
        }
    }
    return Remaining>0.f&&Duration>0.f;
}

void UUmbraAbilitySystemComponent::MulticastEnchantmentImpact_Implementation(UNiagaraSystem* Effect, FVector Location)
{
    if (Effect && GetNetMode() != NM_DedicatedServer)
        UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, Effect, Location);
}

namespace
{
    void ActivateSkillParticle(UParticleSystemComponent* Effect, AActor* Avatar)
    {
        if (!Effect) return;
        // Paragon bone/vertex emitters declare their source actor as an instance parameter.
        // Populate declared parameters before activation rather than guessing a particular socket name.
        Effect->AutoPopulateInstanceProperties();
        for (auto& Parameter : Effect->InstanceParameters)
            if (Parameter.ParamType == PSPT_Actor) Parameter.Actor = Avatar;
        Effect->ActivateSystem();
    }
}

static TAutoConsoleVariable<float> CVarUmbraAttackMeasureSeconds(
	TEXT("umbra.Attack.MeasureSeconds"), 0.f,
	TEXT("Server: set to N>0 to measure settled basic-attack GE damage for N seconds from the next attack start; one shot."));

void UUmbraAbilitySystemComponent::ServerReceivePrimaryAttackIntent_Implementation(
	AActor* Target, bool bCombo, bool bContinueAttacking)
{
	if (AUmbraPlayerCharacter* Character = Cast<AUmbraPlayerCharacter>(GetAvatarActor()))
	{
		Character->ReceivePrimaryAttackIntent(Target, bCombo, bContinueAttacking);
	}
}

void UUmbraAbilitySystemComponent::ServerCancelPrimaryAttackContinuation_Implementation()
{
	if (AUmbraPlayerCharacter* Character = Cast<AUmbraPlayerCharacter>(GetAvatarActor()))
	{
		Character->StopPrimaryAttackContinuation();
	}
}

void UUmbraAbilitySystemComponent::RequestPrimaryAttackMovementCancellation()
{
	if (AActor* Avatar = GetAvatarActor())
	{
		FGameplayEventData Event;
		Event.EventTag = UmbraGameplayTags::Event_Attack_MovementCommand;
		Event.Instigator = Avatar;
		UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Avatar, Event.EventTag, Event);
	}
	if (!IsOwnerActorAuthoritative())
	{
		ServerRequestPrimaryAttackMovementCancellation();
	}
}

void UUmbraAbilitySystemComponent::ServerRequestPrimaryAttackMovementCancellation_Implementation()
{
	if (AUmbraPlayerCharacter* Character = Cast<AUmbraPlayerCharacter>(GetAvatarActor()))
	{
		Character->StopPrimaryAttackContinuation();
	}
	if (AActor* Avatar = GetAvatarActor())
	{
		FGameplayEventData Event;
		Event.EventTag = UmbraGameplayTags::Event_Attack_MovementCommand;
		Event.Instigator = Avatar;
		UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Avatar, Event.EventTag, Event);
	}
}

uint32 UUmbraAbilitySystemComponent::BeginPrimaryAttackInstance(float EffectivePeriodSeconds)
{
	++PrimaryAttackInstanceSerial;
	if (PrimaryAttackInstanceSerial == 0)
	{
		++PrimaryAttackInstanceSerial;
	}
	ActivePrimaryAttackInstanceId = PrimaryAttackInstanceSerial;
	ActivePrimaryAttackStartTime = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	ActivePrimaryAttackPeriod = FMath::IsFinite(EffectivePeriodSeconds)
		? FMath::Max(0.f, EffectivePeriodSeconds) : 0.f;
	if (IsOwnerActorAuthoritative())
	{
		if (bPrimaryAttackDamageMeasurementActive
			&& ActivePrimaryAttackStartTime >= PrimaryAttackDamageMeasurementEnd)
		{
			FinishPrimaryAttackDamageMeasurement();
		}
		if (!bPrimaryAttackDamageMeasurementActive)
		{
			const float RequestedSeconds = CVarUmbraAttackMeasureSeconds.GetValueOnGameThread();
			if (FMath::IsFinite(RequestedSeconds) && RequestedSeconds > 0.f)
			{
				StartPrimaryAttackDamageMeasurement(FMath::Min(RequestedSeconds, 3600.f));
				CVarUmbraAttackMeasureSeconds->Set(0.f, ECVF_SetByConsole);
			}
		}
		if (bPrimaryAttackDamageMeasurementActive
			&& ActivePrimaryAttackStartTime < PrimaryAttackDamageMeasurementEnd)
		{
			++PrimaryAttackDamageMeasurementStarts;
		}
	}
	return ActivePrimaryAttackInstanceId;
}

void UUmbraAbilitySystemComponent::StartPrimaryAttackDamageMeasurement(float DurationSeconds)
{
	UWorld* World = GetWorld();
	if (!World || !IsOwnerActorAuthoritative() || !FMath::IsFinite(DurationSeconds) || DurationSeconds <= 0.f)
	{
		return;
	}
	PrimaryAttackDamageMeasurementStart = World->GetTimeSeconds();
	PrimaryAttackDamageMeasurementDuration = DurationSeconds;
	PrimaryAttackDamageMeasurementEnd = PrimaryAttackDamageMeasurementStart + DurationSeconds;
	PrimaryAttackDamageMeasurementAvatar = GetNameSafe(GetAvatarActor());
	PrimaryAttackDamageMeasurementTotal = 0.0;
	PrimaryAttackDamageMeasurementStarts = 0;
	PrimaryAttackDamageMeasurementHits = 0;
	bPrimaryAttackDamageMeasurementActive = true;
	World->GetTimerManager().SetTimer(PrimaryAttackDamageMeasurementTimer,
		FTimerDelegate::CreateUObject(this, &ThisClass::FinishPrimaryAttackDamageMeasurement, false),
		DurationSeconds, false);
	UE_LOG(LogUmbra, Log, TEXT("[AttackMeasure] Started avatar=%s serverStart=%.4f duration=%.3f end=%.4f"),
		*PrimaryAttackDamageMeasurementAvatar, PrimaryAttackDamageMeasurementStart,
		DurationSeconds, PrimaryAttackDamageMeasurementEnd);
}

void UUmbraAbilitySystemComponent::RecordPrimaryAttackSettledDamage(float SettledDamage, const AActor* Target)
{
	const double Now = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	if (!IsOwnerActorAuthoritative() || !bPrimaryAttackDamageMeasurementActive
		|| Now < PrimaryAttackDamageMeasurementStart || Now >= PrimaryAttackDamageMeasurementEnd
		|| !FMath::IsFinite(SettledDamage))
	{
		return;
	}
	UE_LOG(LogUmbra, Log, TEXT("[AttackMeasure] Settled source=%s target=%s server=%.4f settledDamage=%.3f"),
		*PrimaryAttackDamageMeasurementAvatar, *GetNameSafe(Target), Now, SettledDamage);
	if (SettledDamage <= 0.f) return;
	PrimaryAttackDamageMeasurementTotal += SettledDamage;
	++PrimaryAttackDamageMeasurementHits;
}

void UUmbraAbilitySystemComponent::FinishPrimaryAttackDamageMeasurement(bool bAborted)
{
	if (!bPrimaryAttackDamageMeasurementActive) return;
	UWorld* World = GetWorld();
	const double ReportTime = World ? World->GetTimeSeconds() : PrimaryAttackDamageMeasurementEnd;
	if (World) World->GetTimerManager().ClearTimer(PrimaryAttackDamageMeasurementTimer);
	const double CountedSeconds = bAborted
		? FMath::Clamp(ReportTime - PrimaryAttackDamageMeasurementStart, 0.0, double(PrimaryAttackDamageMeasurementDuration))
		: double(PrimaryAttackDamageMeasurementDuration);
	UE_LOG(LogUmbra, Log,
		TEXT("[AttackMeasure] %s avatar=%s start=%.4f windowEnd=%.4f reported=%.4f seconds=%.3f starts=%d damagingHits=%d settledDamage=%.3f DPS=%.3f"),
		bAborted ? TEXT("Aborted") : TEXT("Complete"), *PrimaryAttackDamageMeasurementAvatar,
		PrimaryAttackDamageMeasurementStart, PrimaryAttackDamageMeasurementEnd, ReportTime, CountedSeconds,
		PrimaryAttackDamageMeasurementStarts, PrimaryAttackDamageMeasurementHits,
		PrimaryAttackDamageMeasurementTotal,
		CountedSeconds > 0.0 ? PrimaryAttackDamageMeasurementTotal / CountedSeconds : 0.0);
	AUmbraPlayerController* Recipient = nullptr;
	if (const APawn* AvatarPawn = Cast<APawn>(GetAvatarActor()))
	{
		Recipient = Cast<AUmbraPlayerController>(AvatarPawn->GetController());
	}
	if (!Recipient)
	{
		if (const APlayerState* OwnerPlayerState = Cast<APlayerState>(GetOwnerActor()))
		{
			Recipient = Cast<AUmbraPlayerController>(OwnerPlayerState->GetPlayerController());
		}
	}
	if (Recipient)
	{
		Recipient->ClientShowAttackDamageMeasurement(float(CountedSeconds),
			PrimaryAttackDamageMeasurementStarts, PrimaryAttackDamageMeasurementHits,
			float(PrimaryAttackDamageMeasurementTotal),
			CountedSeconds > 0.0 ? float(PrimaryAttackDamageMeasurementTotal / CountedSeconds) : 0.f,
			bAborted);
	}
	bPrimaryAttackDamageMeasurementActive = false;
	PrimaryAttackDamageMeasurementAvatar.Reset();
	PrimaryAttackDamageMeasurementTotal = 0.0;
	PrimaryAttackDamageMeasurementStarts = 0;
	PrimaryAttackDamageMeasurementHits = 0;
}

bool UUmbraAbilitySystemComponent::CommitPrimaryAttackInterval(uint32 AttackInstanceId)
{
	if (AttackInstanceId == 0 || AttackInstanceId != ActivePrimaryAttackInstanceId)
	{
		return false;
	}
	NextPrimaryAttackAllowedTime = FMath::Max(NextPrimaryAttackAllowedTime,
		ActivePrimaryAttackStartTime + ActivePrimaryAttackPeriod);
	return true;
}

void UUmbraAbilitySystemComponent::EndPrimaryAttackInstance(uint32 AttackInstanceId)
{
	if (AttackInstanceId != 0 && AttackInstanceId == ActivePrimaryAttackInstanceId)
	{
		ActivePrimaryAttackInstanceId = 0;
		ActivePrimaryAttackStartTime = 0.0;
		ActivePrimaryAttackPeriod = 0.f;
	}
}

bool UUmbraAbilitySystemComponent::IsPrimaryAttackIntervalReady() const
{
	return GetPrimaryAttackIntervalRemaining() <= KINDA_SMALL_NUMBER;
}

float UUmbraAbilitySystemComponent::GetPrimaryAttackIntervalRemaining() const
{
	const double Now = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
	return static_cast<float>(FMath::Max(0.0, NextPrimaryAttackAllowedTime - Now));
}

FUmbraAbilitySystemLifecycle UUmbraAbilitySystemComponent::OnLifecycleChanged;

void UUmbraAbilitySystemComponent::InitAbilityActorInfo(AActor* InOwnerActor, AActor* InAvatarActor)
{
	if (AActor* PreviousAvatar = GetAvatarActor(); PreviousAvatar && PreviousAvatar != InAvatarActor)
	{
        ClearFocusVisual();
		ClearGuardShield();
		StopSkillAudio();
		FinishPrimaryAttackDamageMeasurement(true);
		// Instanced tasks and cached attack targets are scoped to the old avatar.
		CancelAllAbilities();
		ClearAbilityInput();
		ActivePrimaryAttackInstanceId = 0;
		ActivePrimaryAttackStartTime = 0.0;
		ActivePrimaryAttackPeriod = 0.f;
		NextPrimaryAttackAllowedTime = 0.0;
	}
	UnbindMoveSpeed();
	Super::InitAbilityActorInfo(InOwnerActor, InAvatarActor);
	if (!SkillAudioDeathHandle.IsValid())
		SkillAudioDeathHandle = RegisterGameplayTagEvent(UmbraGameplayTags::State_Dead, EGameplayTagEventType::NewOrRemoved)
			.AddUObject(this, &ThisClass::HandleSkillAudioDeath);
	bActorInfoReady = IsValid(InOwnerActor) && IsValid(InAvatarActor);
	if (bActorInfoReady && GetSet<UUmbraAttributeSet>())
	{
		// One-time migration fallback: preserve existing BP movement defaults unless
		// an initial GE or debug override supplies MoveSpeed. Rebinding never reseeds it.
		if (!bAttributesInitialized && IsOwnerActorAuthoritative())
		{
			if (const ACharacter* Character = Cast<ACharacter>(InAvatarActor))
			{
				SetNumericAttributeBase(UUmbraAttributeSet::GetMoveSpeedAttribute(), Character->GetCharacterMovement()->MaxWalkSpeed);
			}
		}
		MoveSpeedHandle = GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetMoveSpeedAttribute())
			.AddUObject(this, &ThisClass::HandleMoveSpeedChanged);
		MoveSpeedBonusHandle = GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetMoveSpeedBonusAttribute())
			.AddUObject(this, &ThisClass::HandleMoveSpeedChanged);
		ApplyMoveSpeed();
	}
	StartSecondaryRecovery();
	OnLifecycleChanged.Broadcast(this, bActorInfoReady);
}

void UUmbraAbilitySystemComponent::UnbindMoveSpeed()
{
	GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetMoveSpeedAttribute()).Remove(MoveSpeedHandle);
	MoveSpeedHandle.Reset();
	GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetMoveSpeedBonusAttribute()).Remove(MoveSpeedBonusHandle);
	MoveSpeedBonusHandle.Reset();
}

void UUmbraAbilitySystemComponent::ApplyMoveSpeed()
{
	if (ACharacter* Character = Cast<ACharacter>(GetAvatarActor()))
	{
		const float Speed = GetNumericAttribute(UUmbraAttributeSet::GetMoveSpeedAttribute())
			* (1.f + FMath::Clamp(GetNumericAttribute(UUmbraAttributeSet::GetMoveSpeedBonusAttribute()), 0.f, .30f));
		const float SafeSpeed = FMath::IsFinite(Speed) ? FMath::Max(0.f, Speed) : 0.f;
		Character->GetCharacterMovement()->MaxWalkSpeed = SafeSpeed;
		if (AUmbraPlayerCharacter* PlayerCharacter = Cast<AUmbraPlayerCharacter>(Character))
		{
			// Keep movement-facing responsiveness proportional to GAS MoveSpeed without Tick polling.
			PlayerCharacter->ApplyMoveSpeedDrivenYawRate(SafeSpeed);
		}
	}
}

void UUmbraAbilitySystemComponent::HandleMoveSpeedChanged(const FOnAttributeChangeData& Data)
{
	ApplyMoveSpeed();
}

void UUmbraAbilitySystemComponent::ClearActorInfo()
{
	StopSecondaryRecovery();
    ClearFocusVisual();
	ClearGuardShield();
	StopSkillAudio();
	FinishPrimaryAttackDamageMeasurement(true);
	CancelAllAbilities();
	ClearAbilityInput();
	UnbindMoveSpeed();
	bActorInfoReady = false;
	ActivePrimaryAttackInstanceId = 0;
	ActivePrimaryAttackStartTime = 0.0;
	ActivePrimaryAttackPeriod = 0.f;
	NextPrimaryAttackAllowedTime = 0.0;
	Super::ClearActorInfo();
	OnLifecycleChanged.Broadcast(this, false);
}

void UUmbraAbilitySystemComponent::OnUnregister()
{
	StopSecondaryRecovery();
    ClearFocusVisual();
	ClearGuardShield();
	StopSkillAudio();
	RegisterGameplayTagEvent(UmbraGameplayTags::State_Dead, EGameplayTagEventType::NewOrRemoved).Remove(SkillAudioDeathHandle);
	SkillAudioDeathHandle.Reset();
	for (auto& Entry : SkillActiveEffects)
		if (Entry.Value.IsValid()) Entry.Value->DestroyComponent();
	SkillActiveEffects.Reset();
	for (auto& Entry : SkillActiveNiagara)
		if (Entry.Value.IsValid()) Entry.Value->DestroyComponent();
	SkillActiveNiagara.Reset();
	FinishPrimaryAttackDamageMeasurement(true);
	UnbindMoveSpeed();
	bActorInfoReady = false;
	OnLifecycleChanged.Broadcast(this, false);
	Super::OnUnregister();
}

void UUmbraAbilitySystemComponent::HandleSkillAudioDeath(FGameplayTag Tag, int32 Count)
{
	if (Count > 0) { ClearGuardShield(); StopSkillAudio(); }
}

void UUmbraAbilitySystemComponent::StopSkillAudio()
{
    if (RecoveryPullGroundVisual.IsValid()) RecoveryPullGroundVisual->Destroy();
    RecoveryPullGroundVisual.Reset();
    if (RecoveryDescentAudio.IsValid()) RecoveryDescentAudio->Stop();
    RecoveryDescentAudio.Reset();
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(RecoveryLaunchAudioTimer);
    if (RecoveryLaunchAudio.IsValid()) RecoveryLaunchAudio->Stop();
    RecoveryLaunchAudio.Reset();
    for (auto& Entry : SkillCastSounds) if (Entry.Value.IsValid()) Entry.Value->FadeOut(.08f,0.f);
    SkillCastSounds.Reset();
	for (auto& Entry : SkillActiveSounds)
		if (Entry.Value.IsValid()) Entry.Value->Stop();
	SkillActiveSounds.Reset();
	if (SkillVoice.IsValid()) SkillVoice->Stop();
	SkillVoice.Reset();
}

void UUmbraAbilitySystemComponent::InitializeAttributes(TSubclassOf<UGameplayEffect> InitialEffect, const FUmbraDebugInitialAttributes* DebugAttributes)
{
	if (bAttributesInitialized || !IsOwnerActorAuthoritative() || !GetSet<UUmbraAttributeSet>())
	{
		return;
	}
	if (InitialEffect && InitialEffect.GetDefaultObject()->DurationPolicy != EGameplayEffectDurationType::Instant)
	{
		UE_LOG(LogTemp, Error, TEXT("Umbra initial attributes must use an Instant Gameplay Effect: %s"), *GetNameSafe(InitialEffect));
		return;
	}
	bAttributesInitialized = true;
	if (InitialEffect)
	{
		const FGameplayEffectSpecHandle Spec = MakeOutgoingSpec(InitialEffect, 1.f, MakeEffectContext());
		if (Spec.IsValid())
		{
			ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
		}
	}
#if !UE_BUILD_SHIPPING
	if (DebugAttributes)
	{
		UGameplayEffect* DebugEffect = NewObject<UGameplayEffect>(GetTransientPackage());
		DebugEffect->DurationPolicy = EGameplayEffectDurationType::Instant;
		const auto AddOverride = [DebugEffect](const FGameplayAttribute& Attribute, float Value)
		{
			FGameplayModifierInfo& Modifier = DebugEffect->Modifiers.AddDefaulted_GetRef();
			Modifier.Attribute = Attribute;
			Modifier.ModifierOp = EGameplayModOp::Override;
			Modifier.ModifierMagnitude = FScalableFloat(Value);
		};
		AddOverride(UUmbraAttributeSet::GetMaxHealthAttribute(), DebugAttributes->MaxHealth);
		AddOverride(UUmbraAttributeSet::GetMaxResourceAttribute(), DebugAttributes->MaxResource);
		AddOverride(UUmbraAttributeSet::GetHealthRegenAttribute(), DebugAttributes->HealthRegen);
		AddOverride(UUmbraAttributeSet::GetResourceRegenAttribute(), DebugAttributes->ResourceRegen);
		AddOverride(UUmbraAttributeSet::GetStrengthAttribute(), DebugAttributes->Strength);
		AddOverride(UUmbraAttributeSet::GetDexterityAttribute(), DebugAttributes->Dexterity);
		AddOverride(UUmbraAttributeSet::GetIntelligenceAttribute(), DebugAttributes->Intelligence);
		AddOverride(UUmbraAttributeSet::GetFaithAttribute(), DebugAttributes->Faith);
		AddOverride(UUmbraAttributeSet::GetAttackPowerAttribute(), DebugAttributes->AttackPower);
		AddOverride(UUmbraAttributeSet::GetAbilityPowerAttribute(), DebugAttributes->AbilityPower);
		AddOverride(UUmbraAttributeSet::GetAttackSpeedAttribute(), DebugAttributes->AttackSpeed);
		AddOverride(UUmbraAttributeSet::GetCriticalChanceAttribute(), DebugAttributes->CriticalChance);
		AddOverride(UUmbraAttributeSet::GetCriticalDamageMultiplierAttribute(), DebugAttributes->CriticalDamageMultiplier);
		AddOverride(UUmbraAttributeSet::GetArmorAttribute(), DebugAttributes->Armor);
		AddOverride(UUmbraAttributeSet::GetMagicResistanceAttribute(), DebugAttributes->MagicResistance);
		AddOverride(UUmbraAttributeSet::GetAbilityHasteAttribute(), DebugAttributes->AbilityHaste);
		AddOverride(UUmbraAttributeSet::GetMoveSpeedAttribute(), DebugAttributes->MoveSpeed);
		ApplyGameplayEffectToSelf(DebugEffect, 1.f, MakeEffectContext());
	}
#endif
	// Fill separately, after all initial maxima have been evaluated.
	const UUmbraAttributeSet* Attributes = GetSet<UUmbraAttributeSet>();
	SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), Attributes->GetMaxHealth());
	SetNumericAttributeBase(UUmbraAttributeSet::GetResourceAttribute(), Attributes->GetMaxResource());
	StartSecondaryRecovery();
}

UUmbraAbilitySystemComponent::UUmbraAbilitySystemComponent()
{
	SetIsReplicatedByDefault(true);
	SetReplicationMode(EGameplayEffectReplicationMode::Mixed);
}

void UUmbraAbilitySystemComponent::AbilityInputTagPressed(const FGameplayTag& InputTag)
{
	if (!InputTag.IsValid())
	{
		return;
	}

	for (const FGameplayAbilitySpec& AbilitySpec : GetActivatableAbilities())
	{
		const UUmbraGameplayAbility* UmbraAbility = Cast<UUmbraGameplayAbility>(AbilitySpec.Ability);
		if (UmbraAbility && (AbilitySpec.GetDynamicSpecSourceTags().HasTagExact(InputTag)
			|| (AbilitySpec.GetDynamicSpecSourceTags().IsEmpty() && UmbraAbility->GetInputTag().MatchesTagExact(InputTag))))
		{
			InputPressedSpecHandles.AddUnique(AbilitySpec.Handle);
			InputHeldSpecHandles.AddUnique(AbilitySpec.Handle);
		}
	}
}

void UUmbraAbilitySystemComponent::AbilityInputTagReleased(const FGameplayTag& InputTag)
{
	if (!InputTag.IsValid())
	{
		return;
	}

	for (const FGameplayAbilitySpec& AbilitySpec : GetActivatableAbilities())
	{
		const UUmbraGameplayAbility* UmbraAbility = Cast<UUmbraGameplayAbility>(AbilitySpec.Ability);
		if (UmbraAbility && (AbilitySpec.GetDynamicSpecSourceTags().HasTagExact(InputTag)
			|| (AbilitySpec.GetDynamicSpecSourceTags().IsEmpty() && UmbraAbility->GetInputTag().MatchesTagExact(InputTag))))
		{
			InputReleasedSpecHandles.AddUnique(AbilitySpec.Handle);
			InputHeldSpecHandles.Remove(AbilitySpec.Handle);
		}
	}
}

void UUmbraAbilitySystemComponent::ProcessAbilityInput(float DeltaTime)
{
	TArray<FGameplayAbilitySpecHandle> AbilitiesToActivate;

	for (const FGameplayAbilitySpecHandle& SpecHandle : InputHeldSpecHandles)
	{
		const FGameplayAbilitySpec* AbilitySpec = FindAbilitySpecFromHandle(SpecHandle);
		const UUmbraGameplayAbility* UmbraAbility = AbilitySpec ? Cast<UUmbraGameplayAbility>(AbilitySpec->Ability) : nullptr;
		if (UmbraAbility
			&& !AbilitySpec->IsActive()
			&& UmbraAbility->GetActivationPolicy() == EUmbraAbilityActivationPolicy::WhileInputActive)
		{
			AbilitiesToActivate.AddUnique(AbilitySpec->Handle);
		}
	}

	for (const FGameplayAbilitySpecHandle& SpecHandle : InputPressedSpecHandles)
	{
		FGameplayAbilitySpec* AbilitySpec = FindAbilitySpecFromHandle(SpecHandle);
		if (!AbilitySpec)
		{
			continue;
		}

		AbilitySpec->InputPressed = true;
        if (!AbilitySpec->IsActive())
            if (const auto* Data=Cast<UUmbraSweepDefinition>(AbilitySpec->SourceObject.Get()); Data && Data->bOrbitSword)
            { ServerToggleOrbitSword(AbilitySpec->Handle); continue; }
		if (AbilitySpec->IsActive())
		{
			if (AbilitySpec->Ability && AbilitySpec->Ability->bReplicateInputDirectly && !IsOwnerActorAuthoritative()) ServerSetInputPressed(AbilitySpec->Handle);
			AbilitySpecInputPressed(*AbilitySpec);
		}
		else if (const UUmbraGameplayAbility* UmbraAbility = Cast<UUmbraGameplayAbility>(AbilitySpec->Ability))
		{
			if (UmbraAbility->GetActivationPolicy() == EUmbraAbilityActivationPolicy::OnInputTriggered)
			{
				AbilitiesToActivate.AddUnique(AbilitySpec->Handle);
			}
		}
	}

	for (const FGameplayAbilitySpecHandle& SpecHandle : AbilitiesToActivate)
	{
		TryActivateAbility(SpecHandle);
	}

	for (const FGameplayAbilitySpecHandle& SpecHandle : InputReleasedSpecHandles)
	{
		FGameplayAbilitySpec* AbilitySpec = FindAbilitySpecFromHandle(SpecHandle);
		if (!AbilitySpec)
		{
			continue;
		}

		AbilitySpec->InputPressed = false;
		// The tag-driven input path bypasses AbilityLocalInputReleased. Forward even when a
		// server-initiated activation is still in flight, so a short tap cannot latch a channel.
		if (AbilitySpec->Ability && AbilitySpec->Ability->bReplicateInputDirectly && !IsOwnerActorAuthoritative())
			ServerSetInputReleased(AbilitySpec->Handle);
		if (AbilitySpec->IsActive())
		{
			AbilitySpecInputReleased(*AbilitySpec);
		}
	}

	InputPressedSpecHandles.Reset();
	InputReleasedSpecHandles.Reset();
}

void UUmbraAbilitySystemComponent::ClearAbilityInput()
{
	const auto Held = InputHeldSpecHandles;
	for (const auto& Handle : Held)
		if (auto* Spec = FindAbilitySpecFromHandle(Handle))
		{
			if (Spec->Ability && Spec->Ability->bReplicateInputDirectly && !IsOwnerActorAuthoritative())
				ServerSetInputReleased(Handle);
			AbilitySpecInputReleased(*Spec);
		}
	InputPressedSpecHandles.Reset();
	InputReleasedSpecHandles.Reset();
	InputHeldSpecHandles.Reset();
}

void UUmbraAbilitySystemComponent::MulticastSkillPresentation_Implementation(const UUmbraSweepDefinition* Definition,
	FVector Location, FRotator Rotation, bool bFireSchool)
{
	if (!Definition) return;
    if (Definition->bSchoolGatedFire && !bFireSchool && Definition->Execution==EUmbraSkillExecution::StoneRecovery) return;
    // Focus's existing StrikeSound/ResolveVoice accompany every accepted buff application.
    // Only its legacy fire visuals are school-gated; FocusVisual owns elemental sustain audio.
    const bool bFocusWithoutFire = Definition->Execution==EUmbraSkillExecution::BattleFocus
        && Definition->bSchoolGatedFire && !bFireSchool;
	// Bow targeting describes aim only. Its physical arrows already own hit settlement;
	// spawning the directional area actor here adds a decal and a second damage path.
	if (Definition->bTargetedDirection && Definition->Execution != EUmbraSkillExecution::Projectile
        && !Definition->IsBowSkill())
	{
		auto* Effect=GetWorld()->SpawnActor<AUmbraDirectionalSkillEffect>();
		if (Effect) Effect->Initialize(Definition,GetAvatarActor(),Location,Rotation.Vector(),IsOwnerActorAuthoritative());
		return;
	}
	if (GetNetMode() == NM_DedicatedServer) return;
	if (Definition->bTargetedLeap && Definition->TargetIndicatorMaterial && !Definition->StrikeVisualClass)
	{
		FVector Ground=Location;
		auto* Material=UMaterialInstanceDynamic::Create(Definition->TargetIndicatorMaterial,this);
		Material->SetVectorParameterValue(TEXT("Tint"),FLinearColor(.9f,.75f,.15f));
		Material->SetScalarParameterValue(TEXT("LineWidth"),3.f/Definition->Radius);
		UGameplayStatics::SpawnDecalAtLocation(this,Material,FVector(40,Definition->Radius,Definition->Radius),Ground+FVector(0,0,8),FRotator(-90,0,0),.6f);
	}
    if (!bFocusWithoutFire && Definition->StrikeVisualClass)
    {
        const FTransform Transform(Rotation,Location+Rotation.RotateVector(Definition->EffectOffset),Definition->EffectScale);
        auto* Visual=GetWorld()->SpawnActorDeferred<AActor>(Definition->StrikeVisualClass,Transform,GetAvatarActor(),nullptr,ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
        if (Visual)
        {
            Visual->SetReplicates(false); Visual->SetActorEnableCollision(false);
            Visual->FinishSpawning(Transform);
            Visual->SetActorEnableCollision(false); Visual->SetLifeSpan(Definition->StrikeVisualLifetime);
            if (Definition->bRecoveryLava)
            {
                auto* LavaAudio = NewObject<UUmbraRecoveryLavaAudio>(Visual);
                LavaAudio->RegisterComponent();
                LavaAudio->Initialize(Definition);
            }
            if (Definition->bLeapRockSmash)
            {
                // Anchor to the local visual's spawn, not ability recovery or per-enemy damage ticks.
                const double Started=GetWorld()->GetTimeSeconds();
                for (int32 Phase=1; Phase<=2; ++Phase)
                {
                    USoundBase* Sound=Phase==1 ? Definition->RockCrackSound.Get() : Definition->RockBurstSound.Get();
                    if (!Sound) continue;
                    const float Delay=Definition->RockCrackDelay+(Phase==2 ? Definition->RockCrackDuration : 0.f);
                    FTimerHandle Handle;
                    const TWeakObjectPtr<const UUmbraSweepDefinition> WeakDefinition(Definition);
                    GetWorld()->GetTimerManager().SetTimer(Handle,FTimerDelegate::CreateWeakLambda(Visual,[Visual,WeakDefinition,Phase,Started]()
                    {
                        const auto* Data=WeakDefinition.Get(); if (!Data) return;
                        USoundBase* PhaseSound=Phase==1 ? Data->RockCrackSound.Get() : Data->RockBurstSound.Get();
                        if (!PhaseSound) return;
                        UGameplayStatics::SpawnSoundAtLocation(Visual,PhaseSound,Visual->GetActorLocation(),FRotator::ZeroRotator,
                            Data->SkillSoundVolume,1.f,0.f,Data->SkillAttenuation,Data->SkillSoundConcurrency,true);
                        UE_LOG(LogUmbra,Verbose,TEXT("RockSmashAudio phase=%d age=%.3f sound=%s"),Phase,Visual->GetWorld()->GetTimeSeconds()-Started,*GetPathNameSafe(PhaseSound));
                    }),FMath::Max(.001f,Delay),false);
                }
            }
        }
    }
    else
	if (!bFocusWithoutFire && Definition->Execution != EUmbraSkillExecution::SwordStorm && Definition->StrikeNiagara)
		UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, Definition->StrikeNiagara,
			Location + Rotation.RotateVector(Definition->EffectOffset),
			(Rotation.Quaternion() * Definition->EffectRotation.Quaternion()).Rotator(), Definition->EffectScale);
	else if (!bFocusWithoutFire && Definition->Execution != EUmbraSkillExecution::SwordStorm && Definition->StrikeEffect)
		ActivateSkillParticle(UGameplayStatics::SpawnEmitterAtLocation(GetWorld(), Definition->StrikeEffect,
			Location + Rotation.RotateVector(Definition->EffectOffset),
			(Rotation.Quaternion() * Definition->EffectRotation.Quaternion()).Rotator(), Definition->EffectScale,
			true, EPSCPoolMethod::None, false), GetAvatarActor());
    // Sky recovery reaches this presentation only after the authoritative Landed event.
    if (Definition->bSkyRecovery && Definition->RecoveryDescentArrivalSound)
    {
        if (RecoveryDescentAudio.IsValid()) RecoveryDescentAudio->Stop();
        RecoveryDescentAudio=UGameplayStatics::SpawnSoundAtLocation(this,Definition->RecoveryDescentArrivalSound,
            Location,FRotator::ZeroRotator,Definition->SkillSoundVolume,1.f,0.f,Definition->SkillAttenuation,nullptr,true);
    }
	if (Definition->StrikeSound)
		UGameplayStatics::SpawnSoundAtLocation(this, Definition->StrikeSound, Location, FRotator::ZeroRotator,
			Definition->SkillSoundVolume, 1.f, 0.f, Definition->SkillAttenuation, Definition->SkillSoundConcurrency, true);
	if (!Definition->bSkyRecovery) PlaySkillVoice(Definition, Definition->ResolveVoice);
    else if (Definition->RecoveryLandingVoice) PlaySkillVoice(Definition,Definition->RecoveryLandingVoice);
}

void UUmbraAbilitySystemComponent::PlaySkillVoice(const UUmbraSweepDefinition* Definition, USoundBase* Sound)
{
	AActor* Avatar = GetAvatarActor();
	if (!Sound || !IsValid(Avatar)) return;
	// Replace the preceding skill voice; leave hurt/death to the existing damage audio route.
	if (SkillVoice.IsValid()) SkillVoice->FadeOut(.08f, 0.f);
	SkillVoiceOwner = Definition->SkillId;
    // The owner's ground-level camera is outside attenuation at the 42m descent apex.
    // Keep the synchronized voice audible locally; other listeners retain spatial attenuation.
    if (const auto* Pawn=Cast<APawn>(Avatar); Pawn && Pawn->IsLocallyControlled()
        && Definition->bSkyRecovery && Definition->RecoveryLandingVoice)
    {
        SkillVoice=UGameplayStatics::SpawnSound2D(this,Sound,Definition->SkillVoiceVolume);
        return;
    }
	SkillVoice = UGameplayStatics::SpawnSoundAttached(Sound, Avatar->GetRootComponent(), NAME_None,
		FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, true, Definition->SkillVoiceVolume,
		1.f, 0.f, Definition->SkillAttenuation, nullptr, true);
}

void UUmbraAbilitySystemComponent::MulticastSkillActiveEffect_Implementation(const UUmbraSweepDefinition* Definition, bool bStart, bool bCancelled, bool bFireSchool, int32 GuardSchool)
{
	if (!Definition || GetNetMode() == NM_DedicatedServer) return;
    if (Definition->IsBowSkill())
    {
        // Bow ground effects belong to the committed rain actor, while voice belongs to cast start.
        if (bStart) { PlaySkillVoice(Definition,Definition->CastVoice); PlaySkillCastSound(Definition,Definition->CastSound); }
        return;
    }
    if (Definition->bRecoveryLava)
    {
        if (bStart)
        {
            if (RecoveryPullGroundVisual.IsValid()) RecoveryPullGroundVisual->Stop();
            RecoveryPullGroundVisual.Reset();
            if (Definition->RecoveryPullGroundMaterial && GetAvatarActor())
            {
                auto* Visual=GetWorld()->SpawnActor<AUmbraPullGroundVisual>();
                if (Visual) { Visual->Initialize(Definition,GetAvatarActor()); RecoveryPullGroundVisual=Visual; }
            }
        }
        else if (bCancelled && RecoveryPullGroundVisual.IsValid()) RecoveryPullGroundVisual->Stop();
        if (bStart || bCancelled)
        {
            if (RecoveryDescentAudio.IsValid()) RecoveryDescentAudio->FadeOut(.03f,0.f);
            RecoveryDescentAudio.Reset();
        }
        GetWorld()->GetTimerManager().ClearTimer(RecoveryLaunchAudioTimer);
        if (bStart || bCancelled)
        {
            if (RecoveryLaunchAudio.IsValid()) RecoveryLaunchAudio->FadeOut(Definition->RecoveryLaunchFadeOutDuration,0.f);
            RecoveryLaunchAudio.Reset();
        }
        if (bStart && Definition->RecoveryLaunchSound)
        {
            TWeakObjectPtr<const UUmbraSweepDefinition> Data(Definition);
            GetWorld()->GetTimerManager().SetTimer(RecoveryLaunchAudioTimer,
                FTimerDelegate::CreateWeakLambda(this,[this,Data]()
                {
                    if (!Data.IsValid() || !GetAvatarActor()) return;
                    RecoveryLaunchAudio=UGameplayStatics::SpawnSoundAttached(Data->RecoveryLaunchSound,
                        GetAvatarActor()->GetRootComponent(),NAME_None,FVector::ZeroVector,
                        EAttachLocation::KeepRelativeOffset,true,Data->SkillSoundVolume,1.f,0.f,
                        Data->SkillAttenuation,Data->SkillSoundConcurrency,true);
                    // Bind the tail to this playback, so a later cast cannot be faded by an old timer.
                    if (RecoveryLaunchAudio.IsValid())
                    {
                        const float Duration=Data->RecoveryLaunchSound->GetDuration();
                        if (FMath::IsFinite(Duration) && Duration>0.f && Duration<INDEFINITELY_LOOPING_DURATION)
                        {
                            // The flyby's entire second half recedes, rather than just its already quiet final 450ms.
                            const float FadeSeconds=Duration*.5f;
                            const TWeakObjectPtr<UAudioComponent> Audio=RecoveryLaunchAudio;
                            FTimerHandle TailTimer;
                            GetWorld()->GetTimerManager().SetTimer(TailTimer,
                                FTimerDelegate::CreateWeakLambda(Audio.Get(),[Audio,FadeSeconds]()
                                {
                                    if (Audio.IsValid() && Audio->IsPlaying()) Audio->FadeOut(FadeSeconds,0.f);
                                }),FMath::Max(.001f,Duration-FadeSeconds),false);
                        }
                    }
                }),FMath::Max(.001f,Definition->GetRecoveryPullDuration()-Definition->RecoveryLaunchAudioLeadTime),false);
        }
    }
	if (auto* Existing = SkillActiveSounds.Find(Definition->SkillId))
	{
		if (Existing->IsValid()) Existing->Get()->FadeOut(.12f, 0.f);
		SkillActiveSounds.Remove(Definition->SkillId);
	}
    if (auto* Cast = SkillCastSounds.Find(Definition->SkillId); Cast && Cast->IsValid())
        (*Cast)->FadeOut(.08f,0.f);
    SkillCastSounds.Remove(Definition->SkillId);
	if (!bStart && bCancelled && SkillVoiceOwner == Definition->SkillId && SkillVoice.IsValid())
	{
		SkillVoice->FadeOut(.08f, 0.f);
		SkillVoice.Reset();
	}
	if (auto* Existing = SkillActiveEffects.Find(Definition->SkillId))
	{
		if (Existing->IsValid()) Existing->Get()->DestroyComponent();
		SkillActiveEffects.Remove(Definition->SkillId);
	}
	AActor* Avatar = GetAvatarActor();
	if (auto* Existing = SkillActiveNiagara.Find(Definition->SkillId))
	{
		if (Existing->IsValid()) Existing->Get()->DestroyComponent();
		SkillActiveNiagara.Remove(Definition->SkillId);
	}
    if (Definition->Execution==EUmbraSkillExecution::Guard)
    {
        if (GuardOrbitVisual.IsValid()) GuardOrbitVisual->DestroyComponent();
        if (GuardShellVisual.IsValid()) GuardShellVisual->DestroyComponent();
        GuardOrbitVisual.Reset(); GuardShellVisual.Reset();
        if (Definition->GuardOrbitNiagara)
        {
            if (bStart && IsValid(Avatar))
            {
                auto Spawn=[&](UNiagaraSystem* System,const FVector& Offset,const FVector& Scale)
                {
                    return System ? UNiagaraFunctionLibrary::SpawnSystemAttached(System,Avatar->GetRootComponent(),NAME_None,
                        Offset,FRotator::ZeroRotator,Scale,EAttachLocation::KeepRelativeOffset,false,ENCPoolMethod::None,false,false) : nullptr;
                };
                GuardOrbitVisual=Spawn(Definition->GuardOrbitNiagara,Definition->GuardOrbitOffset,Definition->GuardOrbitScale);
                if (GuardOrbitVisual.IsValid()) { GuardOrbitVisual->SetVariableFloat(TEXT("User.GuardLifetime"),Definition->GuardDuration+.5f); GuardOrbitVisual->Activate(true); }
                if (GuardSchool>=int32(EUmbraWeaponDamageType::Fire) && GuardSchool<=int32(EUmbraWeaponDamageType::Shadow))
                {
                    const auto* SchoolEffect = Definition->GuardSchoolEffects.Find(EUmbraWeaponDamageType(GuardSchool));
                    if (SchoolEffect && *SchoolEffect)
                    {
                        // Select the vendor's authored color variant using the cast snapshot, never the current equipment.
                        auto* Effect = UGameplayStatics::SpawnEmitterAttached(*SchoolEffect, Avatar->GetRootComponent(),
                            NAME_None, Definition->GuardShellOffset, FRotator::ZeroRotator, Definition->GuardShellScale,
                            EAttachLocation::KeepRelativeOffset, false, EPSCPoolMethod::None, false);
                        ActivateSkillParticle(Effect, Avatar);
                        SkillActiveEffects.Add(Definition->SkillId, Effect);
                    }
                    else
                    {
                    GuardShellVisual=Spawn(Definition->GuardShellNiagara,Definition->GuardShellOffset,Definition->GuardShellScale);
                    if (GuardShellVisual.IsValid())
                    {
                        const auto Element=EUmbraWeaponDamageType(GuardSchool);
                        FLinearColor Color=GetDefault<UUmbraSchoolStyle>()->Color(Element);
                        if (const auto* Styles=LoadObject<UUmbraSchoolBannerStyles>(nullptr,TEXT("/Game/UI/Skills/DA_SchoolBannerStyles.DA_SchoolBannerStyles")))
                            if (const auto* Style=Styles->Schools.Find(Element)) Color=Style->EmblemColor;
                        GuardShellVisual->SetVariableFloat(TEXT("User.GuardLifetime"),Definition->GuardDuration+.5f);
                        GuardShellVisual->SetVariableLinearColor(Definition->GuardShellColorParameter,Color);
                        GuardShellVisual->Activate(true);
                    }
                    }
                }
                // Neutral shield sounds are presentation assets, independent of elemental damage audio.
                PlaySkillCastSound(Definition,Definition->CastSound);
                PlaySkillVoice(Definition,Definition->CastVoice);
            }
            return;
        }
    }
    const bool bSchoolEffectsAllowed = !Definition->bSchoolGatedFire || bFireSchool
        || (Definition->Execution!=EUmbraSkillExecution::Guard && Definition->Execution!=EUmbraSkillExecution::BattleFocus
            && Definition->Execution!=EUmbraSkillExecution::SwordStorm && Definition->Execution!=EUmbraSkillExecution::StoneRecovery);
    if (bStart && !bSchoolEffectsAllowed && Definition->Execution!=EUmbraSkillExecution::BattleFocus) return;
    // Shared Focus cast audio must not inherit the legacy fire VFX/loop gate.
	if (bStart && bSchoolEffectsAllowed && Definition->ActiveNiagara && IsValid(Avatar))
	{
		USceneComponent* Attachment = Avatar->GetRootComponent();
		if (!Definition->CastSocket.IsNone())
			if (auto* Character = Cast<AUmbraPlayerCharacter>(Avatar)) Attachment = Character->GetMesh();
		auto* Effect = UNiagaraFunctionLibrary::SpawnSystemAttached(Definition->ActiveNiagara, Attachment,
			Definition->CastSocket, Definition->ActiveEffectOffset, FRotator::ZeroRotator, Definition->ActiveEffectScale,
			EAttachLocation::KeepRelativeOffset, false, ENCPoolMethod::None, true, false);
		SkillActiveNiagara.Add(Definition->SkillId, Effect);
	}
	else if (bStart && bSchoolEffectsAllowed && Definition->ActiveEffect && IsValid(Avatar))
	{
		USceneComponent* Attachment = Avatar->GetRootComponent();
		if (!Definition->CastSocket.IsNone())
			if (auto* Character = Cast<AUmbraPlayerCharacter>(Avatar)) Attachment = Character->GetMesh();
		auto* Effect = UGameplayStatics::SpawnEmitterAttached(Definition->ActiveEffect, Attachment,
			Definition->CastSocket, Definition->ActiveEffectOffset, FRotator::ZeroRotator, Definition->ActiveEffectScale,
			EAttachLocation::KeepRelativeOffset, true, EPSCPoolMethod::None, false);
		if (Effect && Definition->Execution == EUmbraSkillExecution::SwordStorm && Definition->bSyncStormToAnimation)
			Effect->CustomTimeDilation = Definition->PlayRate;
		ActivateSkillParticle(Effect, Avatar);
		SkillActiveEffects.Add(Definition->SkillId, Effect);
	}
	if (bStart && Definition->CastSound && IsValid(Avatar))
        PlaySkillCastSound(Definition, Definition->CastSound);
	if (bStart && IsValid(Avatar))
	{
		PlaySkillVoice(Definition, Definition->CastVoice);
		if (bSchoolEffectsAllowed && Definition->ActiveSound)
			SkillActiveSounds.Add(Definition->SkillId, UGameplayStatics::SpawnSoundAttached(Definition->ActiveSound,
				Avatar->GetRootComponent(), NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset,
				true, Definition->SkillSoundVolume, 1.f, 0.f, Definition->SkillAttenuation, Definition->SkillSoundConcurrency, true));
	}
}

void UUmbraAbilitySystemComponent::ServerReceiveSkillAim_Implementation(FVector_NetQuantizeNormal Direction)
{
	if (Direction.ContainsNaN() || Direction.IsNearlyZero() || HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking)
		|| HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)) return;
	if (AActor* Avatar = GetAvatarActor()) Avatar->SetActorRotation(FVector(Direction).GetSafeNormal2D().Rotation());
}

bool UUmbraAbilitySystemComponent::ActivateTargetedLeap(FGameplayAbilitySpecHandle Handle, const FVector& Ground, FText& Reason, AActor* AimActor)
{
    if (!IsOwnerActorAuthoritative()) return false;
    const auto* Spec=FindAbilitySpecFromHandle(Handle);
    const auto* D=Spec ? Cast<UUmbraSweepDefinition>(Spec->SourceObject.Get()) : nullptr;
    FVector Resolved;
    if (!D || !D->UsesTargeting() || !UUmbraSkillTargetingComponent::EvaluateTarget(Cast<ACharacter>(GetAvatarActor()),D,Ground,false,Resolved,Reason)) return false;
    PendingLeapTargets.Add(Handle,Resolved);
    PendingSkillAimActors.Add(Handle,AimActor);
    const bool Accepted=TryActivateAbility(Handle);
    PendingLeapTargets.Remove(Handle);
    PendingSkillAimActors.Remove(Handle);
    if (!Accepted) Reason=FText::FromString(TEXT("技能暂时不可施放"));
    return Accepted;
}
AActor* UUmbraAbilitySystemComponent::GetPendingSkillAimActor(FGameplayAbilitySpecHandle Handle) const
{
    const auto* Target=PendingSkillAimActors.Find(Handle); return Target ? Target->Get() : nullptr;
}
bool UUmbraAbilitySystemComponent::ConsumeTargetedLeap(FGameplayAbilitySpecHandle Handle, FVector& Ground)
{
    return PendingLeapTargets.RemoveAndCopyValue(Handle,Ground);
}

void UUmbraAbilitySystemComponent::MulticastStormHit_Implementation(const UUmbraSweepDefinition* Definition, FVector Location, FRotator Rotation, bool bFireSchool)
{
    if(Definition && Definition->bSchoolGatedFire && !bFireSchool)return;
    if (!Definition || GetNetMode()==NM_DedicatedServer) return;
    // Authoritative damage supplies each victim's position; never emit hit sparks at the caster.
    if (Definition->StrikeEffect)
        ActivateSkillParticle(UGameplayStatics::SpawnEmitterAtLocation(GetWorld(), Definition->StrikeEffect,
            Location + Rotation.RotateVector(Definition->EffectOffset), Rotation, Definition->EffectScale,
            true, EPSCPoolMethod::None, false), nullptr);
}

bool UUmbraAbilitySystemComponent::IsLeapSkillActive() const
{
    for (const auto& Spec : GetActivatableAbilities())
        if (Spec.IsActive())
            if (const auto* Data=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get()))
                if (Data->Execution==EUmbraSkillExecution::LeapSlam || Data->bSkyRecovery) return true;
    return false;
}

#include "Materials/MaterialInstanceDynamic.h"
#include "Curves/CurveVector.h"

void UUmbraAbilitySystemComponent::UpdateRecoveryTeleport()
{
    auto* C=Cast<AUmbraPlayerCharacter>(GetAvatarActor());
    const auto* D=RecoveryTeleportDefinition.Get();
    if (!C || !D || !D->RecoveryTeleportCurves) return;
    const float Time=(GetWorld()->GetTimeSeconds()-RecoveryTeleportStart)*D->PlayRate;
    const FVector Values=D->RecoveryTeleportCurves->GetVectorValue(Time);
    if ((!D->bSchoolGatedFire || bRecoveryFire) && !bRecoveryMaterialsApplied && !D->RecoveryTeleportMaterials.IsEmpty() && Time>=D->RecoveryMaterialStartTime)
    {
        auto* Mesh=C->GetMesh();
        for (int32 I=0;I<Mesh->GetNumMaterials();++I)
            if (D->RecoveryTeleportMaterials.IsValidIndex(I) && D->RecoveryTeleportMaterials[I])
            {
                auto* MID=Mesh->CreateDynamicMaterialInstance(I,D->RecoveryTeleportMaterials[I]);
                MID->SetVectorParameterValue(TEXT("Color"),D->RecoveryTeleportColor);
            }
        // The source material moves vertices far beyond the animated mesh bounds.
        Mesh->SetBoundsScale(FMath::Max(RecoveryOriginalBoundsScale,12.f));
        Mesh->SetCastShadow(false);
        bRecoveryMaterialsApplied=true;
    }
    for (int32 I=0;I<C->GetMesh()->GetNumMaterials();++I)
        // Empty overrides preserve the equipped skin, including existing dynamic material parameters.
        if (bRecoveryMaterialsApplied && D->RecoveryTeleportMaterials.IsValidIndex(I) && D->RecoveryTeleportMaterials[I])
        if (auto* MID=Cast<UMaterialInstanceDynamic>(C->GetMesh()->GetMaterial(I)))
        {
            MID->SetScalarParameterValue(TEXT("Dissolve"),Values.X);
            MID->SetScalarParameterValue(TEXT("strength_VN"),Values.Y);
            MID->SetScalarParameterValue(TEXT("color Opacity"),Values.Z);
        }
    if (!bRecoveryAscentSpawned && Time>=D->RecoveryAscendStartTime)
    {
        bRecoveryAscentSpawned=true;
        if (!D->bRecoveryAimAfterAscent) PlaySkillVoice(D,D->ResolveVoice);
        if(!D->bSchoolGatedFire || bRecoveryFire)RecoveryPillar=UNiagaraFunctionLibrary::SpawnSystemAtLocation(this,D->RecoveryAscendNiagara,
            RecoveryTeleportGround,FRotator::ZeroRotator,D->RecoveryAscendScale,false,true);
    }
}

void UUmbraAbilitySystemComponent::MulticastRecoveryPhase_Implementation(const UUmbraSweepDefinition* Definition,uint8 Phase,FVector Ground,bool bFireSchool)
{
    auto* C=Cast<AUmbraPlayerCharacter>(GetAvatarActor());
    if (!C || !Definition) return;
    // Keep the committed marker at ground level only until landing or interruption.
    if (RecoveryLandingIndicator)
    {
        RecoveryLandingIndicator->DestroyComponent();
        RecoveryLandingIndicator=nullptr;
    }
    if (Phase==2 && GetNetMode()!=NM_DedicatedServer && Definition->TargetIndicatorMaterial)
    {
        RecoveryLandingIndicator=NewObject<UDecalComponent>(C); RecoveryLandingIndicator->RegisterComponent();
        RecoveryLandingIndicator->SetWorldRotation(FRotator(-90,0,0)); RecoveryLandingIndicator->SetWorldLocation(Ground+FVector(0,0,8));
        RecoveryLandingIndicator->DecalSize=FVector(100,Definition->Radius,Definition->Radius); RecoveryLandingIndicator->SetFadeScreenSize(0);
        auto* Material=UMaterialInstanceDynamic::Create(Definition->TargetIndicatorMaterial,this);
        RecoveryLandingIndicator->SetDecalMaterial(Material);
        Material->SetScalarParameterValue(TEXT("WorldRadius"),Definition->Radius);
        Material->SetScalarParameterValue(TEXT("Preview"),1); Material->SetScalarParameterValue(TEXT("ShowMarker"),0);
        Material->SetScalarParameterValue(TEXT("Fill"),.08f); Material->SetScalarParameterValue(TEXT("Strength"),.7f);
        Material->SetScalarParameterValue(TEXT("LineWidth"),3.f/FMath::Max(Definition->Radius,1.f));
        Material->SetVectorParameterValue(TEXT("Tint"),FLinearColor(1,.16f,.01f));
        RecoveryLandingIndicator->MarkRenderStateDirty();
    }
    if (GetNetMode()!=NM_DedicatedServer)
    {
        if (Phase==0 || Phase==2)
        {
            GetWorld()->GetTimerManager().ClearTimer(RecoveryLaunchAudioTimer);
            if (RecoveryLaunchAudio.IsValid()) RecoveryLaunchAudio->FadeOut(Definition->RecoveryLaunchFadeOutDuration,0.f);
            RecoveryLaunchAudio.Reset();
        }
        if (Phase==1) PlaySkillCastSound(Definition,Definition->VanishSound);
        if (Phase==2)
        {
            PlaySkillCastSound(Definition,Definition->FallSound);
            if (RecoveryDescentAudio.IsValid()) RecoveryDescentAudio->Stop();
            // Anchor at the landing site: the 42m apex would otherwise cull the approaching layer.
            // Source envelope supplies far-to-near motion; no shared concurrency steals the rock/voice layers.
            RecoveryDescentAudio=Definition->RecoveryDescentWhoosh
                ? UGameplayStatics::SpawnSoundAtLocation(this,Definition->RecoveryDescentWhoosh,Ground,
                    FRotator::ZeroRotator,Definition->SkillSoundVolume,1.f,0.f,Definition->SkillAttenuation,nullptr,true)
                : nullptr;
            // Selection alone is silent; authority enters descent only after accepting the landing point.
            if (Definition->bRecoveryAimAfterAscent) PlaySkillVoice(Definition,Definition->ResolveVoice);
        }
        if (Phase==0)
        {
            PlaySkillCastSound(Definition,nullptr);
            if (RecoveryDescentAudio.IsValid()) RecoveryDescentAudio->FadeOut(.003f,0.f);
            RecoveryDescentAudio.Reset();
        }
    }
    auto* Mesh=C->GetMesh(); auto* Boom=C->GetCameraBoom();
    if (Phase==3 && Definition->RecoveryTeleportCurves && GetNetMode()!=NM_DedicatedServer)
    {
        bRecoveryFire=bFireSchool;
        RecoveryTeleportDefinition=Definition; RecoveryTeleportStart=GetWorld()->GetTimeSeconds();
        RecoveryTeleportGround=Ground; bRecoveryAscentSpawned=false;
        bRecoveryMaterialsApplied=false; RecoveryOriginalBoundsScale=Mesh->BoundsScale;
        bRecoveryOriginalCastShadow=Mesh->CastShadow;
        RecoveryOriginalMaterials.Reset();
        for (int32 I=0;I<Mesh->GetNumMaterials();++I)
        {
            RecoveryOriginalMaterials.Add(Mesh->GetMaterial(I));
        }
        UpdateRecoveryTeleport();
        GetWorld()->GetTimerManager().SetTimer(RecoveryTeleportTimer,this,&ThisClass::UpdateRecoveryTeleport,1.f/60.f,true);
    }
    if (Phase==1 && !bRecoveryPresentationActive)
    {
        RecoveryCameraGround=Ground;
        if (!Definition->RecoveryTeleportCurves && !Definition->bRecoveryAimAfterAscent) PlaySkillVoice(Definition,Definition->ResolveVoice);
        bRecoveryPresentationActive=true; bRecoveryMeshWasHidden=Mesh->bHiddenInGame;
        if (C->IsLocallyControlled() && Boom->GetAttachParent())
        {
            RecoveryCameraParent=Boom->GetAttachParent(); RecoveryCameraRelative=Boom->GetRelativeTransform();
            Boom->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
        }
        Mesh->SetHiddenInGame(true,true);
        if (GetNetMode()!=NM_DedicatedServer && Definition->RecoveryAscendNiagara && !Definition->RecoveryTeleportCurves)
            if(!Definition->bSchoolGatedFire || bFireSchool)RecoveryPillar=UNiagaraFunctionLibrary::SpawnSystemAtLocation(this,Definition->RecoveryAscendNiagara,
                Ground,FRotator::ZeroRotator,Definition->RecoveryAscendScale,false,true);
    }
    if (Phase==2 || Phase==0)
    {
        // Keep the camera at ground height, now centered on the confirmed landing point.
        if (Phase==2 && RecoveryCameraParent.IsValid())
        {
            Boom->AddWorldOffset(Ground-RecoveryCameraGround);
            RecoveryCameraGround=Ground;
        }
        GetWorld()->GetTimerManager().ClearTimer(RecoveryTeleportTimer);
        if (bRecoveryMaterialsApplied)
        {
            Mesh->SetBoundsScale(RecoveryOriginalBoundsScale);
            Mesh->SetCastShadow(bRecoveryOriginalCastShadow);
        }
        bRecoveryMaterialsApplied=false;
        for (int32 I=0;I<RecoveryOriginalMaterials.Num();++I) Mesh->SetMaterial(I,RecoveryOriginalMaterials[I]);
        RecoveryOriginalMaterials.Reset(); RecoveryTeleportDefinition=nullptr;
        if (bRecoveryPresentationActive) Mesh->SetHiddenInGame(bRecoveryMeshWasHidden,true);
        if (RecoveryPillar) RecoveryPillar->DestroyComponent();
        RecoveryPillar=nullptr;
    }
    if (Phase==0 && bRecoveryPresentationActive)
    {
        if (RecoveryCameraParent.IsValid())
        {
            Boom->AttachToComponent(RecoveryCameraParent.Get(),FAttachmentTransformRules::KeepRelativeTransform);
            Boom->SetRelativeTransform(RecoveryCameraRelative);
        }
        RecoveryCameraParent.Reset(); bRecoveryPresentationActive=false;
    }
}

void UUmbraAbilitySystemComponent::ServerToggleOrbitSword_Implementation(FGameplayAbilitySpecHandle Handle)
{
    const auto* Spec=FindAbilitySpecFromHandle(Handle);
    const auto* Data=Spec ? Cast<UUmbraSweepDefinition>(Spec->SourceObject.Get()) : nullptr;
    if (!Data || !Data->bOrbitSword || Spec->IsActive() || !GetAvatarActor()) return;
    for (TActorIterator<AUmbraOrbitSword> It(GetWorld()); It; ++It)
        if (It->GetOwner()==GetAvatarActor() && It->Matches(Data))
        { It->Retire(); return; }
    TryActivateAbility(Handle);
}

void UUmbraAbilitySystemComponent::GrantGuardShield(const UUmbraSweepDefinition* Definition, float Level, const FUmbraSkillDamageSnapshot& School)
{
    if (!IsOwnerActorAuthoritative() || !Definition) return;
    ClearGuardShield();
    GuardShieldDefinition = Definition;
    bGuardFire=School.bHasEnchantment && School.Element==EUmbraWeaponDamageType::Fire;
    const float MaxHP=GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute());
    if(Definition->bUseSchoolBuffGrowth)
    {
        auto Stats=MakeOutgoingSpec(UUmbraSkillGuardEffect::StaticClass(),Level,MakeEffectContext());
        Stats.Data->SetDuration(Definition->GuardDuration,true);
        Stats.Data->SetSetByCallerMagnitude(TEXT("GuardArmor"),MaxHP*Definition->GuardArmorHealthFraction.GetValueAtLevel(Level));
        Stats.Data->SetSetByCallerMagnitude(TEXT("GuardResistance"),0.f);
        for(int32 I=0;I<6;++I)Stats.Data->SetSetByCallerMagnitude(FName(*FString::Printf(TEXT("GuardElement%d"),I)),School.bHasEnchantment && int32(School.Element)==I+3 ? Definition->GuardElementResistance.GetValueAtLevel(Level) : 0.f);
        GuardStatsEffect=ApplyGameplayEffectSpecToSelf(*Stats.Data.Get());
    }
    const double BaseShield = Definition->bUseSchoolBuffGrowth
        ? Definition->GuardBase.GetValueAtLevel(Level)+Definition->GuardHealthFraction.GetValueAtLevel(Level)*MaxHP
        : Definition->bUseGuardGrowth
        ? Definition->GuardBase.GetValueAtLevel(Level) + Definition->GuardAPCoefficient.GetValueAtLevel(Level) * GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute())
            + Definition->GuardMaxHealthCoefficient * GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute())
        : double(GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute())) * Definition->GuardShieldFraction;
    SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),
        float(FMath::Min(double(MAX_flt), BaseShield
            * (1. + GetNumericAttribute(UUmbraAttributeSet::GetShieldGenerationAttribute())))));
    MulticastSkillActiveEffect(Definition, true, false, bGuardFire, School.bHasEnchantment ? int32(School.Element) : -1);
    GetWorld()->GetTimerManager().SetTimer(GuardShieldTimer, this, &ThisClass::ExpireGuardShield, Definition->GuardDuration, false);
    GuardPresentationTime.Definition=Definition;
    GuardPresentationTime.InitialShield=GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute());
    GuardPresentationTime.Duration=GetWorld()->GetTimerManager().GetTimerRate(GuardShieldTimer);
    GuardPresentationTime.EndsAt=GetWorld()->GetTimeSeconds()+GetWorld()->GetTimerManager().GetTimerRemaining(GuardShieldTimer);
    GetOwner()->ForceNetUpdate();
}
void UUmbraAbilitySystemComponent::ExpireGuardShield()
{
    if (GuardShieldDefinition && (GuardShieldDefinition->GuardOrbitNiagara || !GuardShieldDefinition->bSchoolGatedFire || bGuardFire)) MulticastSkillAccent(GuardShieldDefinition,GuardShieldDefinition->EndSound,.45f);
    ClearGuardShield();
}
void UUmbraAbilitySystemComponent::NotifyGuardAbsorbed(bool bBroken)
{
    if (!IsOwnerActorAuthoritative() || !GuardShieldDefinition) return;
    const double Now=GetWorld()->GetTimeSeconds();
    if ((GuardShieldDefinition->GuardOrbitNiagara || !GuardShieldDefinition->bSchoolGatedFire || bGuardFire) && (bBroken || Now-LastShieldSoundTime>=.12))
    {
        MulticastSkillAccent(GuardShieldDefinition,bBroken ? GuardShieldDefinition->ShieldBreakSound : GuardShieldDefinition->ShieldHitSound,bBroken ? .85f : .5f);
        LastShieldSoundTime=Now;
    }
    if (bBroken) ClearGuardShield();
}
void UUmbraAbilitySystemComponent::ClearGuardShield()
{
    if (IsOwnerActorAuthoritative()) { GuardPresentationTime={}; GetOwner()->ForceNetUpdate(); }
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(GuardShieldTimer);
    if (!GuardShieldDefinition) return;
    if (IsOwnerActorAuthoritative())
    {
        SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
        MulticastSkillActiveEffect(GuardShieldDefinition, false);
    }
    GuardShieldDefinition = nullptr;
    if(GuardStatsEffect.IsValid())RemoveActiveGameplayEffect(GuardStatsEffect);
    GuardStatsEffect.Invalidate();
}

void UUmbraAbilitySystemComponent::ClearFocusVisual()
{
    if (auto* Delegate = OnGameplayEffectRemoved_InfoDelegate(FocusVisualEffect))
        Delegate->Remove(FocusRemovedDelegate);
    FocusRemovedDelegate.Reset();
    FocusVisualEffect.Invalidate();
    if (IsValid(FocusVisual)) FocusVisual->Destroy();
    FocusVisual = nullptr;
    FocusAudioDefinition = nullptr;
}

void UUmbraAbilitySystemComponent::HandleFocusRemoved(const FGameplayEffectRemovalInfo& Info)
{
    if (!Info.bPrematureRemoval && FocusAudioDefinition && IsOwnerActorAuthoritative() && (!FocusAudioDefinition->bSchoolGatedFire || (FocusSchool.bHasEnchantment && FocusSchool.Element==EUmbraWeaponDamageType::Fire)))
        MulticastSkillAccent(FocusAudioDefinition,FocusAudioDefinition->EndSound,.4f);
    ClearFocusVisual();
}

void UUmbraAbilitySystemComponent::TrackFocusVisual(FActiveGameplayEffectHandle Handle, const UUmbraSweepDefinition* Definition, const FUmbraSkillDamageSnapshot& School)
{
    ClearFocusVisual();
    if (!IsOwnerActorAuthoritative() || !Definition || !GetAvatarActor() || !GetActiveGameplayEffect(Handle)) return;
    FocusVisualEffect = Handle;
    FocusAudioDefinition = Definition;
    FocusSchool=School;FocusAPCoefficient=Definition->FocusEnchantmentAP.GetValueAtLevel(School.Level);
    FocusBase=Definition->FocusEnchantmentBase.GetValueAtLevel(School.Level);
    FocusSchool.StatusDamageBase=Definition->StatusDamageBase.GetValueAtLevel(School.Level);
    if (auto* Delegate = OnGameplayEffectRemoved_InfoDelegate(Handle))
        FocusRemovedDelegate = Delegate->AddUObject(this, &ThisClass::HandleFocusRemoved);
    FActorSpawnParameters Params;
    Params.Owner = GetAvatarActor();
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    const bool bNeutral = Definition->bSchoolGatedFire && (!School.bHasEnchantment || School.Element!=EUmbraWeaponDamageType::Fire);
    const auto* SourceStyle = School.bHasEnchantment ? Definition->FocusSchoolVisuals.Find(School.Element) : nullptr;
    if (bNeutral && !Definition->FocusNeutralStartNiagara && !Definition->FocusNeutralLoopNiagara
        && !(SourceStyle && SourceStyle->SourceVisual) && !Definition->EnchantmentAudio.Contains(School.Element)) return;
    FocusVisual = GetWorld()->SpawnActor<AUmbraFocusVisual>(AUmbraFocusVisual::StaticClass(), GetAvatarActor()->GetActorTransform(), Params);
    if (FocusVisual) FocusVisual->Initialize(Definition,bNeutral,School.bHasEnchantment ? School.Element : EUmbraWeaponDamageType::Slashing);
}

void UUmbraAbilitySystemComponent::PlaySkillCastSound(const UUmbraSweepDefinition* Definition, USoundBase* Sound)
{
    if (auto* Old=SkillCastSounds.Find(Definition->SkillId); Old && Old->IsValid()) (*Old)->FadeOut(.08f,0.f);
    SkillCastSounds.Remove(Definition->SkillId);
    if (!Sound || !GetAvatarActor() || GetNetMode()==NM_DedicatedServer) return;
    SkillCastSounds.Add(Definition->SkillId,UGameplayStatics::SpawnSoundAttached(Sound,GetAvatarActor()->GetRootComponent(),NAME_None,
        FVector::ZeroVector,EAttachLocation::KeepRelativeOffset,true,Definition->SkillSoundVolume,1.f,0.f,Definition->SkillAttenuation,Definition->SkillSoundConcurrency,true));
}
void UUmbraAbilitySystemComponent::MulticastSkillAccent_Implementation(const UUmbraSweepDefinition* Definition, USoundBase* Sound,float VolumeScale)
{
    if (!Definition || !Sound || !GetAvatarActor() || GetNetMode()==NM_DedicatedServer) return;
    UGameplayStatics::SpawnSoundAttached(Sound,GetAvatarActor()->GetRootComponent(),NAME_None,FVector::ZeroVector,
        EAttachLocation::KeepRelativeOffset,true,Definition->SkillSoundVolume*VolumeScale,1.f,0.f,Definition->SkillAttenuation,Definition->SkillSoundConcurrency,true);
}

AUmbraFocusVisual* UUmbraAbilitySystemComponent::GetActiveFocusVisual() const
{
    return GetActiveGameplayEffect(FocusVisualEffect) ? FocusVisual.Get() : nullptr;
}

const UUmbraSweepDefinition* UUmbraAbilitySystemComponent::GetActiveFocusDefinition() const
{
    return GetActiveGameplayEffect(FocusVisualEffect) ? FocusAudioDefinition.Get() : nullptr;
}

bool UUmbraAbilitySystemComponent::ReadFocusEnchantment(EUmbraWeaponDamageType& Element,float& Coefficient,float* Base) const
{
    if(!GetActiveGameplayEffect(FocusVisualEffect) || !FocusSchool.bHasEnchantment
        || !FMath::IsFinite(FocusAPCoefficient) || !FMath::IsFinite(FocusBase)
        || FocusAPCoefficient<0.f || FocusBase<0.f || (FocusAPCoefficient<=0.f && FocusBase<=0.f))return false;
    Element=FocusSchool.Element;Coefficient=FocusAPCoefficient;if(Base)*Base=FocusBase;return true;
}

bool UUmbraAbilitySystemComponent::ReadFocusStatusPayload(FUmbraSkillDamageSnapshot& Out, const UUmbraSweepDefinition*& Definition) const
{
    EUmbraWeaponDamageType Element; float Coefficient;
    if (!ReadFocusEnchantment(Element,Coefficient) || !FocusAudioDefinition) return false;
    Out=FocusSchool; Out.bEnabled=true; Out.bHasEnchantment=true;
    Out.Enchantment.Minimum=Out.Enchantment.Maximum=Out.StatusDamageBase;
    Out.Enchantment.Coefficient=Coefficient;
    Definition=FocusAudioDefinition.Get(); return true;
}
