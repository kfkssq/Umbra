#pragma once
#include "CoreMinimal.h"
#include "AIController.h"
#include "UmbraARPGEnemyController.generated.h"
class AUmbraARPGEnemyCharacter;
class UUmbraEnemyAIProfile;
UENUM(BlueprintType)
enum class EUmbraEnemyAIState : uint8 { Idle, Chasing, Attacking, Controlled, Returning, Dead, Disabled };

/** 10 Hz decisions, bounded repaths and no global attack queue: several enemies may attack together. */
UCLASS()
class UMBRA_API AUmbraARPGEnemyController : public AAIController
{
    GENERATED_BODY()
public:
    AUmbraARPGEnemyController();
    virtual void Tick(float DeltaSeconds) override;
    UPROPERTY(BlueprintReadOnly,Category="AI") EUmbraEnemyAIState State=EUmbraEnemyAIState::Idle;
    UPROPERTY(BlueprintReadOnly,Category="AI") FVector DesiredGoal;
    UPROPERTY(BlueprintReadOnly,Category="AI") int32 RepathCount=0;
protected:
    virtual void OnPossess(APawn* InPawn) override;
private:
    bool HasSight(const AActor* Target) const;
    APawn* FindTarget(float Radius) const;
    void ReturnHome();
    void RequestPathMove(FVector Goal,float Acceptance);
    TWeakObjectPtr<APawn> Target;
    FVector Home,LastSeen,ProgressPosition;
    double NextAttack=0,NextPath=0,LastSeenAt=0,LastProgress=0,AcquireAfter=0,NextPatrol=0;
    float ApproachAngle=0;
    int32 StuckAttempts=0;
    bool bReturning=false;
};

