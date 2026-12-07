// Copyright Epic Games, Inc. All Rights Reserved.

#include "UmbraPlayerController.h"
#include "Camera/UmbraCutawayRegion.h"
#include "Camera/UmbraCameraPresentationComponent.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Audio/UmbraAudioComponent.h"
#include "Audio/UmbraAudioFunctionLibrary.h"

#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Blueprint/UserWidget.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "Components/SkeletalMeshComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/PawnMovementComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "HAL/IConsoleManager.h"
#include "GameFramework/HUD.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "InputMappingContext.h"
#include "Interfaces/UmbraAttackable.h"
#include "NavigationPath.h"
#include "NavigationSystem.h"
#include "Umbra.h"
#include "Widgets/Input/SVirtualJoystick.h"
#include "UI/UmbraAttributeDebugPanel.h"
#include "UI/UmbraCharacterMenu.h"

namespace UmbraAttackHighlightDebug
{
	constexpr uint64 StatusMessageKey = 1001;
	constexpr uint64 HoverEventMessageKey = 1002;
	constexpr uint64 RequestEventMessageKey = 1003;
	constexpr uint64 ForceTestMessageKey = 1004;
	constexpr uint64 FunctionEventMessageKey = 1010;
}

static TAutoConsoleVariable<float> CVarCameraOrbitSensitivity(
	TEXT("umbra.Camera.OrbitSensitivity"), 0.3f,
	TEXT("Camera yaw degrees per horizontal mouse delta while middle mouse is held. Zero disables orbit."));

AUmbraPlayerController::AUmbraPlayerController()
{
	CameraPresentation = CreateDefaultSubobject<UUmbraCameraPresentationComponent>(TEXT("CameraPresentation"));
	SkillTargeting = CreateDefaultSubobject<UUmbraSkillTargetingComponent>(TEXT("SkillTargeting"));
	AudioEvents = CreateDefaultSubobject<UUmbraAudioComponent>(TEXT("AudioEvents"));
}

void AUmbraPlayerController::BeginPlay()
{
	Super::BeginPlay();
	InitializeCombatHUD();
	InitializePointerFeedback();

	if (IsLocalPlayerController())
	{
		bShowMouseCursor = true;
		DefaultMouseCursor = EMouseCursor::Default;
		FInputModeGameAndUI InputMode;
		InputMode.SetHideCursorDuringCapture(false);
		SetInputMode(InputMode);
		UE_LOG(LogUmbra, Log, TEXT("Attack highlight debug: local controller %s is updating cursor hover."), *GetNameSafe(this));
	}

	if (IsLocalPlayerController() && ShouldUseTouchControls())
	{
		MobileControlsWidget = CreateWidget<UUserWidget>(this, MobileControlsWidgetClass);
		if (MobileControlsWidget)
		{
			MobileControlsWidget->AddToPlayerScreen(0);
		}
		else
		{
			UE_LOG(LogUmbra, Error, TEXT("Could not spawn mobile controls widget."));
		}
	}
	CreateAttributeDebugPanel();
	if (IsLocalPlayerController() && SkillBarClass)
	{
		SkillBar = CreateWidget<UUserWidget>(this, SkillBarClass);
		if (SkillBar)
		{
			SkillBar->AddToViewport(5);
			// SetPosition resets viewport anchors in UE; apply the anchor after the offset.
			SkillBar->SetPositionInViewport(SkillBarOffset, false);
			SkillBar->SetAnchorsInViewport(FAnchors(0.5f, 1.f));
			SkillBar->SetAlignmentInViewport(FVector2D(0.5f, 1.f));
			SkillBar->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
		}
	}
}

void AUmbraPlayerController::SetPawn(APawn* InPawn)
{
	if (InPawn != GetPawn())
	{
		// Command state belongs to one avatar and must never leak across respawn/possession.
		// Character switching preserves a trade session until possession commits or rolls back.
		if (!bSwitchingCharacter) CloseServiceScreen();
		CancelCombatCommandState();
	}
	Super::SetPawn(InPawn);
}

void AUmbraPlayerController::InitializeCombatHUD()
{
	if (!IsLocalController() || IsValid(CombatHUD))
	{
		return;
	}

	if (!CombatHUDClass)
	{
		UE_LOG(LogUmbra, Warning, TEXT("Combat HUD class is not configured on %s."), *GetNameSafe(this));
		return;
	}

	CombatHUD = CreateWidget<UUserWidget>(this, CombatHUDClass);
	if (!IsValid(CombatHUD))
	{
		UE_LOG(LogUmbra, Error, TEXT("Failed to create combat HUD %s for %s."),
			*GetNameSafe(CombatHUDClass), *GetNameSafe(this));
		return;
	}

	CombatHUD->AddToViewport();
	UE_LOG(LogUmbra, Log, TEXT("Created combat HUD %s for local controller %s."),
		*GetNameSafe(CombatHUD), *GetNameSafe(this));
}

void AUmbraPlayerController::ShowCombatHUD()
{
	if (!IsValid(CombatHUD))
	{
		InitializeCombatHUD();
	}
	if (IsValid(CombatHUD))
	{
		CombatHUD->SetVisibility(ESlateVisibility::Visible);
	}
}

void AUmbraPlayerController::HideCombatHUD()
{
	if (IsValid(CombatHUD))
	{
		CombatHUD->SetVisibility(ESlateVisibility::Collapsed);
	}
}

void AUmbraPlayerController::ToggleCharacterMenu()
{
	if (ServiceScreen) { CloseServiceScreen(); return; }
	if (!IsLocalPlayerController())
	{
		return;
	}

	if (bCharacterMenuOpen)
	{
		bCharacterMenuOpen = false;
		UUmbraAudioFunctionLibrary::PlayUI(this, EUmbraAudioEvent::MenuClose, {});
		if (IsValid(CharacterMenu))
		{
			if (UUmbraCharacterMenu* Menu = Cast<UUmbraCharacterMenu>(CharacterMenu)) Menu->SetMenuOpen(false);
			CharacterMenu->SetVisibility(ESlateVisibility::Collapsed);
		}
		// Pointer movement uses the cursor position; GameOnly permanently captures the mouse
		// and consumes its first click after returning from UI.
		FInputModeGameAndUI InputMode;
		InputMode.SetHideCursorDuringCapture(false);
		SetInputMode(InputMode);
		bShowMouseCursor = true;
		return;
	}

	if (!IsValid(CharacterMenu))
	{
		if (!CharacterMenuClass)
		{
			UE_LOG(LogUmbra, Warning, TEXT("CharacterMenuClass is not configured on %s."), *GetNameSafe(this));
			return;
		}

		CharacterMenu = CreateWidget<UUserWidget>(this, CharacterMenuClass);
		if (!IsValid(CharacterMenu))
		{
			UE_LOG(LogUmbra, Error, TEXT("Failed to create character menu %s for %s."),
				*GetNameSafe(CharacterMenuClass), *GetNameSafe(this));
			return;
		}
	}

	if (!CharacterMenu->IsInViewport())
	{
		// Keep the interactive menu above the combat HUD and debug overlays.
		CharacterMenu->AddToViewport(100);
	}
	CharacterMenu->SetVisibility(ESlateVisibility::Visible);
	bCharacterMenuOpen = true;
	UUmbraAudioFunctionLibrary::PlayUI(this, EUmbraAudioEvent::MenuOpen, {});
	if (UUmbraCharacterMenu* Menu = Cast<UUmbraCharacterMenu>(CharacterMenu)) Menu->SetMenuOpen(true);
	ResetPrimaryActionState();
	CancelCombatCommandState();
	if (const AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
	{
		if (UUmbraAbilitySystemComponent* ASC = Cast<UUmbraAbilitySystemComponent>(UmbraCharacter->GetAbilitySystemComponent()))
		{
			// Flush held input, ending held channels; one-shot skills and attributes are unchanged.
			ASC->ClearAbilityInput();
		}
	}

	FInputModeGameAndUI InputMode;
	InputMode.SetHideCursorDuringCapture(false);
	SetInputMode(InputMode);
	bShowMouseCursor = true;
}

void AUmbraPlayerController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (!IsLocalPlayerController())
	{
		return;
	}
	UpdateServiceInteraction();
	if (IsCharacterMenuOpen())
	{
		UpdatePointerFeedback();
		return;
	}

	UpdateAttackHover();
	UpdatePointerFeedback();
	UpdateWorldItemHover();
	UpdateAttackHighlightDebug();

	if (bPrimaryActionHeld && ActivePrimaryActionContext == EUmbraPrimaryActionContext::Ground)
	{
		UpdateHeldMovement(DeltaSeconds);
	}
	else if (PendingAttackTarget.IsValid())
	{
		UpdatePendingAttack();
	}
	else if (bAutoMoving)
	{
		UpdateAutoMove();
	}
}

void AUmbraPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	CleanupCharacterStates();
	CloseServiceScreen();
	ClearPointerFeedback();
	for (const auto& Entry : WorldItemLabelStates)
		if (Entry.Key.IsValid()) Entry.Key->OnDestroyed.RemoveDynamic(this, &ThisClass::OnWorldItemLabelDestroyed);
	WorldItemLabelStates.Reset();
	WorldItemLabelRects.Reset();
	if (auto* Item = HoveredWorldItem.Get()) Item->SetHighlighted(false);
	if (IsValid(CharacterMenu))
	{
		CharacterMenu->RemoveFromParent();
		CharacterMenu = nullptr;
	}
	bCharacterMenuOpen = false;
	if (IsValid(CombatHUD))
	{
		CombatHUD->RemoveFromParent();
		CombatHUD = nullptr;
	}
	ClearDamageNumbers();
	if (SkillBar) { SkillBar->RemoveFromParent(); SkillBar = nullptr; }
	bEndingPlay = true;
	RemoveQuickTestGameplayEffect();
	RemoveQuickVulnerableGameplayEffect();
	RemoveAttributeDebugPanel();
	ClearAttributeDebugEffects();
	ClearAttackHighlightDebugMessages();
	if (AActor* HoveredActor = HoveredAttackTarget.Get())
	{
		IUmbraAttackable::Execute_SetAttackHighlighted(HoveredActor, false);
	}
	HoveredAttackTarget.Reset();
	CancelCombatCommandState();

	Super::EndPlay(EndPlayReason);
}

bool AUmbraPlayerController::GetCursorGroundHit(FHitResult& OutHitResult) const
{
	return IsLocalPlayerController()
		&& !IsPointerOverAttributeDebugPanel()
		&& GetCameraAwareCursorHit(OutHitResult)
		&& OutHitResult.bBlockingHit;
}

bool AUmbraPlayerController::InputKey(const FInputKeyEventArgs& Params)
{
	if ((Params.Key == EKeys::MouseScrollUp || Params.Key == EKeys::MouseScrollDown) && Params.Event == IE_Pressed
		&& IsLocalPlayerController() && !IsCharacterMenuOpen() && !IsPointerOverAttributeDebugPanel() && CameraPresentation)
	{
		CameraPresentation->StepZoom(Params.Key == EKeys::MouseScrollUp ? -1 : 1);
		return true;
	}
	if (Params.Key == EKeys::MouseX && Params.Event == IE_Axis
		&& IsLocalPlayerController() && IsInputKeyDown(EKeys::MiddleMouseButton)
		&& !IsCharacterMenuOpen() && !IsPointerOverAttributeDebugPanel())
	{
		if (auto* OrbitPawn = Cast<AUmbraPlayerCharacter>(GetPawn()))
		{
			if (auto* Boom = OrbitPawn->GetCameraBoom())
			{
				// Mouse delta is already displacement; multiplying by frame time makes orbit frame-rate dependent.
				const float DeltaYaw = Params.AmountDepressed * FMath::Clamp(CVarCameraOrbitSensitivity.GetValueOnGameThread(), 0.f, 5.f);
				if (FMath::IsFinite(DeltaYaw))
				{
					FRotator Rotation = Boom->GetComponentRotation();
					Rotation.Yaw = FRotator::NormalizeAxis(Rotation.Yaw + DeltaYaw);
					Boom->SetWorldRotation(Rotation);
				}
				return true;
			}
		}
	}
	if (Params.Key == SwitchCharacterKey && Params.Event == IE_Pressed)
	{
		SwitchToNextCharacter();
		return true;
	}
	if (ServiceScreen && Params.Key == EKeys::Escape && Params.Event == IE_Pressed) { CloseServiceScreen(); return true; }
	if (SkillTargeting && SkillTargeting->HandlePointerKey(Params.Key, Params.Event)) return true;
	return Super::InputKey(Params);
}

void AUmbraPlayerController::AddCameraCursorIgnores(FCollisionQueryParams& Query) const
{
	if (CameraPresentation) CameraPresentation->AddCursorIgnoredComponents(Query);
}

bool AUmbraPlayerController::GetCameraAwareCursorHit(FHitResult& OutHitResult, bool bTraceComplex) const
{
	float X,Y;
	if (!GetMousePosition(X,Y)) return false;
	FCollisionQueryParams Query(SCENE_QUERY_STAT(UmbraCameraCursor),bTraceComplex);
	AddCameraCursorIgnores(Query);
	FVector Origin, Direction;
	if (!DeprojectScreenPositionToWorld(X,Y,Origin,Direction)) return false;
	return AUmbraCutawayRegion::TraceVisible(GetWorld(),OutHitResult,Origin,Origin+Direction*HitResultTraceDistance,Query);
}

void AUmbraPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	SetupAttributeDebugInput();
	SetupQuickGameplayEffectInput();

	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(InputComponent))
	{
		if (PrimaryAction)
		{
			EnhancedInputComponent->BindAction(PrimaryAction, ETriggerEvent::Started, this, &AUmbraPlayerController::PrimaryActionStarted);
			EnhancedInputComponent->BindAction(PrimaryAction, ETriggerEvent::Completed, this, &AUmbraPlayerController::PrimaryActionCompleted);
			EnhancedInputComponent->BindAction(PrimaryAction, ETriggerEvent::Canceled, this, &AUmbraPlayerController::PrimaryActionCompleted);
		}
		else
		{
			UE_LOG(LogUmbra, Warning, TEXT("No PrimaryAction is configured for %s."), *GetNameSafe(this));
		}

		if (PrimaryAttackAction)
		{
			EnhancedInputComponent->BindAction(PrimaryAttackAction, ETriggerEvent::Started, this, &AUmbraPlayerController::PrimaryAttackStarted);
		}
		else
		{
			UE_LOG(LogUmbra, Warning, TEXT("No PrimaryAttackAction is configured for %s."), *GetNameSafe(this));
		}

		if (ToggleCharacterMenuAction)
		{
			EnhancedInputComponent->BindAction(ToggleCharacterMenuAction, ETriggerEvent::Started,
				this, &AUmbraPlayerController::ToggleCharacterMenu);
		}
		else
		{
			UE_LOG(LogUmbra, Warning, TEXT("No ToggleCharacterMenuAction is configured for %s."), *GetNameSafe(this));
		}
	}

	if (IsLocalPlayerController())
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
		{
			for (UInputMappingContext* CurrentContext : DefaultMappingContexts)
			{
				Subsystem->AddMappingContext(CurrentContext, 0);
			}

			if (!ShouldUseTouchControls())
			{
				for (UInputMappingContext* CurrentContext : MobileExcludedMappingContexts)
				{
					Subsystem->AddMappingContext(CurrentContext, 0);
				}
			}
		}
	}
}

bool AUmbraPlayerController::ShouldUseTouchControls() const
{
	return SVirtualJoystick::ShouldDisplayTouchInterface() || bForceTouchControls;
}

EUmbraPrimaryActionContext AUmbraPlayerController::DeterminePrimaryActionContext_Implementation(const FHitResult& CursorHit) const
{
	const AActor* HitActor = CursorHit.GetActor();
	return HitActor && HitActor->Implements<UUmbraAttackable>()
		? EUmbraPrimaryActionContext::Ability
		: EUmbraPrimaryActionContext::Ground;
}

void AUmbraPlayerController::HandlePrimaryAbilityPressed(const FHitResult& CursorHit)
{
}

void AUmbraPlayerController::HandlePrimaryAbilityReleased()
{
}

void AUmbraPlayerController::PrimaryActionStarted()
{
    const bool bTraceBowInput=SkillTargeting && (SkillTargeting->IsMobilePrimaryMode() || SkillTargeting->HasActiveMobilePrimaryCast());
    if (bTraceBowInput) UE_LOG(LogUmbra,Log,TEXT("[BowInput] Press time=%.4f menu=%d ui=%d targeting=%d"),GetWorld()->GetTimeSeconds(),IsCharacterMenuOpen(),IsPointerOverAttributeDebugPanel(),SkillTargeting->IsTargeting());
    // Ignore attack clicks throughout leap windup, flight and landing recovery.
    if (const auto* C=Cast<AUmbraPlayerCharacter>(GetPawn()))
        if (const auto* ASC=Cast<UUmbraAbilitySystemComponent>(C->GetAbilitySystemComponent()))
            if (ASC->IsLeapSkillActive()) return;

	if (SkillTargeting && SkillTargeting->IsTargeting()) return;
	if (IsCharacterMenuOpen())
	{
		return;
	}
	if (IsPointerOverAttributeDebugPanel())
	{
		StopPointerActionsForDebugUI();
		return;
	}
	bPrimaryActionHeld = false;
	bPrimaryActionIsHold = false;
	PrimaryActionHeldTime = 0.0f;
	CancelPickupApproach();
    if (SkillTargeting && SkillTargeting->IsWaveAttackMode() && (IsInputKeyDown(EKeys::LeftShift) || IsInputKeyDown(EKeys::RightShift)))
    { ClearPrimaryAttackIntent(); ActivePrimaryActionContext=EUmbraPrimaryActionContext::Ability; SkillTargeting->TryWavePrimaryAttack(); return; }
	AActor* AttackableActor = nullptr;
	if (GetAttackableUnderCursor(AttackableActor))
	{
		ActivePrimaryActionContext = EUmbraPrimaryActionContext::Ability;
		return;
	}
	if (auto* Service = GetServiceUnderCursor()) { BeginServiceInteraction(Service); return; }
	if (auto* Item = GetWorldItemUnderCursor())
	{
		BeginPickup(Item);
		return;
	}

	if (!GetCursorGroundHit(PrimaryActionInitialHit))
	{
		if (bTraceBowInput) UE_LOG(LogUmbra,Log,TEXT("[BowInput] NoGround time=%.4f"),GetWorld()->GetTimeSeconds());
		return;
	}

	AActor* HitActor = PrimaryActionInitialHit.GetActor();
	ActivePrimaryActionContext = HitActor && HitActor->Implements<UUmbraAttackable>()
		? EUmbraPrimaryActionContext::Ability
		: DeterminePrimaryActionContext(PrimaryActionInitialHit);
    if (bTraceBowInput) UE_LOG(LogUmbra,Log,TEXT("[BowInput] Hit actor=%s context=%d point=%s time=%.4f"),*GetNameSafe(HitActor),int32(ActivePrimaryActionContext),*PrimaryActionInitialHit.ImpactPoint.ToString(),GetWorld()->GetTimeSeconds());
	if (ActivePrimaryActionContext == EUmbraPrimaryActionContext::Ability)
	{
		HandlePrimaryAbilityPressed(PrimaryActionInitialHit);
		return;
	}
	if (const AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn());
		!UmbraCharacter || !UmbraCharacter->IsMovementEnabled())
	{
		return;
	}

    // Ground press is an explicit cancellation, including before the first release.
    if (SkillTargeting && (SkillTargeting->IsMobilePrimaryMode() || SkillTargeting->HasActiveMobilePrimaryCast()))
    {
        SkillTargeting->CancelTargeting(); SkillTargeting->ServerCancelMobilePrimaryCast();
        ClearPrimaryAttackIntent(); CancelAutoMove();
        UE_LOG(LogUmbra,Log,TEXT("[BowInput] GroundCancel time=%.4f"),GetWorld()->GetTimeSeconds());
    }
	bPrimaryActionHeld = true;
	if (!IsAttackMovementLocked())
	{
		CancelPendingAttack();
		CancelAutoMove();
	}
}

void AUmbraPlayerController::PrimaryAttackStarted()
{
    if (SkillTargeting && SkillTargeting->IsWaveAttackMode() && (IsInputKeyDown(EKeys::LeftShift) || IsInputKeyDown(EKeys::RightShift))) return;
    // Ignore attack clicks throughout leap windup, flight and landing recovery.
    if (const auto* C=Cast<AUmbraPlayerCharacter>(GetPawn()))
        if (const auto* ASC=Cast<UUmbraAbilitySystemComponent>(C->GetAbilitySystemComponent()))
            if (ASC->IsLeapSkillActive()) return;

	if (SkillTargeting && SkillTargeting->IsTargeting()) return;
	if (IsCharacterMenuOpen())
	{
		return;
	}
	if (IsPointerOverAttributeDebugPanel())
	{
		return;
	}
	AActor* AttackableActor = nullptr;
	if (GetAttackableUnderCursor(AttackableActor))
	{
		BeginAttackTarget(AttackableActor);
	}
}

void AUmbraPlayerController::PrimaryActionCompleted()
{
	if (SkillTargeting && SkillTargeting->IsTargeting()) { ResetPrimaryActionState(); return; }
	if (IsCharacterMenuOpen())
	{
		return;
	}
	if (IsPointerOverAttributeDebugPanel())
	{
		StopPointerActionsForDebugUI();
		return;
	}
	if (ActivePrimaryActionContext == EUmbraPrimaryActionContext::Ability)
	{
		HandlePrimaryAbilityReleased();
	}
	else if (bPrimaryActionHeld && !bPrimaryActionIsHold)
	{
		if (IsAttackMovementLocked())
		{
			FVector Destination;
			if (GetNavigableCursorLocation(Destination))
			{
				QueueMoveCommand(Destination);
				ShowMoveClickFeedback(Destination);
			}
		}
		else
		{
			StartAutoMoveToCursor();
		}
	}

	ResetPrimaryActionState();
}

void AUmbraPlayerController::UpdateHeldMovement(float DeltaSeconds)
{
	PrimaryActionHeldTime += DeltaSeconds;
	if (PrimaryActionHeldTime < PrimaryActionHoldThreshold)
	{
		return;
	}

	bPrimaryActionIsHold = true;
	FVector CursorLocation;
	if (GetNavigableCursorLocation(CursorLocation))
	{
		if (IsAttackMovementLocked())
		{
			QueueMoveCommand(CursorLocation);
		}
		else
		{
			MovePawnToward(CursorLocation);
		}
	}
}

void AUmbraPlayerController::StartAutoMoveToCursor()
{
	FVector Destination;
	if (!GetNavigableCursorLocation(Destination))
	{
		return;
	}

	if (StartAutoMoveToLocation(Destination))
	{
		ShowMoveClickFeedback(AutoMoveTargetLocation);
	}
}

bool AUmbraPlayerController::StartAutoMoveToLocation(const FVector& Destination)
{
	APawn* ControlledPawn = GetPawn();
	UNavigationSystemV1* NavigationSystem = UNavigationSystemV1::GetCurrent(GetWorld());
	if (!ControlledPawn || !NavigationSystem)
	{
		UE_LOG(LogUmbra, Warning, TEXT("Cannot start auto move for %s: no pawn or navigation system."), *GetNameSafe(this));
		return false;
	}

	FNavLocation ProjectedDestination;
	if (!NavigationSystem->ProjectPointToNavigation(Destination, ProjectedDestination))
	{
		UE_LOG(LogUmbra, Warning, TEXT("Cannot project auto-move destination %s onto the navigation mesh."),
			*Destination.ToCompactString());
		return false;
	}

	UNavigationPath* NavigationPath = NavigationSystem->FindPathToLocationSynchronously(
		GetWorld(),
		ControlledPawn->GetActorLocation(),
		ProjectedDestination.Location,
		ControlledPawn);
	if (!NavigationPath || !NavigationPath->IsValid() || NavigationPath->IsPartial() || NavigationPath->PathPoints.Num() < 2)
	{
		UE_LOG(LogUmbra, Warning, TEXT("Cannot find a complete navigation path from %s to %s."),
			*ControlledPawn->GetActorLocation().ToCompactString(),
			*Destination.ToCompactString());
		return false;
	}

	AutoMovePathPoints = NavigationPath->PathPoints;
	AutoMoveTargetLocation = ProjectedDestination.Location;
	CurrentPathPointIndex = 1;
	bAutoMoving = true;
	return true;
}

void AUmbraPlayerController::BeginAttackTarget(AActor* TargetActor)
{
    // Ignore attack clicks throughout leap windup, flight and landing recovery.
    if (const auto* C=Cast<AUmbraPlayerCharacter>(GetPawn()))
        if (const auto* ASC=Cast<UUmbraAbilitySystemComponent>(C->GetAbilitySystemComponent()))
            if (ASC->IsLeapSkillActive()) return;

	CancelPickupApproach();
	if (!IsValid(TargetActor)
		|| !TargetActor->Implements<UUmbraAttackable>()
		|| !IUmbraAttackable::Execute_CanBeAttacked(TargetActor))
	{
		return;
	}
	AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn());
	if (!UmbraCharacter)
	{
		return;
	}
    if (SkillTargeting && SkillTargeting->IsWaveAttackMode())
    {
        if (PendingAttackTarget.Get()==TargetActor) return;
        if (SkillTargeting->HasActiveMobilePrimaryCast()) SkillTargeting->ServerCancelMobilePrimaryCast();
        CancelAutoMove(); ResetPrimaryActionState(); ClearQueuedCommand(); PendingAttackTarget=TargetActor; UpdateAutoAttackHighlight(); UpdatePendingAttack(); return;
    }
	if (IsPrimaryAttackActive())
	{
		if (bEnableAutoAttack && PendingAttackTarget.Get() == TargetActor)
		{
			ClearQueuedCommand();
			UmbraCharacter->TryActivatePrimaryAttack(TargetActor, true);
		}
		else if (!bEnableAutoAttack && UmbraCharacter->GetPrimaryAttackTarget() == TargetActor)
		{
			// Preserve the original click-to-buffer combo behavior when automatic attacks are disabled.
			UmbraCharacter->TryActivatePrimaryAttack(TargetActor, false);
		}
		else
		{
			QueueAttackCommand(TargetActor);
		}
		return;
	}

	CancelAutoMove();
	ResetPrimaryActionState();
	ClearQueuedCommand();
	PendingAttackTarget = TargetActor;
	UpdateAutoAttackHighlight();
	if (APawn* ControlledPawn = GetPawn())
	{
		if (UPawnMovementComponent* MovementComponent = ControlledPawn->GetMovementComponent())
		{
			MovementComponent->StopMovementImmediately();
		}
	}
	UpdatePendingAttack();
}

void AUmbraPlayerController::UpdatePendingAttack()
{
	AActor* TargetActor = PendingAttackTarget.Get();
	AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn());
	if (!IsValid(TargetActor)
		|| !UmbraCharacter
		|| !UmbraCharacter->IsMovementEnabled()
		|| !IUmbraAttackable::Execute_CanBeAttacked(TargetActor))
	{
		if (IsPrimaryAttackActive())
		{
			FGameplayTagContainer BasicAttackTags;
			BasicAttackTags.AddTag(UmbraGameplayTags::Ability_Attack_Basic);
			UmbraCharacter->GetAbilitySystemComponent()->CancelAbilities(&BasicAttackTags);
		}
		if (SkillTargeting && SkillTargeting->HasActiveMobilePrimaryCast()) SkillTargeting->ServerCancelMobilePrimaryCast();
		CancelPendingAttack();
		return;
	}
	if (IsPrimaryAttackActive())
	{
		return;
	}

	const FVector TargetLocation = TargetActor->GetActorLocation();
	if (UmbraCharacter->IsTargetInPrimaryAttackRange(TargetActor))
	{
		CancelAutoMove();
		if (UPawnMovementComponent* MovementComponent = UmbraCharacter->GetMovementComponent(); MovementComponent && !(SkillTargeting && SkillTargeting->IsWaveAttackMode()))
		{
			MovementComponent->StopMovementImmediately();
		}
		if (UmbraCharacter->TryActivatePrimaryAttack(TargetActor, bEnableAutoAttack))
		{
			if (!bEnableAutoAttack)
			{
				PendingAttackTarget.Reset();
				UpdateAutoAttackHighlight();
			}
		}
		return;
	}
    // A mobile bow lock waits for range/sight to return; it never starts a chase.
    if (SkillTargeting && SkillTargeting->IsMobilePrimaryMode()) { CancelAutoMove(); return; }
	if (!bChaseAttackTarget)
	{
		CancelPendingAttack();
		return;
	}

	if (bAutoMoving)
	{
		if (FVector::DistSquared2D(AutoMoveTargetLocation, TargetLocation) > FMath::Square(AutoMoveAcceptanceRadius))
		{
			CancelAutoMove();
		}
		else
		{
			UpdateAutoMove();
		}
	}
	if (!bAutoMoving)
	{
		if (!StartAutoMoveToLocation(TargetLocation))
		{
			CancelPendingAttack();
		}
	}
}

void AUmbraPlayerController::UpdateAttackHover()
{
	AActor* NewHoveredActor = nullptr;
	bAttackHighlightDebugHasPawnHit = false;
	AttackHighlightDebugHit = FHitResult();
	GetAttackableUnderCursor(NewHoveredActor, &AttackHighlightDebugHit);
	bAttackHighlightDebugHasPawnHit = AttackHighlightDebugHit.bBlockingHit;
	AActor* CurrentHoveredActor = HoveredAttackTarget.Get();
	if (CurrentHoveredActor == NewHoveredActor)
	{
		return;
	}

	UE_LOG(LogUmbra, Log, TEXT("Attack highlight debug: hover changed from %s to %s."),
		*GetNameSafe(CurrentHoveredActor),
		*GetNameSafe(NewHoveredActor));
	if (bShowAttackHighlightDebug && GEngine)
	{
		GEngine->AddOnScreenDebugMessage(
			UmbraAttackHighlightDebug::HoverEventMessageKey,
			2.5f,
			FColor::Cyan,
			FString::Printf(TEXT("Hover changed: %s -> %s"), *GetNameSafe(CurrentHoveredActor), *GetNameSafe(NewHoveredActor)));
	}

	if (IsValid(CurrentHoveredActor) && CurrentHoveredActor != HighlightedAutoAttackTarget.Get())
	{
		IUmbraAttackable::Execute_SetAttackHighlighted(CurrentHoveredActor, false);
		if (bShowAttackHighlightDebug && GEngine)
		{
			GEngine->AddOnScreenDebugMessage(UmbraAttackHighlightDebug::RequestEventMessageKey, 2.5f, FColor::White,
				TEXT("Highlight requested: False"));
		}
	}
	HoveredAttackTarget = NewHoveredActor;
	OnHighlightedTargetChanged.Broadcast();
	if (IsValid(NewHoveredActor) && NewHoveredActor != HighlightedAutoAttackTarget.Get())
	{
		IUmbraAttackable::Execute_SetAttackHighlighted(NewHoveredActor, true);
		if (bShowAttackHighlightDebug && GEngine)
		{
			GEngine->AddOnScreenDebugMessage(UmbraAttackHighlightDebug::RequestEventMessageKey, 2.5f, FColor::Green,
				TEXT("Highlight requested: True"));
		}
	}
}

void AUmbraPlayerController::UpdateAutoAttackHighlight()
{
	AActor* DesiredTarget = nullptr;
	if (IsLocalPlayerController() && bEnableAutoAttack && QueuedCommand != EUmbraQueuedPlayerCommand::Move
		&& QueuedCommand != EUmbraQueuedPlayerCommand::DirectMove
		&& QueuedCommand != EUmbraQueuedPlayerCommand::Stop)
	{
		DesiredTarget = QueuedCommand == EUmbraQueuedPlayerCommand::Attack
			? QueuedAttackTarget.Get() : PendingAttackTarget.Get();
		if (!IsAttackableTarget(DesiredTarget)) DesiredTarget = nullptr;
	}
	AActor* PreviousTarget = HighlightedAutoAttackTarget.Get();
	if (PreviousTarget == DesiredTarget) return;
	if (IsValid(PreviousTarget) && PreviousTarget != HoveredAttackTarget.Get())
	{
		IUmbraAttackable::Execute_SetAttackHighlighted(PreviousTarget, false);
	}
	HighlightedAutoAttackTarget = DesiredTarget;
	OnHighlightedTargetChanged.Broadcast();
	if (IsValid(DesiredTarget) && DesiredTarget != HoveredAttackTarget.Get())
	{
		IUmbraAttackable::Execute_SetAttackHighlighted(DesiredTarget, true);
	}
}

void AUmbraPlayerController::UpdateAttackHighlightDebug()
{
	if (!GEngine)
	{
		return;
	}

	if (!bShowAttackHighlightDebug)
	{
		ClearAttackHighlightDebugMessages();
		return;
	}

	AActor* HitActor = bAttackHighlightDebugHasPawnHit ? AttackHighlightDebugHit.GetActor() : nullptr;
	UPrimitiveComponent* HitComponent = bAttackHighlightDebugHasPawnHit ? AttackHighlightDebugHit.GetComponent() : nullptr;
	const bool bImplementsAttackable = IsValid(HitActor) && HitActor->Implements<UUmbraAttackable>();
	AActor* HoveredActor = HoveredAttackTarget.Get();
	USkeletalMeshComponent* EnemyMesh = IsValid(HoveredActor)
		? HoveredActor->FindComponentByClass<USkeletalMeshComponent>()
		: (IsValid(HitActor) ? HitActor->FindComponentByClass<USkeletalMeshComponent>() : nullptr);

	if (bForceHighlightDebug && EnemyMesh)
	{
		EnemyMesh->SetCustomDepthStencilValue(1);
		EnemyMesh->SetRenderCustomDepth(true);
	}

	const bool bMeshValid = IsValid(EnemyMesh);
	const bool bRenderCustomDepth = bMeshValid && EnemyMesh->bRenderCustomDepth;
	const int32 StencilValue = bMeshValid ? EnemyMesh->CustomDepthStencilValue : 0;
	FColor StatusColor = FColor::White;
	if (IsValid(HitActor) && !bImplementsAttackable)
	{
		StatusColor = FColor::Yellow;
	}
	else if (bImplementsAttackable && (!bMeshValid || (IsValid(HoveredActor) && !bRenderCustomDepth)))
	{
		StatusColor = FColor::Red;
	}
	else if (bImplementsAttackable && bMeshValid && bRenderCustomDepth)
	{
		StatusColor = FColor::Green;
	}

	const FString DebugText = FString::Printf(
		TEXT("[Highlight Debug]\nController: %s\nLocal Controller: %s\nMouse Cursor: %s\nCursor Query: Pawn Objects\nHit Actor: %s\nHit Component: %s\nImplements Attackable: %s\nHovered Target: %s\nMesh Valid: %s\nRender CustomDepth: %s\nStencil Value: %d"),
		*GetNameSafe(this),
		IsLocalPlayerController() ? TEXT("True") : TEXT("False"),
		bShowMouseCursor ? TEXT("True") : TEXT("False"),
		*GetNameSafe(HitActor),
		*GetNameSafe(HitComponent),
		bImplementsAttackable ? TEXT("True") : TEXT("False"),
		*GetNameSafe(HoveredActor),
		bMeshValid ? TEXT("True") : TEXT("False"),
		bRenderCustomDepth ? TEXT("True") : TEXT("False"),
		StencilValue);
	GEngine->AddOnScreenDebugMessage(UmbraAttackHighlightDebug::StatusMessageKey, 0.0f, StatusColor, DebugText);

	if (bForceHighlightDebug)
	{
		GEngine->AddOnScreenDebugMessage(UmbraAttackHighlightDebug::ForceTestMessageKey, 0.0f, FColor::Yellow,
			TEXT("FORCE HIGHLIGHT TEST: ACTIVE"));
	}
	else
	{
		GEngine->RemoveOnScreenDebugMessage(UmbraAttackHighlightDebug::ForceTestMessageKey);
	}
}

void AUmbraPlayerController::ClearAttackHighlightDebugMessages() const
{
	if (!GEngine)
	{
		return;
	}

	GEngine->RemoveOnScreenDebugMessage(UmbraAttackHighlightDebug::StatusMessageKey);
	GEngine->RemoveOnScreenDebugMessage(UmbraAttackHighlightDebug::HoverEventMessageKey);
	GEngine->RemoveOnScreenDebugMessage(UmbraAttackHighlightDebug::RequestEventMessageKey);
	GEngine->RemoveOnScreenDebugMessage(UmbraAttackHighlightDebug::ForceTestMessageKey);
	GEngine->RemoveOnScreenDebugMessage(UmbraAttackHighlightDebug::FunctionEventMessageKey);
}

void AUmbraPlayerController::CancelPendingAttack()
{
	PendingAttackTarget.Reset();
	UpdateAutoAttackHighlight();
	if (AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
	{
		UmbraCharacter->StopPrimaryAttackContinuation();
	}
}

bool AUmbraPlayerController::IsPrimaryAttackActive() const
{
	const AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn());
	const UAbilitySystemComponent* ASC = UmbraCharacter ? UmbraCharacter->GetAbilitySystemComponent() : nullptr;
	return ASC && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking);
}

bool AUmbraPlayerController::IsAttackMovementLocked() const
{
	const auto* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn());
	const auto* ASC = UmbraCharacter ? UmbraCharacter->GetAbilitySystemComponent() : nullptr;
	return IsPrimaryAttackActive() && !(ASC && (ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_SwordStorm) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_GuardCasting) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_FocusCasting) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_MobileCasting)));
}

void AUmbraPlayerController::QueueMoveCommand(const FVector& Destination)
{
	CancelPickupApproach();
	if (Destination.ContainsNaN())
	{
		return;
	}
	QueuedCommand = EUmbraQueuedPlayerCommand::Move;
	QueuedMoveDestination = Destination;
	QueuedAttackTarget.Reset();
	PendingAttackTarget.Reset();
	UpdateAutoAttackHighlight();
	if (AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
	{
		UmbraCharacter->StopPrimaryAttackContinuation();
		if (UUmbraAbilitySystemComponent* ASC = Cast<UUmbraAbilitySystemComponent>(UmbraCharacter->GetAbilitySystemComponent()))
		{
			ASC->RequestPrimaryAttackMovementCancellation();
		}
	}
}

void AUmbraPlayerController::QueueDirectMoveCommand(const FVector& WorldDirection)
{
	CancelPickupApproach();
	if (WorldDirection.ContainsNaN() || WorldDirection.IsNearlyZero())
	{
		return;
	}
	QueuedCommand = EUmbraQueuedPlayerCommand::DirectMove;
	QueuedMoveDestination = WorldDirection.GetSafeNormal();
	QueuedAttackTarget.Reset();
	PendingAttackTarget.Reset();
	UpdateAutoAttackHighlight();
	if (AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
	{
		UmbraCharacter->StopPrimaryAttackContinuation();
		if (UUmbraAbilitySystemComponent* ASC = Cast<UUmbraAbilitySystemComponent>(UmbraCharacter->GetAbilitySystemComponent()))
		{
			ASC->RequestPrimaryAttackMovementCancellation();
		}
	}
}

void AUmbraPlayerController::QueueAttackCommand(AActor* TargetActor)
{
	CancelPickupApproach();
	if (!IsAttackableTarget(TargetActor))
	{
		return;
	}
	QueuedCommand = EUmbraQueuedPlayerCommand::Attack;
	QueuedAttackTarget = TargetActor;
	QueuedMoveDestination = FVector::ZeroVector;
	UpdateAutoAttackHighlight();
	if (AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
	{
		UmbraCharacter->StopPrimaryAttackContinuation();
	}
}

void AUmbraPlayerController::QueueStopCommand()
{
	CancelPickupApproach();
	QueuedCommand = EUmbraQueuedPlayerCommand::Stop;
	QueuedAttackTarget.Reset();
	QueuedMoveDestination = FVector::ZeroVector;
	UpdateAutoAttackHighlight();
	if (AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
	{
		UmbraCharacter->StopPrimaryAttackContinuation();
	}
}

void AUmbraPlayerController::ClearQueuedCommand()
{
	QueuedPickup.Reset();
	QueuedCommand = EUmbraQueuedPlayerCommand::None;
	QueuedAttackTarget.Reset();
	QueuedMoveDestination = FVector::ZeroVector;
	UpdateAutoAttackHighlight();
}

bool AUmbraPlayerController::HandlePrimaryAttackTransition(AActor* CurrentTarget)
{
	if (IsCharacterMenuOpen())
	{
		return false;
	}
	AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn());
	if (!UmbraCharacter || QueuedCommand != EUmbraQueuedPlayerCommand::None || !bEnableAutoAttack
		|| !UmbraCharacter->ShouldContinuePrimaryAttack() || !IsAttackableTarget(CurrentTarget))
	{
		return false;
	}
	PendingAttackTarget = CurrentTarget;
	UpdateAutoAttackHighlight();
	return UmbraCharacter->IsTargetInPrimaryAttackRange(CurrentTarget);
}

void AUmbraPlayerController::ExecuteQueuedCommand()
{
	const EUmbraQueuedPlayerCommand Command = QueuedCommand;
	const FVector MoveDestination = QueuedMoveDestination;
	AActor* AttackTarget = QueuedAttackTarget.Get();
	AUmbraWorldItem* PickupTarget = QueuedPickup.Get();
	ClearQueuedCommand();

	switch (Command)
	{
	case EUmbraQueuedPlayerCommand::Pickup:
		BeginPickup(PickupTarget);
		break;
	case EUmbraQueuedPlayerCommand::Move:
		CancelPendingAttack();
		CancelAutoMove();
		StartAutoMoveToLocation(MoveDestination);
		break;
	case EUmbraQueuedPlayerCommand::DirectMove:
		CancelPendingAttack();
		CancelAutoMove();
		if (AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
		{
			UmbraCharacter->AddMovementInput(MoveDestination);
		}
		break;
	case EUmbraQueuedPlayerCommand::Attack:
		CancelPendingAttack();
		BeginAttackTarget(AttackTarget);
		break;
	case EUmbraQueuedPlayerCommand::Stop:
		CancelPendingAttack();
		CancelAutoMove();
		break;
	default:
		break;
	}
}

void AUmbraPlayerController::NotifyPrimaryAttackAbilityEnded(bool bWasCancelled, bool bExecuteQueuedCommand)
{
	if (bExecuteQueuedCommand)
	{
		ExecuteQueuedCommand();
		return;
	}
	if (bWasCancelled)
	{
		CancelCombatCommandState();
		return;
	}
	ExecuteQueuedCommand();
	if (!IsAttackableTarget(PendingAttackTarget.Get()))
	{
		CancelPendingAttack();
	}
}

void AUmbraPlayerController::CancelCombatCommandState()
{
	if (auto* Item = HoveredWorldItem.Get()) Item->SetHighlighted(false);
	HoveredWorldItem.Reset();
	ClearQueuedCommand();
	CancelPendingAttack();
	CancelAutoMove();
}

bool AUmbraPlayerController::GetAttackableUnderCursor(AActor*& OutTargetActor, FHitResult* OutCursorHit) const
{
	OutTargetActor = nullptr;
	if (IsPointerOverAttributeDebugPanel() || GetWorldItemLabelUnderCursor() || GetServiceUnderCursor())
	{
		return false;
	}
	FHitResult CursorHit;
	float MouseX, MouseY;
	FVector Origin, Direction;
	const bool bHasPawnHit = IsLocalPlayerController() && GetMousePosition(MouseX, MouseY)
		&& (!GetHUD() || !GetHUD()->GetHitBoxAtCoordinates(FVector2D(MouseX, MouseY), true))
		&& DeprojectScreenPositionToWorld(MouseX, MouseY, Origin, Direction)
		&& TraceAttackablePawn(Origin, Origin + Direction * HitResultTraceDistance, CursorHit);
	if (OutCursorHit)
	{
		*OutCursorHit = CursorHit;
	}
	if (!bHasPawnHit)
	{
		return false;
	}

	AActor* HitActor = CursorHit.GetActor();
	if (!IsAttackableTarget(HitActor))
	{
		return false;
	}

	OutTargetActor = HitActor;
	return true;
}

bool AUmbraPlayerController::TraceAttackablePawn(const FVector& Start, const FVector& End, FHitResult& Hit) const
{
	FCollisionObjectQueryParams Objects;
	Objects.AddObjectTypesToQuery(ECC_Pawn);
	// At melee distance the player's capsule can cover the enemy on screen.
	// Ignore only our own pawn, preserving nearest-other-pawn selection semantics.
	FCollisionQueryParams Query(SCENE_QUERY_STAT(UmbraAttackSelection), false, GetPawn());
	return GetWorld() && GetWorld()->LineTraceSingleByObjectType(Hit, Start, End, Objects, Query);
}

void AUmbraPlayerController::UpdateAutoMove()
{
	const APawn* ControlledPawn = GetPawn();
	if (!ControlledPawn || !AutoMovePathPoints.IsValidIndex(CurrentPathPointIndex))
	{
		CancelAutoMove();
		return;
	}

	const FVector PawnLocation = ControlledPawn->GetActorLocation();
	float ArrivalRadius = AutoMoveAcceptanceRadius;
	const auto* MovingCharacter = Cast<AUmbraPlayerCharacter>(ControlledPawn);
	const bool bPredictiveArrival = bUsePredictiveAutoMoveBraking
		|| (MovingCharacter && MovingCharacter->bUsePredictiveAutoMoveBraking);
	// Only a final ground-click leg can coast. Interaction/attack approaches and path corners
	// retain their existing acceptance rules. Disabled by default, including for Greystone.
	if (bPredictiveArrival && CurrentPathPointIndex == AutoMovePathPoints.Num() - 1
		&& !PendingPickup.IsValid() && !PendingService.IsValid() && !PendingAttackTarget.IsValid())
	{
		const auto* Movement = Cast<UCharacterMovementComponent>(ControlledPawn->GetMovementComponent());
		if (Movement && Movement->IsMovingOnGround() && Movement->bUseSeparateBrakingFriction
			&& FMath::IsNearlyZero(Movement->BrakingFriction) && Movement->BrakingDecelerationWalking > 0.f)
		{
			const float Speed = Movement->Velocity.Size2D();
			const float Step = FMath::Clamp(GetWorld()->GetDeltaSeconds(), 0.f, .1f);
			const float NextSpeed = FMath::Min(Speed + Movement->GetMaxAcceleration() * Step,
				FMath::Max(Speed, Movement->GetMaxSpeed()));
			const float NextTravel = (Speed + NextSpeed) * .5f * Step;
			const float StopDistance = FMath::Square(NextSpeed) / (2.f * Movement->BrakingDecelerationWalking);
			ArrivalRadius = FMath::Max(ArrivalRadius, NextTravel + StopDistance);
		}
	}
	if (FVector::DistSquared2D(PawnLocation, AutoMoveTargetLocation) <= FMath::Square(ArrivalRadius))
	{
		if (PendingPickup.IsValid()) { CompletePickupApproach(); return; }
		CancelAutoMove();
		return;
	}

	while (AutoMovePathPoints.IsValidIndex(CurrentPathPointIndex))
	{
		const bool bFinalPoint = CurrentPathPointIndex == AutoMovePathPoints.Num() - 1;
		const float AcceptanceRadius = bFinalPoint ? AutoMoveAcceptanceRadius : PathPointAcceptanceRadius;
		if (FVector::DistSquared2D(PawnLocation, AutoMovePathPoints[CurrentPathPointIndex]) > FMath::Square(AcceptanceRadius))
		{
			break;
		}

		++CurrentPathPointIndex;
	}

	if (!AutoMovePathPoints.IsValidIndex(CurrentPathPointIndex))
	{
		CancelAutoMove();
		return;
	}

	MovePawnToward(AutoMovePathPoints[CurrentPathPointIndex]);
}

bool AUmbraPlayerController::GetNavigableCursorLocation(FVector& OutLocation) const
{
	FHitResult CursorHit;
	if (!GetCursorGroundHit(CursorHit))
	{
		return false;
	}

	const UNavigationSystemV1* NavigationSystem = UNavigationSystemV1::GetCurrent(GetWorld());
	FNavLocation ProjectedLocation;
	if (!NavigationSystem || !NavigationSystem->ProjectPointToNavigation(CursorHit.ImpactPoint, ProjectedLocation))
	{
		return false;
	}

	OutLocation = ProjectedLocation.Location;
	return true;
}

void AUmbraPlayerController::MovePawnToward(const FVector& WorldLocation)
{
	if (AUmbraPlayerCharacter* UmbraCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
	{
		UmbraCharacter->MoveTowardWorldLocation(WorldLocation);
	}
}

void AUmbraPlayerController::CancelAutoMove()
{
	PendingService.Reset();
	CancelPickupApproach();
	bAutoMoving = false;
	AutoMoveTargetLocation = FVector::ZeroVector;
	CurrentPathPointIndex = INDEX_NONE;
	AutoMovePathPoints.Reset();
}

bool AUmbraPlayerController::TryBeginManualMovement(const FVector& WorldDirection)
{
	if (SkillTargeting && SkillTargeting->IsTargeting()) return false;
	CancelPickupApproach();
	if (IsCharacterMenuOpen())
	{
		return false;
	}
	if (bPrimaryActionIsHold)
	{
		return false;
	}
    if (SkillTargeting && (SkillTargeting->IsMobilePrimaryMode() || SkillTargeting->HasActiveMobilePrimaryCast()))
    {
        // WASD cancels navigation only. Target, volley and the single follow-up intent survive.
        CancelAutoMove(); ResetPrimaryActionState(); return !IsAttackMovementLocked();
    }
	if (IsAttackMovementLocked())
	{
		QueueDirectMoveCommand(WorldDirection);
		return false;
	}

	CancelAutoMove();
	CancelPendingAttack();
	ResetPrimaryActionState();
	return true;
}

void AUmbraPlayerController::ResetPrimaryActionState()
{
	bPrimaryActionHeld = false;
	bPrimaryActionIsHold = false;
	PrimaryActionHeldTime = 0.0f;
	ActivePrimaryActionContext = EUmbraPrimaryActionContext::Ground;
}

AActor* AUmbraPlayerController::GetHighlightedEnemyForUI() const
{
 if (IsAttackableTarget(HoveredAttackTarget.Get())) return HoveredAttackTarget.Get();
 return IsAttackableTarget(HighlightedAutoAttackTarget.Get()) ? HighlightedAutoAttackTarget.Get() : nullptr;
}

void AUmbraPlayerController::ClearPrimaryAttackIntent()
{
    CancelPendingAttack();ClearQueuedCommand();ResetPrimaryActionState();
}
