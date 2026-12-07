#pragma once

#include "Characters/UmbraPlayerCharacter.h"
#include "UmbraTravelTurnCharacter.generated.h"

class UAnimMontage;

/** Opt-in prototype: coordinates stationary travel turns with the existing official montage graph. */
UCLASS()
class UMBRA_API AUmbraTravelTurnCharacter : public AUmbraPlayerCharacter
{
    GENERATED_BODY()
public:
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn") bool bEnableTravelTurn = false;
    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn") TObjectPtr<UAnimSequence> TurnLeft90;
    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn") TObjectPtr<UAnimSequence> TurnRight90;
    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn") TObjectPtr<UAnimSequence> TurnLeft180;
    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn") TObjectPtr<UAnimSequence> TurnRight180;
    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn", meta=(ClampMin="0",Units="cm/s")) float TurnEntryMaxSpeed = 120.f;
    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn", meta=(ClampMin="10",ClampMax="180",Units="deg")) float TurnEntryAngle = 75.f;
    UPROPERTY(EditDefaultsOnly, Category="Animation|Travel Turn", meta=(ClampMin="1",Units="deg/s")) float TravelTurnYawRate = 360.f;

    UPROPERTY(Transient, BlueprintReadOnly, Category="Animation|Travel Turn") bool bTravelTurning = false;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Animation|Travel Turn") float TravelTurnSourceTime = 0.f;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Animation|Travel Turn") float TravelTurnRemainingYaw = 0.f;

private:
    void CancelTravelTurn();
    bool BeginTravelTurn(float DeltaYaw);
    float FindTurnSourceTime(float RemainingAngle) const;
    UPROPERTY(Transient) TObjectPtr<UAnimMontage> TravelTurnMontage;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> TravelTurnSequence;
    float LastTurnTargetYaw = 0.f;
    TWeakObjectPtr<AController> TurnInputController;
};
