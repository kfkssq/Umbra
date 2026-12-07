#include "AI/UmbraEnemySpawner.h"
#include "Characters/UmbraARPGEnemyCharacter.h"
#include "Characters/UmbraEnemyDefinition.h"
#include "NavigationSystem.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "Umbra.h"
AUmbraEnemySpawner::AUmbraEnemySpawner(){SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));}
void AUmbraEnemySpawner::BeginPlay(){Super::BeginPlay();if(HasAuthority() && bSpawnOnBeginPlay)GetWorldTimerManager().SetTimer(RetryTimer,this,&ThisClass::TrySpawn,.5f,true);}
void AUmbraEnemySpawner::TrySpawn()
{
    SpawnEncounter();if(bSpawned || ++Attempts>=20)GetWorldTimerManager().ClearTimer(RetryTimer);
}
int32 AUmbraEnemySpawner::SpawnEncounter()
{
    if(!HasAuthority() || bSpawned || !EnemyClass || Definitions.IsEmpty())return SpawnedCount;
    auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());FNavLocation Home;
    if(!Nav || !Nav->ProjectPointToNavigation(GetActorLocation(),Home,FVector(200,200,400)))return 0;
    FRandomStream Random(Seed);TArray<FVector> Positions;
    for(int32 I=0;I<FMath::Clamp(Count,1,64);++I)
    {
        auto* Definition=Definitions[Random.RandRange(0,Definitions.Num()-1)].Get();if(!Definition)continue;
        FNavLocation Location;bool bPlaced=false;
        for(int32 Try=0;Try<24;++Try)
        {
            const float Angle=Random.FRand()*2*PI;const float R=FMath::Sqrt(Random.FRand())*FMath::Max(100.f,Radius);
            const FVector Candidate=Home.Location+FVector(FMath::Cos(Angle)*R,FMath::Sin(Angle)*R,0);
            if(!Nav->ProjectPointToNavigation(Candidate,Location,FVector(80,80,200)))continue;
            bool bClear=true;for(FVector Used:Positions)if(FVector::DistSquared2D(Used,Location.Location)<FMath::Square(110.f)){bClear=false;break;}
            if(bClear){bPlaced=true;break;}
        }
        if(!bPlaced)continue;
        const FTransform Transform(FRotator(0,Random.FRand()*360.f,0),Location.Location+FVector(0,0,95));
        auto* Enemy=GetWorld()->SpawnActorDeferred<AUmbraARPGEnemyCharacter>(EnemyClass,Transform,this,nullptr,ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButDontSpawnIfColliding);
        if(!Enemy)continue;
        Enemy->Definition=Definition;Enemy->AppearanceSeed=Random.RandRange(1,MAX_int32);
        Enemy->FinishSpawning(Transform);Positions.Add(Location.Location);++SpawnedCount;
    }
    bSpawned=true;UE_LOG(LogUmbra,Log,TEXT("[EnemyEncounter] seed=%d requested=%d spawned=%d"),Seed,Count,SpawnedCount);return SpawnedCount;
}
void AUmbraEnemySpawner::EndPlay(EEndPlayReason::Type Reason){GetWorldTimerManager().ClearTimer(RetryTimer);Super::EndPlay(Reason);}
