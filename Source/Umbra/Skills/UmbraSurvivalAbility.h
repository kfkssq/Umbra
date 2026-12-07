#pragma once
#include "CoreMinimal.h"
#include "AbilitySystem/UmbraGameplayAbility.h"
#include "UmbraSurvivalAbility.generated.h"

UCLASS()
class UMBRA_API UUmbraSurvivalAbility : public UUmbraGameplayAbility
{
    GENERATED_BODY()
public:
    UUmbraSurvivalAbility();
    virtual bool CanActivateAbility(FGameplayAbilitySpecHandle Handle,const FGameplayAbilityActorInfo* Info,const FGameplayTagContainer* Source=nullptr,const FGameplayTagContainer* Target=nullptr,FGameplayTagContainer* Relevant=nullptr) const override;
    virtual void ActivateAbility(FGameplayAbilitySpecHandle Handle,const FGameplayAbilityActorInfo* Info,FGameplayAbilityActivationInfo Activation,const FGameplayEventData* Event) override;
    virtual void EndAbility(FGameplayAbilitySpecHandle Handle,const FGameplayAbilityActorInfo* Info,FGameplayAbilityActivationInfo Activation,bool bReplicate,bool bCancelled) override;
private:
    UFUNCTION() void FinishDash();
    void CheckDash();
    FTimerHandle DashTimer;
    uint16 DashSourceId=0;
    double DashEndTime=0;
    bool bDashStarted=false;
    bool bFireSnapshot=false;
};
