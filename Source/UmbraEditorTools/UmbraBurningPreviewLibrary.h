#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraBurningPreviewLibrary.generated.h"

/** Editor-only, isolated FireBurn review assets. Never changes enemy defaults. */
UCLASS()
class UUmbraBurningPreviewLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Three frozen points on the actual UMG trajectory; one screenshot, no repeated capture. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Preview")
    static TArray<class UUserWidget*> ReviewStatusNumbers(class APlayerController* Controller,
        TSubclassOf<class UUmbraDamageNumber> NumberClass, FVector Position);
    UFUNCTION(BlueprintCallable, Category="Umbra|Preview")
    static FString BuildFireBurn(class UMaterialInterface* Material);
    UFUNCTION(BlueprintCallable, Category="Umbra|Preview")
    static FString ReviewPerfectFire(class UNiagaraSystem* System, bool bTune);
};
