#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UmbraElementalVisual.generated.h"

class UMaterialInterface;
class UMaterialInstanceDynamic;
class UStaticMesh;
class UStaticMeshComponent;
class USkeletalMeshComponent;
class AUmbraEnemyCharacter;

/** Cosmetic only. GAS owns freezing and Damage owns every explosion victim. */
UCLASS(Blueprintable)
class UMBRA_API AUmbraElementalVisual : public AActor
{
    GENERATED_BODY()
public:
    AUmbraElementalVisual();
    void BeginFreeze(AUmbraEnemyCharacter* Enemy);
    void EndFreeze(bool bImmediate = false);
    void BeginPoisonFire(FVector Center, float Radius);
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UMaterialInterface> FrostMaterial;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UMaterialInterface> CrystalMaterial;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UMaterialInterface> MistMaterial;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UMaterialInterface> BurstMaterial;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UMaterialInterface> RingMaterial;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UStaticMesh> CrystalMesh;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UStaticMesh> CardMesh;
    /** Seconds; never changes GAS duration. */
    UPROPERTY(EditDefaultsOnly, Category="Presentation", meta=(ClampMin="0.01")) float FreezeInTime = .18f;
    UPROPERTY(EditDefaultsOnly, Category="Presentation", meta=(ClampMin="0.01")) float ThawTime = .32f;
    UPROPERTY(EditDefaultsOnly, Category="Presentation", meta=(ClampMin="0.1")) float BurstDuration = .65f;
    /** Maximum crystal length in cm, normalized to the imported mesh bounds. */
    UPROPERTY(EditDefaultsOnly, Category="Presentation", meta=(ClampMin="1")) float CrystalLength = 22.f;
private:
    UStaticMeshComponent* MakeMesh(UStaticMesh* Mesh, UMaterialInterface* Material);
    UPROPERTY(Transient) TArray<TObjectPtr<USkeletalMeshComponent>> Shells;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Crystals;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> Cards;
    UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> CardMaterials;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> FrostMID;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CrystalMID;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Ring;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> RingMID;
    TWeakObjectPtr<AUmbraEnemyCharacter> FrozenEnemy;
    TArray<FVector> CrystalScales;
    float Age = 0.f, FrostAmount = 0.f, EffectRadius = 0.f, FootZ = 0.f;
    bool bThawing = false, bBurst = false;
};
