#pragma once

#include "CoreMinimal.h"
#include "UmbraDamageAudioDescriptor.generated.h"

UENUM(BlueprintType)
enum class EUmbraDamageAudioForm : uint8 { None, Slash, Blunt, MagicBurst, Burn, Arrow, Poison };
UENUM(BlueprintType)
enum class EUmbraDamageAudioStyle : uint8 { Any, Sword, Rock };
UENUM(BlueprintType)
enum class EUmbraDamageAudioPhase : uint8 { DirectHit, RockImpact, RockCrack, RockBurst, Landing, LavaPeriodic };

/** Cosmetic delivery identity. None retains legacy feedback; never determines damage arithmetic. */
USTRUCT(BlueprintType)
struct UMBRA_API FUmbraDamageAudioDescriptor
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EUmbraDamageAudioForm Form = EUmbraDamageAudioForm::None;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EUmbraDamageAudioStyle Style = EUmbraDamageAudioStyle::Any;
	/** Add one burn layer only when the executor confirms positive final fire damage. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bFireLayer = true;
};
