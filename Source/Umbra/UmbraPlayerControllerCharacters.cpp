#include "UmbraPlayerController.h"

#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Blueprint/UserWidget.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/GameStateBase.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Player/UmbraPlayerState.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Umbra.h"
#include "Interaction/UmbraServiceActor.h"
#include "UI/UmbraTradeMenu.h"
#include "UI/UmbraCharacterMenu.h"
#include "Blueprint/WidgetTree.h"
#include "UI/UmbraHeroInfo.h"
#include "UI/UmbraPortrait.h"
#include "UI/UmbraPartyEntry.h"
#include "UI/UmbraProgressionBar.h"
#include "UI/UmbraPlayerStatusBar.h"
#include "UI/UmbraPlayerAttributeBar.h"
#include "UI/UmbraCharacterStatsPanel.h"
#include "UI/UmbraAttributeDebugPanel.h"
#include "UI/Combat/UmbraCombatInfo.h"
#include "UI/Inventory/UmbraInventoryMenu.h"
#include "UI/Equipment/UmbraEquipmentMenu.h"
#include "UI/UmbraSkillTreeView.h"
#include "UI/UmbraSkillBar.h"
#include "Components/CapsuleComponent.h"
#include "Audio/UmbraAudioFunctionLibrary.h"
#include "NiagaraFunctionLibrary.h"

int32 AUmbraPlayerController::GetActiveCharacterIndex() const
{
	if (const APawn* CurrentPawn = GetPawn())
		for (int32 Index = 0; Index < PlayableCharacters.Num(); ++Index)
			if (PlayableCharacters[Index].PawnClass.ToSoftObjectPath() == FSoftObjectPath(CurrentPawn->GetClass())) return Index;
	return INDEX_NONE;
}

AUmbraPlayerState* AUmbraPlayerController::GetCharacterState(int32 CharacterIndex) const
{
	if (!PlayableCharacters.IsValidIndex(CharacterIndex)) return nullptr;
	if (CharacterIndex == GetActiveCharacterIndex()) return GetPlayerState<AUmbraPlayerState>();
	return CharacterStates.IsValidIndex(CharacterIndex) && IsValid(CharacterStates[CharacterIndex]) ? CharacterStates[CharacterIndex].Get() : nullptr;
}

UTexture2D* AUmbraPlayerController::GetCharacterPortrait(int32 CharacterIndex) const
{
	if (!PlayableCharacters.IsValidIndex(CharacterIndex)) return nullptr;
	const AUmbraPlayerState* State = CharacterStates.IsValidIndex(CharacterIndex) ? CharacterStates[CharacterIndex].Get() : nullptr;
	if (CharacterIndex == GetActiveCharacterIndex()) State = GetPlayerState<AUmbraPlayerState>();
	if (!IsValid(State))
		if (const UClass* StateClass = PlayableCharacters[CharacterIndex].PlayerStateClass.LoadSynchronous())
			State = StateClass->GetDefaultObject<AUmbraPlayerState>();
	return State ? State->CharacterPortrait.Get() : nullptr;
}

bool AUmbraPlayerController::SwitchToNextCharacter()
{
	const int32 CurrentIndex = GetActiveCharacterIndex();
	return CurrentIndex != INDEX_NONE && PlayableCharacters.Num() > 1
		&& SwitchToCharacter((CurrentIndex + 1) % PlayableCharacters.Num());
}

bool AUmbraPlayerController::SwitchToCharacter(int32 CharacterIndex)
{
	const auto Reject = [this](const TCHAR* Reason)
	{
		ClientMessage(Reason);
		UE_LOG(LogUmbra, Log, TEXT("Character switch rejected: %s"), Reason);
		return false;
	};
	// Replacing PlayerState is deliberately limited to local play; network identity is not a hero slot.
	if (!HasAuthority() || GetNetMode() != NM_Standalone || bSwitchingCharacter)
		return Reject(TEXT("Character switching is available in standalone play only."));
	if (!PlayableCharacters.IsValidIndex(CharacterIndex)) return Reject(TEXT("Invalid character selection."));
	if (CharacterIndex == GetActiveCharacterIndex()) return false;
	const auto* TradeScreen = Cast<UUmbraTradeMenu>(ServiceScreen);
	if (TradeScreen && TradeScreen->IsTradePending()) return Reject(TEXT("Wait for the current trade request to finish."));
	TWeakObjectPtr<AUmbraServiceActor> ResumeMerchant = TradeScreen ? ActiveService : nullptr;
	auto* PreviousPawn = Cast<AUmbraPlayerCharacter>(GetPawn());
	auto* PreviousState = GetPlayerState<AUmbraPlayerState>();
	auto* ASC = PreviousState ? PreviousState->GetUmbraAbilitySystemComponent() : nullptr;
	if (!PreviousPawn || !ASC || PlayableCharacters.Num() < 2)
		return Reject(TEXT("Character switching is not configured for this player."));
	if (ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f
		|| ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)
		|| ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)
		|| ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen)
		|| !PreviousPawn->GetCharacterMovement()->IsMovingOnGround())
		return Reject(TEXT("Cannot switch while dead, disabled or airborne."));
	for (const FGameplayAbilitySpec& Spec : ASC->GetActivatableAbilities())
		if (Spec.IsActive()) return Reject(TEXT("Finish the current ability before switching characters."));

	int32 CurrentIndex = INDEX_NONE;
	for (int32 Index = 0; Index < PlayableCharacters.Num(); ++Index)
		if (PlayableCharacters[Index].PawnClass.ToSoftObjectPath() == FSoftObjectPath(PreviousPawn->GetClass()))
			CurrentIndex = Index;
	if (CurrentIndex == INDEX_NONE)
		return Reject(TEXT("The current pawn is not in the playable character roster."));
	const int32 NextIndex = CharacterIndex;
	TGuardValue<bool> Guard(bSwitchingCharacter, true);
	UClass* PawnClass = PlayableCharacters[NextIndex].PawnClass.LoadSynchronous();
	UClass* StateClass = PlayableCharacters[NextIndex].PlayerStateClass.LoadSynchronous();
	if (!PawnClass || !StateClass || PawnClass->HasAnyClassFlags(CLASS_Abstract) || StateClass->HasAnyClassFlags(CLASS_Abstract))
		return Reject(TEXT("The selected character assets could not be loaded."));
	CharacterStates.SetNum(PlayableCharacters.Num());
	CharacterStates[CurrentIndex] = PreviousState;
	auto* NextState = CharacterStates[NextIndex].Get();
	if (IsValid(NextState) && NextState->GetUmbraAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f)
		return Reject(TEXT("The selected character is dead."));
	const bool bNewState = !IsValid(NextState);
	if (bNewState)
	{
		FActorSpawnParameters Params;
		Params.Owner = this;
		NextState = GetWorld()->SpawnActor<AUmbraPlayerState>(StateClass, Params);
		if (!NextState) return Reject(TEXT("Could not create the selected character state."));
	}

	// Ignore the outgoing capsule, but keep world collision checks and rollback on blocked placement.
	const bool bHadCollision = PreviousPawn->GetActorEnableCollision();
	PreviousPawn->SetActorEnableCollision(false);
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButDontSpawnIfColliding;
	auto* NextPawn = GetWorld()->SpawnActor<AUmbraPlayerCharacter>(PawnClass, PreviousPawn->GetActorTransform(), Params);
	PreviousPawn->SetActorEnableCollision(bHadCollision);
	if (!NextPawn)
	{
		if (bNewState) NextState->Destroy();
		return Reject(TEXT("There is not enough room to switch characters here."));
	}

	// Leave the menu intact through possession: failed switches preserve its UI and bindings.
	// Orbit rotates the absolute spring arm, not ControlRotation or the actor transform.
	// Transfer the view before possession so the new avatar never starts at its default yaw.
	if (const auto* PreviousBoom = PreviousPawn->GetCameraBoom())
		if (auto* NextBoom = NextPawn->GetCameraBoom())
			NextBoom->SetWorldRotation(PreviousBoom->GetComponentRotation());
	// Keep the trade screen until possession succeeds, so rollback preserves its offers.
	if (!ResumeMerchant.IsValid()) CloseServiceScreen();
	if (SkillTargeting) SkillTargeting->ResetForCharacterSwitch();
	RemoveQuickTestGameplayEffect();
	ResetPrimaryActionState();
	CancelCombatCommandState();
	ASC->ClearAbilityInput();
	// Use the project's lifecycle hook to stop avatar-bound visuals, audio and movement delegates.
	ASC->InitAbilityActorInfo(PreviousState, nullptr);
	UnPossess();
	SetPlayerState(NextState);
	NextState->SetOwner(this);
	Possess(NextPawn);
	if (GetPawn() != NextPawn)
	{
		SetPlayerState(PreviousState);
		Possess(PreviousPawn);
		NextPawn->Destroy();
		if (bNewState) NextState->Destroy();
		return Reject(TEXT("Could not possess the selected character."));
	}
	CharacterStates[NextIndex] = NextState;
	PreviousState->SetOwner(nullptr);
	if (auto* GameState = GetWorld()->GetGameState())
	{
		GameState->RemovePlayerState(PreviousState);
		GameState->AddPlayerState(NextState);
	}
	PreviousPawn->Destroy();
	RefreshCharacterWidgets();
	if (auto* Merchant = ResumeMerchant.Get())
	{
		if (Merchant->IsInInteractionRange(NextPawn))
		{
			if (auto* Trade = Cast<UUmbraTradeMenu>(ServiceScreen)) Trade->InitializeMerchant(Merchant);
		}
		else CloseServiceScreen();
	}
	// Only the committed switch produces feedback; rejected selections and rollback stay silent.
	UUmbraAudioFunctionLibrary::PlayUI(this, EUmbraAudioEvent::CharacterSwitch, {});
	if (IsLocalController() && CharacterSwitchEffect)
	{
		const FVector Feet = NextPawn->GetActorLocation() - FVector(0,0,NextPawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
		UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, CharacterSwitchEffect, Feet, FRotator::ZeroRotator,
			FVector(CharacterSwitchEffectScale), true, true, ENCPoolMethod::None, false);
	}
	UE_LOG(LogUmbra, Log, TEXT("Character switched to %s; independent state %s"), *GetNameSafe(PawnClass), *GetNameSafe(NextState));
	return true;
}

void AUmbraPlayerController::RefreshCharacterWidgets()
{
	// Keep Slate instances, portrait captures, page selection and authored materials alive.
	// Rebind data only after the new pawn and independent PlayerState have committed.
	TFunction<void(UUserWidget*)> Refresh = [&](UUserWidget* Widget)
	{
		if (!Widget) return;
		if (auto* W=Cast<UUmbraHeroInfo>(Widget)) W->RefreshIdentity();
		if (auto* W=Cast<UUmbraPortrait>(Widget)) W->RefreshPortrait();
		if (auto* W=Cast<UUmbraPartyEntry>(Widget)) W->Refresh();
		if (auto* W=Cast<UUmbraProgressionBar>(Widget)) W->Refresh();
		if (auto* W=Cast<UUmbraPlayerStatusBar>(Widget)) W->RefreshStatus();
		if (auto* W=Cast<UUmbraPlayerAttributeBar>(Widget)) W->NotifyPlayerContextChanged();
		if (auto* W=Cast<UUmbraCharacterStatsPanel>(Widget)) W->NotifyPlayerContextChanged();
		if (auto* W=Cast<UUmbraAttributeDebugPanel>(Widget)) W->NotifyPlayerContextChanged();
		if (auto* W=Cast<UUmbraCombatInfo>(Widget)) W->NotifyPlayerContextChanged();
		if (auto* W=Cast<UUmbraInventoryMenu>(Widget)) W->NotifyPlayerContextChanged();
		if (auto* W=Cast<UUmbraEquipmentMenu>(Widget)) W->NotifyPlayerContextChanged();
		if (auto* W=Cast<UUmbraSkillTreeView>(Widget)) W->RefreshPlayerContext();
		if (auto* W=Cast<UUmbraSkillSlotWidget>(Widget)) W->RefreshSkill();
		if (Widget->WidgetTree) Widget->WidgetTree->ForEachWidget([&](UWidget* Child)
		{
			if (auto* Nested=Cast<UUserWidget>(Child)) Refresh(Nested);
		});
	};
	for (UUserWidget* Root : {CombatHUD.Get(), CharacterMenu.Get(), SkillBar.Get(), ServiceScreen.Get(), static_cast<UUserWidget*>(AttributeDebugPanel.Get())}) Refresh(Root);
}

void AUmbraPlayerController::CleanupCharacterStates()
{
	for (const auto& State : CharacterStates)
		if (IsValid(State) && State != PlayerState) State->Destroy();
	CharacterStates.Reset();
}
