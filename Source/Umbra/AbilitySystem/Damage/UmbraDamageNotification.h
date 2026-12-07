#pragma once

#include "CoreMinimal.h"

class UAbilitySystemComponent;
class AUmbraPlayerController;
struct FGameplayEffectSpec;

/** Presentation IDs: 0 physical, 1 legacy magic, 2..7 Fire..Shadow. */
namespace UmbraDamageNumbers
{
	FName ResultKey(int32 DamageType);
	void BuildParts(const FGameplayEffectSpec& Spec, float HealthDamage, TArray<float>& Amounts, TArray<uint8>& Types);
}

/** Per-hit presentation snapshot. Capture before Health callbacks can destroy the victim. */
struct FUmbraDamageNotification
{

	static FUmbraDamageNotification Capture(UAbilitySystemComponent* Target, const FGameplayEffectSpec& Spec, float Damage);
	void Dispatch() const;
	bool HasRecipient() const { return Recipient.IsValid(); }

private:
	TWeakObjectPtr<AUmbraPlayerController> Recipient;
	FVector Position = FVector::ZeroVector;
	TArray<float> Amounts;
	TArray<uint8> Types;
	bool bCritical = false;
    bool bStatusDamage = false;
};
