#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "UmbraEnemyAIProfile.generated.h"

/** Enemy behavior tuning; all distances cm and all times seconds. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraEnemyAIProfile : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="100",Units="cm")) float DetectionRange=1000.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="100",Units="cm")) float LoseTargetRange=1600.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="100",Units="cm")) float LeashRadius=1800.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",Units="s")) float LostSightGrace=2.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0.1",Units="s")) float AttackInterval=1.2f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0.1",Units="s")) float RepathInterval=.4f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0.5",Units="s")) float StuckTimeout=3.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",Units="cm")) float PatrolRadius=0.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",Units="deg/s")) float TurnSpeed=540.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",ClampMax="90")) float FacingTolerance=20.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",ClampMax="90")) float ApproachSpreadDegrees=40.f;
};
