#include "Skills/UmbraSweepDefinition.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Animation/AnimMontage.h"
#include "Curves/CurveVector.h"
#include "GameplayEffect.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "HAL/IConsoleManager.h"

bool FUmbraSkillSlot::ResolveEquipmentSlot(EUmbraEquipmentSlot& OutSlot) const
{
    const FGameplayTag Inputs[] = {UmbraGameplayTags::Input_Skill_One, UmbraGameplayTags::Input_Skill_Two,
        UmbraGameplayTags::Input_Skill_Three, UmbraGameplayTags::Input_Skill_Four,
        UmbraGameplayTags::Input_Skill_Five, UmbraGameplayTags::Input_Skill_Six};
    const EUmbraEquipmentSlot Slots[] = {EUmbraEquipmentSlot::MainHand, EUmbraEquipmentSlot::OffHand,
        EUmbraEquipmentSlot::Head, EUmbraEquipmentSlot::Chest, EUmbraEquipmentSlot::Hands, EUmbraEquipmentSlot::Legs};
    for (int32 Index = 0; Index < UE_ARRAY_COUNT(Inputs); ++Index)
        if (InputTag == Inputs[Index]) { OutSlot = Slots[Index]; return true; }
    return false;
}

static TAutoConsoleVariable<int32> CVarIgnoreSkillCooldowns(TEXT("umbra.Skills.IgnoreCooldowns"), 0,
    TEXT("Prototype: 1 bypasses skill cooldown checks/application/UI; costs and action locks still apply."));

bool UmbraSkills::AreCooldownsEnabled()
{
    return CVarIgnoreSkillCooldowns.GetValueOnGameThread() == 0;
}

bool UUmbraSweepDefinition::Validate(FString& Reason) const
{
    if (!FMath::IsFinite(ArrowArcHeight) || ArrowArcHeight<0.f || ArrowArcHeight>40.f
        || !FMath::IsFinite(ArrowLateralSpread) || ArrowLateralSpread<0.f || ArrowLateralSpread>40.f)
    { Reason=TEXT("Arrow path offsets must be finite and between 0 and 40 cm."); return false; }
    if(!FMath::IsFinite(WaveImpactDepth)||WaveImpactDepth<0.f||WaveImpactDepth>500.f)
    {Reason=TEXT("WaveImpactDepth must be between 0 and 500 cm.");return false;}
    if (bEnableBranches && (!UmbraSkillBranches::Supports(this) || !bUseLevelDamage || !BranchTuning.IsValid()))
    { Reason=TEXT("Branches require an authored level-damage directional wave/orbit and valid tuning."); return false; }
    if (IsBowSkill() && (ArrowCount<1 || ArrowCount>8 || !FMath::IsFinite(ArrowInterval) || ArrowInterval<.1f
        || !FMath::IsFinite(RainDelay) || RainDelay<.05f || RainDelay>5.f || !ProjectileMesh
        || !FMath::IsFinite(ProjectileInitialSpeed) || ProjectileInitialSpeed<=0.f || ProjectileInitialSpeed>10000.f
        || !FMath::IsFinite(ProjectileRadius) || ProjectileRadius<=0.f || ProjectileRadius>100.f
        || !FMath::IsFinite(ProjectileLifetime) || ProjectileLifetime<=0.f || ProjectileLifetime>10.f
        || ArrowMeshRotation.ContainsNaN() || !bQuickCast || !bTargetedDirection))
    { Reason=TEXT("Invalid bow release, flight, mesh or targeting configuration."); return false; }
    if(Execution==EUmbraSkillExecution::HealingPotion || Execution==EUmbraSkillExecution::BlinkDash)
    {
        const bool Valid=!SkillId.IsNone() && !DisplayName.IsEmpty() && CooldownTag.IsValid()
            && CooldownTag.ToString().StartsWith(TEXT("Cooldown.Skill.")) && ResourceCost==0.f
            && FMath::IsFinite(CooldownSeconds)
            && (Execution==EUmbraSkillExecution::BlinkDash ? CooldownSeconds>=0.f : CooldownSeconds>0.f)
            && FMath::IsFinite(DashDistance) && DashDistance>=30.f && DashDistance<=1500.f
            && FMath::IsFinite(DashDuration) && DashDuration>=.08f && DashDuration<=1.f;
        Reason=Valid?TEXT(""):TEXT("Invalid survival skill identity, cooldown or movement parameters.");return Valid;
    }
    if(bUseSchoolBuffGrowth)
        for(int32 Rank=1;Rank<=5;++Rank)
        {
            const auto Valid=[](float V){return FMath::IsFinite(V) && V>=0.f;};
            if(Execution==EUmbraSkillExecution::Guard && (!Valid(GuardBase.GetValueAtLevel(Rank)) || !Valid(GuardHealthFraction.GetValueAtLevel(Rank)) || !Valid(GuardArmorHealthFraction.GetValueAtLevel(Rank)) || !Valid(GuardElementResistance.GetValueAtLevel(Rank)) || GuardElementResistance.GetValueAtLevel(Rank)>1.f))
            {Reason=TEXT("Invalid guard school growth at a supported rank.");return false;}
            if(Execution==EUmbraSkillExecution::BattleFocus && (!Valid(FocusCriticalGrowth.GetValueAtLevel(Rank)) || FocusCriticalGrowth.GetValueAtLevel(Rank)>1.f || !Valid(FocusAttackSpeedGrowth.GetValueAtLevel(Rank)) || !Valid(FocusEnchantmentAP.GetValueAtLevel(Rank))))
            {Reason=TEXT("Invalid focus school growth at a supported rank.");return false;}
        }
    if (bUseLevelDamage && (Execution == EUmbraSkillExecution::Guard || Execution == EUmbraSkillExecution::BattleFocus))
    { Reason=TEXT("Guard and focus do not support level damage enchantments yet."); return false; }
    if (bLeapRockSmash && (!FMath::IsFinite(RockPitRadius+RockCrackHalfWidth+RockRingInnerRadius+RockCrackDelay+RockCrackDuration+RockLaunchHorizontal+RockLaunchVertical)
        || RockPitRadius<=0 || RockCrackHalfWidth<=0 || RockRingInnerRadius<=RockPitRadius
        || RockRingInnerRadius*EffectScale.X>=Radius || RockCrackDelay<=0 || RockCrackDuration<=0
        || RockLaunchHorizontal<0 || RockLaunchVertical<0 || EffectScale.X<=0 || !FMath::IsNearlyEqual(EffectScale.X,EffectScale.Y)))
    { Reason=TEXT("RockSmash requires ordered pit/ring radii, positive timing and uniform XY scale."); return false; }
    if (bLeapRockSmash && (bLeapGroundCrack || !bTargetedLeap || !StrikeVisualClass
        || LeapContactOffset.ContainsNaN() || LeapContactOffset.Size2D()>400.f || LeapContactOffset.Z!=0.f || ArcDegrees!=360.f))
    { Reason=TEXT("RockSmash requires an exclusive radial targeted leap and calibrated contact."); return false; }
    if (bLeapGroundCrack && (!bTargetedLeap || !StrikeVisualClass || !LeapImpactIndicatorMaterial
        || !FMath::IsFinite(LeapCrackLength) || LeapCrackLength <= 0.f || LeapCrackLength > 2000.f
        || !FMath::IsFinite(LeapCrackHalfWidth) || LeapCrackHalfWidth <= 0.f || LeapCrackHalfWidth > Radius
        || LeapContactOffset.ContainsNaN() || LeapContactOffset.Size2D() > 400.f || LeapContactOffset.Z != 0.f))
    { Reason=TEXT("Ground crack requires a targeted leap, visual/preview assets and bounded world-space footprint."); return false; }
    if (StrikeVisualClass && (StrikeEffect || StrikeNiagara || !FMath::IsFinite(StrikeVisualLifetime) || StrikeVisualLifetime<=0.f || StrikeVisualLifetime>30.f))
    { Reason=TEXT("Impact Blueprint requires an exclusive presentation and bounded lifetime."); return false; }
    if (RecoveryTeleportCurves && (!bSkyRecovery || !FMath::IsFinite(RecoveryMaterialStartTime)
        || RecoveryMaterialStartTime<0.f || RecoveryMaterialStartTime>=RecoveryVanishTime
        || RecoveryTeleportMaterials.Contains(nullptr) || !RecoveryAscendNiagara
        || !FMath::IsFinite(RecoveryAscendStartTime) || RecoveryAscendStartTime<0.f || RecoveryAscendStartTime>=RecoveryVanishTime))
    { Reason=TEXT("Teleport presentation requires valid optional materials and ascent before vanish."); return false; }
    if (bRecoveryLava && (!bSkyRecovery || !bRecoveryAimAfterAscent || !TargetIndicatorMaterial
        || !FMath::IsFinite(RecoveryPullRadius) || RecoveryPullRadius<Radius || RecoveryPullRadius>3000.f
        || !FMath::IsFinite(RecoveryPullStopRadius) || RecoveryPullStopRadius<50.f || RecoveryPullStopRadius>=Radius
        || !FMath::IsFinite(RecoveryPullSpeed) || RecoveryPullSpeed<=0 || RecoveryPullSpeed>3000.f
        || !FMath::IsFinite(RecoveryPullAcceleration) || RecoveryPullAcceleration<=0 || RecoveryPullAcceleration>20000.f
        || !FMath::IsFinite(RecoveryPullDuration) || RecoveryPullDuration<=0 || RecoveryPullDuration>3.f
        || !FMath::IsFinite(RecoveryKnockdownDuration) || RecoveryKnockdownDuration<=0 || RecoveryKnockdownDuration>5.f
        || !FMath::IsFinite(RecoveryLavaDuration) || RecoveryLavaDuration<=0 || RecoveryLavaDuration>15.f
        || !FMath::IsFinite(RecoveryBurnInterval) || RecoveryBurnInterval<.1f || RecoveryBurnInterval>RecoveryLavaDuration
        || !FMath::IsFinite(RecoveryBurnBaseDPS) || RecoveryBurnBaseDPS<0
        || !FMath::IsFinite(RecoveryBurnAPCoefficient) || RecoveryBurnAPCoefficient<0
        || !FMath::IsFinite(RecoveryEruptionDelay) || RecoveryEruptionDelay<=0 || RecoveryEruptionDelay>=RecoveryLavaDuration
        || !FMath::IsFinite(RecoveryLaunchVertical) || RecoveryLaunchVertical<=0 || RecoveryLaunchVertical>2000.f))
    { Reason=TEXT("Invalid recovery pull, control or lava phase configuration."); return false; }
    if (bRecoveryAimAfterAscent && (!bSkyRecovery || !TargetIndicatorMaterial || ResourceCost!=0.f))
    { Reason=TEXT("Post-ascent targeting requires sky recovery, an indicator material and zero resource cost."); return false; }
    // Ascent VFX is optional presentation; removing an asset must not disable the skill.
    if (bSkyRecovery && (Execution != EUmbraSkillExecution::StoneRecovery || !Montage
        || Montage->GetSectionIndex(TEXT("Fall")) == INDEX_NONE || Montage->GetSectionIndex(TEXT("Land")) == INDEX_NONE
        || !FMath::IsFinite(RecoveryVanishTime) || RecoveryVanishTime<=0.f || RecoveryVanishTime>=Montage->GetAnimCompositeSection(Montage->GetSectionIndex(TEXT("Fall"))).GetTime()
        || !FMath::IsFinite(RecoveryHiddenDuration) || RecoveryHiddenDuration<.1f || RecoveryHiddenDuration>5.f
        || !FMath::IsFinite(RecoverySkyHeight) || RecoverySkyHeight<1000.f || RecoverySkyHeight>5000.f
        || !FMath::IsFinite(RecoveryFallDuration) || RecoveryFallDuration<.3f || RecoveryFallDuration>3.f
        || (RecoveryAscendNiagara && (RecoveryAscendScale.ContainsNaN() || RecoveryAscendScale.GetMin()<=0.f))))
    { Reason=TEXT("Invalid staged sky recovery montage, timings or effect scale."); return false; }

    if (bOrbitSword && (!FMath::IsFinite(OrbitDuration) || OrbitDuration < .1f || !OrbitSwordMesh || !FMath::IsFinite(OrbitPeriod) || OrbitPeriod < .2f || !FMath::IsFinite(OrbitRadius) || OrbitRadius < 40.f || !FMath::IsFinite(OrbitHeight) || OrbitHitRadius < 5.f)) { Reason=TEXT("Invalid orbit sword configuration."); return false; }
    if (!FMath::IsFinite(WindupEndTime) || !FMath::IsFinite(WindupDuration) || WindupEndTime < 0.f
        || WindupDuration < 0.f || WindupDuration > 3.f
        || ((WindupEndTime > 0.f || WindupDuration > 0.f) && (Execution != EUmbraSkillExecution::Projectile
            || WindupEndTime <= 0.f || WindupDuration < .05f || WindupEndTime >= StrikeTime
            || !Montage || StrikeTime >= Montage->GetPlayLength())))
    { Reason = TEXT("Projectile windup requires a positive duration and 0 < WindupEndTime < StrikeTime < montage length."); return false; }
    if (bScaleCastWithAttackSpeed && (Execution != EUmbraSkillExecution::Projectile || WindupDuration <= 0.f
        || CastPhaseMinimumSeconds.ContainsNaN() || CastPhaseMinimumSeconds.GetMin() < .02f
        || bUseBowPhaseTimeline || bSkyRecovery))
    { Reason=TEXT("Attack-speed phases require a staged projectile and positive readable phase minima (at least 0.02 seconds)."); return false; }
    if (!FMath::IsFinite(MobileCastMoveSpeedMultiplier) || MobileCastMoveSpeedMultiplier < .1f || MobileCastMoveSpeedMultiplier > 1.f)
    { Reason=TEXT("Mobile cast movement multiplier must be between 0.1 and 1."); return false; }
    if (bTogglePrimaryAttackMode && (!bQuickCast || !bTargetedDirection || (Execution!=EUmbraSkillExecution::Projectile && Execution!=EUmbraSkillExecution::RapidFire && Execution!=EUmbraSkillExecution::PenetratingShot)))
    { Reason=TEXT("Primary attack mode requires a quick-cast directional projectile."); return false; }
    if (bShowProjectilePrediction && (!bQuickCast || !bTargetedDirection || Execution!=EUmbraSkillExecution::Projectile || !TargetIndicatorMaterial))
    { Reason=TEXT("Projectile prediction requires a quick-cast directional projectile and indicator material."); return false; }
    if (bQuickCast && !bTargetedDirection)
    { Reason = TEXT("Quick cast requires directional targeting."); return false; }
    if (bTargetedDirection && (bTargetedLeap || (!bQuickCast && !TargetIndicatorMaterial) || (ResourceCost != 0.f && !IsBowSkill())
        || (Execution != EUmbraSkillExecution::Sector && Execution != EUmbraSkillExecution::LinearWave && Execution != EUmbraSkillExecution::Projectile && !IsBowSkill())
        || !FMath::IsFinite(TargetLineLength) || TargetLineLength <= 0.f || TargetLineLength > 2000.f
        || !FMath::IsFinite(TargetLineHalfWidth) || TargetLineHalfWidth <= 0.f || TargetLineHalfWidth > 500.f
        || !FMath::IsFinite(TargetWaveSpeed) || TargetWaveSpeed < 100.f || TargetWaveSpeed > 5000.f))
    { Reason = TEXT("Directional prototype requires a valid shape/material and zero cost."); return false; }
    if (bTargetedDirection && Execution == EUmbraSkillExecution::Projectile
        && (ProjectileTurnRate != 0.f || ProjectileAcceleration != 0.f || ProjectileInitialSpeed != ProjectileMaxSpeed))
    { Reason=TEXT("Targeted projectile strip requires a straight constant-speed wave."); return false; }
    if (bDistanceScaledLeap && (!bTargetedLeap || !FMath::IsFinite(TargetLeapMinHeight) || TargetLeapMinHeight <= 0.f || TargetLeapMinHeight > LeapHeight))
    { Reason=TEXT("Distance-scaled leap needs a valid minimum height and targeted leap."); return false; }
    if (bTargetedLeap && (Execution != EUmbraSkillExecution::LeapSlam || !TargetLeapCurve || !TargetIndicatorMaterial
        || ResourceCost != 0.f || !FMath::IsFinite(TargetMaxHeightDifference) || TargetMaxHeightDifference < 0.f || TargetMaxHeightDifference > 500.f))
    { Reason = TEXT("Targeted leap requires curve/material, bounded height and zero prototype cost."); return false; }
    if (!FMath::IsFinite(SkillSoundVolume) || SkillSoundVolume < 0.f || SkillSoundVolume > 2.f
        || !FMath::IsFinite(SkillVoiceVolume) || SkillVoiceVolume < 0.f || SkillVoiceVolume > 2.f
        || (Execution == EUmbraSkillExecution::SwordStorm && ResolveVoice))
    { Reason = TEXT("Invalid audio gain or repeated voice on storm pulses; use CastVoice for storm."); return false; }
    for (const auto& Entry : ProjectileSchoolVisuals)
        if (Entry.Value.VisualClass && (!FMath::IsFinite(Entry.Value.ReferenceWidth)
            || Entry.Value.ReferenceWidth < 1.f || Entry.Value.Rotation.ContainsNaN()))
        { Reason = TEXT("School projectile visual requires finite rotation and a positive reference width."); return false; }
    if (ProjectileVisualClass && (ProjectileEffect || ProjectileNiagara || ProjectileMesh
        || !FMath::IsFinite(ProjectileVisualReferenceWidth) || ProjectileVisualReferenceWidth < 1.f
        || ProjectileVisualRotation.ContainsNaN()))
    { Reason = TEXT("Projectile Blueprint requires exclusive presentation and a positive reference width."); return false; }
    if ((ActiveEffect && ActiveNiagara) || (StrikeEffect && StrikeNiagara)
        || (ProjectileEffect && ProjectileNiagara) || (ImpactEffect && ImpactNiagara))
    { Reason = TEXT("Choose either Cascade or Niagara for each presentation phase."); return false; }
    if (SkillId.IsNone() || DisplayName.IsEmpty() || !CooldownTag.IsValid()
        || !CooldownTag.ToString().StartsWith(TEXT("Cooldown.Skill.")) || !Montage)
    { Reason = TEXT("Identity, skill cooldown tag and montage are required."); return false; }
    if (!FMath::IsFinite(PlayRate) || PlayRate < 0.1f || PlayRate > 3.f
        || !FMath::IsFinite(StrikeTime) || StrikeTime <= 0.f || StrikeTime >= Montage->GetPlayLength()
        || !FMath::IsFinite(Radius) || Radius <= 0.f || Radius > 2000.f
        || !FMath::IsFinite(ArcDegrees) || ArcDegrees <= 0.f || ArcDegrees > 360.f
        || !FMath::IsFinite(HeightTolerance) || HeightTolerance <= 0.f
        || !FMath::IsFinite(ResourceCost) || ResourceCost < 0.f
        || !FMath::IsFinite(CooldownSeconds) || CooldownSeconds < 0.f
        || (CooldownSeconds==0.f && Execution!=EUmbraSkillExecution::RapidFire && Execution!=EUmbraSkillExecution::PenetratingShot)
        || EffectOffset.ContainsNaN() || EffectRotation.ContainsNaN() || EffectScale.ContainsNaN()
        || EffectScale.GetMin() <= 0.f)
    { Reason = TEXT("Invalid timing, sector, cost, cooldown or presentation transform."); return false; }
    if (Execution != EUmbraSkillExecution::Guard && Execution != EUmbraSkillExecution::BattleFocus
        && !bUseLevelDamage && Damage.Typed.Model == EUmbraDamageModel::Legacy && !DamageEffect)
    { Reason = TEXT("Legacy damage requires an execution effect."); return false; }
    if (ActiveEffectOffset.ContainsNaN() || ActiveEffectScale.ContainsNaN() || ActiveEffectScale.GetMin() <= 0.f
        || (Execution == EUmbraSkillExecution::SwordStorm && (PulseCount < 1 || PulseCount > 20
            || !FMath::IsFinite(PulseInterval) || PulseInterval < .1f || PulseInterval > 5.f))
        || (Execution == EUmbraSkillExecution::Guard && (!FMath::IsFinite(GuardDuration) || GuardDuration <= 0.f || GuardDuration > 30.f
            || !FMath::IsFinite(GuardShieldFraction) || GuardShieldFraction <= 0.f || GuardShieldFraction > 1.f
            || !FMath::IsFinite(GuardArmor) || GuardArmor < 0.f || !FMath::IsFinite(GuardPhysicalResistance) || GuardPhysicalResistance < 0.f))
        || (Execution == EUmbraSkillExecution::LeapSlam && (!FMath::IsFinite(LeapDistance) || LeapDistance <= 0.f || LeapDistance > 1500.f
            || !FMath::IsFinite(LeapHeight) || LeapHeight <= 0.f || LeapHeight > 1000.f
            || !FMath::IsFinite(LeapDuration) || LeapDuration < .2f || LeapDuration > 3.f))
        || (Execution == EUmbraSkillExecution::StoneRecovery && (!FMath::IsFinite(HealMaxHealthFraction)
            || HealMaxHealthFraction <= 0.f || HealMaxHealthFraction > 1.f)))
    { Reason = TEXT("Invalid execution-specific parameters."); return false; }
    if (Execution == EUmbraSkillExecution::BattleFocus && (!FMath::IsFinite(FocusDuration) || FocusDuration <= 0.f || FocusDuration > 30.f
        || !FMath::IsFinite(FocusCriticalChance) || FocusCriticalChance <= 0.f || FocusCriticalChance > 1.f))
    { Reason = TEXT("Invalid focus duration or critical chance."); return false; }
    Reason.Reset();
    if (Execution == EUmbraSkillExecution::Projectile &&
        (!FMath::IsFinite(ProjectileInitialSpeed) || ProjectileInitialSpeed <= 0.f || ProjectileInitialSpeed > 10000.f
        || !FMath::IsFinite(ProjectileMaxSpeed) || ProjectileMaxSpeed < ProjectileInitialSpeed || ProjectileMaxSpeed > 10000.f
        || !FMath::IsFinite(ProjectileAcceleration) || ProjectileAcceleration < 0.f || ProjectileAcceleration > 20000.f
        || !FMath::IsFinite(ProjectileAccelerationDelay) || ProjectileAccelerationDelay < 0.f
        || !FMath::IsFinite(ProjectileLifetime) || ProjectileLifetime <= 0.f || ProjectileLifetime > 10.f
        || !FMath::IsFinite(ProjectileRadius) || ProjectileRadius <= 0.f || ProjectileRadius > 100.f
        || !FMath::IsFinite(ProjectileTurnRate) || ProjectileTurnRate < 0.f || ProjectileTurnRate > 360.f
        || !FMath::IsFinite(ProjectileHalfWidth) || ProjectileHalfWidth < 0.f || ProjectileHalfWidth > 300.f
        || ProjectileMeshScale.ContainsNaN() || ProjectileMeshScale.GetMin() <= 0.f
        || (!ProjectileEffect && !ProjectileNiagara && !ProjectileMesh && !ProjectileVisualClass) || (!ImpactEffect && !ImpactNiagara)))
    { Reason = TEXT("Invalid projectile movement or missing flight/impact presentation."); return false; }
    return true;
}

FVector UUmbraSweepDefinition::GetCastPhaseDurations(float AttackSpeed) const
{
    const float Speed = FMath::IsFinite(AttackSpeed) ? FMath::Clamp(AttackSpeed, .2f, 10.f) : 1.f;
    // Sustained cadence has no fixed phase floors. First-entry readability is applied by the ability only.
    return FVector(WindupDuration / Speed, (StrikeTime - WindupEndTime) / PlayRate / Speed,
        (Montage ? Montage->GetPlayLength() - StrikeTime : 0.f) / PlayRate / Speed);
}

float UUmbraSweepDefinition::GetInitialPlayRate() const
{
    return WindupEndTime > 0.f && WindupDuration > 0.f ? WindupEndTime / WindupDuration : PlayRate;
}

float UUmbraSweepDefinition::GetReleaseDelay() const
{
    return WindupEndTime > 0.f && WindupDuration > 0.f
        ? WindupDuration + (StrikeTime - WindupEndTime) / PlayRate : StrikeTime / PlayRate;
}

bool UUmbraSweepDefinition::ContainsTarget(const FVector& Origin, const FVector& Forward, const FVector& Target) const
{
    const FVector Delta = Target - Origin;
    if (bLeapGroundCrack)
    {
        const FVector Direction = Forward.GetSafeNormal2D();
        const float Along = FVector::DotProduct(Delta, Direction);
        const float Across = FVector::DotProduct(Delta, FVector(-Direction.Y, Direction.X, 0));
        return !Delta.ContainsNaN() && FMath::Abs(Delta.Z) <= HeightTolerance
            && (Delta.SizeSquared2D() <= FMath::Square(Radius)
                || (Along >= 0.f && Along <= LeapCrackLength && FMath::Abs(Across) <= LeapCrackHalfWidth));
    }
    if (bTargetedDirection && UsesLineTargeting())
    {
        const FVector Direction = Forward.GetSafeNormal2D();
        const float Along = FVector::DotProduct(Delta, Direction);
        const float Across = FVector::DotProduct(Delta, FVector(-Direction.Y, Direction.X, 0));
        return !Delta.ContainsNaN() && FMath::Abs(Delta.Z) <= HeightTolerance
            && Along >= 0.f && Along <= TargetLineLength && FMath::Abs(Across) <= TargetLineHalfWidth;
    }
    if (Delta.ContainsNaN() || FMath::Abs(Delta.Z) > HeightTolerance || Delta.SizeSquared2D() > FMath::Square(Radius)) return false;
    return Delta.IsNearlyZero() || Delta.SizeSquared2D() < KINDA_SMALL_NUMBER
        || FVector::DotProduct(Forward.GetSafeNormal2D(), Delta.GetSafeNormal2D())
            >= FMath::Cos(FMath::DegreesToRadians(ArcDegrees * 0.5f)) - KINDA_SMALL_NUMBER;
}

float UUmbraSweepDefinition::GetStormPulseInterval() const
{
    if (bSyncStormToAnimation && Montage && !Montage->SlotAnimTracks.IsEmpty()
        && !Montage->SlotAnimTracks[0].AnimTrack.AnimSegments.IsEmpty())
    {
        const auto& Segment = Montage->SlotAnimTracks[0].AnimTrack.AnimSegments[0];
        const float Cycle = (Segment.AnimEndTime - Segment.AnimStartTime)
            / FMath::Max(.01f, FMath::Abs(Segment.AnimPlayRate) * PlayRate);
        return FMath::Max(.1f, Cycle / FMath::Clamp(StormPulsesPerCycle, 1, 8));
    }
    return PulseInterval;
}

FVector UUmbraSweepDefinition::GetTargetLeapOffset(float Time, float Distance) const
{
    if (!bDistanceScaledLeap) return TargetLeapCurve ? TargetLeapCurve->GetVectorValue(Time) : FVector::ZeroVector;
    const float Height=FMath::Lerp(TargetLeapMinHeight,LeapHeight,FMath::Clamp(Distance/LeapDistance,0.f,1.f));
    return FVector(0,0,4.f*Time*(1.f-Time)*Height);
}
UCurveVector* UUmbraSweepDefinition::MakeTargetLeapCurve(UObject* Outer, float Distance) const
{
    if (!bDistanceScaledLeap) return TargetLeapCurve;
    auto* Curve=NewObject<UCurveVector>(Outer);
    for (int32 I=0; I<=48; ++I)
    {
        const float T=float(I)/48.f;
        const FVector Offset=GetTargetLeapOffset(T,Distance);
        for (int32 Axis=0; Axis<3; ++Axis)
        {
            const FKeyHandle Key=Curve->FloatCurves[Axis].AddKey(T,Offset[Axis]);
            Curve->FloatCurves[Axis].SetKeyInterpMode(Key,RCIM_Linear);
        }
    }
    return Curve;
}

FVector UUmbraSweepDefinition::GetLeapImpactOrigin(const FVector& Landing, const FVector& Facing) const
{
    return UsesLeapContactFootprint() ? Landing + Facing.GetSafeNormal2D().Rotation().RotateVector(LeapContactOffset) : Landing;
}

float UUmbraSweepDefinition::GetImpactQueryRadius() const
{
    return bLeapGroundCrack ? FMath::Max(Radius,FMath::Sqrt(FMath::Square(LeapCrackLength)+FMath::Square(LeapCrackHalfWidth))) : Radius;
}

bool UUmbraSweepDefinition::ContainsRockPhase(const FVector& Center, const FVector& Facing, const FVector& Target, int32 Phase, float Progress) const
{
    const FVector Delta=Target-Center, F=Facing.GetSafeNormal2D();
    if (FMath::Abs(Delta.Z)>HeightTolerance || Delta.SizeSquared2D()>FMath::Square(Radius)) return false;
    const FVector2D P(FVector::DotProduct(Delta,F)/EffectScale.X, FVector::DotProduct(Delta,FVector(-F.Y,F.X,0))/EffectScale.X);
    if (Phase==0) return P.SizeSquared()<=FMath::Square(RockPitRadius);
    if (Phase==2) return P.SizeSquared()>=FMath::Square(RockRingInnerRadius);
    if (Phase!=1 || Progress<=0) return false;
    // Authored Decal_Crack centres, identical to M_TargetRockSmash's straight strips.
    const FVector2D Paths[]={{0,-230},{195.241929,160.21079},{-198.988432,141.536085}};
    for (int32 I=0;I<3;++I)
    {
        const FVector2D Dir=Paths[I].GetSafeNormal(), Side(-Dir.Y,Dir.X);
        const float End=Paths[I].Size()*1.88f;
        const float Along=FVector2D::DotProduct(P,Dir);
        if (Along>=130.f && Along<=FMath::Lerp(130.f,End,FMath::Clamp(Progress,0.f,1.f))
            && FMath::Abs(FVector2D::DotProduct(P,Side))<=RockCrackHalfWidth) return true;
    }
    return false;
}

float UmbraSkills::ReadResourceCost(const UUmbraSweepDefinition* Definition,const UAbilitySystemComponent* ASC)
{
    if (!Definition) return 0.f;
    return Definition->ResourceCost * (1.f-FMath::Clamp(ASC ? ASC->GetNumericAttribute(UUmbraAttributeSet::GetResourceCostReductionAttribute()) : 0.f,0.f,.40f));
}
