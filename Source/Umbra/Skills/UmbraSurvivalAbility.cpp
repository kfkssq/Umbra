#include "Skills/UmbraSurvivalAbility.h"
#include "Skills/UmbraTraversal.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSweepAbility.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraSurvivalComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/RootMotionSource.h"
#include "Components/CapsuleComponent.h"
#include "Abilities/Tasks/AbilityTask_ApplyRootMotionMoveToForce.h"
#include "TimerManager.h"
#include "NavigationSystem.h"

UUmbraSurvivalAbility::UUmbraSurvivalAbility()
{
    InstancingPolicy=EGameplayAbilityInstancingPolicy::InstancedPerActor;
    NetExecutionPolicy=EGameplayAbilityNetExecutionPolicy::ServerOnly;
    ActivationBlockedTags.AddTag(UmbraGameplayTags::State_Dead);
}
bool UUmbraSurvivalAbility::CanActivateAbility(FGameplayAbilitySpecHandle Handle,const FGameplayAbilityActorInfo* Info,const FGameplayTagContainer* Source,const FGameplayTagContainer* Target,FGameplayTagContainer* Relevant) const
{
    if(!Super::CanActivateAbility(Handle,Info,Source,Target,Relevant))return false;
    const auto* Spec=Info->AbilitySystemComponent->FindAbilitySpecFromHandle(Handle);
    const auto* D=Spec?Cast<UUmbraSweepDefinition>(Spec->SourceObject.Get()):nullptr;
    const auto* PS=Cast<AUmbraPlayerState>(Info->OwnerActor.Get());
    if(!D || !PS || !PS->SurvivalComponent || Info->AbilitySystemComponent->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<=0)return false;
    if(D->Execution==EUmbraSkillExecution::HealingPotion)return PS->SurvivalComponent->CanDrink();
    const auto* Character=Cast<ACharacter>(Info->AvatarActor.Get());
    return Character && Character->GetCharacterMovement()->IsMovingOnGround()
        && !Info->AbilitySystemComponent->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking)
        && !Info->AbilitySystemComponent->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)
        && !Info->AbilitySystemComponent->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen)
        && !Info->AbilitySystemComponent->HasMatchingGameplayTag(D->CooldownTag);
}
void UUmbraSurvivalAbility::ActivateAbility(FGameplayAbilitySpecHandle Handle,const FGameplayAbilityActorInfo* Info,FGameplayAbilityActivationInfo Activation,const FGameplayEventData* Event)
{
    Super::ActivateAbility(Handle,Info,Activation,Event);
    auto* PS=Cast<AUmbraPlayerState>(Info->OwnerActor.Get());auto* ASC=PS?PS->GetUmbraAbilitySystemComponent():nullptr;
    const auto* Spec=ASC?ASC->FindAbilitySpecFromHandle(Handle):nullptr;const auto* D=Spec?Cast<UUmbraSweepDefinition>(Spec->SourceObject.Get()):nullptr;
    auto* Character=Cast<ACharacter>(Info->AvatarActor.Get());
    if(!PS || !D || !Character){EndAbility(Handle,Info,Activation,true,true);return;}
    if(D->Execution==EUmbraSkillExecution::HealingPotion)
    {const bool Success=PS->SurvivalComponent->Drink();EndAbility(Handle,Info,Activation,true,!Success);return;}
    const FVector Start=Character->GetActorLocation(),Direction=Character->GetActorForwardVector().GetSafeNormal2D();
    const FVector End=UmbraTraversal::ResolveDashEnd(Character,Direction,D->DashDistance);
    if(FVector::Dist2D(Start,End)<30.f){EndAbility(Handle,Info,Activation,true,true);return;}
    const auto School=PS->GetEquipmentComponent()->ReadFirstAccessorySchool();
    bFireSnapshot=School.bHasSchool && School.Element==EUmbraWeaponDamageType::Fire;
    // Zero is an explicit tuning override; do not create a zero-duration cooldown effect.
    if(D->CooldownSeconds>0.f)
    {
        auto Cooldown=ASC->MakeOutgoingSpec(UUmbraSkillCooldownEffect::StaticClass(),1.f,ASC->MakeEffectContext());
        Cooldown.Data->SetDuration(D->CooldownSeconds,true);Cooldown.Data->DynamicGrantedTags.AddTag(D->CooldownTag);
        ASC->ApplyGameplayEffectSpecToSelf(*Cooldown.Data.Get());
    }
    Character->GetCharacterMovement()->StopMovementImmediately();
    bDashStarted=true;ASC->AddLooseGameplayTag(UmbraGameplayTags::State_Attacking);
    PS->SurvivalComponent->MulticastDash(Character,true,bFireSnapshot,D->DashDuration);
    auto Motion=MakeShared<FRootMotionSource_MoveToDynamicForce>();
    Motion->InstanceName=TEXT("UmbraEvade");Motion->AccumulateMode=ERootMotionAccumulateMode::Override;Motion->Priority=1000;
    Motion->StartLocation=Start;Motion->InitialTargetLocation=End;Motion->TargetLocation=End;
    Motion->Duration=D->DashDuration;Motion->TimeMappingCurve=D->DashProgressCurve;Motion->bRestrictSpeedToExpected=false;
    // Evade stays grounded: ResolveDashEnd includes capsule floor clearance, not a
    // jump height. Let CharacterMovement handle floor slopes/steps instead of
    // converting that clearance into lift and triggering the landing animation.
    Motion->Settings.SetFlag(ERootMotionSourceSettingsFlags::IgnoreZAccumulate);
    Motion->FinishVelocityParams.Mode=ERootMotionFinishVelocityMode::SetVelocity;Motion->FinishVelocityParams.SetVelocity=FVector::ZeroVector;
    DashSourceId=Character->GetCharacterMovement()->ApplyRootMotionSource(Motion);
    DashEndTime=GetWorld()->GetTimeSeconds()+D->DashDuration;
    GetWorld()->GetTimerManager().SetTimer(DashTimer,this,&ThisClass::CheckDash,.01f,true);
}
void UUmbraSurvivalAbility::CheckDash()
{
    const auto* ASC=GetAbilitySystemComponentFromActorInfo();
    if(!ASC || ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<=0 || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen))
        CancelAbility(CurrentSpecHandle,CurrentActorInfo,CurrentActivationInfo,true);
    else if(GetWorld()->GetTimeSeconds()>=DashEndTime)FinishDash();
}
void UUmbraSurvivalAbility::FinishDash(){EndAbility(CurrentSpecHandle,CurrentActorInfo,CurrentActivationInfo,true,false);}
void UUmbraSurvivalAbility::EndAbility(FGameplayAbilitySpecHandle Handle,const FGameplayAbilityActorInfo* Info,FGameplayAbilityActivationInfo Activation,bool bReplicate,bool bCancelled)
{
    GetWorld()->GetTimerManager().ClearTimer(DashTimer);
    if(bDashStarted)
    {
        bDashStarted=false;Info->AbilitySystemComponent->RemoveLooseGameplayTag(UmbraGameplayTags::State_Attacking);
        if(auto* C=Cast<ACharacter>(Info->AvatarActor.Get()))
        {C->GetCharacterMovement()->RemoveRootMotionSourceByID(DashSourceId);C->GetCharacterMovement()->StopMovementImmediately();}
        if(auto* PS=Cast<AUmbraPlayerState>(Info->OwnerActor.Get()))PS->SurvivalComponent->MulticastDash(Cast<ACharacter>(Info->AvatarActor.Get()),false,bFireSnapshot,0.f,bCancelled);
    }
    Super::EndAbility(Handle,Info,Activation,bReplicate,bCancelled);
}
