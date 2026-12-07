#pragma once

#include "CoreMinimal.h"
#include "CollisionQueryParams.h"
#include "GameFramework/Actor.h"
#include "UmbraCutawayRegion.generated.h"

class UBoxComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

USTRUCT()
struct FUmbraCutawayMaterialSlot
{
    GENERATED_BODY()
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
    UPROPERTY() TObjectPtr<UMaterialInterface> Original;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Dynamic;
    int32 Slot = 0;
};

/** Authored single-player presentation sample. Source assets and physical collision remain intact. */
UCLASS()
class UMBRA_API AUmbraCutawayRegion : public AActor
{
    GENERATED_BODY()
public:
    AUmbraCutawayRegion();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Cutaway") TObjectPtr<UBoxComponent> Region;
    /** Only explicit, matching source materials are eligible. Overrides exist only during play. */
    UPROPERTY(EditAnywhere, Category="Cutaway") TMap<TObjectPtr<UMaterialInterface>, TObjectPtr<UMaterialInterface>> MaterialVariants;
    UPROPERTY(EditAnywhere, Category="Cutaway", meta=(Units="cm")) float CutHeight = -1800.f;
    UPROPERTY(EditAnywhere, Category="Cutaway", meta=(ClampMin="0", Units="cm")) float ExitMargin = 250.f;
    UPROPERTY(EditAnywhere, Category="Cutaway", meta=(ClampMin="0.05", Units="s")) float FadeDuration = .45f;
    UPROPERTY(EditAnywhere, Category="Cutaway") bool bEnabled = true;
    UFUNCTION(BlueprintPure, Category="Cutaway") float GetFade() const { return Fade; }
    UFUNCTION(BlueprintPure, Category="Cutaway") int32 GetManagedSlotCount() const { return Slots.Num(); }
    bool ClipsPoint(const UPrimitiveComponent* Mesh, const FVector& Point) const;
    /** Retry beyond clipped triangles, retaining the uncut portions of the same component. */
    static bool TraceVisible(UWorld* World, FHitResult& Hit, const FVector& Start, const FVector& End,
        const FCollisionQueryParams& Query, const FCollisionObjectQueryParams* Objects = nullptr);
private:
    void RegisterMeshes();
    UPROPERTY(Transient) TArray<FUmbraCutawayMaterialSlot> Slots;
    TSet<TWeakObjectPtr<UStaticMeshComponent>> Managed;
    float Fade = 0.f;
    float EffectiveHeight = 0.f;
    float ScanElapsed = 0.f;
    bool bOccupied = false;
    FVector ViewPosition = FVector::ZeroVector;
    FVector FocusPosition = FVector::ZeroVector;
    TSet<TWeakObjectPtr<UStaticMeshComponent>> WholeRoofs;
};
