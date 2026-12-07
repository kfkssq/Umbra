#include "AI/UmbraARPGEnemyController.h"
#include "AI/UmbraEnemyAIProfile.h"
#include "Characters/UmbraARPGEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "AbilitySystemComponent.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "NavigationSystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"

AUmbraARPGEnemyController::AUmbraARPGEnemyController(){PrimaryActorTick.bCanEverTick=true;PrimaryActorTick.TickInterval=.1f;}
void AUmbraARPGEnemyController::OnPossess(APawn* InPawn)
{
    Super::OnPossess(InPawn);if(InPawn){Home=ProgressPosition=InPawn->GetActorLocation();LastProgress=GetWorld()->GetTimeSeconds();}
}
bool AUmbraARPGEnemyController::HasSight(const AActor* Other) const
{
    if(!GetPawn() || !Other)return false;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(EnemySight),false,GetPawn());Query.AddIgnoredActor(Other);
    FCollisionObjectQueryParams Objects;Objects.AddObjectTypesToQuery(ECC_WorldStatic);Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    FHitResult Hit;return !GetWorld()->LineTraceSingleByObjectType(Hit,GetPawn()->GetActorLocation(),Other->GetActorLocation(),Objects,Query);
}
APawn* AUmbraARPGEnemyController::FindTarget(float Radius) const
{
    APawn* Best=nullptr;double BestDistance=FMath::Square(Radius);
    for(TActorIterator<AUmbraPlayerCharacter> It(GetWorld());It;++It)
    {
        if(It->IsDead())continue;
        const double D=FVector::DistSquared2D(GetPawn()->GetActorLocation(),It->GetActorLocation());
        if(D<BestDistance && HasSight(*It)){Best=*It;BestDistance=D;}
    }
    return Best;
}
void AUmbraARPGEnemyController::ReturnHome()
{
    Target.Reset();if(auto* E=Cast<AUmbraARPGEnemyCharacter>(GetPawn()))E->SetCombatTarget(nullptr);
    StopMovement();State=EUmbraEnemyAIState::Returning;bReturning=true;NextPath=0;LastProgress=GetWorld()->GetTimeSeconds();StuckAttempts=0;
}
void AUmbraARPGEnemyController::RequestPathMove(FVector Goal,float Acceptance)
{
    auto* E=Cast<AUmbraARPGEnemyCharacter>(GetPawn());const auto* P=E ? E->GetAIProfile() : nullptr;if(!P)return;
    const double Now=GetWorld()->GetTimeSeconds();if(Now<NextPath)return;
    NextPath=Now+FMath::Max(.1f,P->RepathInterval);++RepathCount;
    auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());FNavLocation Point;
    if(Nav && Nav->ProjectPointToNavigation(Goal,Point,FVector(100,100,200)))Goal=Point.Location;
    DesiredGoal=Goal;MoveToLocation(Goal,Acceptance,false,true,true,false,nullptr,true);
}
void AUmbraARPGEnemyController::Tick(float Delta)
{
    Super::Tick(Delta);auto* E=Cast<AUmbraARPGEnemyCharacter>(GetPawn());if(!E || !E->HasAuthority())return;
    const auto* P=E->GetAIProfile();const double Now=GetWorld()->GetTimeSeconds();
    if(E->IsDead()){State=EUmbraEnemyAIState::Dead;StopMovement();return;}
    if(!P || !E->IsAIBehaviorEnabled()){State=EUmbraEnemyAIState::Disabled;StopMovement();Target.Reset();E->SetCombatTarget(nullptr);return;}
    auto* ASC=E->GetAbilitySystemComponent();
    if(E->CrowdControl->IsControlled() || E->GetCharacterMovement()->IsFalling() || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned))
    {State=EUmbraEnemyAIState::Controlled;StopMovement();LastProgress=Now;return;}
    if(ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking))
    {State=EUmbraEnemyAIState::Attacking;StopMovement();LastProgress=Now;return;}
    const FVector Here=E->GetActorLocation();
    if(FVector::DistSquared2D(Here,Home)>FMath::Square(FMath::Max(100.f,P->LeashRadius)) && !bReturning)ReturnHome();
    if(bReturning)
    {
        State=EUmbraEnemyAIState::Returning;
        if(FVector::DistSquared2D(Here,Home)<FMath::Square(90.f))
        {StopMovement();E->Defenses->ResetDefenses();bReturning=false;State=EUmbraEnemyAIState::Idle;AcquireAfter=Now+2.;LastProgress=Now;}
        else
        {
            RequestPathMove(Home,50.f);
            if(FVector::DistSquared2D(Here,ProgressPosition)>400.){ProgressPosition=Here;LastProgress=Now;}
            // Never teleport an unreachable enemy. Back off before another return attempt.
            if(Now-LastProgress>FMath::Max(.5f,P->StuckTimeout)*3){StopMovement();NextPath=Now+2.;LastProgress=Now;}
        }
        return;
    }
    APawn* Victim=Target.Get();
    if(!Victim)
    {
        if(Now<AcquireAfter)return;
        Victim=FindTarget(FMath::Max(100.f,P->DetectionRange));
        if(Victim)
        {
            Target=Victim;E->SetCombatTarget(Victim);LastSeen=Victim->GetActorLocation();LastSeenAt=LastProgress=Now;
            const float Base=(Here-LastSeen).Rotation().Yaw;
            ApproachAngle=Base+((uint32(E->AppearanceSeed)*2654435761u)%1000/999.f*2.f-1.f)*P->ApproachSpreadDegrees;
            NextPath=0;StuckAttempts=0;
        }
        else
        {
            State=EUmbraEnemyAIState::Idle;
            if(P->PatrolRadius>0 && Now>=NextPatrol)
            {
                FNavLocation Point;auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
                if(Nav && Nav->GetRandomReachablePointInRadius(Home,P->PatrolRadius,Point))RequestPathMove(Point.Location,50.f);
                NextPatrol=Now+4.;
            }
            return;
        }
    }
    const auto* Player=Cast<AUmbraPlayerCharacter>(Victim);
    const float Distance=FVector::Dist2D(Here,Victim->GetActorLocation());
    if(!Player || Player->IsDead() || Distance>P->LoseTargetRange){ReturnHome();return;}
    const bool bSight=HasSight(Victim);
    if(bSight){LastSeen=Victim->GetActorLocation();LastSeenAt=Now;}
    else if(Now-LastSeenAt>P->LostSightGrace){ReturnHome();return;}
    const float Range=E->MaximumAttackRange();
    if(bSight && Range>0 && Distance<=Range)
    {
        StopMovement();State=EUmbraEnemyAIState::Attacking;LastProgress=Now;StuckAttempts=0;
        const float Yaw=(Victim->GetActorLocation()-Here).Rotation().Yaw;
        const float Error=FMath::Abs(FMath::FindDeltaAngleDegrees(E->GetActorRotation().Yaw,Yaw));
        E->SetActorRotation(FRotator(0,FMath::FixedTurn(E->GetActorRotation().Yaw,Yaw,P->TurnSpeed*Delta),0));
        if(Error<=P->FacingTolerance && Now>=NextAttack && E->TryAttack(Distance))NextAttack=Now+FMath::Max(.1f,P->AttackInterval);
        return;
    }
    State=EUmbraEnemyAIState::Chasing;
    if(FVector::DistSquared2D(Here,ProgressPosition)>400.){ProgressPosition=Here;LastProgress=Now;StuckAttempts=0;}
    if(Now-LastProgress>FMath::Max(.5f,P->StuckTimeout))
    {
        LastProgress=Now;ApproachAngle+=60.f;NextPath=0;
        if(++StuckAttempts>=3){ReturnHome();return;}
    }
    const float R=FMath::Max(80.f,Range*.65f);
    const FVector Offset=bSight ? FRotator(0,ApproachAngle,0).Vector()*R : FVector::ZeroVector;
    RequestPathMove(LastSeen+Offset,30.f);
}

