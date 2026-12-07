#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UmbraSurvivalVisual.generated.h"

/** Short, local-only billboards. Blueprint defaults select dust or recovery motes. */
UCLASS()
class UMBRA_API AUmbraSurvivalVisual : public AActor
{
    GENERATED_BODY()
public:
    AUmbraSurvivalVisual();
    UPROPERTY(EditDefaultsOnly, Category="Visual") TObjectPtr<class UMaterialInterface> Material;
    UPROPERTY(EditDefaultsOnly, Category="Visual") FLinearColor Tint=FLinearColor(.23f,.20f,.16f,1);
    UPROPERTY(EditDefaultsOnly, Category="Visual", meta=(ClampMin="1",ClampMax="12")) int32 Count=5;
    UPROPERTY(EditDefaultsOnly, Category="Visual", meta=(ClampMin="0.1",ClampMax="2")) float Duration=.36f;
    UPROPERTY(EditDefaultsOnly, Category="Visual") float Size=12.f;
    UPROPERTY(EditDefaultsOnly, Category="Visual") float Spread=18.f;
    UPROPERTY(EditDefaultsOnly, Category="Visual") float Rise=16.f;
    UPROPERTY(EditDefaultsOnly, Category="Visual") float Opacity=.3f;
    UPROPERTY(EditDefaultsOnly, Category="Visual") bool bExpand=true;
    virtual void Tick(float DeltaSeconds) override;
protected:
    virtual void BeginPlay() override;
private:
    UPROPERTY(Transient) TArray<TObjectPtr<class UMaterialBillboardComponent>> Puffs;
    UPROPERTY(Transient) TArray<TObjectPtr<class UMaterialInstanceDynamic>> Materials;
    TArray<FVector> Offsets;
    float Age=0.f;
};
