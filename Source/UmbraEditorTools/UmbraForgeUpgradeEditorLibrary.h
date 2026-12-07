#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraForgeUpgradeEditorLibrary.generated.h"

UCLASS()
class UUmbraForgeUpgradeEditorLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Targeted authoring: expose existing rank text and material icon, preserve all other art/layout. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Forge") static bool Configure();
    UFUNCTION(BlueprintCallable, Category="Umbra|Forge Test") static FGuid GrantFixture(class UUmbraInventoryComponent* Inventory, class UUmbraItemDefinition* Definition, int32 Quantity, int32 Upgrade);
};
