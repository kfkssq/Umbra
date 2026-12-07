// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Components/SlateWrapperTypes.h"
#include "Inventory/UmbraItemTransferRequest.h"
#include "Inventory/UmbraTradeRules.h"
#include "Items/UmbraUpgradeRules.h"
#include "Audio/UmbraAudioTypes.h"
#include "GameFramework/PlayerController.h"
#include "GameplayEffectTypes.h"
#include "UI/UmbraAttributeDebugTypes.h"
#include "Loot/UmbraWorldItem.h"
#include "UI/Items/UmbraWorldLabelLayout.h"
#include "UmbraPlayerController.generated.h"

class UInputMappingContext;
class UUmbraCameraPresentationComponent;
class UInputAction;
class UUserWidget;
class UUmbraDamageNumber;
class UUmbraAttributeDebugPanel;
class UAbilitySystemComponent;
class UGameplayEffect;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FUmbraHighlightedTargetChanged);

/** Pawn presentation and its independent, session-local progression owner. */
USTRUCT(BlueprintType)
struct FUmbraPlayableCharacter
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftClassPtr<class AUmbraPlayerCharacter> PawnClass;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TSoftClassPtr<class AUmbraPlayerState> PlayerStateClass;
};

UENUM(BlueprintType)
enum class EUmbraPrimaryActionContext : uint8
{
	Ground,
	Ability
};

enum class EUmbraQueuedPlayerCommand : uint8
{
	None,
	Move,
	DirectMove,
	Attack,
	Pickup,
	Stop
};

/**
 *  Basic PlayerController class for a third person game
 *  Manages input mappings
 */
UCLASS(abstract, Config=Game)
class AUmbraPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	/** Standalone prototype: preserves each character's PlayerState until this session ends. */
	UFUNCTION(BlueprintCallable, Category="Character Switching") bool SwitchToNextCharacter();
	UFUNCTION(BlueprintCallable, Category="Character Switching") bool SwitchToCharacter(int32 CharacterIndex);
	UFUNCTION(BlueprintPure, Category="Character Switching") int32 GetActiveCharacterIndex() const;
	/** Returns only a live session state; reading the roster never initializes gameplay. */
	UFUNCTION(BlueprintPure, Category="Character Switching") class AUmbraPlayerState* GetCharacterState(int32 CharacterIndex) const;
	/** Static roster identity is available before the inactive character has been spawned. */
	UFUNCTION(BlueprintPure, Category="Character Switching") class UTexture2D* GetCharacterPortrait(int32 CharacterIndex) const;
	UPROPERTY(EditDefaultsOnly, Config, BlueprintReadOnly, Category="Character Switching")
	TArray<FUmbraPlayableCharacter> PlayableCharacters;
	UPROPERTY(EditDefaultsOnly, Config, BlueprintReadOnly, Category="Character Switching")
	FKey SwitchCharacterKey = EKeys::Q;
	/** Cosmetic burst after a successful switch; asset and tuning belong to BP defaults. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Switching|Presentation") TObjectPtr<class UNiagaraSystem> CharacterSwitchEffect;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Switching|Presentation", meta=(ClampMin="0")) float CharacterSwitchEffectScale = .65f;
	/** Only sent after authoritative currency inventory transfer succeeds. */
	UFUNCTION(Client, Reliable) void ClientGoldPickup();
	/** One notification per authoritative XP grant, including multi-level grants. */
	UFUNCTION(Client, Reliable) void ClientLevelUp(int32 NewLevel);
	/** Blueprint presentation defaults; one-shot spawned at the pawn's feet. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Progression|Presentation") TSoftObjectPtr<class UNiagaraSystem> LevelUpEffect;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Progression|Presentation", meta=(ClampMin="0.1",ClampMax="3")) float LevelUpEffectScale = 0.7f;
	AUmbraPlayerController();
	/** Hover takes priority over the persistent auto-attack highlight. */
	UFUNCTION(BlueprintPure, Category="UI|Target") AActor* GetHighlightedEnemyForUI() const;
	UPROPERTY(BlueprintAssignable, Category="UI|Target") FUmbraHighlightedTargetChanged OnHighlightedTargetChanged;
	UFUNCTION(BlueprintCallable, Category="Inventory")
	EUmbraTransferResult RequestItemTransfer(EUmbraItemTransferOperation Operation, FGuid InstanceId, EUmbraEquipmentSlot Slot, int32 TargetCell = -1);
	EUmbraTransferResult SubmitItemTransfer(EUmbraItemTransferOperation Operation, FGuid InstanceId, EUmbraEquipmentSlot Slot, int32 TargetCell,
		TFunction<void(const FUmbraItemTransferResponse&)> Completion);
	UPROPERTY(BlueprintReadOnly, Category="Inventory") FUmbraItemTransferResponse LastItemTransferResponse;
	UFUNCTION(BlueprintImplementableEvent, Category="Inventory") void BP_ItemTransferFinished(const FUmbraItemTransferResponse& Response);
	/** Authority evaluator also used by protocol tests. Ownership is fixed to this controller. */
	FUmbraItemTransferResponse ProcessItemTransfer(const FUmbraItemTransferRequest& Request);
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Audio") TObjectPtr<class UUmbraAudioComponent> AudioEvents;
	/** Centimeters, checked again on the server; Blueprint defaults override native defaults. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Loot", meta = (ClampMin = "100", ClampMax = "500")) float PickupRange = 150.f;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Loot", meta = (ClampMin = "1", ClampMax = "60")) float PickupApproachTimeout = 15.f;
	bool CanPickupItems() const;
	bool IsWithinPickupRange(const AUmbraWorldItem* Item) const;
	UFUNCTION(BlueprintImplementableEvent, Category = "Loot") void BP_PickupResult(EUmbraPickupResult Result);
	/** Prototype shortcut only: 8 applies once, 9 removes the exact retained handle. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Debug|Quick Gameplay Effect")
	bool bEnableQuickGameplayEffectKeys = true;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Debug|Quick Gameplay Effect")
	TSoftClassPtr<UGameplayEffect> QuickTestGameplayEffect = TSoftClassPtr<UGameplayEffect>(FSoftObjectPath(
		TEXT("/Game/Blueprints/GameplayEffect/GE_TestDamageBonuses.GE_TestDamageBonuses_C")));
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Debug|Quick Gameplay Effect", meta = (DevelopmentOnly))
	FActiveGameplayEffectHandle ApplyQuickTestGameplayEffect();
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Debug|Quick Gameplay Effect", meta = (DevelopmentOnly))
	void RemoveQuickTestGameplayEffect();
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Debug|Quick Gameplay Effect")
	FActiveGameplayEffectHandle QuickTestGameplayEffectHandle;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Debug|Quick Gameplay Effect")
	TSoftClassPtr<UGameplayEffect> QuickVulnerableGameplayEffect = TSoftClassPtr<UGameplayEffect>(FSoftObjectPath(
		TEXT("/Game/Blueprints/GameplayEffect/GE_TestVulnerable.GE_TestVulnerable_C")));
	/** Retains one enemy test effect; changing target removes the previous test effect. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Debug|Quick Gameplay Effect", meta = (DevelopmentOnly))
	FActiveGameplayEffectHandle ApplyQuickVulnerableGameplayEffect(AActor* Target);
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Debug|Quick Gameplay Effect", meta = (DevelopmentOnly))
	void RemoveQuickVulnerableGameplayEffect();
	UPROPERTY(Transient, BlueprintReadOnly, Category = "Debug|Quick Gameplay Effect")
	FActiveGameplayEffectHandle QuickVulnerableGameplayEffectHandle;
	virtual void SetPawn(APawn* InPawn) override;
	UFUNCTION(Client, Unreliable)
	void ClientShowDamageNumber(FVector WorldPosition, float Damage, uint8 Type, bool bCritical);
	/** One packet per settled hit keeps simultaneous components together. */
	UFUNCTION(Client, Unreliable)
	void ClientShowDamageNumbers(FVector WorldPosition, const TArray<float>& Amounts, const TArray<uint8>& Types, bool bCritical, bool bStatusDamage = false);
    /** Temporary review opt-in. Keep false in saved player BP until visual approval. */
    UPROPERTY(EditAnywhere, Category="Debug|Presentation") bool bPreviewStatusDamageMotion = false;
	/** Shows the server's finished basic-attack damage measurement to the owning player. */
	UFUNCTION(Client, Reliable)
	void ClientShowAttackDamageMeasurement(float Seconds, int32 AttackStarts, int32 DamagingHits,
		float HealthDamage, float DamagePerSecond, bool bAborted);
	void ReleaseDamageNumber(UUmbraDamageNumber* Number);
	virtual void Tick(float DeltaSeconds) override;
	virtual bool InputKey(const FInputKeyEventArgs& Params) override;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Skills") TObjectPtr<class UUmbraSkillTargetingComponent> SkillTargeting;

	void RequestAttributeDebugOperation(AActor* Target, EUmbraAttributeDebugOperation Operation);
	void StopPointerActionsForDebugUI();
    void ClearPrimaryAttackIntent();
	bool IsPointerOverAttributeDebugPanel() const;
	void AttributeDebugPanelRemoved(UUmbraAttributeDebugPanel* RemovedPanel);

	UFUNCTION(BlueprintCallable, Category = "Debug|Attributes", meta = (DevelopmentOnly))
	void RemoveAttributeDebugPanel();

	/** Enables the fixed-key on-screen diagnostics for cursor attack highlighting. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Debug")
	bool bShowAttackHighlightDebug = true;

	/** Forces the Pawn currently under the cursor to write stencil 1 for isolation testing. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Debug")
	bool bForceHighlightDebug = false;

	bool ShouldShowAttackHighlightDebug() const { return bShowAttackHighlightDebug; }

	/** Returns the current visibility-channel hit under the mouse cursor. */
	bool GetCursorGroundHit(FHitResult& OutHitResult) const;
	bool GetCameraAwareCursorHit(FHitResult& OutHitResult, bool bTraceComplex = false) const;
	void AddCameraCursorIgnores(FCollisionQueryParams& Query) const;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera") TObjectPtr<UUmbraCameraPresentationComponent> CameraPresentation;

	/** Stops following the current navigation path. */
	void CancelAutoMove();
	/** Called by the basic-attack ability at an authored transition point or normal montage end. */
	bool HandlePrimaryAttackTransition(AActor* CurrentTarget);
	bool HasQueuedPrimaryCommand() const { return QueuedCommand != EUmbraQueuedPlayerCommand::None; }
	/** Completes or discards the latest queued command after the ability releases State.Attacking. */
	void NotifyPrimaryAttackAbilityEnded(bool bWasCancelled, bool bExecuteQueuedCommand);

	/** Returns whether manual movement may proceed, canceling pending primary movement when appropriate. */
	bool TryBeginManualMovement(const FVector& WorldDirection);

	/** Creates the local player's combat HUD once when a class is configured. */
	void InitializeCombatHUD();

	/** Shows the existing combat HUD, creating it first when necessary. */
	UFUNCTION(BlueprintCallable, Category = "UI")
	void ShowCombatHUD();

	/** Hides the combat HUD without destroying it. */
	UFUNCTION(BlueprintCallable, Category = "UI")
	void HideCombatHUD();

	/** Toggles the local character menu without removing gameplay input mappings. */
	UFUNCTION(BlueprintCallable, Category = "UI|Character Menu")
	void ToggleCharacterMenu();

	UFUNCTION(BlueprintPure, Category = "UI|Character Menu")
	bool IsCharacterMenuOpen() const { return bCharacterMenuOpen || ServiceScreen != nullptr; }
	UFUNCTION(BlueprintCallable, Category="Service") void BeginServiceInteraction(class AUmbraServiceActor* Service);
	UFUNCTION(BlueprintCallable, Category="Service") void CloseServiceScreen();
	void RequestMerchantStock(AUmbraServiceActor* Merchant, FGuid Session);
	void SubmitForgeUpgrade(AUmbraServiceActor* Forge, FGuid Session, FGuid Item, int32 Revision);
	void SubmitMerchantTrade(AUmbraServiceActor* Merchant, FGuid Session, int32 PlayerRevision, int32 MerchantRevision, const TArray<FUmbraTradeLine>& PlayerOffer, const TArray<FUmbraTradeLine>& MerchantOffer);
	UFUNCTION(BlueprintPure, Category="Service") UUserWidget* GetServiceScreen() const { return ServiceScreen; }

protected:
	UPROPERTY(Transient) TArray<TObjectPtr<class AUmbraPlayerState>> CharacterStates;
	bool bSwitchingCharacter = false;
	void RefreshCharacterWidgets();
	void CleanupCharacterStates();
	/** BP defaults select presentation assets; null disables the respective feedback. */
	UPROPERTY(EditDefaultsOnly, Category="UI|Pointer Feedback")
	TObjectPtr<class UTexture2D> AttackCursorTexture;
	/** Logical Slate units; BP defaults override this native size. */
	UPROPERTY(EditDefaultsOnly, Category="UI|Pointer Feedback", meta=(ClampMin="8", ClampMax="128"))
	float AttackCursorSize = 40.f;
	UPROPERTY(EditDefaultsOnly, Category="UI|Pointer Feedback")
	TObjectPtr<class UNiagaraSystem> MoveClickEffect;
	/** Uniform scale of the authored Niagara effect; BP defaults override this value. */
	UPROPERTY(EditDefaultsOnly, Category="UI|Pointer Feedback", meta=(ClampMin="0.01"))
	float MoveClickEffectScale = 1.f;
	/** Root combat HUD configured by BP_UmbraPlayerController. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "UI")
	TSubclassOf<UUserWidget> CombatHUDClass;

	/** Set to WBP_CharacterMenu on BP_UmbraPlayerController. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "UI|Character Menu")
	TSubclassOf<UUserWidget> CharacterMenuClass;

	/** Digital action mapped to the menu key in IMC_Default. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input|Character Menu")
	TObjectPtr<UInputAction> ToggleCharacterMenuAction;

	UPROPERTY(EditDefaultsOnly, Category="UI|Damage Numbers")
	TSubclassOf<UUmbraDamageNumber> DamageNumberClass;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void OnRep_PlayerState() override;

	/** Must also be enabled on the server's controller class. Ignored in Shipping/Test. */
	UPROPERTY(EditDefaultsOnly, Category = "Debug|Attributes")
	bool bEnableAttributeDebugPanel = false;

	UPROPERTY(EditDefaultsOnly, Category = "Debug|Attributes")
	TSubclassOf<UUmbraAttributeDebugPanel> AttributeDebugPanelClass;

	UPROPERTY(EditDefaultsOnly, Category = "Debug|Attributes")
	TObjectPtr<UInputMappingContext> AttributeDebugMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Debug|Attributes")
	TObjectPtr<UInputAction> ViewPlayerAttributesAction;

	UPROPERTY(EditDefaultsOnly, Category = "Debug|Attributes")
	TObjectPtr<UInputAction> LockHoveredAttributesAction;

	/** Context-sensitive primary action, configured as left mouse button in the mapping context. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input|Primary Action")
	TObjectPtr<UInputAction> PrimaryAction;

	/** Existing IA_Attack_Primary action used to select and attack cursor targets. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input|Primary Action")
	TObjectPtr<UInputAction> PrimaryAttackAction;

	/** One attack command keeps repeating against its target until superseded or invalidated. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Combat|Auto Attack",
		meta = (ToolTip = "When enabled, one attack command repeats until another command, interruption, or invalid target stops it."))
	bool bEnableAutoAttack = true;

	/** Follow an automatic-attack target that moves outside PrimaryAttackRange. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Combat|Auto Attack",
		meta = (ToolTip = "Uses the character's existing PrimaryAttackRange and the existing auto-move acceptance settings."))
	bool bChaseAttackTarget = true;

	/** Time in seconds before primary action input becomes a hold. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Input|Primary Action", meta = (ClampMin = "0.0", UIMin = "0.0"))
	float PrimaryActionHoldThreshold = 0.25f;

	/** Distance from the final navigation target at which automatic movement stops. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Auto Move", meta = (ClampMin = "1.0", UIMin = "1.0"))
	float AutoMoveAcceptanceRadius = 60.0f;

	/** Opt-in for zero-friction separate braking: leave room for the next input tick and deceleration. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Auto Move")
	bool bUsePredictiveAutoMoveBraking = false;

	/** Distance at which the next point along an automatic path becomes active. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Auto Move", meta = (ClampMin = "1.0", UIMin = "1.0"))
	float PathPointAcceptanceRadius = 50.0f;

	/** Future extension point: enemy hover can return Ability instead of Ground. */
	UFUNCTION(BlueprintNativeEvent, Category = "Input|Primary Action")
	EUmbraPrimaryActionContext DeterminePrimaryActionContext(const FHitResult& CursorHit) const;

	/** Future ability-context hooks. Intentionally empty during the ground-movement phase. */
	virtual void HandlePrimaryAbilityPressed(const FHitResult& CursorHit);
	virtual void HandlePrimaryAbilityReleased();

	/** Input Mapping Contexts */
	UPROPERTY(EditAnywhere, Category ="Input|Input Mappings")
	TArray<UInputMappingContext*> DefaultMappingContexts;

	/** Input Mapping Contexts */
	UPROPERTY(EditAnywhere, Category="Input|Input Mappings")
	TArray<UInputMappingContext*> MobileExcludedMappingContexts;

	/** Mobile controls widget to spawn */
	UPROPERTY(EditAnywhere, Category="Input|Touch Controls")
	TSubclassOf<UUserWidget> MobileControlsWidgetClass;

	/** Pointer to the mobile controls widget */
	UPROPERTY()
	TObjectPtr<UUserWidget> MobileControlsWidget;

	/** If true, the player will use UMG touch controls even if not playing on mobile platforms */
	UPROPERTY(EditAnywhere, Config, Category = "Input|Touch Controls")
	bool bForceTouchControls = false;

	/** Gameplay initialization */
	virtual void BeginPlay() override;

	/** Input mapping context setup */
	virtual void SetupInputComponent() override;

	/** Returns true if the player should use UMG touch controls */
	bool ShouldUseTouchControls() const;

private:
	class AUmbraServiceActor* GetServiceUnderCursor() const;
	void UpdateServiceInteraction();
	void ShowServiceScreen(TSubclassOf<UUserWidget> WidgetClass);
	UFUNCTION() void OpenServiceTrade();
	UFUNCTION() void OpenServiceForge();
	UFUNCTION() void PlayServiceRumour();
	UPROPERTY(Transient) TObjectPtr<UUserWidget> ServiceScreen;
	TWeakObjectPtr<class AUmbraServiceActor> HoveredService;
	TWeakObjectPtr<class AUmbraServiceActor> PendingService;
	TWeakObjectPtr<class AUmbraServiceActor> ActiveService;
	double ServiceApproachDeadline = 0;
	UPROPERTY(EditDefaultsOnly, Category="UI|Pointer Feedback") TObjectPtr<class UTexture2D> InteractionCursorTexture;
	UPROPERTY(Transient) TObjectPtr<class UUmbraAttackCursor> InteractionCursorWidget;
	void InitializePointerFeedback();
	void UpdatePointerFeedback();
	void ShowMoveClickFeedback(const FVector& Destination);
	void ClearPointerFeedback();
	UPROPERTY(Transient) TObjectPtr<class UUmbraAttackCursor> AttackCursorWidget;
	UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> ActiveMoveClickEffect;
	UFUNCTION(Server, Reliable) void ServerForgeUpgrade(AUmbraServiceActor* Forge, FGuid Session, FGuid Item, int32 Revision);
	UFUNCTION(Client, Reliable) void ClientForgeUpgrade(FGuid Session, EUmbraUpgradeResult Result);
	UFUNCTION(Server, Reliable) void ServerMerchantStock(AUmbraServiceActor* Merchant, FGuid Session);
	UFUNCTION(Server, Reliable) void ServerMerchantTrade(AUmbraServiceActor* Merchant, FGuid Session, int32 PlayerRevision, int32 MerchantRevision, const TArray<FUmbraTradeLine>& PlayerOffer, const TArray<FUmbraTradeLine>& MerchantOffer);
	UFUNCTION(Client, Reliable) void ClientMerchantStock(FGuid Session, EUmbraTradeResult Result, FUmbraInventorySnapshot PlayerSnapshot, FUmbraInventorySnapshot MerchantSnapshot);
	UFUNCTION(Server, Reliable) void ServerItemTransfer(FUmbraItemTransferRequest Request);
	UFUNCTION(Client, Reliable) void ClientItemTransferResult(FUmbraItemTransferResponse Response);
	int32 NextItemTransferRequest = 0;
	int32 LastProcessedItemTransfer = 0;
	int32 PendingItemTransfer = 0;
	TFunction<void(const FUmbraItemTransferResponse&)> ItemTransferCompletion;
	AUmbraWorldItem* GetWorldItemUnderCursor() const;
	AUmbraWorldItem* GetWorldItemLabelUnderCursor() const;
	AUmbraWorldItem* FindWorldItemLabelAt(const FVector2D& Position) const;
	friend class FUmbraWorldItemInteractionTest;
	virtual void UpdateCameraManager(float DeltaSeconds) override;
	void LayoutWorldItemLabels(float DeltaTime);
	UFUNCTION() void OnWorldItemLabelDestroyed(AActor* Actor);
	TMap<TWeakObjectPtr<AUmbraWorldItem>, UmbraWorldLabelLayout::FState> WorldItemLabelStates;
	TMap<TWeakObjectPtr<AUmbraWorldItem>, FBox2D> WorldItemLabelRects;
	/** Screen-space label separation, in DPI-independent Slate units. */
	UPROPERTY(EditDefaultsOnly, Category = "Loot|Labels", meta = (ClampMin="0", ClampMax="32")) float WorldItemLabelGap = 4.f;
	/** Slate units: preference margin when repairing an invalid previous layout. */
	UPROPERTY(EditDefaultsOnly, Category = "Loot|Labels", meta = (ClampMin="0", ClampMax="64")) float WorldItemLabelSwitchThreshold = 12.f;
	/** Exponential response rate, per second. */
	UPROPERTY(EditDefaultsOnly, Category = "Loot|Labels", meta = (ClampMin="1", ClampMax="60")) float WorldItemLabelMoveSpeed = 16.f;
	void UpdateWorldItemHover();
	void BeginPickup(AUmbraWorldItem* Item);
	void CheckPickupApproach();
	void CompletePickupApproach();
	void CancelPickupApproach();
	void ReportPickupResult(EUmbraPickupResult Result);
	UFUNCTION(Server, Reliable) void ServerPickupWorldItem(AUmbraWorldItem* Item);
	UFUNCTION(Client, Reliable) void ClientPickupResult(EUmbraPickupResult Result, FUmbraAudioContext AudioContext);
	TWeakObjectPtr<AUmbraWorldItem> PendingPickup;
	TWeakObjectPtr<AUmbraWorldItem> QueuedPickup;
	TWeakObjectPtr<AUmbraWorldItem> HoveredWorldItem;
	FTimerHandle PickupApproachTimer;
	double PickupDeadline = 0.0;
	friend class FUmbraQuickEffectTest;
	void SetupQuickGameplayEffectInput();
	void QuickGameplayEffectPressed();
	void QuickVulnerableGameplayEffectPressed();
	TWeakObjectPtr<UAbilitySystemComponent> QuickVulnerableGameplayEffectASC;
	TWeakObjectPtr<UInputComponent> QuickGameplayEffectInput;
	TWeakObjectPtr<UAbilitySystemComponent> QuickGameplayEffectASC;
	friend class FUmbraCombatMaintenanceTest;
	bool TraceAttackablePawn(const FVector& Start, const FVector& End, FHitResult& Hit) const;

	/** Strong reflected reference prevents the viewport widget from being garbage collected. */
	UPROPERTY(Transient)
	TObjectPtr<UUserWidget> CombatHUD;
	void UpdateDialogueHUDVisibility(bool bDialogueOpen);
	TOptional<ESlateVisibility> CombatHUDVisibilityBeforeDialogue;
	TOptional<ESlateVisibility> SkillBarVisibilityBeforeDialogue;
	UPROPERTY(EditDefaultsOnly, Category="UI|Skills")
	TSubclassOf<UUserWidget> SkillBarClass;
	/** DPI-independent offset from bottom center, configured alongside the existing HUD. */
	UPROPERTY(EditDefaultsOnly, Category="UI|Skills")
	FVector2D SkillBarOffset = FVector2D(0.f, -155.f);
	UPROPERTY(Transient)
	TObjectPtr<UUserWidget> SkillBar;

	UPROPERTY(Transient)
	TObjectPtr<UUserWidget> CharacterMenu;

	bool bCharacterMenuOpen = false;

	void ClearDamageNumbers();
	UPROPERTY(Transient)
	TArray<TObjectPtr<UUmbraDamageNumber>> ActiveDamageNumbers;
	void CreateAttributeDebugPanel();
	void SetupAttributeDebugInput();
	void CleanupAttributeDebugInput();
	void ViewPlayerAttributes();
	void LockHoveredAttributes();
	void ClearAttributeDebugEffects();
	static bool IsAttackableTarget(AActor* Target);

	UFUNCTION(Server, Reliable)
	void ServerAttributeDebugOperation(AActor* Target, EUmbraAttributeDebugOperation Operation);

	UFUNCTION(Server, Reliable)
	void ServerClearAttributeDebugEffects();

	UPROPERTY(Transient)
	TObjectPtr<UUmbraAttributeDebugPanel> AttributeDebugPanel;

	// Authority-only handles; each click may add a layer, and each controller removes only its own layers.
	TMap<TWeakObjectPtr<UAbilitySystemComponent>, TArray<FActiveGameplayEffectHandle>> AttributeDebugEffects;
	TArray<uint32> AttributeDebugInputBindingHandles;
	bool bAddedAttributeDebugMapping = false;
	bool bEndingPlay = false;

	void PrimaryActionStarted();
	void PrimaryActionCompleted();
	void PrimaryAttackStarted();
	void UpdateHeldMovement(float DeltaSeconds);
	void UpdateAutoMove();
	void UpdatePendingAttack();
	void UpdateAttackHover();
	void UpdateAutoAttackHighlight();
	void UpdateAttackHighlightDebug();
	void ClearAttackHighlightDebugMessages() const;
	void StartAutoMoveToCursor();
	bool StartAutoMoveToLocation(const FVector& Destination);
	void BeginAttackTarget(AActor* TargetActor);
	void CancelPendingAttack();
	bool IsPrimaryAttackActive() const;
	bool IsAttackMovementLocked() const;
	void QueueMoveCommand(const FVector& Destination);
	void QueueDirectMoveCommand(const FVector& WorldDirection);
	void QueueAttackCommand(AActor* TargetActor);
	void QueueStopCommand();
	void ClearQueuedCommand();
	void ExecuteQueuedCommand();
	void CancelCombatCommandState();
	bool GetAttackableUnderCursor(AActor*& OutTargetActor, FHitResult* OutCursorHit = nullptr) const;
	bool GetNavigableCursorLocation(FVector& OutLocation) const;
	void MovePawnToward(const FVector& WorldLocation);
	void ResetPrimaryActionState();

	TArray<FVector> AutoMovePathPoints;
	FHitResult PrimaryActionInitialHit;
	FVector AutoMoveTargetLocation = FVector::ZeroVector;
	int32 CurrentPathPointIndex = INDEX_NONE;
	float PrimaryActionHeldTime = 0.0f;
	bool bPrimaryActionHeld = false;
	bool bPrimaryActionIsHold = false;
	bool bAutoMoving = false;
	TWeakObjectPtr<AActor> PendingAttackTarget;
	TWeakObjectPtr<AActor> QueuedAttackTarget;
	FVector QueuedMoveDestination = FVector::ZeroVector;
	EUmbraQueuedPlayerCommand QueuedCommand = EUmbraQueuedPlayerCommand::None;
	TWeakObjectPtr<AActor> HoveredAttackTarget;
	TWeakObjectPtr<AActor> HighlightedAutoAttackTarget;
	FHitResult AttackHighlightDebugHit;
	bool bAttackHighlightDebugHasPawnHit = false;
	EUmbraPrimaryActionContext ActivePrimaryActionContext = EUmbraPrimaryActionContext::Ground;

};
