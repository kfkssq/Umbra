// Copyright Epic Games, Inc. All Rights Reserved.

#include "Characters/UmbraPlayerCharacter.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Audio/UmbraAudioComponent.h"
#include "Skills/UmbraSweepAbility.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Animation/AnimSequence.h"
#include "Net/UnrealNetwork.h"

#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Interfaces/UmbraAttackable.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "Camera/CameraComponent.h"
#include "Components/MeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputActionValue.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Player/UmbraPlayerState.h"
#include "Umbra.h"
#include "UmbraPlayerController.h"

AUmbraPlayerCharacter::AUmbraPlayerCharacter()
{
	AudioEvents = CreateDefaultSubobject<UUmbraAudioComponent>(TEXT("AudioEvents"));
	PrimaryActorTick.bCanEverTick = true;

	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->bUseControllerDesiredRotation = false;
	GetCharacterMovement()->RotationRate = FRotator(0.0f, 600.0f, 0.0f);
	GetCharacterMovement()->MaxWalkSpeed = 500.0f;
	GetCharacterMovement()->BrakingDecelerationWalking = 2000.0f;
	GetMesh()->SetRenderCustomDepth(false);
	GetMesh()->SetCustomDepthStencilValue(0);

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->SetUsingAbsoluteRotation(true);
	CameraBoom->TargetArmLength = 900.0f;
	CameraBoom->SetRelativeRotation(FRotator(-55.0f, 0.0f, 0.0f));
	CameraBoom->bUsePawnControlRotation = false;
	CameraBoom->bDoCollisionTest = false;
	CameraBoom->bEnableCameraLag = true;
	CameraBoom->CameraLagSpeed = 8.0f;
	CameraBoom->CameraLagMaxDistance = 150.0f;

	TopDownCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("TopDownCamera"));
	TopDownCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	TopDownCamera->bUsePawnControlRotation = false;
}

void AUmbraPlayerCharacter::BeginPlay()
{
	Super::BeginPlay();

	// CharacterMovement is the sole owner of locomotion facing. Blueprint component
	// defaults may tune RotationRate, but may not restore controller/custom-Tick rotation.
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;
	GetCharacterMovement()->bUseControllerDesiredRotation = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	PrimaryAttackFacingInstanceId = 0;

	// The player and all owned presentation meshes are never part of the enemy-hover stencil mask.
	TInlineComponentArray<UMeshComponent*> OwnedMeshComponents(this);
	for (UMeshComponent* MeshComponent : OwnedMeshComponents)
	{
		MeshComponent->SetRenderCustomDepth(false);
		MeshComponent->SetCustomDepthStencilValue(0);
	}

	bMovementEnabled = !bIsDead;
	if (!bIsDead && GetCharacterMovement()->MovementMode == MOVE_None)
	{
		GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	}
}

void AUmbraPlayerCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
    if (PrimaryAttackFacingInstanceId && AttackTurnDuration>0.f && !bIsDead && (HasAuthority() || IsLocallyControlled()))
    {
        AttackTurnElapsed += DeltaSeconds;
        const float T=FMath::Clamp(AttackTurnElapsed/AttackTurnDuration,0.f,1.f);
        const float Smooth=T*T*(3.f-2.f*T);
        SetActorRotation(FRotator(0.f,AttackTurnStartYaw+FMath::FindDeltaAngleDegrees(AttackTurnStartYaw,AttackTurnTargetYaw)*Smooth,0.f));
        if(T>=1.f)AttackTurnDuration=0.f;
    }
    if (bMobileCastFacing && !bIsDead && (HasAuthority() || IsLocallyControlled()))
    {
        const auto* ASC=GetAbilitySystemComponent();
        if (ASC && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_MobileCasting))
        {
            const FVector ToPoint=((IsValid(MobileCastFacingActor) ? MobileCastFacingActor->GetActorLocation() : MobileCastFacingPoint)-GetActorLocation()).GetSafeNormal2D();
            if (!ToPoint.IsNearlyZero())
            {
                // Core bow follows the target without teleporting the mesh and cloth each shot.
                const FRotator Facing=(IsCoreBowPresentation() || IsMobileWavePresentation())
                    ? FMath::RInterpConstantTo(GetActorRotation(),ToPoint.Rotation(),DeltaSeconds,GetCharacterMovement()->RotationRate.Yaw)
                    : ToPoint.Rotation();
                SetActorRotation(Facing);
            }
        }
    }
    if (GetVelocity().SizeSquared2D()>25.f) BowMovementDirection=GetCastMovementDirection();

	if (IsLocallyControlled() && !bIsDead)
	{
		if (UUmbraAbilitySystemComponent* AbilitySystemComponent = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponent()))
		{
			AbilitySystemComponent->ProcessAbilityInput(DeltaSeconds);
		}
	}

}

void AUmbraPlayerCharacter::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	InitializeAbilitySystem();
}

void AUmbraPlayerCharacter::OnRep_PlayerState()
{
	Super::OnRep_PlayerState();
	InitializeAbilitySystem();
}

UAbilitySystemComponent* AUmbraPlayerCharacter::GetAbilitySystemComponent() const
{
	const AUmbraPlayerState* UmbraPlayerState = GetPlayerState<AUmbraPlayerState>();
	return UmbraPlayerState ? UmbraPlayerState->GetAbilitySystemComponent() : nullptr;
}

float AUmbraPlayerCharacter::GetLocomotionAnimationPlayRate() const
{
	const UCharacterMovementComponent* Movement = GetCharacterMovement();
	const float ReferenceSpeed = FMath::IsFinite(LocomotionAnimationReferenceSpeed)
		? FMath::Max(1.f, LocomotionAnimationReferenceSpeed) : 500.f;
	const float MinRate = FMath::Clamp(FMath::IsFinite(MinLocomotionAnimationPlayRate)
		? MinLocomotionAnimationPlayRate : 0.25f, 0.05f, 10.f);
	const float MaxRate = FMath::Max(MinRate, FMath::Clamp(FMath::IsFinite(MaxLocomotionAnimationPlayRate)
		? MaxLocomotionAnimationPlayRate : 3.f, 0.05f, 10.f));
	const float TargetSpeed = Movement && FMath::IsFinite(Movement->MaxWalkSpeed)
		? FMath::Max(0.f, Movement->MaxWalkSpeed) : 0.f;
	return FMath::Clamp(TargetSpeed / ReferenceSpeed, MinRate, MaxRate);
}

float AUmbraPlayerCharacter::CalculateMovementYawRate(float MoveSpeed) const
{
	const float ReferenceSpeed = FMath::IsFinite(LocomotionAnimationReferenceSpeed)
		? FMath::Max(1.f, LocomotionAnimationReferenceSpeed) : 500.f;
	const float BaseYawRate = FMath::IsFinite(BaseMovementYawRate)
		? FMath::Max(0.f, BaseMovementYawRate) : 600.f;
	const float MaxYawRate = FMath::Max(BaseYawRate, FMath::IsFinite(MaxMovementYawRate)
		? FMath::Max(0.f, MaxMovementYawRate) : 1800.f);
	const float SafeMoveSpeed = FMath::IsFinite(MoveSpeed) ? FMath::Max(0.f, MoveSpeed) : 0.f;
	return FMath::Clamp(BaseYawRate * SafeMoveSpeed / ReferenceSpeed, 0.f, MaxYawRate);
}

void AUmbraPlayerCharacter::ApplyMoveSpeedDrivenYawRate(float MoveSpeed)
{
	if (UCharacterMovementComponent* Movement = GetCharacterMovement())
	{
		Movement->RotationRate.Yaw = CalculateMovementYawRate(MoveSpeed);
	}
}

void AUmbraPlayerCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!EnhancedInputComponent)
	{
		UE_LOG(LogUmbra, Error, TEXT("%s requires an Enhanced Input component."), *GetNameSafe(this));
		return;
	}

	if (!MoveAction)
	{
		UE_LOG(LogUmbra, Warning, TEXT("No MoveAction is configured for %s."), *GetNameSafe(this));
	}
	else
	{
		EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AUmbraPlayerCharacter::Move);
	}

	for (const FUmbraTaggedInputAction& TaggedInputAction : AbilityInputActions)
	{
		if (!TaggedInputAction.InputAction || !TaggedInputAction.InputTag.IsValid())
		{
			continue;
		}
		if (TaggedInputAction.InputTag.MatchesTagExact(UmbraGameplayTags::Input_Attack_Primary))
		{
			continue;
		}

		EnhancedInputComponent->BindAction(
			TaggedInputAction.InputAction,
			ETriggerEvent::Started,
			this,
			&AUmbraPlayerCharacter::AbilityInputTagPressed,
			TaggedInputAction.InputTag);
		EnhancedInputComponent->BindAction(
			TaggedInputAction.InputAction,
			ETriggerEvent::Completed,
			this,
			&AUmbraPlayerCharacter::AbilityInputTagReleased,
			TaggedInputAction.InputTag);
		EnhancedInputComponent->BindAction(
			TaggedInputAction.InputAction,
			ETriggerEvent::Canceled,
			this,
			&AUmbraPlayerCharacter::AbilityInputTagReleased,
			TaggedInputAction.InputTag);
	}
}

bool AUmbraPlayerCharacter::TryActivatePrimaryAttack(AActor* TargetActor, bool bContinueAttacking)
{
	UUmbraAbilitySystemComponent* AbilitySystemComponent = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponent());
	if (bIsDead || !IsValid(TargetActor) || !AbilitySystemComponent || AbilitySystemComponent->IsLeapSkillActive())
	{
		return false;
	}

    if (auto* PC=Cast<AUmbraPlayerController>(GetController()); PC && PC->SkillTargeting && PC->SkillTargeting->IsWaveAttackMode())
        return PC->SkillTargeting->TryWavePrimaryAttack(TargetActor);
	PrimaryAttackTarget = TargetActor;
	bContinuePrimaryAttack = bContinueAttacking;
	if (!HasAuthority())
	{
		AbilitySystemComponent->ServerReceivePrimaryAttackIntent(TargetActor,
			AbilitySystemComponent->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking),
			bContinueAttacking);
	}
	if (AbilitySystemComponent->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking))
	{
		FGameplayEventData ComboInputEvent;
		ComboInputEvent.EventTag = UmbraGameplayTags::Event_Attack_ComboInput;
		ComboInputEvent.Instigator = this;
		ComboInputEvent.Target = TargetActor;
		UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(
			this,
			UmbraGameplayTags::Event_Attack_ComboInput,
			ComboInputEvent);
		return true;
	}

	FGameplayTagContainer AbilityTags;
	AbilityTags.AddTag(UmbraGameplayTags::Ability_Attack_Basic);
	if (AbilitySystemComponent->TryActivateAbilitiesByTag(AbilityTags))
	{
		return true;
	}

	PrimaryAttackTarget.Reset();
	bContinuePrimaryAttack = false;
	return false;
}

bool AUmbraPlayerCharacter::IsTargetInPrimaryAttackRange(const AActor* TargetActor, float ExtraTolerance) const
{
	if (!IsValid(TargetActor)) return false;
    const auto* TargetPC=Cast<AUmbraPlayerController>(GetController());
    if (bRequirePrimaryAttackSight || (TargetPC && TargetPC->SkillTargeting && TargetPC->SkillTargeting->IsMobilePrimaryMode()))
    {
        FHitResult Hit; FCollisionQueryParams Query(SCENE_QUERY_STAT(RangedAttackSight),false,this);
        if (GetWorld()->LineTraceSingleByChannel(Hit,GetActorLocation()+FVector(0,0,15),TargetActor->GetActorLocation(),ECC_Visibility,Query)
            && Hit.GetActor()!=TargetActor) return false;
    }
    if (const auto* PC=Cast<AUmbraPlayerController>(GetController()); PC && PC->SkillTargeting && PC->SkillTargeting->IsWaveAttackMode())
        return FVector::DistSquared2D(GetActorLocation(),TargetActor->GetActorLocation())<=FMath::Square(PC->SkillTargeting->GetWaveAttackRange());
	const ACharacter* TargetCharacter = Cast<ACharacter>(TargetActor);
	const float TargetRadius = TargetCharacter && TargetCharacter->GetCapsuleComponent()
		? TargetCharacter->GetCapsuleComponent()->GetScaledCapsuleRadius() : 0.f;
	return FVector::DistSquared2D(GetActorLocation(), TargetActor->GetActorLocation())
		<= FMath::Square(FMath::Max(0.f, PrimaryAttackRange + TargetRadius + FMath::Max(0.f, ExtraTolerance)));
}

void AUmbraPlayerCharacter::ReceivePrimaryAttackIntent(
	AActor* TargetActor, bool bCombo, bool bContinueAttacking)
{
    if (const auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponent()))
        if (ASC->IsLeapSkillActive()) return;

	if (!HasAuthority() || bIsDead)
	{
		return;
	}
	if (!IsValid(TargetActor) || TargetActor == this || TargetActor->GetWorld() != GetWorld()
		|| !TargetActor->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(TargetActor)
		|| !IsTargetInPrimaryAttackRange(TargetActor, 100.f))
	{
		PrimaryAttackTarget.Reset();
		bContinuePrimaryAttack = false;
		return;
	}
    if (auto* PC=Cast<AUmbraPlayerController>(GetController()); PC && PC->SkillTargeting && PC->SkillTargeting->IsWaveAttackMode())
        return; // Wave-mode attacks use the targeted-skill RPC, never the melee combo RPC.
	PrimaryAttackTarget = TargetActor;
	bContinuePrimaryAttack = bContinueAttacking;
	// The authoritative windup timer still decides whether this intent resolves a hit.
	if (bCombo && GetAbilitySystemComponent()
		&& GetAbilitySystemComponent()->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking))
	{
		FGameplayEventData Event;
		Event.EventTag = UmbraGameplayTags::Event_Attack_ComboInput;
		Event.Instigator = this;
		Event.Target = TargetActor;
		UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(this, Event.EventTag, Event);
	}
	else if (!bCombo && GetAbilitySystemComponent()
		&& !GetAbilitySystemComponent()->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking))
	{
		// The client-predicted activation does not replicate this transient target pointer.
		// Start the authoritative ability once the owned ASC RPC arrives.
		TryActivatePrimaryAttack(TargetActor, bContinueAttacking);
	}
}

void AUmbraPlayerCharacter::StopPrimaryAttackContinuation()
{
	const bool bWasContinuing = bContinuePrimaryAttack;
	bContinuePrimaryAttack = false;
	if (bWasContinuing && !HasAuthority())
	{
		if (UUmbraAbilitySystemComponent* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponent()))
		{
			ASC->ServerCancelPrimaryAttackContinuation();
		}
	}
}

void AUmbraPlayerCharacter::Move(const FInputActionValue& Value)
{
	if (!bMovementEnabled)
	{
		return;
	}

	const FVector2D MovementInput = Value.Get<FVector2D>();
	if (MovementInput.IsNearlyZero())
	{
		return;
	}

	const FRotator MovementRotation(0.0f, CameraBoom->GetComponentRotation().Yaw, 0.0f);
	const FVector ForwardDirection = MovementRotation.RotateVector(FVector::ForwardVector);
	const FVector RightDirection = MovementRotation.RotateVector(FVector::RightVector);
	const FVector MovementDirection =
		(ForwardDirection * MovementInput.Y + RightDirection * MovementInput.X).GetSafeNormal();
	if (AUmbraPlayerController* PlayerController = Cast<AUmbraPlayerController>(GetController()))
	{
		if (!PlayerController->TryBeginManualMovement(MovementDirection))
		{
			return;
		}
	}

	AddMovementInput(ForwardDirection, MovementInput.Y);
	AddMovementInput(RightDirection, MovementInput.X);
}

void AUmbraPlayerCharacter::BeginPrimaryAttackFacing(uint32 AttackInstanceId, const FVector& WorldLocation, float WindupSeconds)
{
	if (bIsDead || AttackInstanceId == 0)
	{
		return;
	}

	PrimaryAttackFacingInstanceId = AttackInstanceId;
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;
	GetCharacterMovement()->StopMovementImmediately();
	ConsumeMovementInputVector();
	GetCharacterMovement()->bUseControllerDesiredRotation = false;
	GetCharacterMovement()->bOrientRotationToMovement = false;

	FVector FacingDirection = WorldLocation - GetActorLocation();
	FacingDirection.Z = 0.0f;
	if (!FacingDirection.IsNearlyZero())
	{
        AttackTurnStartYaw=GetActorRotation().Yaw;AttackTurnTargetYaw=FacingDirection.Rotation().Yaw;AttackTurnElapsed=0.f;
        AttackTurnDuration=FMath::Min(FMath::Max(0.f,PrimaryAttackTurnDuration),FMath::Max(0.f,WindupSeconds*.5f));
        if(AttackTurnDuration<=SMALL_NUMBER)SetActorRotation(FRotator(0.0f,AttackTurnTargetYaw,0.0f));
	}
}

void AUmbraPlayerCharacter::EndPrimaryAttackFacing(uint32 AttackInstanceId)
{
	if (AttackInstanceId == 0 || AttackInstanceId != PrimaryAttackFacingInstanceId)
	{
		return;
	}

	PrimaryAttackFacingInstanceId = 0;
    AttackTurnDuration=0.f;
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;
	GetCharacterMovement()->bUseControllerDesiredRotation = false;

	const UAbilitySystemComponent* AbilitySystemComponent = GetAbilitySystemComponent();
	if (!AbilitySystemComponent
		|| !AbilitySystemComponent->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead))
	{
		// Do not write ActorRotation here. The first real movement input/path segment
		// becomes CharacterMovement's desired direction and RotationRate limits the turn.
		GetCharacterMovement()->bOrientRotationToMovement = true;
	}
}

void AUmbraPlayerCharacter::MoveTowardWorldLocation(const FVector& WorldLocation)
{
	if (!bMovementEnabled)
	{
		return;
	}

	FVector MovementDirection = WorldLocation - GetActorLocation();
	MovementDirection.Z = 0.0f;
	MovementDirection = MovementDirection.GetSafeNormal();
	if (MovementDirection.IsNearlyZero())
	{
		return;
	}

	AddMovementInput(MovementDirection);
}

void AUmbraPlayerCharacter::FinishSpawnAnimation()
{
	bMovementEnabled = !bIsDead;
	if (!bIsDead && GetCharacterMovement()->MovementMode == MOVE_None)
	{
		GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	}
}


void AUmbraPlayerCharacter::AbilityInputTagPressed(FGameplayTag InputTag)
{
	if (bIsDead) return;
	if (const auto* PC=Cast<AUmbraPlayerController>(GetController());PC && PC->IsCharacterMenuOpen())return;
	if (auto* PC = Cast<AUmbraPlayerController>(GetController()); PC && PC->SkillTargeting
		&& PC->SkillTargeting->HandleSkillInput(InputTag)) return;
	if (const AUmbraPlayerController* PlayerController = Cast<AUmbraPlayerController>(GetController());
		PlayerController && PlayerController->IsCharacterMenuOpen())
	{
		return;
	}
	if (UUmbraAbilitySystemComponent* AbilitySystemComponent = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponent()))
	{
		if (InputTag == UmbraGameplayTags::Input_BlinkDash)
        {
            FVector Aim=GetVelocity().GetSafeNormal2D();FHitResult Hit;
            if(auto* PC=Cast<AUmbraPlayerController>(GetController());PC && PC->IsLocalController())
            {
                if(Aim.IsNearlyZero() && PC->GetCursorGroundHit(Hit))Aim=(Hit.ImpactPoint-GetActorLocation()).GetSafeNormal2D();
                if(Aim.IsNearlyZero())Aim=GetActorForwardVector().GetSafeNormal2D();
                AbilitySystemComponent->ServerReceiveSkillAim(Aim);
                PC->CancelAutoMove();
            }
        }
		if (InputTag == UmbraGameplayTags::Input_Skill_Seven)
		{
			FHitResult Hit;
			if (const auto* PC = Cast<AUmbraPlayerController>(GetController()); PC && PC->IsLocalController()
				&& PC->GetCursorGroundHit(Hit))
			{
				const FVector Aim = (Hit.ImpactPoint - GetActorLocation()).GetSafeNormal2D();
				if (!Aim.IsNearlyZero()) AbilitySystemComponent->ServerReceiveSkillAim(Aim);
			}
		}
		AbilitySystemComponent->AbilityInputTagPressed(InputTag);
	}
}

void AUmbraPlayerCharacter::AbilityInputTagReleased(FGameplayTag InputTag)
{
	if (UUmbraAbilitySystemComponent* AbilitySystemComponent = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponent()))
	{
		AbilitySystemComponent->AbilityInputTagReleased(InputTag);
	}
}

void AUmbraPlayerCharacter::InitializeAbilitySystem()
{
	AUmbraPlayerState* UmbraPlayerState = GetPlayerState<AUmbraPlayerState>();
	if (!UmbraPlayerState)
	{
		return;
	}

	UUmbraAbilitySystemComponent* AbilitySystemComponent = UmbraPlayerState->GetUmbraAbilitySystemComponent();
	if (!AbilitySystemComponent)
	{
		return;
	}

	AbilitySystemComponent->ClearAbilityInput();
	AbilitySystemComponent->InitAbilityActorInfo(UmbraPlayerState, this);
	UmbraPlayerState->InitializeAttributes();
	UmbraPlayerState->GrantInitialAbilities();
	if (BoundHealthASC.IsValid())
		BoundHealthASC->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(HealthChangedHandle);
	BoundHealthASC = AbilitySystemComponent;
	HealthChangedHandle = AbilitySystemComponent->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute())
		.AddUObject(this, &AUmbraPlayerCharacter::HandleHealthChanged);
	// Replicated death can precede PlayerState/ASC initialization.
	if (bIsDead)
	{
		ApplyDeathAbilityState();
		GetCharacterMovement()->DisableMovement();
	}
	FOnAttributeChangeData Health;
	Health.NewValue = AbilitySystemComponent->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
	HandleHealthChanged(Health);
}

void AUmbraPlayerCharacter::HandleHealthChanged(const FOnAttributeChangeData& ChangeData)
{
	if (!HasAuthority() || bIsDead || ChangeData.NewValue > 0.f) return;
	bIsDead = true;
	ApplyDeathState();
	AudioEvents->PlayAuthority(EUmbraAudioEvent::Death, AudioEvents->GetContext(), GetActorLocation());
	ForceNetUpdate();
}

void AUmbraPlayerCharacter::ApplyDeathAbilityState()
{
	if (UAbilitySystemComponent* ASC = GetAbilitySystemComponent())
	{
		ASC->SetLooseGameplayTagCount(UmbraGameplayTags::State_Dead, 1);
		ASC->RemoveActiveGameplayEffectBySourceEffect(UUmbraSkillFocusEffect::StaticClass(), ASC);
		if (UUmbraAbilitySystemComponent* UmbraASC = Cast<UUmbraAbilitySystemComponent>(ASC)) UmbraASC->ClearAbilityInput();
		ASC->CancelAllAbilities();
	}
}

void AUmbraPlayerCharacter::ApplyDeathState()
{
	if (bDeathStateApplied) return;
	bDeathStateApplied = true;
	bMovementEnabled = false;
	StopPrimaryAttackContinuation();
	ClearPrimaryAttackTarget();
	ApplyDeathAbilityState();
	if (AController* OwningController = GetController()) OwningController->StopMovement();
	ConsumeMovementInputVector();
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->DisableMovement();
	GetCharacterMovement()->bOrientRotationToMovement = false;
	GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	// Single-node playback prevents locomotion transitions from overriding the corpse.
	if (DeathAnimation) GetMesh()->PlayAnimation(DeathAnimation, false);
	else UE_LOG(LogUmbra, Warning, TEXT("%s has no DeathAnimation configured."), *GetName());
	OnDeathStarted();
}

void AUmbraPlayerCharacter::OnRep_IsDead()
{
	if (bIsDead) ApplyDeathState();
}

void AUmbraPlayerCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AUmbraPlayerCharacter, bIsDead);
    DOREPLIFETIME(AUmbraPlayerCharacter, bMobileCastFacing);
    DOREPLIFETIME(AUmbraPlayerCharacter, MobileCastFacingPoint);
    DOREPLIFETIME(AUmbraPlayerCharacter, MobileCastFacingActor);
}

void AUmbraPlayerCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (BoundHealthASC.IsValid())
		BoundHealthASC->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(HealthChangedHandle);
	Super::EndPlay(EndPlayReason);
}

float AUmbraPlayerCharacter::GetCastMovementDirection() const
{
    const FVector Local = FRotator(0,GetActorRotation().Yaw,0).UnrotateVector(GetVelocity());
    return Local.SizeSquared2D()>1.f ? FMath::RadiansToDegrees(FMath::Atan2(Local.Y,Local.X)) : 0.f;
}
float AUmbraPlayerCharacter::GetCastMovementPlayRate() const
{
    float Reference=LocomotionAnimationReferenceSpeed;
    if (IsCoreBowPresentation() && BowLocomotionReferenceSpeeds.GetMin()>1.f)
    {
        const float Angle=FMath::Abs(GetCastMovementDirection());
        Reference=Angle<=90.f ? FMath::Lerp(BowLocomotionReferenceSpeeds.X,BowLocomotionReferenceSpeeds.Y,Angle/90.f)
            : FMath::Lerp(BowLocomotionReferenceSpeeds.Y,BowLocomotionReferenceSpeeds.Z,(Angle-90.f)/90.f);
    }
    return FMath::Clamp(GetVelocity().Size2D()/FMath::Max(1.f,Reference),.1f,3.f);
}
bool AUmbraPlayerCharacter::UseDirectionalCastLocomotion() const
{
    const auto* ASC = GetAbilitySystemComponent();
    return ASC && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_MobileCasting)
        && GetCharacterMovement()->IsMovingOnGround() && GetVelocity().SizeSquared2D()>25.f;
}

bool AUmbraPlayerCharacter::IsCoreBowPresentation() const
{
    const auto* Anim=GetMesh()->GetAnimInstance();
    const auto* Montage=Anim ? Anim->GetCurrentActiveMontage() : nullptr;
    return Montage && Montage->GetPathName().StartsWith(TEXT("/Game/Skills/Rogue/"))
        && Montage->GetName().EndsWith(TEXT("_Mobile"));
}
bool AUmbraPlayerCharacter::IsMobileWavePresentation() const
{
    const auto* ASC=GetAbilitySystemComponent();
    if (ASC) for (const auto& Spec:ASC->GetActivatableAbilities())
        if (const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get()); Spec.IsActive() && D && D->bScaleCastWithAttackSpeed && D->IsMobilePrimarySkill()) return true;
    const auto* PC=Cast<AUmbraPlayerController>(GetController());
    return !bIsDead && GetWorld()->GetTimeSeconds()<WaveReadyUntil && PC && PC->SkillTargeting && PC->SkillTargeting->IsMobilePrimaryMode();
}

void AUmbraPlayerCharacter::BeginMobileCastFacing(const FVector& Point, AActor* Target)
{
    if (!HasAuthority() || Point.ContainsNaN()) return;
    MobileCastFacingPoint=Point; MobileCastFacingActor=Target; bMobileCastFacing=true; ForceNetUpdate();
}
void AUmbraPlayerCharacter::EndMobileCastFacing()
{
    if (!HasAuthority()) return;
    bMobileCastFacing=false; MobileCastFacingActor=nullptr; ForceNetUpdate();
}

float AUmbraPlayerCharacter::GetPrimaryAttackRange() const
{
    const auto* PC=Cast<AUmbraPlayerController>(GetController());
    return PC && PC->SkillTargeting && PC->SkillTargeting->IsWaveAttackMode() ? PC->SkillTargeting->GetWaveAttackRange() : PrimaryAttackRange;
}
