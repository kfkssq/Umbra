#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UmbraPullGroundVisual.generated.h"

/** Local cosmetic mesh decals: never changes source receivers, collision or damage. */
UCLASS()
class UMBRA_API AUmbraPullGroundVisual : public AActor
{
    GENERATED_BODY()
public:
    AUmbraPullGroundVisual();
    void Initialize(const class UUmbraSweepDefinition* Data, AActor* Caster);
    void Stop();
    virtual void Tick(float DeltaSeconds) override;
private:
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Material;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Surfaces;
    TWeakObjectPtr<AActor> Source;
    float Age=0.f;
    float Duration=0.f;
    float Fade=.2f;
    float StopAge=-1.f;
};
