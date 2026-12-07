#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Skills/UmbraSkillDamage.h"
#include "UmbraRecoveryLava.generated.h"
class UUmbraSweepDefinition;
class UAbilitySystemComponent;
class AUmbraEnemyCharacter;
/** Committed ground area: authoritative control/typed fire ticks; no targeting presentation after landing. */
UCLASS()
class UMBRA_API AUmbraRecoveryLava : public AActor
{
    GENERATED_BODY()
public:
    AUmbraRecoveryLava();
    void Initialize(UAbilitySystemComponent* Source,const UUmbraSweepDefinition* Data,FVector Center,float Level,const FUmbraSkillDamageSnapshot& InDamage);
    static TArray<AUmbraEnemyCharacter*> GatherEnemies(UWorld* World,AActor* Caster,FVector Center,float Radius,float Height);
    virtual void EndPlay(EEndPlayReason::Type Reason) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Props) const override;
private:
    void Advance();
    void Burn(float Seconds);
    void Erupt();
    UPROPERTY(Replicated) TObjectPtr<const UUmbraSweepDefinition> Definition;
    TWeakObjectPtr<UAbilitySystemComponent> Source;
    UPROPERTY() FUmbraSkillDamageSnapshot AudioSnapshot;
    bool bFireSchool=false;
    double Started=0;
    float Level=1,NextBurn=0;
    bool bErupted=false;
    FTimerHandle Timer;
};
