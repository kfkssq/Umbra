#include "Skills/UmbraTraversal.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"

namespace
{
    FCollisionQueryParams SkillQuery(ACharacter* C)
    {
        FCollisionQueryParams Q(SCENE_QUERY_STAT(UmbraTraversal),false,C);
        // Match leap/recovery's existing pawn-ignore policy, never ignore world roofs or walls.
        for(TActorIterator<APawn> It(C->GetWorld());It;++It) Q.AddIgnoredActor(*It);
        return Q;
    }
}

bool UmbraTraversal::ResolveLeapArc(ACharacter* C,const UUmbraSweepDefinition* D,const FVector& End,float& Scale)
{
    Scale=1.f;
    if (!C || !D) return false;
    const FVector Start=C->GetActorLocation();
    const float Distance=FVector::Dist2D(Start,End);
    const FRotator Facing=(End-Start).GetSafeNormal2D().Rotation();
    const auto* Capsule=C->GetCapsuleComponent();
    const auto Shape=FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(),Capsule->GetScaledCapsuleHalfHeight());
    const auto Q=SkillQuery(C);
    // Keep outdoor tuning unchanged; search shorter vertical arcs only when the authored arc is obstructed.
    for(const float Candidate : {1.f,.75f,.5f,.25f,.1f})
    {
        FVector Previous=Start; bool Clear=true;
        for(int32 I=1;I<=48;++I)
        {
            const float T=float(I)/48.f;
            FVector Offset=D->GetTargetLeapOffset(T,Distance); Offset.Z*=Candidate;
            const FVector Next=FMath::Lerp(Start,End,T)+Facing.RotateVector(Offset);
            FHitResult Hit;
            if(C->GetWorld()->SweepSingleByChannel(Hit,Previous,Next,FQuat::Identity,Capsule->GetCollisionObjectType(),Shape,Q))
            { Clear=false; break; }
            Previous=Next;
        }
        if(Clear) { Scale=Candidate; return true; }
    }
    return false;
}

bool UmbraTraversal::ResolveVerticalClearance(ACharacter* C,const FVector& Base,float Desired,float& Height)
{
    Height=0.f;
    if(!C || Desired<0.f) return false;
    const auto* Capsule=C->GetCapsuleComponent();
    const auto Shape=FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(),Capsule->GetScaledCapsuleHalfHeight());
    auto Q=SkillQuery(C);FHitResult Hit;
    if(C->GetWorld()->OverlapBlockingTestByChannel(Base,FQuat::Identity,Capsule->GetCollisionObjectType(),Shape,Q)) return false;
    Height=Desired;
    if(C->GetWorld()->SweepSingleByChannel(Hit,Base,Base+FVector(0,0,Desired),FQuat::Identity,Capsule->GetCollisionObjectType(),Shape,Q))
        Height=Hit.bStartPenetrating ? 0.f : FMath::Max(0.f,Hit.Distance-4.f);
    // A genuinely cramped space remains invalid; do not teleport into the roof to make the cast succeed.
    return Height>=24.f;
}

FVector UmbraTraversal::ResolveDashEnd(ACharacter* C,const FVector& Direction,float Distance)
{
    const FVector Start=C->GetActorLocation();
    const auto* Capsule=C->GetCapsuleComponent();auto* Move=C->GetCharacterMovement();
    const float Half=Capsule->GetScaledCapsuleHalfHeight();
    const float Step=FMath::Max(0.f,Move->MaxStepHeight);
    const auto Shape=FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(),Half);
    FCollisionQueryParams Q(SCENE_QUERY_STAT(UmbraDashGround),false,C);
    FVector Last=Start;
    const int32 Steps=FMath::Max(1,FMath::CeilToInt(Distance/25.f));
    for(int32 I=1;I<=Steps;++I)
    {
        FVector P=Start+Direction*(Distance*float(I)/Steps);
        const float Feet=Last.Z-Half;FHitResult Floor;
        if(!C->GetWorld()->LineTraceSingleByChannel(Floor,FVector(P.X,P.Y,Feet+Step+4.f),FVector(P.X,P.Y,Feet-45.f),ECC_Pawn,Q)
            || Floor.bStartPenetrating || !Move->IsWalkable(Floor)) break;
        const float Rise=Floor.ImpactPoint.Z-Feet;
        if(Rise>Step || (Rise>2.f && Floor.GetComponent() && !Floor.GetComponent()->CanCharacterStepUp(C))) break;
        P.Z=Floor.ImpactPoint.Z+Half+2.5f;
        FHitResult Hit;
        if(C->GetWorld()->SweepSingleByChannel(Hit,Last,P,FQuat::Identity,ECC_Pawn,Shape,Q))
        {
            if(Hit.bStartPenetrating || !Move->CanStepUp(Hit)) break;
            const FVector Up=Last+FVector(0,0,Step);
            const FVector Across(P.X,P.Y,Up.Z);
            // Preview the same up/forward/down clearance that CharacterMovement needs to step over a sill.
            if(C->GetWorld()->SweepSingleByChannel(Hit,Last,Up,FQuat::Identity,ECC_Pawn,Shape,Q)
                || C->GetWorld()->SweepSingleByChannel(Hit,Up,Across,FQuat::Identity,ECC_Pawn,Shape,Q)) break;
            // At a sill the capsule's front touches the top before its center ray reaches it.
            // Find the capsule's supported position instead of rejecting that overlap outright.
            if(!C->GetWorld()->SweepSingleByChannel(Hit,Across,P-FVector(0,0,Step),FQuat::Identity,ECC_Pawn,Shape,Q)
                || Hit.bStartPenetrating || !Move->IsWalkable(Hit)
                || Hit.Location.Z-Last.Z>Step || !Move->CanStepUp(Hit)) break;
            P=Hit.Location+FVector(0,0,2.5f);
        }
        if(C->GetWorld()->OverlapBlockingTestByChannel(P,FQuat::Identity,ECC_Pawn,Shape,Q)) break;
        Last=P;
    }
    return Last;
}
