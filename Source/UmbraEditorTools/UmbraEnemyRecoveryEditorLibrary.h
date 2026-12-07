#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraEnemyRecoveryEditorLibrary.generated.h"
class UAnimSequence;
class UAnimBlueprint;
class UAnimMontage;
class UBlendSpace;
class AActor;
class UStaticMesh;

UCLASS()
class UMBRAEDITORTOOLS_API UUmbraEnemyRecoveryEditorLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Project-only club derivative: preserve grip geometry and shorten the distal shaft/head. */
    UFUNCTION(BlueprintCallable) static UStaticMesh* CreateTrollReviewClub(UStaticMesh* Source, const FString& Path, float GripEnd=5.f, float DistalLengthScale=.4f);
    /** Align prototype nav data to its existing project agent and rebuild; no geometry/volume changes. */
    UFUNCTION(BlueprintCallable) static bool RebuildBossTestNavigation(UObject* WorldContext);
    UFUNCTION(BlueprintCallable) static bool ConfigurePullControlBlend(UAnimBlueprint* Blueprint);
    UFUNCTION(BlueprintCallable) static UBlendSpace* CreatePullReviewBlendSpace(const TArray<UAnimSequence*>& Directions, const FString& Path);
    UFUNCTION(BlueprintCallable) static bool ConfigurePullReviewGraph(UAnimBlueprint* Blueprint, UBlendSpace* BlendSpace);
    UFUNCTION(BlueprintCallable) static bool ConfigurePullReviewBlendTimes(UAnimBlueprint* Blueprint, float EnterSeconds, float ExitSeconds);
    UFUNCTION(BlueprintCallable) static bool BeginPullReview(AActor* Enemy, AActor* Source, FVector Center, float Duration=1.f);
    UFUNCTION(BlueprintCallable) static bool EnsureRecoveryMontageSection(UAnimMontage* Montage);
    /** Match the vendor sword grip to the animated hand on project recovery clips. */
    UFUNCTION(BlueprintCallable) static bool FixRecoveryWeaponTrack(UAnimSequence* Clip, UAnimSequence* GripPose);
    /** Crop raw absolute tracks into a project-only in-place clip, preserving source packages. */
    UFUNCTION(BlueprintCallable) static UAnimSequence* BakeClip(UAnimSequence* Source, const FString& Path, float Start, float End, float Rate=1.f);
    /** Reapply a complete recoil's local pose deltas to the target's own idle stance. */
    UFUNCTION(BlueprintCallable) static UAnimSequence* BakeRecoilOnIdle(UAnimSequence* Source, UAnimSequence* Idle, const FString& Path);
    UFUNCTION(BlueprintCallable) static UAnimBlueprint* CreateRecoveryAnimBlueprint(UAnimSequence* Idle, UAnimSequence* Run, const FString& Path);
    UFUNCTION(BlueprintCallable) static UAnimMontage* CreateRecoveryMontage(UAnimSequence* Sequence, const FString& Path, float HitStart=-1.f, float HitEnd=-1.f);
};
