#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "UmbraEnemyRecoveryProfile.generated.h"
class UAnimSequence;

/** Project-authored, non-additive in-place clips. CharacterMovement owns translation. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraEnemyRecoveryProfile : public UDataAsset
{
    GENERATED_BODY()
public:
    /** In-place B stagger to C drag; optional, matched to this enemy's skeleton. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Pull;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0",Units="s")) float PullHoldTime=2.05f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0",Units="s")) float PullBlendOutTime=.4f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Knockback;
    /** Optional complete directional recoil clips; Knockback is the front-hit fallback. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> KnockbackFromBack;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> KnockbackFromLeft;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> KnockbackFromRight;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Knockdown;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Airborne;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Landing;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Downed;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> GetUp;
    /** Seconds on the floor, excluding fall, landing and get-up animations. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", Units="s")) float DownedDuration = .8f;
    /** Zero plays the selected recoil at authored speed; positive values override its duration. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", Units="s")) float KnockbackDuration = .55f;
    /** Translation impulse ends before the settling pose. Zero preserves legacy full-duration travel. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", Units="s")) float KnockbackTravelDuration = 0.f;
    /** Skill supplies requested speed; this enemy-specific ceiling is applied last, in cm/s. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", Units="cm/s")) float MaxKnockbackSpeed = 650.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", Units="cm/s")) float MaxLaunchSpeed = 1400.f;
};
