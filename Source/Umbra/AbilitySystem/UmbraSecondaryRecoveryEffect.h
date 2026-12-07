#pragma once
#include "CoreMinimal.h"
#include "GameplayEffect.h"
#include "UmbraSecondaryRecoveryEffect.generated.h"

/** Instant regeneration; intentionally separate from active healing bonuses. */
UCLASS()
class UUmbraSecondaryRecoveryEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraSecondaryRecoveryEffect();
};
