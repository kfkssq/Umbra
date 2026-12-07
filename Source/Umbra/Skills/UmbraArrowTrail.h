#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UmbraArrowTrail.generated.h"

struct FUmbraArrowVisual;
class USplineMeshComponent;
class UMaterialInstanceDynamic;

/** Local cosmetic path history. Never collides, applies damage or replicates. */
UCLASS()
class UMBRA_API AUmbraArrowTrail : public AActor
{
    GENERATED_BODY()
public:
    AUmbraArrowTrail();
    void Initialize(AActor* Arrow, const FUmbraArrowVisual& Visual);
    void Finish(const FVector& End);
    virtual void Tick(float DeltaSeconds) override;
private:
    void Append(const FVector& Position);
    struct FSample { FVector Position; float Time; };
    TArray<FSample> Samples;
    TWeakObjectPtr<AActor> Target;
    UPROPERTY() TArray<TObjectPtr<USplineMeshComponent>> Segments;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Materials;
    float Clock = 0.f;
    float Lifetime = .18f;
    float MaxLength = 300.f;
    float Width = 8.f;
};
