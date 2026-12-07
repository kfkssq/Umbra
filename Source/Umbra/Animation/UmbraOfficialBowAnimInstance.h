#pragma once
#include "Animation/UmbraBowAnimInstance.h"
#include "UmbraOfficialBowAnimInstance.generated.h"

/** Adapter for the project copy of Epic's Sparrow graph; gameplay remains in GAS/CharacterMovement. */
UCLASS(Blueprintable)
class UMBRA_API UUmbraOfficialBowAnimInstance : public UUmbraBowAnimInstance
{
    GENERATED_BODY()
public:
    /** Review baseline: original graph inputs, with all pose timing authored by Epic unchanged. */
    UPROPERTY(EditDefaultsOnly, Category="Bow|Locomotion") bool bUseOfficialBaselineInputs = false;
    virtual void NativeUpdateAnimation(float DeltaSeconds) override;
    UFUNCTION(BlueprintPure, Category="Bow|Locomotion") FName GetBowGroundState() const;
    UFUNCTION(BlueprintPure, Category="Bow|Locomotion") float GetBowGroundPlaybackTime();
    UPROPERTY(BlueprintReadOnly, Category="Bow|Locomotion") float StartStopPlayRate = 1.f;
    UPROPERTY(BlueprintReadOnly, Category="Bow|Locomotion") bool bLayerBowAttack = false;
    UPROPERTY(EditDefaultsOnly, Category="Bow|Locomotion", meta=(ClampMin="1", Units="cm/s")) float TransitionReferenceSpeed = 500.f;
private:
    float PreviousYaw = 0.f;
    float SmoothedLean = 0.f;
    bool bHasPreviousYaw = false;
    bool bHadMovementIntent = false;
};
