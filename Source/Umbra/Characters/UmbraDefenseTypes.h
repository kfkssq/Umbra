#pragma once
#include "CoreMinimal.h"
#include "UmbraDefenseTypes.generated.h"

UENUM(BlueprintType)
enum class EUmbraDefenseHit : uint8 { None, Physical, Magical, Both };

UENUM(BlueprintType)
enum class EUmbraDefensePhase : uint8 { Guarded, Broken, Recovering };

/** None opts out; other legacy labels enable counting from the actual settled physical/magical sides. */
USTRUCT(BlueprintType)
struct FUmbraDefenseHitConfig
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EUmbraDefenseHit Type = EUmbraDefenseHit::Physical;
	/** Per source/skill/target. Zero permits every independent hit; DOT/reflection never count. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", Units="s")) float MinimumInterval = 0.f;
};
