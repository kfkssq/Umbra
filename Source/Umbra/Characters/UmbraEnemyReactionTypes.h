#pragma once
#include "CoreMinimal.h"
#include "UmbraEnemyReactionTypes.generated.h"

/** Gameplay phase identifiers intentionally independent of audio and input slot numbers. */
UENUM(BlueprintType)
enum class EUmbraReactionPhase : uint8 { DirectHit, RockImpact, RockCrack, RockBurst, RecoveryLanding, RecoveryEruption };
UENUM(BlueprintType)
enum class EUmbraHitControl : uint8 { DefaultKnockback, None, Knockback, Knockdown, Launch };
UENUM(BlueprintType)
enum class EUmbraReactionDirection : uint8 { AwayFromSource, AwayFromImpact, AlongFacing };
USTRUCT(BlueprintType)
struct FUmbraHitReactionConfig
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,BlueprintReadOnly) EUmbraHitControl Control=EUmbraHitControl::DefaultKnockback;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) bool bRequireEmptyPoise=true;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) bool bConsumesPoise=true;
    /** Only the same source and cast may upgrade its own ground knockdown into a launch. */
    UPROPERTY(EditAnywhere,BlueprintReadOnly) bool bContinueOwnKnockdown=false;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) EUmbraReactionDirection Direction=EUmbraReactionDirection::AwayFromImpact;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",Units="cm/s")) float HorizontalSpeed=500.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",Units="cm/s")) float VerticalSpeed=850.f;
    /** Negative selects the enemy profile default. */
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(Units="s")) float DownedHold=-1.f;
};
