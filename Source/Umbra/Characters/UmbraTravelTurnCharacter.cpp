#include "Characters/UmbraTravelTurnCharacter.h"
#include "AbilitySystemComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameplayTags/UmbraGameplayTags.h"

void AUmbraTravelTurnCharacter::BeginPlay()
{
    Super::BeginPlay();
    if (bEnableTravelTurn && GetNetMode() == NM_Standalone)
    {
        // Only this opt-in subclass changes tick order. Input must be inspected before
        // CharacterMovement consumes it; ability input runs first in Super::Tick.
        UCharacterMovementComponent* Movement = GetCharacterMovement();
        PrimaryActorTick.RemovePrerequisite(Movement, Movement->PrimaryComponentTick);
        Movement->AddTickPrerequisiteActor(this);
    }
}

float AUmbraTravelTurnCharacter::FindTurnSourceTime(float RemainingAngle) const
{
    if (!TravelTurnSequence) return 0.f;
    // These four authored curves are monotonic negative remaining angles. Sprint
    // Pivot's displacement curve is deliberately not accepted as a turn source.
    const float Target = -FMath::Abs(RemainingAngle);
    float Low = 0.f, High = TravelTurnSequence->GetPlayLength();
    for (int32 I = 0; I < 18; ++I)
    {
        const float Mid = (Low + High) * .5f;
        const float Value = TravelTurnSequence->EvaluateCurveData(TEXT("DistanceCurve"), FAnimExtractContext(Mid));
        if (Value < Target) Low = Mid; else High = Mid;
    }
    return High;
}

bool AUmbraTravelTurnCharacter::BeginTravelTurn(float DeltaYaw)
{
    UAnimInstance* Anim = GetMesh()->GetAnimInstance();
    TravelTurnSequence = FMath::Abs(DeltaYaw) <= 90.f
        ? (DeltaYaw < 0.f ? TurnLeft90 : TurnRight90)
        : (DeltaYaw < 0.f ? TurnLeft180 : TurnRight180);
    if (!Anim || !TravelTurnSequence) return false;
    const float Initial = TravelTurnSequence->EvaluateCurveData(TEXT("DistanceCurve"), FAnimExtractContext(0.));
    const float ExpectedAngle = FMath::Abs(DeltaYaw) <= 90.f ? 90.f : 180.f;
    const float Final = TravelTurnSequence->EvaluateCurveData(TEXT("DistanceCurve"), FAnimExtractContext(TravelTurnSequence->GetPlayLength()));
    if (!FMath::IsFinite(Initial) || !FMath::IsFinite(Final)
        || !FMath::IsNearlyEqual(Initial, -ExpectedAngle, .1f) || !FMath::IsNearlyZero(Final, .1f)) return false;
    TravelTurnSourceTime = FindTurnSourceTime(DeltaYaw);
    // In the preserved official graph, no acceleration selects the full slot pose.
    // UpperBody's name alone is not being used as evidence of skeletal layering.
    TravelTurnMontage = Anim->PlaySlotAnimationAsDynamicMontage(TravelTurnSequence,
        TEXT("UpperBody"), .08f, .08f, 1.f, 1, -1.f, TravelTurnSourceTime);
    if (!TravelTurnMontage) return false;
    Anim->Montage_SetPlayRate(TravelTurnMontage, 0.f);
    bTravelTurning = true;
    return true;
}

void AUmbraTravelTurnCharacter::CancelTravelTurn()
{
    if (UAnimInstance* Anim = GetMesh()->GetAnimInstance(); Anim && TravelTurnMontage)
        Anim->Montage_Stop(.08f, TravelTurnMontage);
    TravelTurnMontage = nullptr;
    TravelTurnSequence = nullptr;
    bTravelTurning = false;
    TravelTurnRemainingYaw = 0.f;
    // Never retain/reinject movement input or restore facing flags owned by combat.
}

void AUmbraTravelTurnCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!bEnableTravelTurn || GetNetMode() != NM_Standalone || !IsLocallyControlled()
        || !FMath::IsFinite(TravelTurnYawRate) || TravelTurnYawRate <= 0.f)
    {
        if (bTravelTurning) CancelTravelTurn();
        return;
    }
    if (TurnInputController.Get() != GetController())
    {
        if (TurnInputController.IsValid()) RemoveTickPrerequisiteActor(TurnInputController.Get());
        TurnInputController = GetController();
        if (GetController()) AddTickPrerequisiteActor(GetController());
    }
    UCharacterMovementComponent* Movement = GetCharacterMovement();
    UAnimInstance* Anim = GetMesh()->GetAnimInstance();
    const UAbilitySystemComponent* ASC = GetAbilitySystemComponent();
    const bool bBlocked = IsDead() || !Movement->IsMovingOnGround() || !Anim || !ASC
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_MobileCasting)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_GuardCasting)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_FocusCasting)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_SwordStorm)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_HitReact)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead);
    const FVector Input = GetPendingMovementInputVector().GetSafeNormal2D();
    if (bBlocked || Input.IsNearlyZero())
    {
        if (bTravelTurning) CancelTravelTurn();
        return;
    }
    if (bTravelTurning && (!Anim->Montage_IsActive(TravelTurnMontage)
        || Anim->GetCurrentActiveMontage() != TravelTurnMontage))
    {
        CancelTravelTurn();
        return;
    }
    const float TargetYaw = Input.Rotation().Yaw;
    float DeltaYaw = FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw, TargetYaw);
    if (bTravelTurning && FMath::Abs(FMath::FindDeltaAngleDegrees(LastTurnTargetYaw, TargetYaw)) > 35.f)
    {
        // Replace only our own presentation using this frame's intent. Never let
        // the old heading continue rotating during the outgoing montage blend.
        CancelTravelTurn();
        if (FMath::Abs(DeltaYaw) < TurnEntryAngle) return;
        if (!BeginTravelTurn(DeltaYaw)) return;
    }
    if (!bTravelTurning)
    {
        if (GetVelocity().Size2D() > TurnEntryMaxSpeed || FMath::Abs(DeltaYaw) < TurnEntryAngle
            || Anim->IsAnyMontagePlaying() || !BeginTravelTurn(DeltaYaw)) return;
    }
    LastTurnTargetYaw = TargetYaw;
    TravelTurnRemainingYaw = DeltaYaw;
    if (FMath::Abs(DeltaYaw) <= 5.f)
    {
        CancelTravelTurn();
        return;
    }
    ConsumeMovementInputVector();
    const float Step = FMath::Max(0.f, TravelTurnYawRate) * FMath::Clamp(DeltaSeconds, 0.f, .1f);
    const float NewYaw = FMath::FixedTurn(GetActorRotation().Yaw, TargetYaw, Step);
    SetActorRotation(FRotator(0.f, NewYaw, 0.f));
    TravelTurnRemainingYaw = FMath::FindDeltaAngleDegrees(NewYaw, TargetYaw);
    TravelTurnSourceTime = FindTurnSourceTime(TravelTurnRemainingYaw);
    Anim->Montage_SetPosition(TravelTurnMontage, TravelTurnSourceTime);
}
