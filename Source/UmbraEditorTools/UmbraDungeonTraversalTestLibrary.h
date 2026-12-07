#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraDungeonTraversalTestLibrary.generated.h"
class ACharacter;
class UUmbraSweepDefinition;
class UStaticMeshComponent;
UCLASS()
class UMBRAEDITORTOOLS_API UUmbraDungeonTraversalTestLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable) static FString InspectTraversal(ACharacter* Character, UUmbraSweepDefinition* Leap, UUmbraSweepDefinition* Recovery, FVector Target);
    UFUNCTION(BlueprintCallable) static FString InspectDoorCollision(UStaticMeshComponent* Component);
    UFUNCTION(BlueprintCallable) static FVector ResolveDashTestEnd(ACharacter* Character,FVector Direction,float Distance);
    UFUNCTION(BlueprintCallable) static bool FindTraversalFloor(ACharacter* Character,FVector Probe,FVector& Center);
};
