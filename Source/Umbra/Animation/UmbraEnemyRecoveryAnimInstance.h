#pragma once
#include "Animation/UmbraLocomotionAnimInstance.h"
#include "UmbraEnemyRecoveryAnimInstance.generated.h"
class UAnimSequence;

/** Read-only presentation of the authoritative control phase; graph remains editable in ABP. */
UCLASS(Blueprintable)
class UMBRA_API UUmbraEnemyRecoveryAnimInstance : public UUmbraLocomotionAnimInstance
{
    GENERATED_BODY()
public:
    virtual void NativeUpdateAnimation(float DeltaSeconds) override;
    UPROPERTY(BlueprintReadOnly, Category="Recovery") TObjectPtr<UAnimSequence> ControlAnimation;
    UPROPERTY(BlueprintReadOnly, Category="Recovery") float ControlTime = 0.f;
    UPROPERTY(BlueprintReadOnly, Category="Recovery") bool bControlPose = false;
    UPROPERTY(BlueprintReadOnly, Category="Recovery") float ControlBlendTime=.1f;
    /** Consumed only by the review graph until the directional gait is approved. */
    UPROPERTY(BlueprintReadOnly, Category="Recovery|Pull") bool bPullMoving=false;
    UPROPERTY(BlueprintReadOnly, Category="Recovery|Pull") float PullDirection=0.f;
    UPROPERTY(BlueprintReadOnly, Category="Recovery|Pull") float PullPlayRate=0.f;
    UPROPERTY(EditDefaultsOnly, Category="Recovery|Pull", meta=(ClampMin="1",Units="cm/s")) float PullStrideReferenceSpeed=200.f;
    /** Presentation only: intentionally allow dragging without changing authoritative movement. */
    UPROPERTY(EditDefaultsOnly, Category="Recovery|Pull", meta=(ClampMin="0.01")) float PullPlayRateScale=1.f;
    UPROPERTY(EditDefaultsOnly, Category="Recovery|Pull", meta=(ClampMin="0.01")) float PullMaxPlayRate=3.f;
private:
    bool bPreviousPullPose=false;
};
