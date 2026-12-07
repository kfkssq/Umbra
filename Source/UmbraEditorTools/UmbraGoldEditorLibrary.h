#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraGoldEditorLibrary.generated.h"

UCLASS()
class UMBRAEDITORTOOLS_API UUmbraGoldEditorLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Export a lit model capture with inverse-opacity converted into ordinary PNG alpha. */
	UFUNCTION(BlueprintCallable, Category="Umbra|Gold") static bool ExportIcon(class UTextureRenderTarget2D* Color, class UTextureRenderTarget2D* Mask, const FString& Filename);
};
