#include "Animation/UmbraBowAnimInstance.h"
#include "Animation/AnimMontage.h"

void UUmbraBowAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);
    const float Speed = FMath::IsFinite(GroundSpeed) ? FMath::Max(0.f, GroundSpeed) : 0.f;
    const float Reference = FMath::IsFinite(SourceRunSpeed) ? FMath::Max(SourceRunSpeed, 1.f) : 775.f;
    const float FullStride = FMath::IsFinite(FullStrideSpeed) ? FMath::Max(FullStrideSpeed, 1.f) : 180.f;
    MovementBlendAlpha = FMath::Clamp(Speed / FullStride, 0.f, 1.f);
    // Below full stride the pose blend reduces foot travel. Compensate its cycle rate
    // so animation foot velocity still follows actual displacement, including braking.
    RunPlayRate = MovementBlendAlpha > UE_SMALL_NUMBER
        ? FMath::Clamp(Speed / (Reference * MovementBlendAlpha), .05f, 3.f) : 0.f;
    BowPose = bMoving ? EUmbraBowPose::BowDownMove : EUmbraBowPose::BowDownIdle;
    if (BasicBowMontage && Montage_IsActive(BasicBowMontage))
    {
        const float Position = Montage_GetPosition(BasicBowMontage);
        BowPose = Montage_GetIsStopped(BasicBowMontage) || Position >= LowerPoseTime
            ? EUmbraBowPose::Lowering : Position < ReleasePoseTime
            ? EUmbraBowPose::Raising : EUmbraBowPose::Releasing;
    }
}
