#include "Animation/UmbraEnemyRecoveryAnimInstance.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyRecoveryProfile.h"

void UUmbraEnemyRecoveryAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);
    auto* Enemy = Cast<AUmbraEnemyCharacter>(TryGetPawnOwner());
    const auto* Control=Enemy ? Enemy->CrowdControl.Get() : nullptr;
    const FVector Velocity=Control ? Control->GetPullVisualVelocity() : FVector::ZeroVector;
    const float Speed=Velocity.Size2D();
    const bool bAuthoredPull=Control && Control->State==EUmbraEnemyControlState::Pulled && Control->GetControlAnimation()!=nullptr;
    bPullMoving=!bAuthoredPull && Enemy && !Enemy->IsDead() && Control && Control->State==EUmbraEnemyControlState::Pulled && Speed>5.f;
    if (bPullMoving)
    {
        const FVector Local=Enemy->GetActorQuat().UnrotateVector(Velocity);
        PullDirection=FMath::RadiansToDegrees(FMath::Atan2(Local.Y,Local.X));
        PullPlayRate=FMath::Clamp(Speed/FMath::Max(1.f,PullStrideReferenceSpeed*Enemy->GetActorScale3D().GetAbsMax())
            *FMath::Max(.01f,PullPlayRateScale),.01f,FMath::Max(.01f,PullMaxPlayRate));
    }
    auto* Next = Enemy && !Enemy->IsDead() && Enemy->CrowdControl ? Enemy->CrowdControl->GetControlAnimation() : nullptr;
    if (Next) ControlBlendTime=.1f;
    else if (bPreviousPullPose) ControlBlendTime=Control && Control->RecoveryProfile ? Control->RecoveryProfile->PullBlendOutTime : .4f;
    if (Enemy && Enemy->IsDead()) ControlBlendTime=0.f;
    bPreviousPullPose=bAuthoredPull;
    bControlPose = Next != nullptr;
    // The outgoing evaluator still contributes during blend-out. Keep its final pose instead
    // of replacing its sequence with null/time zero and blending through a reference pose.
    if (Next)
    {
        ControlAnimation = Next;
        ControlTime = Enemy->CrowdControl->GetControlAnimationTime();
    }
}
