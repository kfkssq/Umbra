#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraAssetOrganizationLibrary.generated.h"

UCLASS()
class UMBRAEDITORTOOLS_API UUmbraAssetOrganizationLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Delete retired dungeon sample packages through the native editor asset path. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static int32 DeleteRetiredDungeonSamples();
    /** Remove the two legacy Paragon Rig packages whose class no longer exists in UE5. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static int32 DeleteObsoleteMinionRigs();
    /** Delete a closed set of unused Minion assets after registry referencer validation. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static int32 DeleteUnusedMinionAssets(const TArray<UObject*>& Assets);
    /** Release the lazy loader's Windows file handle before saving authored skill defaults. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static bool SaveGuardVisualDefaults();
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static int32 DeleteOldVFXRedirectors();
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static bool MoveImportedVFXDirectory(const FString& Name);
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static int32 ResaveImportedVFXReferences(const TArray<FString>& PackagePaths);
    /** Read-only property inspection for a bounded dependency repair plan. No saves. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static TArray<FString> InspectDependencyReferences(const FString& PackagePath, const TArray<FString>& MissingPaths);
    /** Remove only missing, unnamed texture-streaming cache entries; never texture parameters or graph nodes. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static int32 PruneInvalidTextureStreamingEntries(UObject* Asset, const TArray<FString>& MissingPaths);
    /** Bind only the new, unsaved recovery mesh after checking every reference bone. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static bool BindRecoveredMannyPreviewSkeleton(UObject* MeshAsset, UObject* SkeletonAsset);
    /** Caller verifies an empty original reference-pose cache from the recovery snapshot. Does not reconvert pose data. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static bool ClearDependencyRetargetSource(UObject* Asset, const TArray<FString>& ExpectedSourcePackages);
    /** Move only reviewed mannequin dependencies from the retired HallowedDepths pack. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static bool RelocateHallowedMannyDependencies(const TArray<FString>& PackagePaths);
    /** Delete only a closed reviewed set from HallowedDepths or unused Gideon resources. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Asset Maintenance")
    static int32 DeleteRetiredHallowedAndGideonPackages(const TArray<FString>& PackagePaths);
};

