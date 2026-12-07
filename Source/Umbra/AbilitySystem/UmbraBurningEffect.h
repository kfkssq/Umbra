#pragma once
#include "CoreMinimal.h"
#include "GameplayEffect.h"
#include "UmbraBurningEffect.generated.h"

/** Timed status only. Existing skill damage remains the sole damage source. */
UCLASS()
class UMBRA_API UUmbraBurningEffect : public UGameplayEffect
{
    GENERATED_BODY()
public:
    UUmbraBurningEffect();
};
