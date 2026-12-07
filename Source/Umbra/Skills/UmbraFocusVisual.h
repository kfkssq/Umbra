#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Items/UmbraWeaponProfile.h"
#include "UmbraFocusVisual.generated.h"

/** Replicated cosmetic companion; the ASC destroys it when the actual buff is removed. */
UCLASS()
class UMBRA_API AUmbraFocusVisual : public AActor
{
    GENERATED_BODY()
public:
    AUmbraFocusVisual();
    void Initialize(const class UUmbraSweepDefinition* Data, bool bNeutral = false, EUmbraWeaponDamageType School = EUmbraWeaponDamageType::Slashing);
    UFUNCTION(NetMulticast, Unreliable)
    void MulticastFireHit(FVector_NetQuantize Location);
    virtual void Tick(float DeltaSeconds) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Out) const override;
private:
    void CreateVisuals();
    void UpdateTrailFrame();
    void UpdateSourceTransform();
    UPROPERTY(Replicated) TObjectPtr<const class UUmbraSweepDefinition> Definition;
    UPROPERTY(Replicated) bool bNeutralPresentation = false;
    UPROPERTY(Replicated) EUmbraWeaponDamageType AudioSchool = EUmbraWeaponDamageType::Slashing;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UUmbraEnchantmentAudioComponent> EnchantmentAudio;
    UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> NeutralRing;
    UPROPERTY(Replicated) float StartTime = 0.f;
    UPROPERTY(Transient) TArray<TObjectPtr<class UNiagaraComponent>> Flames;
    UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> Burst;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UNiagaraComponent> SwordTrail;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UStaticMeshComponent> SwordGlow;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UChildActorComponent> SourceVisual;
    FVector PreviousLocalTip = FVector::ZeroVector;
    bool bHasPreviousTip = false;
    bool bCreated = false;
    UPROPERTY(VisibleAnywhere) TObjectPtr<class UAudioComponent> FlameAudio;
};
