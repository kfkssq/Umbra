#include "Skills/UmbraRockSmashImpact.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "Interfaces/UmbraAttackable.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "GameFramework/Character.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "AIController.h"
#include "Engine/World.h"
#include "Engine/OverlapResult.h"
#include "TimerManager.h"
#include "Umbra.h"

AUmbraRockSmashImpact::AUmbraRockSmashImpact() { PrimaryActorTick.bCanEverTick=false; }
void AUmbraRockSmashImpact::Initialize(UAbilitySystemComponent* InSource,const UUmbraSweepDefinition* InDefinition,FVector InCenter,FVector InFacing,float InLevel,const FUmbraSkillDamageSnapshot& InDamage)
{
    CastDamage = InDamage;
    if (!HasAuthority() || !InSource || !InDefinition) { Destroy(); return; }
    Source=InSource; Definition=InDefinition; Center=InCenter; Facing=InFacing.GetSafeNormal2D(); Level=InLevel;
    Started=GetWorld()->GetTimeSeconds();
    ApplyPhase(0);
    GetWorldTimerManager().SetTimer(Timer,this,&ThisClass::Advance,.025f,true);
    SetLifeSpan(Definition->RockCrackDelay+Definition->RockCrackDuration+1.f);
}
void AUmbraRockSmashImpact::EndPlay(const EEndPlayReason::Type Reason)
{
    GetWorldTimerManager().ClearTimer(Timer); Super::EndPlay(Reason);
}
void AUmbraRockSmashImpact::Advance()
{
    if (!Source.IsValid() || !IsValid(Source->GetAvatarActor())) { Destroy(); return; }
    const float Age=GetWorld()->GetTimeSeconds()-Started;
    if (Age<Definition->RockCrackDelay) return;
    ApplyPhase(1,FMath::Clamp((Age-Definition->RockCrackDelay)/Definition->RockCrackDuration,0.f,1.f));
    if (Age>=Definition->RockCrackDelay+Definition->RockCrackDuration) { ApplyPhase(2); Destroy(); }
}
void AUmbraRockSmashImpact::ApplyPhase(int32 Phase,float Progress)
{
    auto* ASC=Source.Get(); if (!ASC) return;
    AActor* Caster=ASC->GetAvatarActor();
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RockSmash),false,Caster);
    TArray<FOverlapResult> Overlaps;
    GetWorld()->OverlapMultiByObjectType(Overlaps,Center,FQuat::Identity,FCollisionObjectQueryParams(ECC_Pawn),
        FCollisionShape::MakeSphere(FMath::Sqrt(FMath::Square(Definition->Radius)+FMath::Square(Definition->HeightTolerance))),Query);
    for (const auto& Overlap:Overlaps)
    {
        AActor* Target=Overlap.GetActor();
        if (!IsValid(Target) || Target==Caster || HitActors[Phase].Contains(Target)
            || !Target->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Target)
            ) continue;
        auto* ChainEnemy=Cast<AUmbraEnemyCharacter>(Target);
        const bool bShape=Definition->ContainsRockPhase(Center,Facing,Target->GetActorLocation(),Phase,Progress);
        const bool bContinuation=Phase==2 && ChainEnemy && ChainEnemy->CrowdControl
            && ChainEnemy->CrowdControl->bUsePoiseReactions && ChainEnemy->CrowdControl->OwnsControlChain(Caster,CastDamage.ControlCastId)
            && FVector::DistSquared2D(Center,Target->GetActorLocation())<=FMath::Square(Definition->Radius)
            && FMath::Abs(Target->GetActorLocation().Z-Center.Z)<=Definition->HeightTolerance;
        if(!bShape && !bContinuation)continue;
        FHitResult Blocker;
        if (GetWorld()->LineTraceSingleByChannel(Blocker,Center+FVector(0,0,100),Target->GetActorLocation(),ECC_Visibility,Query)
            && Blocker.GetActor()!=Target) continue;
        if(!bShape && bContinuation)
        {
            FUmbraHitReactionConfig Reaction=CastDamage.bControlCaptured ? CastDamage.Reaction : Definition->HitReaction;
            const auto& Phases=CastDamage.bControlCaptured ? CastDamage.ReactionPhases : Definition->HitReactionPhases;
            if(const auto* Override=Phases.Find(EUmbraReactionPhase::RockBurst))Reaction=*Override;
            ChainEnemy->CrowdControl->ApplyHitReaction(Reaction,Caster,Center,Facing,CastDamage.ControlCastId);
            HitActors[Phase].Add(Target);continue; // Control continuation is not an extra crater damage hit.
        }
        auto* TargetASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target);
        if (!TargetASC) continue;
        const float Before=TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())+TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute());
        FUmbraDamageRequest Request(EUmbraDamageSource::Skill); Request.SkillDefinition=Definition;
        Request.Config=Definition->Damage; Request.EffectClass=Definition->DamageEffect; Request.Level=Level;
        Request.SkillDamage = CastDamage;
        Request.AudioPhase = Phase == 0 ? EUmbraDamageAudioPhase::RockImpact : Phase == 1 ? EUmbraDamageAudioPhase::RockCrack : EUmbraDamageAudioPhase::RockBurst;
        Request.ReactionPhase=Phase==0 ? EUmbraReactionPhase::RockImpact : Phase==1 ? EUmbraReactionPhase::RockCrack : EUmbraReactionPhase::RockBurst;
        Request.bHasReactionOrigin=true;Request.ReactionOrigin=Center;Request.ReactionFacing=Facing;
        if (!UmbraDamage::Apply(ASC,TargetASC,Request)) continue;
        HitActors[Phase].Add(Target);
        const float Health=TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
        const bool bDamaged=Health+TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute())<Before;
        if (!bDamaged) continue;
        FGameplayEventData Hit; Hit.EventTag=UmbraGameplayTags::Event_Combat_HitReceived; Hit.Instigator=Caster; Hit.Target=Target;
        UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Target,Hit.EventTag,Hit);
        const auto* ControlledEnemy=Cast<AUmbraEnemyCharacter>(Target);
        if (Phase==2 && Health>0 && !(ControlledEnemy && ControlledEnemy->CrowdControl && ControlledEnemy->CrowdControl->bUsePoiseReactions))
        {
            if (auto* Character=Cast<ACharacter>(Target))
            {
                if (auto* AI=Cast<AAIController>(Character->GetController())) AI->StopMovement();
                FVector Out=(Target->GetActorLocation()-Center).GetSafeNormal2D();
                const FVector Velocity=Out*Definition->RockLaunchHorizontal+FVector(0,0,Definition->RockLaunchVertical);
                if (auto* Enemy=Cast<AUmbraEnemyCharacter>(Character); Enemy && Enemy->CrowdControl && Enemy->CrowdControl->RecoveryProfile)
                    Enemy->CrowdControl->Launch(Velocity);
                else Character->LaunchCharacter(Velocity,true,true);
            }
        }
        UE_LOG(LogUmbra,Log,TEXT("[RockSmash] phase=%d age=%.3f target=%s damage=%.2f"),Phase,GetWorld()->GetTimeSeconds()-Started,*GetNameSafe(Target),Before-Health-TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()));
    }
}
