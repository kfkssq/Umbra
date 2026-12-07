#pragma once
#include "CoreMinimal.h"
#include "Animation/UmbraLocomotionAnimInstance.h"
#include "UmbraBowAnimInstance.generated.h"

UENUM(BlueprintType)
enum class EUmbraBowPose : uint8
{
    BowDownIdle, BowDownMove, Raising, Releasing, Lowering
};

/** Presentation only. GAS owns attacks, release, cancellation and damage. */
UCLASS(Blueprintable)
class UMBRA_API UUmbraBowAnimInstance : public UUmbraLocomotionAnimInstance
{
    GENERATED_BODY()
public:
    virtual void NativeUpdateAnimation(float DeltaSeconds) override;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Bow") TObjectPtr<class UAnimMontage> BasicBowMontage;
    /** Authored montage seconds; must match GA visual strike and the authored lowering segment. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Bow") float ReleasePoseTime = .4666667f;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Bow") float LowerPoseTime = .7666667f;
    /** Source sprint calibration in cm/s; Blueprint may tune without changing gameplay speed. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Bow", meta=(ClampMin="1", Units="cm/s")) float SourceRunSpeed = 775.f;
    /** Below this speed shorten the run pose toward bow-down idle instead of slow-motion sprinting. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Bow", meta=(ClampMin="1", Units="cm/s")) float FullStrideSpeed = 180.f;
    UPROPERTY(BlueprintReadOnly, Category="Bow") float MovementBlendAlpha = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="Bow") float RunPlayRate = 1.f;
    UPROPERTY(BlueprintReadOnly, Category="Bow") EUmbraBowPose BowPose = EUmbraBowPose::BowDownIdle;
};
