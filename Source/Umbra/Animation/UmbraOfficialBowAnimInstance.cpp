#include "Animation/UmbraOfficialBowAnimInstance.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UObject/UnrealType.h"
#include "Animation/AnimNode_StateMachine.h"

float UUmbraOfficialBowAnimInstance::GetBowGroundPlaybackTime()
{
    const FName Name(TEXT("Ground Locomotion"));
    const auto* Machine = GetStateMachineInstanceFromName(Name);
    return Machine ? GetRelevantAnimTime(GetStateMachineIndex(Name), Machine->GetCurrentState()) : 0.f;
}

FName UUmbraOfficialBowAnimInstance::GetBowGroundState() const
{
    const int32 Index=GetStateMachineIndex(TEXT("Ground Locomotion"));
    return Index!=INDEX_NONE ? GetCurrentStateName(Index) : NAME_None;
}

void UUmbraOfficialBowAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);
    // This graph uses a full-stride blendspace; the legacy idle/run pose compensation does not apply.
    RunPlayRate = GroundSpeed > 0.f ? FMath::Clamp(GroundSpeed / FMath::Max(SourceRunSpeed, 1.f), .05f, 3.f) : 0.f;
    const auto* Character = Cast<ACharacter>(TryGetPawnOwner());
    const auto* Movement = Character ? Character->GetCharacterMovement() : nullptr;
    if (!Movement) return;
    const bool bIntent = Movement->GetCurrentAcceleration().SizeSquared2D() > 1.f;
    // A one-shot start/stop must keep playing after actual velocity reaches zero.
    if (bIntent != bHadMovementIntent)
        StartStopPlayRate = FMath::Clamp(Movement->MaxWalkSpeed / FMath::Max(TransitionReferenceSpeed,1.f), .6f, 1.8f);
    bHadMovementIntent = bIntent;
    const float Yaw = Character->GetActorRotation().Yaw;
    const float YawRate = bHasPreviousYaw && DeltaSeconds > SMALL_NUMBER
        ? FMath::FindDeltaAngleDegrees(PreviousYaw,Yaw) / DeltaSeconds : 0.f;
    PreviousYaw = Yaw; bHasPreviousYaw = true;
    // Epic computes Delta(PreviousRotation, CurrentRotation) / DeltaTime / 12, then FInterpTo(6).
    const float LeanTarget = bUseOfficialBaselineInputs ? -YawRate / 12.f
        : (GroundSpeed > 50.f ? FMath::Clamp(YawRate/7.f,-45.f,45.f) : 0.f);
    SmoothedLean = FMath::FInterpTo(SmoothedLean, LeanTarget, DeltaSeconds, bUseOfficialBaselineInputs ? 6.f : 8.f);
    const bool bBasic = BasicBowMontage && Montage_IsActive(BasicBowMontage);
    bLayerBowAttack = bBasic || bIntent;
    // Keep Epic's graph-owned variable names, avoiding duplicate reflected members on reparenting.
    const auto SetFloat=[this](FName Name,float Value)
    {
        if (auto* P=FindFProperty<FFloatProperty>(GetClass(),Name)) P->SetPropertyValue_InContainer(this,Value);
        else if (auto* D=FindFProperty<FDoubleProperty>(GetClass(),Name)) D->SetPropertyValue_InContainer(this,double(Value));
    };
    const auto SetBool=[this](FName Name,bool Value)
    { if (auto* P=FindFProperty<FBoolProperty>(GetClass(),Name)) P->SetPropertyValue_InContainer(this,Value); };
    SetFloat(TEXT("Speed"),GroundSpeed); SetFloat(TEXT("YawDelta"),SmoothedLean);
    SetFloat(TEXT("Pitch"),0.f); SetFloat(TEXT("Yaw"),0.f);
    SetBool(TEXT("IsAccelerating"),bIntent); SetBool(TEXT("IsInAir"),Movement->IsFalling());
    SetBool(TEXT("FullBody"),GetCurrentActiveMontage() && !bBasic);
}
