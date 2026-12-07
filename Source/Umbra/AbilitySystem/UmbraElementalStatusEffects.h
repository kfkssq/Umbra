#pragma once
#include "AbilitySystem/UmbraBurningEffect.h"
#include "UmbraElementalStatusEffects.generated.h"

// Separate GE classes keep each status' target-aggregated stack and refresh independent.
UCLASS()
class UMBRA_API UUmbraFrozenEffect : public UUmbraBurningEffect
{
    GENERATED_BODY()
};
UCLASS()
class UMBRA_API UUmbraPoisonedEffect : public UUmbraBurningEffect
{
    GENERATED_BODY()
};
