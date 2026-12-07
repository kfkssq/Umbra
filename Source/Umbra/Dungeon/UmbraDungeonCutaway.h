#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "UmbraDungeonCutaway.generated.h"

class UPrimitiveComponent;

/** Opt-in visual cutaway. Collision, navigation and projectile blocking are untouched. */
UCLASS()
class UMBRA_API AUmbraDungeonCutaway : public AActor
{
    GENERATED_BODY()
public:
    AUmbraDungeonCutaway();
    virtual void Tick(float DeltaSeconds) override;
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    /** Only map actors carrying this tag participate; no global material edits. */
    UPROPERTY(EditAnywhere, Category="Cutaway") FName OccluderTag = TEXT("DungeonCutaway");
    /** Include nearby combatants so their feet/telegraphs stay visible. cm. */
    UPROPERTY(EditAnywhere, Category="Cutaway", meta=(ClampMin="0", Units="cm")) float CombatRadius = 1500.f;
    /** Extra clearance around each sight line. cm. */
    UPROPERTY(EditAnywhere, Category="Cutaway", meta=(ClampMin="0", Units="cm")) float Clearance = 65.f;
private:
    struct FEntry
    {
        TWeakObjectPtr<UPrimitiveComponent> Component;
        bool bOriginallyHidden = false;
        bool bCut = false;
    };
    TArray<FEntry> Entries;
};
