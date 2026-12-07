#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Skills/UmbraSkillDamage.h"
#include "UmbraSkillProjectile.generated.h"

class UUmbraSweepDefinition;
class UParticleSystemComponent;
class UAudioComponent;
class UNiagaraComponent;

/** Single-hit authoritative swept projectile. Cosmetics cannot apply damage. */
UCLASS()
class UMBRA_API AUmbraSkillProjectile : public AActor
{
    GENERATED_BODY()
public:
    AUmbraSkillProjectile();
    void Initialize(const UUmbraSweepDefinition* InDefinition, FVector InDirection, AActor* InTarget, int32 InLevel, const FUmbraSkillDamageSnapshot& InDamage = {});
    void SetHitGroup(TSharedPtr<FUmbraSkillHitGroup> InGroup) { HitGroup=InGroup; }
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    /** Also used for the owner-to-muzzle clearance sweep, preventing wall bypass. */
    void Impact(const FHitResult& Hit);
private:
    UPROPERTY() FUmbraSkillDamageSnapshot CastDamage;
    UPROPERTY(Replicated) FUmbraSkillBranchSnapshot Branches;
    TSharedPtr<FUmbraSkillHitGroup> HitGroup;
    TSet<TWeakObjectPtr<AActor>> HitTargets;
    bool ApplyContact(AActor* Target);
    UFUNCTION(NetMulticast, Unreliable) void MulticastPierceContact(FVector_NetQuantize Location);
    bool AdvanceTargeted(float Distance);
    FVector LaunchOrigin;
    float Travelled = 0.f;
    UPROPERTY(Replicated) TObjectPtr<const UUmbraSweepDefinition> Definition;
    /** Presentation-only copy of the cast snapshot; never re-read equipment during flight. */
    UPROPERTY(Replicated) EUmbraWeaponDamageType VisualSchool = EUmbraWeaponDamageType::Slashing;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UParticleSystemComponent> Flight;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UAudioComponent> FlightAudio;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UNiagaraComponent> FlightNiagara;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UStaticMeshComponent> FlightMesh;
    UPROPERTY(Transient) TObjectPtr<AActor> FlightVisual;
    UPROPERTY(ReplicatedUsing=OnRep_Impact) bool bImpacted = false;
    UPROPERTY(Replicated) FVector_NetQuantize ImpactLocation;
    UPROPERTY(Replicated) FVector_NetQuantizeNormal ImpactNormal;
    UFUNCTION() void OnRep_Impact();
    TWeakObjectPtr<AActor> HomingTarget;
    FVector Direction = FVector::ForwardVector;
    float Age = 0.f;
    float Speed = 0.f;
    int32 AbilityLevel = 1;
    bool bImpactPresented = false;
};
