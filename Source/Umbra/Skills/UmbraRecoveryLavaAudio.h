#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "UmbraRecoveryLavaAudio.generated.h"

class UUmbraSweepDefinition;
class UNiagaraComponent;
class UAudioComponent;

/** Local strike-visual audio; never tied to ability recovery or damage tick lifetime. */
UCLASS()
class UMBRA_API UUmbraRecoveryLavaAudio : public UActorComponent
{
    GENERATED_BODY()
public:
    void Initialize(const UUmbraSweepDefinition* Data);
    virtual void EndPlay(EEndPlayReason::Type Reason) override;
private:
    UFUNCTION() void OnLavaActivated(UActorComponent* Component, bool bReset);
    UFUNCTION() void OnLavaFinished(UNiagaraComponent* Component);
    void StopLoop(bool bFade);
    UPROPERTY(Transient) TObjectPtr<const UUmbraSweepDefinition> Definition;
    TWeakObjectPtr<UNiagaraComponent> Lava;
    TWeakObjectPtr<UAudioComponent> Loop;
    bool bStarted = false;
};
