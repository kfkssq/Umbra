#include "AbilitySystem/Damage/UmbraDamageNotification.h"

#include "AbilitySystemComponent.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/PlayerState.h"
#include "GameplayEffect.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "UmbraPlayerController.h"

FName UmbraDamageNumbers::ResultKey(int32 DamageType)
{
	return FName(*FString::Printf(TEXT("Umbra.Damage.DisplayResult.%d"), DamageType));
}

void UmbraDamageNumbers::BuildParts(const FGameplayEffectSpec& Spec, float HealthDamage, TArray<float>& Amounts, TArray<uint8>& Types)
{
	Amounts.Reset(); Types.Reset();
	if (!FMath::IsFinite(HealthDamage) || HealthDamage <= 0.f) return;
	if (Spec.GetSetByCallerMagnitude(TEXT("Umbra.Damage.DisplayTyped"), false, 0.f) == 1.f)
	{
		double Groups[8] = {}; double Total = 0.;
		for (int32 I = 0; I < 9; ++I)
		{
			const float Value = Spec.GetSetByCallerMagnitude(ResultKey(I), false, 0.f);
			if (!FMath::IsFinite(Value) || Value < 0.f) return;
			Groups[I < 3 ? 0 : I - 1] += Value; Total += Value;
		}
		if (Total <= 0.) return;
		// The shared shield consumes the hit as a whole. Attribute the remaining
		// health damage proportionally; this never submits another damage effect.
		for (int32 I = 0; I < 8; ++I) if (Groups[I] > 0.)
		{
			Amounts.Add(float(double(HealthDamage) * Groups[I] / Total)); Types.Add(uint8(I));
		}
		return;
	}
	const float Type = Spec.GetSetByCallerMagnitude(UmbraGameplayTags::Damage_Type, false, -1.f);
	if (Type == 0.f || Type == 1.f) { Amounts.Add(HealthDamage); Types.Add(uint8(Type)); }
}

FUmbraDamageNotification FUmbraDamageNotification::Capture(
	UAbilitySystemComponent* Target, const FGameplayEffectSpec& Spec, float Damage)
{
	FUmbraDamageNotification Notification;
	const float Type = Spec.GetSetByCallerMagnitude(UmbraGameplayTags::Damage_Type, false, -1.f);
	const float Critical = Spec.GetSetByCallerMagnitude(UmbraGameplayTags::Damage_ResultCritical, false, -1.f);
	if (!Target || !Target->IsOwnerActorAuthoritative() || !FMath::IsFinite(Damage) || Damage <= 0.f
		|| (Type != 0.f && Type != 1.f) || (Critical != 0.f && Critical != 1.f))
	{
		return Notification;
	}
	const AUmbraEnemyCharacter* Enemy = Cast<AUmbraEnemyCharacter>(Target->GetAvatarActor());
	if (!Enemy)
	{
		return Notification;
	}
	Notification.Position = Enemy->GetMesh() ? Enemy->GetMesh()->Bounds.Origin : Enemy->GetActorLocation();
	if (const UAbilitySystemComponent* Source = Spec.GetContext().GetOriginalInstigatorAbilitySystemComponent())
	{
		if (const APawn* Pawn = Cast<APawn>(Source->GetAvatarActor()))
		{
			Notification.Recipient = Cast<AUmbraPlayerController>(Pawn->GetController());
		}
		if (!Notification.Recipient.IsValid())
		{
			if (const APlayerState* PlayerState = Cast<APlayerState>(Source->GetOwnerActor()))
			{
				Notification.Recipient = Cast<AUmbraPlayerController>(PlayerState->GetPlayerController());
			}
		}
	}
	UmbraDamageNumbers::BuildParts(Spec, Damage, Notification.Amounts, Notification.Types);
	Notification.bCritical = Critical == 1.f;
    Notification.bStatusDamage = Spec.GetSetByCallerMagnitude(TEXT("Umbra.Damage.StatusPeriodic"), false, 0.f) == 1.f;
	return Notification;
}

void FUmbraDamageNotification::Dispatch() const
{
	if (Recipient.IsValid())
	{
		if (!Amounts.IsEmpty()) Recipient->ClientShowDamageNumbers(Position, Amounts, Types, bCritical, bStatusDamage);
	}
}
