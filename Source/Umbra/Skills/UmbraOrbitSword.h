#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Skills/UmbraSkillDamage.h"
#include "UmbraOrbitSword.generated.h"
class UUmbraSweepDefinition;
UCLASS()
class UMBRA_API AUmbraOrbitSword : public AActor
{
    GENERATED_BODY()
public:
    AUmbraOrbitSword();
    void Retire();
    bool Matches(const UUmbraSweepDefinition* Data) const { return !bRetiring && Definition == Data; }
    /** Reads the same cast-time duration and server clock used by retirement. */
    bool ReadEffectTime(float& Remaining,float& Duration) const;
    void Initialize(const UUmbraSweepDefinition* InDefinition, const FUmbraSkillDamageSnapshot& InDamage = {}, int32 InIndex = 0, TSharedPtr<FUmbraSkillHitGroup> InGroup = nullptr);
    virtual void Tick(float DeltaSeconds) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
private:
    UPROPERTY() FUmbraSkillDamageSnapshot CastDamage;
    UPROPERTY(ReplicatedUsing=OnRepDefinition) FUmbraSkillBranchSnapshot Branches;
    UPROPERTY(ReplicatedUsing=OnRepDefinition) int32 SwordIndex = 0;
    TSharedPtr<FUmbraSkillHitGroup> HitGroup;
    float RotationPeriod() const;
    float EffectiveDuration() const;
    // Replicate the cast-time presentation decision, never re-read equipment on clients.
    UPROPERTY(ReplicatedUsing=OnRepDefinition) EUmbraWeaponDamageType VisualSchool = EUmbraWeaponDamageType::Slashing;
    bool IsFireEnchanted() const { return VisualSchool == EUmbraWeaponDamageType::Fire; }
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UStaticMeshComponent> Blade;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UChildActorComponent> SourceVisual;
    FRotator OrbitRotation(float Time) const;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UParticleSystemComponent> Trail;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UNiagaraComponent> ElementalTrail;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UNiagaraComponent> SwordAura;
    UPROPERTY(ReplicatedUsing=OnRepRetiring) bool bRetiring = false;
    UFUNCTION() void OnRepRetiring();
    UPROPERTY(ReplicatedUsing=OnRepDefinition) TObjectPtr<const UUmbraSweepDefinition> Definition;
    UPROPERTY(Replicated) float StartTime = 0.f;
    UFUNCTION() void OnRepDefinition();
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UAudioComponent> OrbitAudio;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UAudioComponent> FlameAudio;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UUmbraEnchantmentAudioComponent> EnchantmentAudio;
    int32 LastAudioRevolution = -1;
    float Age = 0.f;
    FVector PreviousCenter;
    TMap<TWeakObjectPtr<AActor>, float> LastHit;
    TMap<TWeakObjectPtr<AActor>, int32> HitCounts;
    FVector OrbitPoint(const FVector& Center, float Time) const;
    void UpdateTrailFrame();
    TSet<TWeakObjectPtr<AActor>> Touching;
    void SweepBlade(const FVector& From, const FVector& To, float FromTime, float ToTime);
};

