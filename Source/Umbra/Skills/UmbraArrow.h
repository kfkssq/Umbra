#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "UmbraArrow.generated.h"

class UUmbraSweepDefinition;
class UAbilitySystemComponent;

/** Physical arrows and committed rain own their lifetime independently of the casting montage. */
UCLASS()
class UMBRA_API AUmbraArrow : public AActor
{
    GENERATED_BODY()
public:
    AUmbraArrow();
    static AUmbraArrow* Launch(ACharacter* C, const UUmbraSweepDefinition* D, const FVector& Aim,
        const FUmbraDamageRequest& Damage, float ResourceRecovery = 0.f, int32 VolleyIndex = 0);
    static AUmbraArrow* Rain(ACharacter* C, const UUmbraSweepDefinition* D, const FVector& Ground,
        const FUmbraDamageRequest& Damage);
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
private:
    struct FUmbraArrowVisual ResolveVisual() const;
    void SpawnSecondary(const FVector& Start,const FVector& Facing);
    void BranchAfterContact(const FVector& Location);
    void HitTarget(AActor* Target);
    void ResolveRain();
    void Retire();
    UFUNCTION(NetMulticast, Unreliable) void PresentImpact(FVector_NetQuantize Location);
    UPROPERTY(Replicated) TObjectPtr<const UUmbraSweepDefinition> Definition;
    UPROPERTY(Replicated) bool bRain = false;
    /** Replicated cast snapshot; never read current equipment after release. */
    UPROPERTY(Replicated) EUmbraWeaponDamageType VisualSchool = EUmbraWeaponDamageType::Slashing;
    UPROPERTY(Replicated) FUmbraSkillBranchSnapshot Branches;
    UPROPERTY(Replicated) bool bSecondary = false;
    TSharedPtr<FUmbraSkillHitGroup> HitGroup;
    float RangeBudget = 0.f;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UStaticMeshComponent> Mesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UParticleSystemComponent> Effect;
    UPROPERTY() TObjectPtr<UAbilitySystemComponent> Source;
    UPROPERTY() TObjectPtr<class AUmbraArrowTrail> PathTrail;
    FUmbraDamageRequest Request{EUmbraDamageSource::Skill};
    TSet<TWeakObjectPtr<AActor>> Victims;
    FVector Direction;
    FVector CurveOffset = FVector::ZeroVector;
    float Travelled = 0.f;
    float Age = 0.f;
    float Recovery = 0.f;
    bool bResolved = false;
};
