#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "UmbraCameraPresentationComponent.generated.h"

class AUmbraPlayerCharacter;
class UStaticMeshComponent;
class UPrimitiveComponent;

/** Local presentation only. Roof collision and gameplay visibility tests are not changed. */
UCLASS(ClassGroup=(Camera), meta=(BlueprintSpawnableComponent))
class UMBRA_API UUmbraCameraPresentationComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UUmbraCameraPresentationComponent();
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    UFUNCTION(BlueprintCallable, Category="Camera") void StepZoom(int32 Direction);
    UFUNCTION(BlueprintPure, Category="Camera") int32 GetZoomTier() const { return ZoomTier; }
    UFUNCTION(BlueprintPure, Category="Camera") float GetMediumDistance() const { return MediumDistance; }
    UFUNCTION(BlueprintPure, Category="Camera") int32 GetCutawayCount() const { return HiddenByUs.Num(); }
    void AddCursorIgnoredComponents(FCollisionQueryParams& Query) const;

    UPROPERTY(EditAnywhere, Category="Camera|Zoom", meta=(ClampMin="0.2", ClampMax="0.99")) float NearMultiplier = .75f;
    UPROPERTY(EditAnywhere, Category="Camera|Zoom", meta=(ClampMin="1.01", ClampMax="2.0")) float FarMultiplier = 1.3f;
    UPROPERTY(EditAnywhere, Category="Camera|Zoom", meta=(ClampMin="0.01", Units="s")) float ZoomDuration = .2f;
    UPROPERTY(EditAnywhere, Category="Camera|Cutaway") bool bEnableRoofCutaway = true;
    /** Opt in other meshes with UmbraCameraRoof; UmbraCameraKeep always excludes them. */
    UPROPERTY(EditAnywhere, Category="Camera|Cutaway") bool bRecognizeTheDungeonsRoofs = true;
    UPROPERTY(EditAnywhere, Category="Camera|Cutaway", meta=(ClampMin="0", Units="cm")) float Clearance = 180.f;
    UPROPERTY(EditAnywhere, Category="Camera|Cutaway", meta=(ClampMin="0", Units="s")) float RestoreDelay = .35f;
private:
    void RefreshCandidates();
    void RestoreCutaways();
    void SyncPawn();
    TWeakObjectPtr<AUmbraPlayerCharacter> CameraPawn;
    TMap<TWeakObjectPtr<AUmbraPlayerCharacter>, float> PawnMediumDistances;
    TArray<TWeakObjectPtr<UStaticMeshComponent>> Candidates;
    TMap<TWeakObjectPtr<UPrimitiveComponent>, double> HiddenByUs;
    int32 ZoomTier = 1;
    float MediumDistance = 0.f;
    float ZoomStart = 0.f;
    float ZoomElapsed = 0.f;
    float ScanElapsed = 1.f;
};
