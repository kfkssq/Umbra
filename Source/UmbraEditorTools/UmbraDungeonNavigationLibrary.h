#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraDungeonNavigationLibrary.generated.h"

UCLASS()
class UMBRAEDITORTOOLS_API UUmbraDungeonNavigationLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Explicit authoring only; restricted to the user-requested dungeon main map. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Dungeon") static bool ConfigureDungeonNavigation(UObject* WorldContext, const TArray<FBox>& Regions);
};
