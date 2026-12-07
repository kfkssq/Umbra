#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Skills/UmbraSkillDamage.h"
#include "UmbraRockSmashImpact.generated.h"
class UAbilitySystemComponent;
class UUmbraSweepDefinition;
/** Authority-only committed ground impact; survives caster recovery and movement cancellation. */
UCLASS()
class UMBRA_API AUmbraRockSmashImpact : public AActor
{
    GENERATED_BODY()
public:
    AUmbraRockSmashImpact();
    void Initialize(UAbilitySystemComponent* Source, const UUmbraSweepDefinition* Definition, FVector Center, FVector Facing, float Level, const FUmbraSkillDamageSnapshot& InDamage = {});
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    UPROPERTY() FUmbraSkillDamageSnapshot CastDamage;
    void Advance();
    void ApplyPhase(int32 Phase,float Progress=1.f);
    UPROPERTY() TObjectPtr<const UUmbraSweepDefinition> Definition;
    TWeakObjectPtr<UAbilitySystemComponent> Source;
    TSet<TWeakObjectPtr<AActor>> HitActors[3];
    FVector Center, Facing;
    float Level=1;
    double Started=0;
    FTimerHandle Timer;
};
