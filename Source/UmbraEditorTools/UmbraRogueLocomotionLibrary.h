#pragma once
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraRogueLocomotionLibrary.generated.h"

UCLASS()
class UMBRAEDITORTOOLS_API UUmbraRogueLocomotionLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureGroundTransitionsRepair(class UAnimBlueprint* Blueprint, float StopEntryTime);
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureTravelRunRate(class UAnimBlueprint* Blueprint);
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureTravelStartTiming(class UAnimBlueprint* Blueprint, float ExitSourceTime, float BlendSeconds);
    /** Removes only demo-character event bindings; preserves Epic's complete pose graph and timing. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool PrepareOfficialBaseline(class UAnimBlueprint* Blueprint, class UAnimSequence* IdleOverride = nullptr,
        class UAnimSequence* StartOverride = nullptr, class UAnimSequence* StopOverride = nullptr,
        class UBlendSpace* RunOverride = nullptr);
    /** Only replaces the known idle/run boolean switch; preserves sequences and the attack slot. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureSpeedBlend(class UAnimBlueprint* Blueprint);
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool ConfigureOfficialGraph(class UAnimBlueprint* Blueprint, class UAnimSequence* Idle,
        class UAnimSequence* Start, class UAnimSequence* Stop, class UBlendSpace* Run);
    UFUNCTION(BlueprintCallable, Category="Umbra|Rogue Authoring")
    static bool BakeLocomotionRange(class UAnimSequence* Source, class UAnimSequence* Destination,
        float StartTime, float EndTime, float Duration);
};
