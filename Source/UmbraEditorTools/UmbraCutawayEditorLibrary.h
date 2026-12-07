#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraCutawayEditorLibrary.generated.h"
class UMaterial;
class UMaterialExpression;
UCLASS()
class UMBRAEDITORTOOLS_API UUmbraCutawayEditorLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Preserve all vendor attributes; Python cannot safely resize SetMaterialAttributes inputs in UE 5.8. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Camera")
    static bool ConnectSampleOpacityMask(UMaterial* Material, UMaterialExpression* Mask);
};
