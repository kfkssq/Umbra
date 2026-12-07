#pragma once
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraSparrowBaselineLibrary.generated.h"

UCLASS()
class UMBRAEDITORTOOLS_API UUmbraSparrowBaselineLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    // Isolated candidates only: retain the official update chain, then cache project pace for Run.
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureTravelPace(class UAnimBlueprint* Blueprint, float ReferenceSpeed);

    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureTravelStopWindow(class UAnimBlueprint* Blueprint, float Entry, float ExitTime);

    // Single pose-source replacement on an isolated travel candidate; never touches EventGraph.
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ReplaceTravelPose(class UAnimBlueprint* Blueprint, FName State, class UAnimationAsset* Animation);

    // Read-only PIE observation; does not require a different AnimInstance parent.
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static FString ReadGroundPlayback(class UAnimInstance* Instance);

    // Engine debug traversal: reports actual absolute pose-flow weights, not just active state names.
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static FString ReadMobilePoseFlow(class UAnimInstance* Instance);

    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureMobileStopExit(class UAnimBlueprint* Blueprint);

    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureGroundExit(class UAnimBlueprint* Blueprint, FName State, float SourceExitTime, float BlendSeconds);

    // Review copy only. Keeps every node and the complete official locomotion graph.
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool DisconnectSparrowDemoEvents(class UAnimBlueprint* Blueprint);
};
