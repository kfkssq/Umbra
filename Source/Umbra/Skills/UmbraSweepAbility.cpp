#include "Skills/UmbraSweepAbility.h"
#include "Skills/UmbraTraversal.h"
#include "Curves/CurveVector.h"
#include "Skills/UmbraArrow.h"
#include "Skills/UmbraRecoveryLava.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Skills/UmbraRockSmashImpact.h"
#include "Skills/UmbraOrbitSword.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Abilities/Tasks/AbilityTask_ApplyRootMotionMoveToForce.h"
#include "Components/CapsuleComponent.h"
#include "Skills/UmbraSkillProjectile.h"
#include "EngineUtils.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Abilities/Tasks/AbilityTask_PlayMontageAndWait.h"
#include "Abilities/Tasks/AbilityTask_ApplyRootMotionJumpForce.h"
#include "Abilities/Tasks/AbilityTask_WaitGameplayEvent.h"
#include "Abilities/Tasks/AbilityTask_WaitGameplayTag.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "Animation/AnimMontage.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/OverlapResult.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Interfaces/UmbraAttackable.h"
#include "TimerManager.h"
#include "UmbraPlayerController.h"
#include "Umbra.h"
UUmbraSwordStormEffect::UUmbraSwordStormEffect()
{
    DurationPolicy = EGameplayEffectDurationType::Infinite;
}

UUmbraMobileCastEffect::UUmbraMobileCastEffect()
{
    DurationPolicy = EGameplayEffectDurationType::Infinite;
    auto& Modifier = Modifiers.AddDefaulted_GetRef();
    Modifier.Attribute = UUmbraAttributeSet::GetMoveSpeedAttribute();
    Modifier.ModifierOp = EGameplayModOp::Multiplicitive;
    FSetByCallerFloat Value; Value.DataName = TEXT("MobileCastMoveSpeed");
    Modifier.ModifierMagnitude = FGameplayEffectModifierMagnitude(Value);
}

UUmbraSkillGuardEffect::UUmbraSkillGuardEffect()
{
    DurationPolicy = EGameplayEffectDurationType::HasDuration;
    DurationMagnitude = FScalableFloat(1.f);
    for (const FGameplayAttribute Attribute : {UUmbraAttributeSet::GetArmorAttribute(),
        UUmbraAttributeSet::GetSlashingResistanceAttribute(), UUmbraAttributeSet::GetBluntResistanceAttribute(),
        UUmbraAttributeSet::GetPiercingResistanceAttribute()})
    {
        auto& Modifier = Modifiers.AddDefaulted_GetRef();
        Modifier.Attribute = Attribute;
        Modifier.ModifierOp = EGameplayModOp::Additive;
        FSetByCallerFloat Value;
        Value.DataName = Attribute == UUmbraAttributeSet::GetArmorAttribute() ? FName(TEXT("GuardArmor")) : FName(TEXT("GuardResistance"));
        Modifier.ModifierMagnitude = FGameplayEffectModifierMagnitude(Value);
    }
    const FGameplayAttribute Elements[]={UUmbraAttributeSet::GetFireResistanceAttribute(),UUmbraAttributeSet::GetLightningResistanceAttribute(),UUmbraAttributeSet::GetColdResistanceAttribute(),UUmbraAttributeSet::GetRadiantResistanceAttribute(),UUmbraAttributeSet::GetPoisonResistanceAttribute(),UUmbraAttributeSet::GetShadowResistanceAttribute()};
    for(int32 I=0;I<6;++I){auto& M=Modifiers.AddDefaulted_GetRef();M.Attribute=Elements[I];M.ModifierOp=EGameplayModOp::Additive;FSetByCallerFloat V;V.DataName=FName(*FString::Printf(TEXT("GuardElement%d"),I));M.ModifierMagnitude=V;}

}

UUmbraSkillFocusEffect::UUmbraSkillFocusEffect()
{
    DurationPolicy = EGameplayEffectDurationType::HasDuration;
    DurationMagnitude = FScalableFloat(6.f);
    auto& Modifier = Modifiers.AddDefaulted_GetRef();
    Modifier.Attribute = UUmbraAttributeSet::GetCriticalChanceAttribute();
    Modifier.ModifierOp = EGameplayModOp::Additive;
    FSetByCallerFloat Value;
    Value.DataName = TEXT("FocusCriticalChance");
    Modifier.ModifierMagnitude = Value;
    auto& Speed=Modifiers.AddDefaulted_GetRef();Speed.Attribute=UUmbraAttributeSet::GetAttackSpeedAttribute();
    Speed.ModifierOp=EGameplayModOp::MultiplyCompound;
    FSetByCallerFloat SpeedValue;SpeedValue.DataName=TEXT("FocusSpeedMultiplier");Speed.ModifierMagnitude=SpeedValue;
}

UUmbraSkillHealEffect::UUmbraSkillHealEffect()
{
    DurationPolicy = EGameplayEffectDurationType::Instant;
    auto& Modifier = Modifiers.AddDefaulted_GetRef();
    Modifier.Attribute = UUmbraAttributeSet::GetHealthAttribute();
    Modifier.ModifierOp = EGameplayModOp::Additive;
    FSetByCallerFloat Value;
    Value.DataName = TEXT("SkillHeal");
    Modifier.ModifierMagnitude = FGameplayEffectModifierMagnitude(Value);
}

UUmbraSkillCostEffect::UUmbraSkillCostEffect()
{
    DurationPolicy = EGameplayEffectDurationType::Instant;
    FGameplayModifierInfo& Modifier = Modifiers.AddDefaulted_GetRef();
    Modifier.Attribute = UUmbraAttributeSet::GetResourceAttribute();
    Modifier.ModifierOp = EGameplayModOp::Additive;
    FSetByCallerFloat Cost;
    Cost.DataName = TEXT("SkillCost");
    Modifier.ModifierMagnitude = FGameplayEffectModifierMagnitude(Cost);
}

UUmbraSkillCooldownEffect::UUmbraSkillCooldownEffect()
{
    DurationPolicy = EGameplayEffectDurationType::HasDuration;
    DurationMagnitude = FScalableFloat(1.f);
}

UUmbraSweepAbility::UUmbraSweepAbility()
{
    NetExecutionPolicy = EGameplayAbilityNetExecutionPolicy::ServerInitiated;
    bReplicateInputDirectly = true;
    FGameplayTagContainer Tags;
    Tags.AddTag(UmbraGameplayTags::Ability_Skill_Sweep);
    SetAssetTags(Tags);
    ActivationOwnedTags.AddTag(UmbraGameplayTags::State_Attacking);
    ActivationBlockedTags.AddTag(UmbraGameplayTags::State_Attacking);
    ActivationBlockedTags.AddTag(UmbraGameplayTags::State_Dead);
    ActivationBlockedTags.AddTag(UmbraGameplayTags::State_Stunned);
}

const UUmbraSweepDefinition* UUmbraSweepAbility::FindDefinition(FGameplayAbilitySpecHandle Handle,
    const FGameplayAbilityActorInfo* Info) const
{
    const auto* Spec = Info && Info->AbilitySystemComponent.IsValid() ? Info->AbilitySystemComponent->FindAbilitySpecFromHandle(Handle) : nullptr;
    return Spec ? Cast<UUmbraSweepDefinition>(Spec->SourceObject.Get()) : nullptr;
}

bool UUmbraSweepAbility::CanActivateAbility(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info,
    const FGameplayTagContainer* SourceTags, const FGameplayTagContainer* TargetTags, FGameplayTagContainer* Tags) const
{
    const auto* Definition = FindDefinition(Handle, Info);
    const auto* Character = Info ? Cast<AUmbraPlayerCharacter>(Info->AvatarActor.Get()) : nullptr;
    FString Reason;
    const auto* AbilitySpec = Info && Info->AbilitySystemComponent.IsValid() ? Info->AbilitySystemComponent->FindAbilitySpecFromHandle(Handle) : nullptr;
    return AbilitySpec && AbilitySpec->Level > 0 && Definition && Definition->Validate(Reason) && Character && !Character->IsDead()
        && Character->GetMesh()->GetAnimInstance()
        && ((Definition->Execution != EUmbraSkillExecution::LeapSlam && !Definition->bSkyRecovery) || Character->GetCharacterMovement()->IsMovingOnGround())
        && Super::CanActivateAbility(Handle, Info, SourceTags, TargetTags, Tags);
}

bool UUmbraSweepAbility::CheckCost(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info, FGameplayTagContainer* Tags) const
{
    const auto* Definition = FindDefinition(Handle, Info);
    return Definition && Info->AbilitySystemComponent->GetNumericAttribute(UUmbraAttributeSet::GetResourceAttribute()) >= UmbraSkills::ReadResourceCost(Definition,Info->AbilitySystemComponent.Get());
}

bool UUmbraSweepAbility::CheckCooldown(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info, FGameplayTagContainer* Tags) const
{
    const auto* Definition = FindDefinition(Handle, Info);
    return Definition && (Definition->CooldownSeconds<=0.f || !UmbraSkills::AreCooldownsEnabled() || !Info->AbilitySystemComponent->HasMatchingGameplayTag(Definition->CooldownTag));
}

void UUmbraSweepAbility::ApplyCost(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info, FGameplayAbilityActivationInfo ActivationInfo) const
{
    if (!Info->IsNetAuthority()) return;
    const auto* Definition = FindDefinition(Handle, Info);
    auto* ASC = Info->AbilitySystemComponent.Get();
    auto Spec = ASC->MakeOutgoingSpec(UUmbraSkillCostEffect::StaticClass(), 1.f, ASC->MakeEffectContext());
    Spec.Data->SetSetByCallerMagnitude(FName(TEXT("SkillCost")), -UmbraSkills::ReadResourceCost(Definition,Info->AbilitySystemComponent.Get()));
    ASC->ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
}

void UUmbraSweepAbility::ApplyCooldown(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info, FGameplayAbilityActivationInfo ActivationInfo) const
{
    if (!Info->IsNetAuthority() || !UmbraSkills::AreCooldownsEnabled()) return;
    const auto* Definition = FindDefinition(Handle, Info);
    if (!Definition || Definition->CooldownSeconds<=0.f) return;
    auto* ASC = Info->AbilitySystemComponent.Get();
    auto Spec = ASC->MakeOutgoingSpec(UUmbraSkillCooldownEffect::StaticClass(), 1.f, ASC->MakeEffectContext());
    const auto* UmbraASC = Cast<UUmbraAbilitySystemComponent>(Info->AbilitySystemComponent.Get());
    Spec.Data->SetDuration(UmbraASC ? UmbraASC->GetHastedCooldown(Definition->CooldownSeconds) : Definition->CooldownSeconds, true);
    Spec.Data->DynamicGrantedTags.AddTag(Definition->CooldownTag);
    ASC->ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
}

void UUmbraSweepAbility::ActivateAbility(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info,
    FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* Event)
{
    Super::ActivateAbility(Handle, Info, ActivationInfo, Event);
    bEnding = bStruck = bExecuteMovement = false;
    bChannelReleased = false; bOrbitInputReleased = false;
    bBowMovementPending = bBowCooldownCommitted = false; BowArrowsReleased = 0;
    bLanded = false; bSkyRecoveryStarted=false; bSkyRecoveryTeleported=false;
    PulsesRemaining = 0;
    ActivationStartTime = GetWorld()->GetTimeSeconds();
    ActiveDefinition = FindDefinition(Handle, Info);
    CastDamage = {}; BowAimActor.Reset(); bBowActorTargeted=false;
    if (Info->IsNetAuthority() && ActiveDefinition)
    {
        const auto* Spec = Info->AbilitySystemComponent->FindAbilitySpecFromHandle(Handle);
        FGameplayTag Input;
        if (Spec)
            for (const auto Tag : Spec->GetDynamicSpecSourceTags())
            {
                FUmbraSkillSlot Slot; Slot.InputTag = Tag; EUmbraEquipmentSlot EquipmentSlot;
                if (Slot.ResolveEquipmentSlot(EquipmentSlot)) { Input = Tag; break; }
            }
        if (!UmbraSkillDamage::Capture(ActiveDefinition, Info->AbilitySystemComponent.Get(), Input, GetAbilityLevel(), CastDamage))
        { UE_LOG(LogUmbra, Error, TEXT("Skill damage configuration incomplete: %s"), *GetNameSafe(ActiveDefinition)); Interrupt(); return; }
    }
    auto* Character = Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo());
    if (ActiveDefinition && ActiveDefinition->UsesTargeting())
    {
        auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
        if (Info->IsNetAuthority() && ASC && ActiveDefinition->IsMobilePrimarySkill())
        { BowAimActor=ASC->GetPendingSkillAimActor(Handle); bBowActorTargeted=BowAimActor.IsValid(); }
        if (Info->IsNetAuthority() && (!ASC || !ASC->ConsumeTargetedLeap(Handle,ConfirmedGround))) { Interrupt(); return; }
        if (Info->IsNetAuthority() && Character)
        {
            const FVector AimDirection=(ConfirmedGround-Character->GetActorLocation()).GetSafeNormal2D();
            if (!AimDirection.IsNearlyZero() && !(ActiveDefinition->IsMobilePrimarySkill() && ActiveDefinition->bCastWhileMoving)) Character->SetActorRotation(AimDirection.Rotation());
        }
    }
    if (!ActiveDefinition || !Character || (!ActiveDefinition->IsBowSkill() && !CommitAbility(Handle, Info, ActivationInfo))) { Interrupt(); return; }
    BowCastSpeed=1.f;bBowMontageEnded=false;
    CastPhaseDurations = FVector::ZeroVector;
    if (ActiveDefinition->bScaleCastWithAttackSpeed)
    {
        const float Speed = GetAbilitySystemComponentFromActorInfo()->GetNumericAttribute(UUmbraAttributeSet::GetAttackSpeedAttribute());
        CastPhaseDurations = ActiveDefinition->GetCastPhaseDurations(Speed);
        if (GetWorld()->GetTimeSeconds() >= Character->WaveReadyUntil)
            CastPhaseDurations.X=FMath::Max(CastPhaseDurations.X,ActiveDefinition->CastPhaseMinimumSeconds.X);
        UE_LOG(LogUmbra, Log, TEXT("[CastCadence] Start speed=%.3f prepare=%.4f swing=%.4f recovery=%.4f"),
            Speed, CastPhaseDurations.X, CastPhaseDurations.Y, CastPhaseDurations.Z);
    }
    if(ActiveDefinition->IsBowSkill())
    {
        auto* ASC=GetAbilitySystemComponentFromActorInfo();
        BowCastSpeed=FMath::Clamp(ASC->GetNumericAttribute(UUmbraAttributeSet::GetAttackSpeedAttribute()),.2f,10.f)*CastDamage.Branches.BowCadence;
        BowCastArrowCount=ActiveDefinition->Execution==EUmbraSkillExecution::RapidFire?ActiveDefinition->ArrowCount:1;
        BowCastInterval=ActiveDefinition->ArrowInterval/BowCastSpeed;
        BowFirstReleaseTime=GetWorld()->GetTimeSeconds()+ActiveDefinition->GetReleaseDelay()/BowCastSpeed;
        BowCastRequest=FUmbraDamageRequest(EUmbraDamageSource::Skill);
        BowCastRequest.SkillDefinition=ActiveDefinition;BowCastRequest.SkillDamage=CastDamage;
        BowCastRequest.Config=ActiveDefinition->Damage;BowCastRequest.EffectClass=ActiveDefinition->DamageEffect;BowCastRequest.Level=GetAbilityLevel();
        if(Info->IsNetAuthority()&&!UmbraDamage::CaptureOffense(ASC,BowCastRequest)){Interrupt();return;}
    }
    if (Info->IsNetAuthority() && ActiveDefinition->Execution==EUmbraSkillExecution::LeapSlam)
    {
        auto* ASC=GetAbilitySystemComponentFromActorInfo();
        auto Armor=ASC->MakeOutgoingSpec(UUmbraSwordStormEffect::StaticClass(),1.f,ASC->MakeEffectContext());
        Armor.Data->DynamicGrantedTags.AddTag(UmbraGameplayTags::State_SuperArmor);
        LeapArmorHandle=ASC->ApplyGameplayEffectSpecToSelf(*Armor.Data.Get());
    }
    Origin = Character->GetActorLocation();
    Forward = Character->GetActorForwardVector().GetSafeNormal2D();
    if (ActiveDefinition->bScaleCastWithAttackSpeed) Forward=(ConfirmedGround-Origin).GetSafeNormal2D();
    bRestoreCastOrientation = ActiveDefinition->bCastWhileMoving;
    if (bRestoreCastOrientation)
    {
        bPreviousOrientToMovement = Character->GetCharacterMovement()->bOrientRotationToMovement;
        Character->GetCharacterMovement()->bOrientRotationToMovement = false;
    }
    if (Info->IsNetAuthority() && ActiveDefinition->bCastWhileMoving && ActiveDefinition->bTargetedDirection
        && ActiveDefinition->Execution==EUmbraSkillExecution::Projectile)
        Character->BeginMobileCastFacing(Origin+Forward*ActiveDefinition->TargetLineLength*CastDamage.Branches.Range);
    if (Info->IsNetAuthority() && ActiveDefinition->IsMobilePrimarySkill() && ActiveDefinition->bCastWhileMoving)
        Character->BeginMobileCastFacing(ConfirmedGround,BowAimActor.Get());
    Character->StopPrimaryAttackContinuation();
    if (ActiveDefinition->bCastWhileMoving || ActiveDefinition->Execution == EUmbraSkillExecution::SwordStorm || ActiveDefinition->Execution == EUmbraSkillExecution::Guard || ActiveDefinition->Execution == EUmbraSkillExecution::BattleFocus)
    {
        if (Info->IsNetAuthority())
        {
            auto* ASC = GetAbilitySystemComponentFromActorInfo();
            auto Storm = ASC->MakeOutgoingSpec(ActiveDefinition->bCastWhileMoving ? UUmbraMobileCastEffect::StaticClass() : UUmbraSwordStormEffect::StaticClass(), 1.f, ASC->MakeEffectContext());
            if (ActiveDefinition->bCastWhileMoving) Storm.Data->SetSetByCallerMagnitude(TEXT("MobileCastMoveSpeed"), ActiveDefinition->MobileCastMoveSpeedMultiplier);
            Storm.Data->DynamicGrantedTags.AddTag(ActiveDefinition->bCastWhileMoving ? UmbraGameplayTags::State_MobileCasting : ActiveDefinition->Execution == EUmbraSkillExecution::Guard
                ? UmbraGameplayTags::State_GuardCasting : (ActiveDefinition->Execution == EUmbraSkillExecution::BattleFocus
                    ? UmbraGameplayTags::State_FocusCasting : UmbraGameplayTags::State_SwordStorm));
            StormHandle = ASC->ApplyGameplayEffectSpecToSelf(*Storm.Data.Get());
        }
    }
    else
    {
        if (auto* Controller = Cast<AUmbraPlayerController>(Character->GetController())) Controller->CancelAutoMove();
        Character->GetCharacterMovement()->StopMovementImmediately();
    }
    // Reuse the attack-state movement queue, but not the basic attack's instance or strike counters.
    auto* Movement = UAbilityTask_WaitGameplayEvent::WaitGameplayEvent(this, UmbraGameplayTags::Event_Attack_MovementCommand, nullptr, false, true);
    Movement->EventReceived.AddDynamic(this, &ThisClass::MovementRequested);
    Movement->ReadyForActivation();
    for (const FGameplayTag Tag : {FGameplayTag(UmbraGameplayTags::State_Dead), FGameplayTag(UmbraGameplayTags::State_Stunned)})
    {
        auto* Task = UAbilityTask_WaitGameplayTagAdded::WaitGameplayTagAdd(this, Tag, nullptr, true);
        Task->Added.AddDynamic(this, &ThisClass::Interrupt);
        Task->ReadyForActivation();
        if (!IsActive()) return;
    }
    MontageTask = UAbilityTask_PlayMontageAndWait::CreatePlayMontageAndWaitProxy(this, NAME_None,
        ActiveDefinition->Montage, ActiveDefinition->bScaleCastWithAttackSpeed ? ActiveDefinition->WindupEndTime / CastPhaseDurations.X
            : (ActiveDefinition->bUseBowPhaseTimeline ? 1.f : ActiveDefinition->GetInitialPlayRate()*BowCastSpeed),
        NAME_None, !ActiveDefinition->bUseBowPhaseTimeline);
    MontageTask->OnCompleted.AddDynamic(this, &ThisClass::MontageCompleted);
    MontageTask->OnInterrupted.AddDynamic(this, &ThisClass::Interrupt);
    MontageTask->OnCancelled.AddDynamic(this, &ThisClass::Interrupt);
    MontageTask->ReadyForActivation();
    if (!IsActive()) return;
    if (Info->IsNetAuthority() && ActiveDefinition->bSkyRecovery && ActiveDefinition->RecoveryTeleportCurves)
        if (auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo()))
            ASC->MulticastRecoveryPhase(ActiveDefinition,3,Character->GetActorLocation()-FVector(0,0,Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()), CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
    if (ActiveDefinition->bUseBowPhaseTimeline && ActiveDefinition->IsCoreBowSkill())
    {
        // Preserve the authored cycle at every attack speed. Fixed per-phase floors capped
        // throughput and even lengthened the normal-speed volley. Prepare remains readable.
        BowDrawDuration=ActiveDefinition->BowDrawSeconds/BowCastSpeed;
        BowReleaseDuration=ActiveDefinition->BowReleaseSeconds/BowCastSpeed;
        BowRecoverDuration=ActiveDefinition->BowRecoverSeconds/BowCastSpeed;
        BowPhaseDeadline=GetWorld()->GetTimeSeconds();
        bAdvancingBowPhases=false;
        StartBowPhase(GetWorld()->GetTimeSeconds()<Character->BowReadyUntil ? 1 : 0);
        return;
    }
    if (ActiveDefinition->bScaleCastWithAttackSpeed)
    {
        if (Info->IsNetAuthority())
            if (auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo()))
                ASC->MulticastSkillActiveEffect(ActiveDefinition, true, false, CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
        GetWorld()->GetTimerManager().SetTimer(WindupTimer, this, &ThisClass::FinishWindup, CastPhaseDurations.X, false);
        return;
    }
    if (ActiveDefinition->WindupDuration > 0.f)
        GetWorld()->GetTimerManager().SetTimer(WindupTimer, this, &ThisClass::FinishWindup, ActiveDefinition->WindupDuration/BowCastSpeed, false);
    if (Info->IsNetAuthority())
    {
        if (ActiveDefinition->bRecoveryLava) BeginRecoveryPull();
        if (auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo()); ASC && ActiveDefinition->Execution != EUmbraSkillExecution::Guard)
            ASC->MulticastSkillActiveEffect(ActiveDefinition, true, false, CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
        if (ActiveDefinition->Execution == EUmbraSkillExecution::Guard) BeginGuard();
        else GetWorld()->GetTimerManager().SetTimer(StrikeTimer, this, &ThisClass::Strike,
            ActiveDefinition->bSkyRecovery ? ActiveDefinition->RecoveryVanishTime/ActiveDefinition->PlayRate : ActiveDefinition->GetReleaseDelay()/BowCastSpeed, false);
    }
    UE_LOG(LogUmbra, Log, TEXT("[Skill] Start id=%s authority=%d cost=%.1f cooldown=%.2f"),
        *ActiveDefinition->SkillId.ToString(), Info->IsNetAuthority(), ActiveDefinition->ResourceCost, ActiveDefinition->CooldownSeconds);
}

void UUmbraSweepAbility::FinishWindup()
{
    if (!IsActive() || bEnding || !ActiveDefinition) return;
    if (ActiveDefinition->bScaleCastWithAttackSpeed)
    {
        // All boundaries use one cast clock. Short phases can share a frame without adding another frame each.
        const double Remaining=ActivationStartTime+CastPhaseDurations.X+CastPhaseDurations.Y-GetWorld()->GetTimeSeconds();
        if (Remaining<=0.) { ReleaseSpeedScaledProjectile(); return; }
        if (auto* ASC = GetAbilitySystemComponentFromActorInfo())
        {
            CurrentActorInfo->GetAnimInstance()->Montage_SetPosition(ActiveDefinition->Montage,
                ActiveDefinition->StrikeTime-(ActiveDefinition->StrikeTime-ActiveDefinition->WindupEndTime)*Remaining/CastPhaseDurations.Y);
            ASC->CurrentMontageSetPlayRate((ActiveDefinition->StrikeTime - ActiveDefinition->WindupEndTime) / CastPhaseDurations.Y);
        }
        GetWorld()->GetTimerManager().SetTimer(StrikeTimer, this, &ThisClass::ReleaseSpeedScaledProjectile, FMath::Max(.001,Remaining), false);
        return;
    }
    if (auto* ASC = GetAbilitySystemComponentFromActorInfo())
        if (ASC->GetCurrentMontage() == ActiveDefinition->Montage)
            ASC->CurrentMontageSetPlayRate(ActiveDefinition->PlayRate*BowCastSpeed);
}

void UUmbraSweepAbility::ReleaseSpeedScaledProjectile()
{
    if (!IsActive() || bEnding || !ActiveDefinition) return;
    if (auto* ASC = GetAbilitySystemComponentFromActorInfo())
    {
        CurrentActorInfo->GetAnimInstance()->Montage_SetPosition(ActiveDefinition->Montage, ActiveDefinition->StrikeTime);
        ASC->CurrentMontageSetPlayRate((ActiveDefinition->Montage->GetPlayLength() - ActiveDefinition->StrikeTime) / CastPhaseDurations.Z);
    }
    Strike();
    if (!IsActive() || bEnding) return;
    UE_LOG(LogUmbra, Log, TEXT("[CastCadence] Release elapsed=%.4f time=%.4f target=%s"), GetWorld()->GetTimeSeconds() - ActivationStartTime,GetWorld()->GetTimeSeconds(),*GetNameSafe(BowAimActor.Get()));
    const double Remaining=ActivationStartTime+CastPhaseDurations.X+CastPhaseDurations.Y+CastPhaseDurations.Z-GetWorld()->GetTimeSeconds();
    if (Remaining<=0.) Complete();
    else GetWorld()->GetTimerManager().SetTimer(FinishTimer, this, &ThisClass::Complete, Remaining, false);
}

void UUmbraSweepAbility::Strike()
{
    if (!IsActive() || bEnding || bStruck || !ActiveDefinition) return;
    bStruck = true;
    auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
    if (!ASC || !CurrentActorInfo->IsNetAuthority()) return;
    if (ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)) { Interrupt(); return; }
    if (ActiveDefinition->IsBowSkill()) { ReleaseBowArrow(); return; }
    if (ActiveDefinition->bTargetedDirection && ActiveDefinition->Execution != EUmbraSkillExecution::Projectile)
    {
        // Freeze the confirmed origin/direction; forced displacement cancels this cast.
        if (FVector::DistSquared2D(Origin,GetAvatarActorFromActorInfo()->GetActorLocation()) > 25.f) { Interrupt(); return; }
        ASC->MulticastSkillPresentation(ActiveDefinition,Origin,Forward.Rotation(), CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
        return;
    }
    if (ActiveDefinition->bSkyRecovery) { BeginSkyRecovery(); return; }
    if (ActiveDefinition->Execution == EUmbraSkillExecution::BattleFocus)
    {
        // Once resolved, this buff outlives the cast; cancelling recovery must not undo it.
        ASC->RemoveActiveGameplayEffectBySourceEffect(UUmbraSkillFocusEffect::StaticClass(), ASC);
        auto Focus = ASC->MakeOutgoingSpec(UUmbraSkillFocusEffect::StaticClass(), 1.f, ASC->MakeEffectContext());
        Focus.Data->GetContext().AddSourceObject(ActiveDefinition);
        Focus.Data->SetDuration(ActiveDefinition->FocusDuration, true);
        Focus.Data->SetSetByCallerMagnitude(FName(TEXT("FocusCriticalChance")), ActiveDefinition->bUseSchoolBuffGrowth ? ActiveDefinition->FocusCriticalGrowth.GetValueAtLevel(GetAbilityLevel()) : ActiveDefinition->FocusCriticalChance);
        Focus.Data->SetSetByCallerMagnitude(FName(TEXT("FocusSpeedMultiplier")), 1.f+(ActiveDefinition->bUseSchoolBuffGrowth ? ActiveDefinition->FocusAttackSpeedGrowth.GetValueAtLevel(GetAbilityLevel()) : 0.f));
        const FActiveGameplayEffectHandle FocusHandle = ASC->ApplyGameplayEffectSpecToSelf(*Focus.Data.Get());
        ASC->TrackFocusVisual(FocusHandle, ActiveDefinition, CastDamage);
        // A committed cast can still fail to apply the buff; do not announce a failed application.
        if (ASC->GetActiveGameplayEffect(FocusHandle))
            ASC->MulticastSkillPresentation(ActiveDefinition, GetAvatarActorFromActorInfo()->GetActorLocation(), Forward.Rotation(), CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
        return;
    }
    if (ActiveDefinition->Execution == EUmbraSkillExecution::Projectile)
    {
        ASC->MulticastSkillActiveEffect(ActiveDefinition, false);
        LaunchProjectile();
        return;
    }
    if (ActiveDefinition->Execution == EUmbraSkillExecution::LeapSlam)
    {
        auto* Character = Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo());
        if (!Character || !Character->GetCharacterMovement()->IsMovingOnGround()) { Interrupt(); return; }
        if (ActiveDefinition->bTargetedLeap)
        {
            FVector Ground; FText Reason;
            if (!UUmbraSkillTargetingComponent::EvaluateTarget(Character,ActiveDefinition,ConfirmedGround,false,Ground,Reason)) { Interrupt(); return; }
            const FVector End=Ground+FVector(0,0,Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2.5f);
            RuntimeLeapCurve=ActiveDefinition->MakeTargetLeapCurve(this,FVector::Dist2D(Character->GetActorLocation(),Ground));
            float HeightScale;
            if (!UmbraTraversal::ResolveLeapArc(Character,ActiveDefinition,End,HeightScale)) { Interrupt(); return; }
            if (HeightScale<1.f && RuntimeLeapCurve)
            {
                // Never scale the shared DA curve: this cast owns its constrained trajectory.
                RuntimeLeapCurve=NewObject<UCurveVector>(this);
                const float Distance=FVector::Dist2D(Character->GetActorLocation(),Ground);
                for(int32 I=0;I<=48;++I)
                {
                    const float T=float(I)/48.f;
                    FVector Offset=ActiveDefinition->GetTargetLeapOffset(T,Distance);Offset.Z*=HeightScale;
                    for(int32 Axis=0;Axis<3;++Axis)
                    {
                        const auto Key=RuntimeLeapCurve->FloatCurves[Axis].AddKey(T,Offset[Axis]);
                        RuntimeLeapCurve->FloatCurves[Axis].SetKeyInterpMode(Key,RCIM_Linear);
                    }
                }
            }
            IgnoreLeapPawnCollision();
            Character->LandedDelegate.AddDynamic(this,&ThisClass::TargetLeapLanded);
            Character->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
            TargetLeapTask=UAbilityTask_ApplyRootMotionMoveToForce::ApplyRootMotionMoveToForce(this,TEXT("TargetLeap"),End,
                ActiveDefinition->LeapDuration,false,MOVE_Flying,true,RuntimeLeapCurve,
                ERootMotionFinishVelocityMode::SetVelocity,FVector::ZeroVector,0.f);
            TargetLeapTask->OnTimedOutAndDestinationReached.AddDynamic(this,&ThisClass::TargetLeapArrived);
            TargetLeapTask->OnTimedOut.AddDynamic(this,&ThisClass::Interrupt);
            TargetLeapTask->ReadyForActivation();
            GetWorld()->GetTimerManager().SetTimer(FinishTimer,this,&ThisClass::Interrupt,ActiveDefinition->LeapDuration+2.f,false);
            return;
        }
        // CharacterMovement performs capsule sweeps; no teleport and no impact at an assumed endpoint.
        Character->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
        LeapTask = UAbilityTask_ApplyRootMotionJumpForce::ApplyRootMotionJumpForce(this, TEXT("SkillLeap"),
            Forward.Rotation(), ActiveDefinition->LeapDistance, ActiveDefinition->LeapHeight,
            ActiveDefinition->LeapDuration, .1f, true, ERootMotionFinishVelocityMode::SetVelocity,
            FVector::ZeroVector, 0.f, nullptr, nullptr);
        LeapTask->OnLanded.AddDynamic(this, &ThisClass::Landed);
        LeapTask->ReadyForActivation();
        // Falling off a ledge or a blocked trajectory must never leave the attack state locked.
        GetWorld()->GetTimerManager().SetTimer(FinishTimer, this, &ThisClass::Interrupt,
            ActiveDefinition->LeapDuration + 2.f, false);
        return;
    }
    if (ActiveDefinition->Execution == EUmbraSkillExecution::StoneRecovery)
    {
        auto Heal = ASC->MakeOutgoingSpec(UUmbraSkillHealEffect::StaticClass(), 1.f, ASC->MakeEffectContext());
        Heal.Data->SetSetByCallerMagnitude(FName(TEXT("SkillHeal")),
            ASC->ScaleActiveHealing(ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()) * ActiveDefinition->HealMaxHealthFraction));
        ASC->ApplyGameplayEffectSpecToSelf(*Heal.Data.Get());
    }
    if (ActiveDefinition->Execution == EUmbraSkillExecution::SwordStorm && ActiveDefinition->bOrbitSword)
    {
        FActorSpawnParameters Params; Params.Owner=GetAvatarActorFromActorInfo();
        Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        OrbitSword=GetWorld()->SpawnActor<AUmbraOrbitSword>(AUmbraOrbitSword::StaticClass(),Params);
        if (OrbitSword)
        {
            auto Group=MakeShared<FUmbraSkillHitGroup>();
            OrbitSword->Initialize(ActiveDefinition,CastDamage,0,Group);
            if(CastDamage.Branches.Mutation==4)
                for(int32 I=1;I<3;++I)
                    if(auto* Sword=GetWorld()->SpawnActor<AUmbraOrbitSword>(AUmbraOrbitSword::StaticClass(),Params))Sword->Initialize(ActiveDefinition,CastDamage,I,Group);
            ASC->MulticastSkillAccent(ActiveDefinition,ActiveDefinition->StrikeSound);
        } else Interrupt();
        return;
    }
    PulsesRemaining = ActiveDefinition->Execution == EUmbraSkillExecution::SwordStorm ? ActiveDefinition->PulseCount : 1;
    if (ActiveDefinition->Execution == EUmbraSkillExecution::SwordStorm && ActiveDefinition->bChannelWhileHeld)
        GetWorld()->GetTimerManager().SetTimer(StrikeTimer, this, &ThisClass::DamagePulse, ActiveDefinition->GetStormPulseInterval(), true);
    DamagePulse();
}

void UUmbraSweepAbility::BeginGuard()
{
    if (auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo()))
        ASC->GrantGuardShield(ActiveDefinition, GetAbilityLevel(), CastDamage);
}

void UUmbraSweepAbility::Landed()
{
    if (!IsActive() || bEnding || bLanded || !ActiveDefinition) return;
    bLanded = true;
    PulsesRemaining = 1;
    DamagePulse();
    const float Recovery = FMath::Max(.3f, ActiveDefinition->Montage->GetPlayLength() / ActiveDefinition->PlayRate
        - float(GetWorld()->GetTimeSeconds() - ActivationStartTime));
    GetWorld()->GetTimerManager().SetTimer(FinishTimer, this, &ThisClass::Complete, Recovery, false);
}

void UUmbraSweepAbility::TargetLeapArrived()
{
    if (auto* C=Cast<ACharacter>(GetAvatarActorFromActorInfo())) C->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
}
void UUmbraSweepAbility::TargetLeapLanded(const FHitResult& Hit)
{
    if (!IsActive() || bEnding || !ActiveDefinition) return;
    // Do not award damage at a stale selection after dynamic obstruction or forced displacement.
    const FVector Actual=GetAvatarActorFromActorInfo()->GetActorLocation();
    if (FVector::DistSquared2D(Actual,ConfirmedGround)>FMath::Square(5.f)) { Interrupt(); return; }
    LeapImpactGround=Hit.ImpactPoint;
    // Authored contact keeps the confirmed preview and damage identical despite animation tick ordering.
    if (ActiveDefinition->UsesLeapContactFootprint())
    {
        if (!UUmbraSkillTargetingComponent::ResolveLeapImpactGround(Cast<ACharacter>(GetAvatarActorFromActorInfo()),
            ActiveDefinition,ConfirmedGround,Forward,LeapImpactGround)) { Interrupt(); return; }
    }
    else if (!ActiveDefinition->StrikeGroundSocket.IsNone())
        if (auto* C=Cast<ACharacter>(GetAvatarActorFromActorInfo()); C && C->GetMesh()->DoesSocketExist(ActiveDefinition->StrikeGroundSocket))
        {
            const FVector Sword=C->GetMesh()->GetSocketLocation(ActiveDefinition->StrikeGroundSocket);
            FCollisionQueryParams Query(SCENE_QUERY_STAT(LeapSwordContact),false,C);
            for (TActorIterator<APawn> It(GetWorld()); It; ++It) Query.AddIgnoredActor(*It);
            FCollisionObjectQueryParams Objects;
            Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
            FHitResult Contact;
            if (GetWorld()->LineTraceSingleByObjectType(Contact,FVector(Sword.X,Sword.Y,Hit.ImpactPoint.Z+300.f),
                FVector(Sword.X,Sword.Y,Hit.ImpactPoint.Z-300.f),Objects,Query)) LeapImpactGround=Contact.ImpactPoint;
        }
    Landed();
    RestoreLeapPawnCollision();
}

void UUmbraSweepAbility::MontageCompleted()
{
    if (!ActiveDefinition) return;
    if (ActiveDefinition->bScaleCastWithAttackSpeed) return; // Phase timeline owns completion, including a delayed frame.
    if (ActiveDefinition->bUseBowPhaseTimeline) return;
    if(ActiveDefinition->IsBowSkill())
    {
        bBowMontageEnded=true;
        // Montage completion can precede a due timer on a hitch. Authority owns the volley lifetime.
        if(CurrentActorInfo->IsNetAuthority()&&BowArrowsReleased>=BowCastArrowCount)Complete();
        return;
    }
    if (ActiveDefinition->bOrbitSword)
    {
        // Transfer lifetime to the spawned actor only after the summon finishes successfully.
        OrbitSword = nullptr;
        Complete();
        return;
    }
    if (ActiveDefinition->bSkyRecovery && !bLanded) return;
    if (ActiveDefinition->Execution == EUmbraSkillExecution::Guard || ActiveDefinition->bTargetedDirection || ActiveDefinition->Execution == EUmbraSkillExecution::Sector || ActiveDefinition->Execution == EUmbraSkillExecution::StoneRecovery
        || ActiveDefinition->Execution == EUmbraSkillExecution::Projectile || ActiveDefinition->Execution == EUmbraSkillExecution::BattleFocus)
        Complete();
    // Storm, guard and leap have gameplay lifetimes beyond the summoning/stance montage.
}

void UUmbraSweepAbility::DamagePulse()
{
    if (!IsActive() || bEnding || !ActiveDefinition || !CurrentActorInfo->IsNetAuthority()) return;
    const bool bChannel = ActiveDefinition->Execution == EUmbraSkillExecution::SwordStorm && ActiveDefinition->bChannelWhileHeld;
    if (!bChannel && PulsesRemaining <= 0) return;
    auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
    if (!ASC || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)) { Interrupt(); return; }
    if (PulsesRemaining > 0) --PulsesRemaining;
    Origin = GetAvatarActorFromActorInfo()->GetActorLocation();
    const auto& Definition = *ActiveDefinition;
    ASC->MulticastSkillPresentation(ActiveDefinition, Definition.bSkyRecovery ? SkyRecoveryGround : (Definition.bTargetedLeap ? LeapImpactGround : Origin), Forward.Rotation(), CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
    const FVector DamageOrigin=Definition.UsesLeapContactFootprint() ? LeapImpactGround : Origin;
    if (Definition.bLeapRockSmash && Definition.Execution==EUmbraSkillExecution::LeapSlam)
    {
        // Committed impact outlives recovery cancellation; never execute the legacy full disk pulse.
        if (auto* Impact=GetWorld()->SpawnActor<AUmbraRockSmashImpact>())
            Impact->Initialize(ASC,ActiveDefinition,DamageOrigin,Forward,GetAbilityLevel(),CastDamage);
        return;
    }
    TArray<FOverlapResult> Overlaps;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(UmbraSweep), false, GetAvatarActorFromActorInfo());
    GetWorld()->OverlapMultiByObjectType(Overlaps, DamageOrigin, FQuat::Identity,
        FCollisionObjectQueryParams(ECC_Pawn), FCollisionShape::MakeSphere(FMath::Sqrt(FMath::Square(Definition.GetImpactQueryRadius()) + FMath::Square(Definition.HeightTolerance))), Query);
    TSet<AActor*> Visited;
    int32 Submitted = 0;
    for (const auto& Overlap : Overlaps)
    {
        AActor* Target = Overlap.GetActor();
        if (!IsValid(Target) || Target == GetAvatarActorFromActorInfo() || Visited.Contains(Target)) continue;
        Visited.Add(Target);
        if (!Target->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Target)
            || !Definition.ContainsTarget(DamageOrigin, Forward, Target->GetActorLocation())) continue;
        FHitResult Blocker;
        if (GetWorld()->LineTraceSingleByChannel(Blocker, Origin + FVector(0,0,50),
            Target->GetActorLocation() + FVector(0,0,50), ECC_Visibility, Query) && Blocker.GetActor() != Target) continue;
        FUmbraDamageRequest Request(EUmbraDamageSource::Skill); Request.SkillDefinition=ActiveDefinition;
        Request.Config = Definition.Damage;
        Request.SkillDamage = CastDamage;
        if (Definition.Execution == EUmbraSkillExecution::StoneRecovery) Request.AudioPhase = EUmbraDamageAudioPhase::Landing;
        if (Definition.Execution == EUmbraSkillExecution::StoneRecovery) Request.ReactionPhase=EUmbraReactionPhase::RecoveryLanding;
        Request.bHasReactionOrigin=true;Request.ReactionOrigin=DamageOrigin;Request.ReactionFacing=Forward;
        Request.EffectClass = Definition.DamageEffect;
        Request.Level = GetAbilityLevel();
        auto* TargetASC = UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target);
        const float HealthBefore = TargetASC ? TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) : 0.f;
        const FVector HitLocation = Target->GetActorLocation();
        if (UmbraDamage::Apply(ASC, TargetASC, Request))
        {
            ++Submitted;
            if (Definition.Execution == EUmbraSkillExecution::SwordStorm && IsValid(TargetASC)
                && TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) < HealthBefore)
                ASC->MulticastStormHit(ActiveDefinition, HitLocation, (HitLocation-Origin).Rotation());
            FGameplayEventData Hit;
            Hit.EventTag = UmbraGameplayTags::Event_Combat_HitReceived;
            Hit.Instigator = GetAvatarActorFromActorInfo();
            Hit.Target = Target;
            UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Target, Hit.EventTag, Hit);
        }
    }
    UE_LOG(LogUmbra, Log, TEXT("[Skill] Strike id=%s targets=%d radius=%.1f arc=%.1f"),
        *Definition.SkillId.ToString(), Submitted, Definition.Radius, Definition.ArcDegrees);
    if (Definition.Execution == EUmbraSkillExecution::SwordStorm)
    {
        if (bChannel) return; // Repeating timer preserves cadence instead of accumulating one frame per pulse.
        if (PulsesRemaining > 0) GetWorld()->GetTimerManager().SetTimer(StrikeTimer, this, &ThisClass::DamagePulse, Definition.GetStormPulseInterval(), false);
        else
        {
            const float Recovery = FMath::Max(.2f, Definition.Montage->GetPlayLength() / Definition.PlayRate
                - float(GetWorld()->GetTimeSeconds() - ActivationStartTime));
            GetWorld()->GetTimerManager().SetTimer(FinishTimer, this, &ThisClass::Complete, Recovery, false);
        }
    }
}

void UUmbraSweepAbility::MovementRequested(FGameplayEventData Event)
{
    // Keep the committed ascent/flight intact; queued movement may resume after landing.
    // Explicit recovery-target cancellation and death/stun still use their own interrupt paths.
    if (ActiveDefinition && !bLanded
        && (ActiveDefinition->Execution == EUmbraSkillExecution::LeapSlam || ActiveDefinition->bSkyRecovery)) return;
    if (ActiveDefinition && ActiveDefinition->IsBowSkill() && !bStruck && BowArrowsReleased==0)
    { bBowMovementPending = true; return; }
    if (ActiveDefinition && (ActiveDefinition->bCastWhileMoving || ActiveDefinition->Execution == EUmbraSkillExecution::SwordStorm || ActiveDefinition->Execution == EUmbraSkillExecution::Guard || ActiveDefinition->Execution == EUmbraSkillExecution::BattleFocus)) return;
    bExecuteMovement = true;
    Interrupt(); // Before the strike: no hit. After the strike: only recovery is cancelled. No refunds.
}

void UUmbraSweepAbility::ReleaseBowArrow()
{
    if (!IsActive() || bEnding || !ActiveDefinition || !CurrentActorInfo->IsNetAuthority()) return;
    auto* Character=Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo());
    auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
    if (!Character || !ASC || Character->IsDead() || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)
        || (!bBowCooldownCommitted && !CheckCost(CurrentSpecHandle,CurrentActorInfo))) { Interrupt(); return; }
    if (bBowActorTargeted)
    {
        AActor* Target=BowAimActor.Get();
        if (!IsValid(Target) || !Target->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Target))
        { Interrupt(); return; }
        // Range uses the cast snapshot. A lost line of fire ends this volley, never navigates the player.
        FHitResult Hit; FCollisionQueryParams Query(SCENE_QUERY_STAT(BowReleaseSight),false,Character);
        const bool bBlocked=GetWorld()->LineTraceSingleByChannel(Hit,Character->GetActorLocation()+FVector(0,0,15),Target->GetActorLocation(),ECC_Visibility,Query) && Hit.GetActor()!=Target;
        if (bBlocked || FVector::DistSquared2D(Character->GetActorLocation(),Target->GetActorLocation())>FMath::Square(ActiveDefinition->TargetLineLength*CastDamage.Branches.Range))
        { bExecuteMovement=true; Interrupt(); return; }
        ConfirmedGround=Target->GetActorLocation();
        Forward=(ConfirmedGround-Character->GetActorLocation()).GetSafeNormal2D();
    }
    if (!bBowCooldownCommitted)
    {
        ApplyCost(CurrentSpecHandle,CurrentActorInfo,CurrentActivationInfo);
        ApplyCooldown(CurrentSpecHandle,CurrentActorInfo,CurrentActivationInfo); bBowCooldownCommitted=true;
    }
    FUmbraDamageRequest Request=BowCastRequest;
    if (ActiveDefinition->Execution==EUmbraSkillExecution::ArrowRain)
        AUmbraArrow::Rain(Character,ActiveDefinition,ConfirmedGround,Request);
    else
    {
        if (auto* PC=Cast<AUmbraPlayerController>(Character->GetController()); PC && PC->IsLocalController() && !ActiveDefinition->bTogglePrimaryAttackMode)
        {
            FHitResult Hit;
            if (PC->GetCursorGroundHit(Hit))
                Forward=(Hit.ImpactPoint-Character->GetActorLocation()).GetSafeNormal2D();
        }
        if (Forward.IsNearlyZero()) Forward=Character->GetActorForwardVector();
        if (!(ActiveDefinition->IsCoreBowSkill() && ActiveDefinition->bCastWhileMoving)) Character->SetActorRotation(Forward.Rotation());
        // Track the target's bearing, but retain the original distant launch plane.
        // A nearby capsule center pitches piercing arrows into the floor after the victim.
        if (!AUmbraArrow::Launch(Character,ActiveDefinition,Character->GetActorLocation()+Forward*ActiveDefinition->TargetLineLength+FVector(0,0,15),Request,0.f,BowArrowsReleased))
        { Interrupt(); return; }
    }
    ++BowArrowsReleased;
    if (ActiveDefinition->bUseBowPhaseTimeline) return;
    if (bBowMovementPending) { bExecuteMovement=true; Interrupt(); return; }
    if (ActiveDefinition->Execution==EUmbraSkillExecution::RapidFire && BowArrowsReleased<BowCastArrowCount)
    {
        bStruck=false;
        // Absolute deadlines prevent one frame of drift accumulating on every arrow.
        const float Remaining=float(BowFirstReleaseTime+BowArrowsReleased*BowCastInterval-GetWorld()->GetTimeSeconds());
        GetWorld()->GetTimerManager().SetTimer(StrikeTimer,this,&ThisClass::Strike,FMath::Max(.001f,Remaining),false);
    }
    else if(bBowMontageEnded)Complete();
}

void UUmbraSweepAbility::StartBowPhase(int32 Phase)
{
    if (!IsActive() || bEnding || !ActiveDefinition) return;
    static const FName Sections[]={TEXT("Prepare"),TEXT("Draw"),TEXT("Release"),TEXT("Recover"),TEXT("Hold")};
    BowPhase=Phase;
    auto* ASC=GetAbilitySystemComponentFromActorInfo();
    const int32 Section=ActiveDefinition->Montage->GetSectionIndex(Sections[Phase]);
    if (!ASC || Section==INDEX_NONE) { Interrupt(); return; }
    const float Durations[]={ActiveDefinition->BowPrepareSeconds,BowDrawDuration,BowReleaseDuration,BowRecoverDuration,ActiveDefinition->BowHoldSeconds};
    const float Duration=FMath::Max(.0001f,Durations[Phase]);
    BowPhaseDeadline+=Duration;
    ASC->CurrentMontageJumpToSection(Sections[Phase]);
    ASC->CurrentMontageSetPlayRate(ActiveDefinition->Montage->GetSectionLength(Section)/Duration);
    UE_LOG(LogUmbra,Log,TEXT("[BowPhase] skill=%s phase=%s arrow=%d time=%.4f duration=%.4f target=%s"),
        *ActiveDefinition->SkillId.ToString(),*Sections[Phase].ToString(),BowArrowsReleased,GetWorld()->GetTimeSeconds(),Duration,*GetNameSafe(BowAimActor.Get()));
    if (Phase==2 && CurrentActorInfo->IsNetAuthority())
    { bStruck=false; Strike(); if (!IsActive() || bEnding) return; }
    else if (Phase==2) ++BowArrowsReleased;
    if (Phase==4)
    {
        if (auto* C=Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo())) C->BowReadyUntil=GetWorld()->GetTimeSeconds()+Duration;
        Complete(); return; // Presentation finishes Hold/Lower unless the next volley takes ownership.
    }
    if (!bAdvancingBowPhases)
        GetWorld()->GetTimerManager().SetTimer(StrikeTimer,this,&ThisClass::AdvanceBowPhase,
            FMath::Max(.001f,float(BowPhaseDeadline-GetWorld()->GetTimeSeconds())),false);
}

void UUmbraSweepAbility::AdvanceBowPhase()
{
    if (!IsActive() || bEnding || !ActiveDefinition) return;
    // Consume elapsed presentation boundaries against one absolute clock, rather than
    // adding one frame to each of Draw/Release/Recover. Never burst multiple arrows in
    // one callback after a hitch: rebase before the next release when frame-limited.
    const double Now=GetWorld()->GetTimeSeconds();
    const int32 ReleasedBefore=BowArrowsReleased;
    bAdvancingBowPhases=true;
    for (int32 Guard=0;Guard<16 && IsActive() && !bEnding && Now>=BowPhaseDeadline;++Guard)
    {
        const int32 Next=BowPhase==3 ? (BowArrowsReleased<BowCastArrowCount ? 1 : 4) : BowPhase+1;
        if (Next==2 && BowArrowsReleased>ReleasedBefore)
        { BowPhaseDeadline=Now+.001; break; }
        StartBowPhase(Next);
    }
    bAdvancingBowPhases=false;
    if (IsActive() && !bEnding)
        GetWorld()->GetTimerManager().SetTimer(StrikeTimer,this,&ThisClass::AdvanceBowPhase,
            FMath::Max(.001f,float(BowPhaseDeadline-Now)),false);
}

void UUmbraSweepAbility::InputReleased(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info,
    const FGameplayAbilityActivationInfo ActivationInfo)
{
    if (ActiveDefinition && ActiveDefinition->bOrbitSword) { bOrbitInputReleased = true; return; }
    if (Info && Info->IsNetAuthority() && IsActive() && ActiveDefinition
        && ActiveDefinition->Execution == EUmbraSkillExecution::SwordStorm && ActiveDefinition->bChannelWhileHeld)
    {
        bChannelReleased = true;
        Complete(); // Stop damage immediately; montage task blends out without cancelling movement.
    }
}

void UUmbraSweepAbility::LaunchProjectile()
{
    auto* Character = Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo());
    auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
    if (!Character || !ASC || !CurrentActorInfo->IsNetAuthority()) return;
    const FVector Center = Character->GetActorLocation();
    if (ActiveDefinition->bScaleCastWithAttackSpeed && bBowActorTargeted)
    {
        AActor* Aim=BowAimActor.Get();
        if (!IsValid(Aim) || !Aim->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Aim)) { Interrupt(); return; }
        FHitResult Hit; FCollisionQueryParams Query(SCENE_QUERY_STAT(WaveReleaseSight),false,Character);
        const bool Blocked=GetWorld()->LineTraceSingleByChannel(Hit,Center+FVector(0,0,15),Aim->GetActorLocation(),ECC_Visibility,Query) && Hit.GetActor()!=Aim;
        if (Blocked || FVector::DistSquared2D(Center,Aim->GetActorLocation())>FMath::Square(ActiveDefinition->TargetLineLength*CastDamage.Branches.Range))
        { bExecuteMovement=true; Interrupt(); return; }
        ConfirmedGround=Aim->GetActorLocation();
        Forward=(ConfirmedGround-Center).GetSafeNormal2D();
    }
    if (ActiveDefinition->bCastWhileMoving && ActiveDefinition->bTargetedDirection)
    {
        const FVector ToPoint=((ActiveDefinition->bScaleCastWithAttackSpeed ? ConfirmedGround : Character->GetMobileCastFacingPoint())-Center).GetSafeNormal2D();
        if (!ToPoint.IsNearlyZero()) { Forward=ToPoint; if (!ActiveDefinition->bScaleCastWithAttackSpeed) Character->SetActorRotation(Forward.Rotation()); }
    }
    FVector Muzzle = Center + Forward * 55.f + FVector(0, 0, 15.f);
    if (ActiveDefinition->bTargetedDirection) Muzzle=Center+FVector(0,0,15.f);
    else if (!ActiveDefinition->CastSocket.IsNone() && Character->GetMesh()->DoesSocketExist(ActiveDefinition->CastSocket))
        Muzzle = Character->GetMesh()->GetSocketLocation(ActiveDefinition->CastSocket) + Forward * 20.f;
    AActor* Target = nullptr;
    float BestDistance = FMath::Square(ActiveDefinition->ProjectileMaxSpeed * ActiveDefinition->ProjectileLifetime);
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        AActor* Candidate = *It;
        if (ActiveDefinition->bTargetedDirection || ActiveDefinition->ProjectileTurnRate <= 0.f || Candidate == Character || !Candidate->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Candidate)) continue;
        const FVector Delta = Candidate->GetActorLocation() - Muzzle;
        if (Delta.SizeSquared() >= BestDistance || FVector::DotProduct(Forward, Delta.GetSafeNormal()) < .978f) continue;
        FHitResult Obstruction;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(PebbleTarget), false, Character);
        if (GetWorld()->LineTraceSingleByChannel(Obstruction, Muzzle, Candidate->GetActorLocation(), ECC_Visibility, Query)
            && Obstruction.GetActor() != Candidate) continue;
        Target = Candidate;
        BestDistance = Delta.SizeSquared();
    }
    const FVector Direction = Target ? (Target->GetActorLocation() - Muzzle).GetSafeNormal() : Forward;
    auto Group=MakeShared<FUmbraSkillHitGroup>();
    const int32 WaveCount=CastDamage.Branches.Mutation==4?3:1;
    for(int32 I=0;I<WaveCount;++I)
    {
    const FVector WaveDirection=Direction.RotateAngleAxis(I==0?0.f:(I==1?-1.f:1.f)*CastDamage.Branches.SpreadDegrees,FVector::UpVector);
    const FTransform Transform(WaveDirection.Rotation(), Muzzle);
    auto* Projectile = GetWorld()->SpawnActorDeferred<AUmbraSkillProjectile>(AUmbraSkillProjectile::StaticClass(), Transform,
        Character, Character, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    if (!Projectile) return;
    Projectile->Initialize(ActiveDefinition, WaveDirection, Target, GetAbilityLevel(), CastDamage);
    Projectile->SetHitGroup(Group);
    Projectile->FinishSpawning(Transform);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(PebbleMuzzle), false, Character);
    Query.AddIgnoredActor(Projectile);
    FHitResult Blocker;
    const FCollisionShape Shape = ActiveDefinition->ProjectileHalfWidth > 0.f
        ? FCollisionShape::MakeBox(FVector(ActiveDefinition->ProjectileRadius, ActiveDefinition->ProjectileHalfWidth, ActiveDefinition->ProjectileRadius))
        : FCollisionShape::MakeSphere(ActiveDefinition->ProjectileRadius);
    if (!ActiveDefinition->bTargetedDirection && GetWorld()->SweepSingleByChannel(Blocker, Center, Muzzle, Direction.Rotation().Quaternion(), ECC_Visibility,
        Shape, Query)) Projectile->Impact(Blocker);
    }
    ASC->MulticastSkillPresentation(ActiveDefinition, Muzzle, Direction.Rotation(), CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
    UE_LOG(LogUmbra, Log, TEXT("[Pebble] Launched id=%s target=%s"), *ActiveDefinition->SkillId.ToString(), *GetNameSafe(Target));
}

void UUmbraSweepAbility::Complete()
{
    if (IsActive() && !bEnding) EndAbility(CurrentSpecHandle, CurrentActorInfo, CurrentActivationInfo, true, false);
}

void UUmbraSweepAbility::Interrupt()
{
    if (IsActive() && !bEnding && ActiveDefinition && ActiveDefinition->bSkyRecovery)
        UE_LOG(LogUmbra,Log,TEXT("[SkyRecovery] Interrupted location=%s landing=%s waiting=%d landed=%d"),
            *GetAvatarActorFromActorInfo()->GetActorLocation().ToString(),*SkyRecoveryGround.ToString(),bWaitingRecoveryTarget,bLanded);
    if (IsActive() && !bEnding) EndAbility(CurrentSpecHandle, CurrentActorInfo, CurrentActivationInfo, true, true);
}

void UUmbraSweepAbility::EndAbility(FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info,
    FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled)
{
    if (bEnding || !IsEndAbilityValid(Handle, Info)) return;
    // Event callbacks can end the cast while GAS holds its ability scope lock.
    // Defer before changing local state, otherwise the deferred EndAbility cannot remove owned tags.
    if (ScopeLockCount > 0)
    {
        WaitingToExecute.Add(FPostLockDelegate::CreateUObject(this, &ThisClass::EndAbility,
            Handle, Info, ActivationInfo, bReplicateEndAbility, bWasCancelled));
        return;
    }
    bEnding = true;
    if (bWasCancelled && ActiveDefinition && ActiveDefinition->bUseBowPhaseTimeline)
    {
        if (auto* C=Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo())) C->BowReadyUntil=0.;
        if (auto* ASC=GetAbilitySystemComponentFromActorInfo(); ASC && ASC->GetCurrentMontage()==ActiveDefinition->Montage)
            ASC->CurrentMontageStop(.08f);
    }
    if (IsValid(OrbitSword)) OrbitSword->Retire();
    OrbitSword = nullptr;
    RestoreLeapPawnCollision();
    if (GetWorld())
    {
        GetWorld()->GetTimerManager().ClearTimer(StrikeTimer);
        GetWorld()->GetTimerManager().ClearTimer(WindupTimer);
        GetWorld()->GetTimerManager().ClearTimer(FinishTimer);
    }
    if (Info && Info->IsNetAuthority())
    {
        if (auto* ASC = Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo()))
        {
            if (LeapArmorHandle.IsValid()) ASC->RemoveActiveGameplayEffect(LeapArmorHandle);
            if (GuardHandle.IsValid()) ASC->RemoveActiveGameplayEffect(GuardHandle);
            if (StormHandle.IsValid()) ASC->RemoveActiveGameplayEffect(StormHandle);
            if (ActiveDefinition && ActiveDefinition->Execution != EUmbraSkillExecution::Guard) ASC->MulticastSkillActiveEffect(ActiveDefinition, false, bWasCancelled || bChannelReleased);
        }
    }
    LeapArmorHandle.Invalidate();
    GuardHandle.Invalidate();
    StormHandle.Invalidate();
    auto* Character = Info ? Cast<AUmbraPlayerCharacter>(Info->AvatarActor.Get()) : nullptr;
    if (Character && ActiveDefinition && ActiveDefinition->bScaleCastWithAttackSpeed)
    {
        Character->WaveReadyUntil=bWasCancelled ? 0. : GetWorld()->GetTimeSeconds()+.25;
        UE_LOG(LogUmbra,Log,TEXT("[CastCadence] End time=%.4f cancelled=%d released=%d target=%s"),GetWorld()->GetTimeSeconds(),bWasCancelled,bStruck,*GetNameSafe(BowAimActor.Get()));
    }
    for (auto Control:RecoveryPulledEnemies) if (Control.IsValid()) Control->CancelPull(Character);
    RecoveryPulledEnemies.Reset();
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(RecoveryPullTimer);
    if (Character && bRestoreCastOrientation)
    {
        Character->EndMobileCastFacing();
        if (!Character->IsDead()) Character->GetCharacterMovement()->bOrientRotationToMovement = bPreviousOrientToMovement;
        bRestoreCastOrientation = false;
    }
    if (Character && ActiveDefinition && ActiveDefinition->bTargetedLeap)
    {
        Character->LandedDelegate.RemoveDynamic(this,&ThisClass::TargetLeapLanded);
        if (Character->GetCharacterMovement()->MovementMode==MOVE_Flying)
            Character->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    }
    if (Character && ActiveDefinition && ActiveDefinition->bSkyRecovery)
    {
        Character->LandedDelegate.RemoveDynamic(this,&ThisClass::SkyRecoveryLanded);
        if (Info->IsNetAuthority())
        {
            if (bSkyRecoveryTeleported && !bLanded)
            {
                Character->SetActorLocation(SkyRecoveryReturn,false,nullptr,ETeleportType::TeleportPhysics);
                Character->GetCharacterMovement()->StopMovementImmediately();
                Character->GetCharacterMovement()->SetMovementMode(Character->IsDead() ? MOVE_None : MOVE_Walking);
            }
            if (auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo()))
                ASC->MulticastRecoveryPhase(ActiveDefinition,0,SkyRecoveryGround, CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
        }
    }
    auto* Controller = Character ? Cast<AUmbraPlayerController>(Character->GetController()) : nullptr;
    bWaitingRecoveryTarget=false;
    if (Info->IsNetAuthority() && Controller && Controller->SkillTargeting) Controller->SkillTargeting->EndRecoveryAim(Handle);
    Super::EndAbility(Handle, Info, ActivationInfo, bReplicateEndAbility, bWasCancelled);
    MontageTask = nullptr;
    LeapTask = nullptr;
    ActiveDefinition = nullptr;
    CastDamage = {}; BowAimActor.Reset(); bBowActorTargeted=false;
    if (Controller) Controller->NotifyPrimaryAttackAbilityEnded(bWasCancelled, bExecuteMovement || !bWasCancelled);
}

void UUmbraSweepAbility::IgnoreLeapPawnCollision()
{
    auto* C=Cast<ACharacter>(GetAvatarActorFromActorInfo());
    if (!C || bLeapCollisionIgnored) return;
    bLeapCollisionIgnored=true;
    SavedCapsulePawnResponse=C->GetCapsuleComponent()->GetCollisionResponseToChannel(ECC_Pawn);
    SavedMeshPawnResponse=C->GetMesh()->GetCollisionResponseToChannel(ECC_Pawn);
    C->GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
    C->GetMesh()->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
    for (TActorIterator<APawn> It(GetWorld()); It; ++It)
        if (*It!=C && !C->GetCapsuleComponent()->GetMoveIgnoreActors().Contains(*It))
        { C->GetCapsuleComponent()->IgnoreActorWhenMoving(*It,true); IgnoredLeapPawns.Add(*It); }
}
void UUmbraSweepAbility::RestoreLeapPawnCollision()
{
    if (!bLeapCollisionIgnored) return;
    if (auto* C=Cast<ACharacter>(GetAvatarActorFromActorInfo()))
    {
        C->GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn,SavedCapsulePawnResponse);
        C->GetMesh()->SetCollisionResponseToChannel(ECC_Pawn,SavedMeshPawnResponse);
        for (auto Pawn : IgnoredLeapPawns) if (Pawn.IsValid()) C->GetCapsuleComponent()->IgnoreActorWhenMoving(Pawn.Get(),false);
    }
    IgnoredLeapPawns.Reset(); bLeapCollisionIgnored=false;
}

void UUmbraSweepAbility::InputPressed(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* Info, const FGameplayAbilityActivationInfo ActivationInfo)
{
    if (Info && Info->IsNetAuthority() && IsActive() && ActiveDefinition && ActiveDefinition->bOrbitSword && bOrbitInputReleased)
        Complete();
}

bool UUmbraSweepAbility::CheckSkyRecoveryPath(FVector Start,FVector End) const
{
    auto* C=Cast<ACharacter>(GetAvatarActorFromActorInfo());
    if (!C) return false;
    float R,H; C->GetCapsuleComponent()->GetScaledCapsuleSize(R,H);
    FCollisionQueryParams Q(SCENE_QUERY_STAT(SkyRecoveryPath),false,C);
    for (TActorIterator<APawn> It(GetWorld()); It; ++It) Q.AddIgnoredActor(*It);
    FHitResult Hit;
    return !GetWorld()->SweepSingleByChannel(Hit,Start,End,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(R,H),Q);
}
void UUmbraSweepAbility::BeginSkyRecovery()
{
    auto* C=Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo());
    auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
    if (!C || !ASC || !C->GetCharacterMovement()->IsMovingOnGround()) { Interrupt(); return; }
    SkyRecoveryReturn=C->GetActorLocation();
    SkyRecoveryLanding=SkyRecoveryReturn;
    bWaitingRecoveryTarget=false;
    SkyRecoveryGround=SkyRecoveryReturn-FVector(0,0,C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    float Height;
    if (!UmbraTraversal::ResolveVerticalClearance(C,SkyRecoveryReturn,ActiveDefinition->RecoverySkyHeight,Height)) { Interrupt(); return; }
    bSkyRecoveryStarted=true;
    ASC->CurrentMontageSetPlayRate(0.f);
    ASC->MulticastSkillActiveEffect(ActiveDefinition,false);
    ASC->MulticastRecoveryPhase(ActiveDefinition,1,SkyRecoveryGround, CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
    GetWorld()->GetTimerManager().SetTimer(StrikeTimer,this,&ThisClass::AwaitRecoveryTarget,ActiveDefinition->RecoveryHiddenDuration,false);
}
void UUmbraSweepAbility::BeginRecoveryPull()
{
    auto* C=Cast<ACharacter>(GetAvatarActorFromActorInfo()); if (!C || !ActiveDefinition) return;
    RecoveryPullCenter=C->GetActorLocation()-FVector(0,0,C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    RecoveryPullEndsAt=GetWorld()->GetTimeSeconds()+ActiveDefinition->GetRecoveryPullDuration();
    UpdateRecoveryPull();
    GetWorld()->GetTimerManager().SetTimer(RecoveryPullTimer,this,&ThisClass::UpdateRecoveryPull,.05f,true);
}
void UUmbraSweepAbility::UpdateRecoveryPull()
{
    const float Remaining=RecoveryPullEndsAt-GetWorld()->GetTimeSeconds();
    if (!IsActive() || bEnding || !ActiveDefinition || Remaining<=0)
    { GetWorld()->GetTimerManager().ClearTimer(RecoveryPullTimer); return; }
    auto* C=GetAvatarActorFromActorInfo();
    for (auto* Enemy:AUmbraRecoveryLava::GatherEnemies(GetWorld(),C,RecoveryPullCenter,ActiveDefinition->RecoveryPullRadius,ActiveDefinition->HeightTolerance))
        if (Enemy->CrowdControl && !RecoveryPulledEnemies.Contains(Enemy->CrowdControl)
            && Enemy->CrowdControl->Pull(C,RecoveryPullCenter,Remaining,ActiveDefinition->RecoveryPullSpeed,
                ActiveDefinition->RecoveryPullStopRadius,ActiveDefinition->RecoveryPullAcceleration,true)) RecoveryPulledEnemies.Add(Enemy->CrowdControl);
}
void UUmbraSweepAbility::AwaitRecoveryTarget()
{
    if (!IsActive() || bEnding || !ActiveDefinition) return;
    if (!ActiveDefinition->bRecoveryAimAfterAscent) { DescendSkyRecovery(); return; }
    auto* C=Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo());
    auto* PC=C ? Cast<AUmbraPlayerController>(C->GetController()) : nullptr;
    if (!C || !PC || !PC->SkillTargeting) { Interrupt(); return; }
    IgnoreLeapPawnCollision();
    C->GetCharacterMovement()->StopMovementImmediately();
    C->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
    float Height;
    if (!UmbraTraversal::ResolveVerticalClearance(C,SkyRecoveryReturn,ActiveDefinition->RecoverySkyHeight,Height)) { Interrupt(); return; }
    C->SetActorLocation(SkyRecoveryReturn+FVector(0,0,Height),false,nullptr,ETeleportType::TeleportPhysics);
    bSkyRecoveryTeleported=true; bWaitingRecoveryTarget=true;
    PC->SkillTargeting->BeginRecoveryAim(this,CurrentSpecHandle,ActiveDefinition);
}
bool UUmbraSweepAbility::ConfirmRecoveryTarget(const FVector& Requested,FText& Reason)
{
    if (!IsActive() || bEnding || !bWaitingRecoveryTarget || !CurrentActorInfo->IsNetAuthority()) return false;
    auto* C=Cast<ACharacter>(GetAvatarActorFromActorInfo());
    FVector Ground;
    if (!UUmbraSkillTargetingComponent::EvaluateRecoveryTarget(C,ActiveDefinition,Requested,Ground,Reason)) return false;
    SkyRecoveryGround=Ground;
    SkyRecoveryLanding=Ground+FVector(0,0,C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    bWaitingRecoveryTarget=false;
    DescendSkyRecovery();
    return IsActive() && !bEnding;
}
void UUmbraSweepAbility::CancelRecoveryTarget()
{
    if (IsActive() && bWaitingRecoveryTarget && CurrentActorInfo->IsNetAuthority()) Interrupt();
}
void UUmbraSweepAbility::DescendSkyRecovery()
{
    if (!IsActive() || bEnding || !ActiveDefinition) return;
    auto* C=Cast<AUmbraPlayerCharacter>(GetAvatarActorFromActorInfo());
    auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
    if (!C || !ASC) { Interrupt(); return; }
    float Height;
    const FVector Base=SkyRecoveryLanding+FVector(0,0,2.5f);
    if (!UmbraTraversal::ResolveVerticalClearance(C,Base,ActiveDefinition->RecoverySkyHeight,Height)) { Interrupt(); return; }
    const FVector Sky=Base+FVector(0,0,Height);
    UE_LOG(LogUmbra,Log,TEXT("[SkyRecovery] Descent base=%s height=%.1f duration=%.3f"),*Base.ToString(),Height,ActiveDefinition->RecoveryFallDuration);
    if (!CheckSkyRecoveryPath(Base,Sky)) { Interrupt(); return; }
    IgnoreLeapPawnCollision();
    C->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
    C->SetActorLocation(Sky,false,nullptr,ETeleportType::TeleportPhysics); bSkyRecoveryTeleported=true;
    C->LandedDelegate.AddDynamic(this,&ThisClass::SkyRecoveryLanded);
    ASC->CurrentMontageJumpToSection(TEXT("Fall"));
    const auto* M=ActiveDefinition->Montage.Get();
    const float FallAnimationDuration=M->CompositeSections[M->GetSectionIndex(TEXT("Land"))].GetTime()-M->CompositeSections[M->GetSectionIndex(TEXT("Fall"))].GetTime();
    ASC->CurrentMontageSetPlayRate(FallAnimationDuration/(ActiveDefinition->RecoveryFallDuration+.06f));
    ASC->MulticastRecoveryPhase(ActiveDefinition,2,SkyRecoveryGround, CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
    TargetLeapTask=UAbilityTask_ApplyRootMotionMoveToForce::ApplyRootMotionMoveToForce(this,TEXT("SkyRecovery"),SkyRecoveryLanding+FVector(0,0,2.5f),
        ActiveDefinition->RecoveryFallDuration,false,MOVE_Flying,true,nullptr,ERootMotionFinishVelocityMode::SetVelocity,FVector::ZeroVector,0.f);
    TargetLeapTask->OnTimedOutAndDestinationReached.AddDynamic(this,&ThisClass::TargetLeapArrived);
    TargetLeapTask->OnTimedOut.AddDynamic(this,&ThisClass::Interrupt); TargetLeapTask->ReadyForActivation();
    GetWorld()->GetTimerManager().SetTimer(FinishTimer,this,&ThisClass::Interrupt,ActiveDefinition->RecoveryFallDuration+2.f,false);
}
void UUmbraSweepAbility::SkyRecoveryLanded(const FHitResult& Hit)
{
    if (!IsActive() || bEnding || bLanded || !ActiveDefinition) return;
    auto* Character=Cast<ACharacter>(GetAvatarActorFromActorInfo());
    // A capsule contacts a slope off-center. Validate the actor's horizontal landing and the
    // physical floor height separately; comparing the contact XY rejects ordinary uneven floors.
    if (!Character || !Character->GetCharacterMovement()->IsWalkable(Hit)
        || FVector::DistSquared2D(Character->GetActorLocation(),SkyRecoveryGround)>FMath::Square(5.f)
        || FMath::Abs(Hit.ImpactPoint.Z-SkyRecoveryGround.Z)>12.f)
    {
        UE_LOG(LogUmbra,Log,TEXT("[SkyRecovery] Rejected contact=%s expected=%s component=%s"),*Hit.ImpactPoint.ToString(),*SkyRecoveryGround.ToString(),*GetNameSafe(Hit.GetComponent()));
        Interrupt(); return;
    }
    // Keep damage, healing presentation and the marker centered on the accepted ground selection.
    bLanded=true;
    GetWorld()->GetTimerManager().ClearTimer(FinishTimer);
    RestoreLeapPawnCollision();
    auto* ASC=Cast<UUmbraAbilitySystemComponent>(GetAbilitySystemComponentFromActorInfo());
    ASC->MulticastRecoveryPhase(ActiveDefinition,0,SkyRecoveryGround, CastDamage.bHasEnchantment && CastDamage.Element==EUmbraWeaponDamageType::Fire);
    ASC->CurrentMontageJumpToSection(TEXT("Land")); ASC->CurrentMontageSetPlayRate(ActiveDefinition->PlayRate);
    auto Heal=ASC->MakeOutgoingSpec(UUmbraSkillHealEffect::StaticClass(),1.f,ASC->MakeEffectContext());
    Heal.Data->SetSetByCallerMagnitude(FName(TEXT("SkillHeal")),ASC->ScaleActiveHealing(ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute())*ActiveDefinition->HealMaxHealthFraction));
    ASC->ApplyGameplayEffectSpecToSelf(*Heal.Data.Get());
    PulsesRemaining=1; DamagePulse();
    if (ActiveDefinition->bRecoveryLava)
    {
        FActorSpawnParameters Params; Params.Owner=GetAvatarActorFromActorInfo();
        Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        if (auto* Lava=GetWorld()->SpawnActor<AUmbraRecoveryLava>(AUmbraRecoveryLava::StaticClass(),Params))
            Lava->Initialize(ASC,ActiveDefinition,SkyRecoveryGround,GetAbilityLevel(),CastDamage);
    }
    UE_LOG(LogUmbra,Log,TEXT("[SkyRecovery] Landed ground=%s"),*SkyRecoveryGround.ToString());
    GetWorld()->GetTimerManager().SetTimer(FinishTimer,this,&ThisClass::Complete,2.f,false);
}
