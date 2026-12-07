#include "UmbraPlayerController.h"
#include "UI/UmbraAttackCursor.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "Interaction/UmbraServiceActor.h"

void AUmbraPlayerController::InitializePointerFeedback()
{
	if (IsLocalPlayerController() && InteractionCursorTexture)
	{
		InteractionCursorWidget = CreateWidget<UUmbraAttackCursor>(this);
		InteractionCursorWidget->Configure(InteractionCursorTexture, AttackCursorSize);
		SetMouseCursorWidget(EMouseCursor::Hand, InteractionCursorWidget);
	}
	if (!IsLocalPlayerController() || !AttackCursorTexture) return;
	AttackCursorWidget = CreateWidget<UUmbraAttackCursor>(this);
	if (!AttackCursorWidget) return;
	AttackCursorWidget->Configure(AttackCursorTexture, AttackCursorSize);
	SetMouseCursorWidget(EMouseCursor::Crosshairs, AttackCursorWidget);
}

void AUmbraPlayerController::UpdatePointerFeedback()
{
	// Auto-attack's retained target must never turn the ground cursor into a sword.
	const bool bEnemyHover = !IsCharacterMenuOpen() && AttackCursorWidget
		&& !(SkillTargeting && SkillTargeting->IsTargeting())
		&& IsAttackableTarget(HoveredAttackTarget.Get())
		&& !IsPointerOverAttributeDebugPanel() && !GetWorldItemLabelUnderCursor();
	CurrentMouseCursor = GetServiceUnderCursor() ? EMouseCursor::Hand
		: bEnemyHover ? EMouseCursor::Crosshairs : DefaultMouseCursor.GetValue();
}

void AUmbraPlayerController::ShowMoveClickFeedback(const FVector& Destination)
{
	if (!IsLocalPlayerController() || !MoveClickEffect) return;
	// Keep only the latest click, even when the player issues commands rapidly.
	if (IsValid(ActiveMoveClickEffect)) ActiveMoveClickEffect->DestroyComponent();
	ActiveMoveClickEffect = UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, MoveClickEffect,
		Destination + FVector(0.f, 0.f, 2.f), FRotator::ZeroRotator,
		FVector(FMath::Max(0.01f, MoveClickEffectScale)), true, true, ENCPoolMethod::None, true);
}

void AUmbraPlayerController::ClearPointerFeedback()
{
	if (auto* Service = HoveredService.Get()) Service->SetServiceHighlighted(false);
	HoveredService.Reset();
	if (ULocalPlayer* LocalPlayer = GetLocalPlayer(); LocalPlayer && LocalPlayer->ViewportClient)
		LocalPlayer->ViewportClient->SetSoftwareCursorWidget(EMouseCursor::Hand, TSharedPtr<SWidget>());
	InteractionCursorWidget = nullptr;
	CurrentMouseCursor = DefaultMouseCursor;
	if (AttackCursorWidget)
	{
		if (ULocalPlayer* LocalPlayer = GetLocalPlayer(); LocalPlayer && LocalPlayer->ViewportClient)
			LocalPlayer->ViewportClient->SetSoftwareCursorWidget(EMouseCursor::Crosshairs, TSharedPtr<SWidget>());
		AttackCursorWidget = nullptr;
	}
	if (IsValid(ActiveMoveClickEffect)) ActiveMoveClickEffect->DestroyComponent();
	ActiveMoveClickEffect = nullptr;
}
