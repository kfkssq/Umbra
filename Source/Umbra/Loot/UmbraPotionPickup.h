#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UmbraPotionPickup.generated.h"

/** Charge refill, deliberately independent of inventory and equipment loot. */
UCLASS()
class UMBRA_API AUmbraPotionPickup : public AActor
{
    GENERATED_BODY()
public:
    AUmbraPotionPickup();
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<class UStaticMeshComponent> Mesh;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<class UStaticMeshComponent> Neck;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<class UPointLightComponent> Glow;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, meta=(ClampMin="30",ClampMax="300",Units="cm")) float PickupRadius=130.f;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, meta=(ClampMin="5",Units="s")) float GroundLifetime=120.f;
    virtual void Tick(float DeltaSeconds) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
protected:
    virtual void BeginPlay() override;
private:
    float Age=0.f;
    float CollectedAge=0.f;
    FVector InitialScale=FVector::OneVector;
    UPROPERTY(Replicated) bool bCollected=false;
};
