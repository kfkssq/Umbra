#include "Interaction/UmbraServiceAnimInstance.h"
#include "Interaction/UmbraServiceActor.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimationPoseData.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"

namespace
{
struct FServiceAnimProxy : FAnimInstanceProxy
{
    explicit FServiceAnimProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}
    UAnimSequence* Idle = nullptr;
    UAnimSequence* Turn = nullptr;
    float IdleTime = 0.f;
    float TurnTime = 0.f;
    float Weight = 0.f;

    virtual void PreUpdate(UAnimInstance* Instance, float DeltaSeconds) override
    {
        FAnimInstanceProxy::PreUpdate(Instance, DeltaSeconds);
        // Read UObject state on the game thread; evaluation uses only this snapshot.
        const auto* Service = Cast<AUmbraServiceActor>(Instance->GetOwningActor());
        Idle = Service ? Service->IdleAnimation.Get() : nullptr;
        Turn = Service ? Service->GetCurrentTurnAnimation() : nullptr;
        const float Progress = Service ? Service->GetTurnProgress() : 1.f;
        IdleTime = Idle ? FMath::Fmod(IdleTime + DeltaSeconds, FMath::Max(.01f, Idle->GetPlayLength())) : 0.f;
        TurnTime = Turn ? Progress * Turn->GetPlayLength() : 0.f;
        // Ease both pose boundaries; keep breathing running through the transition.
        Weight = Turn ? FMath::SmoothStep(0.f, .2f, Progress) * (1.f - FMath::SmoothStep(.8f, 1.f, Progress)) : 0.f;
    }

    virtual bool Evaluate(FPoseContext& Output) override
    {
        Output.ResetToRefPose();
        if (!Idle) return true;
        FAnimationPoseData IdleData(Output);
        Idle->GetAnimationPose(IdleData, FAnimExtractContext(IdleTime, false));
        if (Turn && Weight > KINDA_SMALL_NUMBER)
        {
            FPoseContext TurnPose(Output);
            TurnPose.ResetToRefPose();
            FAnimationPoseData TurnData(TurnPose);
            Turn->GetAnimationPose(TurnData, FAnimExtractContext(TurnTime, false));
            // Actor owns yaw and position. Imported root motion must not turn twice or move the NPC.
            TurnPose.Pose[FCompactPoseBoneIndex(0)] = Output.Pose[FCompactPoseBoneIndex(0)];
            FAnimationRuntime::BlendTwoPosesTogetherInPlace(IdleData, TurnData, 1.f - Weight);
        }
        return true;
    }
};
}

FAnimInstanceProxy* UUmbraServiceAnimInstance::CreateAnimInstanceProxy() { return new FServiceAnimProxy(this); }
void UUmbraServiceAnimInstance::DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) { delete Proxy; }
