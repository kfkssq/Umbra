#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraArrowVisualAuthoring.generated.h"

/** Access only project copies when changing a renderer's material. */
UCLASS()
class UUmbraArrowVisualAuthoring : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable) static TArray<UObject*> GetRenderers(class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable) static TArray<class UMaterialInterface*> GetMaterials(class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable) static bool RemapMaterials(class UNiagaraSystem* System, const TMap<class UMaterialInterface*,class UMaterialInterface*>& Replacements);
};
