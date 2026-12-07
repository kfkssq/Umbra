#include "Skills/UmbraSkillPreview.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystemComponent.h"
#include "Engine/CurveTable.h"

static bool ReadSkillEndpoints(const FUmbraSkillSlot& SkillSlot, UAbilitySystemComponent* Source,
    TArray<FUmbraSkillPreviewChannel>& Out, bool bNext)
{
    Out.Reset();
    const auto* D = SkillSlot.Definition.Get();
    if (!D || !Source || !Source->GetSet<UUmbraAttributeSet>()) return false;
    float Level = 0.f;
    for (const auto& Spec : Source->GetActivatableAbilities())
        if (Spec.SourceObject.Get() == D && Spec.GetDynamicSpecSourceTags().HasTagExact(SkillSlot.InputTag))
        { Level = Spec.Level; break; }
    if (Level < 1.f) return false;
    if (bNext)
    {
        if (!D->bUseLevelDamage) return false;
        FUmbraSkillDamageSnapshot Current;
        if (!UmbraSkillDamage::Capture(D,Source,SkillSlot.InputTag,Level,Current) || !Current.bEnabled) return false;
        bool bHasCurve=false;
        const auto Covered=[&](const FScalableFloat& V)
        {
            // Registry-backed values require their own explicit range contract; do not assume coverage.
            if (V.RegistryType.IsValid()) return false;
            if (!V.Curve.CurveTable && V.Curve.RowName.IsNone()) return true;
            if (!V.Curve.CurveTable || V.Curve.RowName.IsNone()) return false;
            const auto* Curve=V.Curve.CurveTable->FindCurve(V.Curve.RowName,TEXT("SkillPreview"),false);
            if (!Curve || Curve->GetNumKeys()<2) return false;
            float First,Last;Curve->GetTimeRange(First,Last);bHasCurve=true;
            return Level>=First && Level+1.f<=Last;
        };
        const auto FormulaCovered=[&](const FUmbraSkillDamageFormula& F)
        {
            return Covered(F.Minimum)&&Covered(F.Maximum)&&Covered(F.PowerCoefficient)
                && (F.Delivery!=EUmbraEnchantmentDelivery::Periodic || (Covered(F.Duration)&&Covered(F.Interval)));
        };
        if (!Covered(D->EnchantmentExtraAP) || !FormulaCovered(D->BaseHitDamage)) return false;
        if (Current.bHasEnchantment)
        {
            const auto* F=D->EnchantmentDamage.Find(Current.Element);
            if (!F || !FormulaCovered(*F)) return false;
        }
        if (!bHasCurve) return false;
        if(D->bRecoveryLava && D->bUseLavaTotalGrowth && (!Covered(D->LavaTotalBase) || !Covered(D->LavaTotalAPCoefficient))) return false;
        if(Level>=5.f)return false;
        Level+=1.f;
    }
    if (D->Execution == EUmbraSkillExecution::Guard || D->Execution == EUmbraSkillExecution::BattleFocus) return true;
    const float AD = Source->GetNumericAttribute(UUmbraAttributeSet::GetAttackPowerAttribute());
    const float AP = Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute());
    if (!FMath::IsFinite(AD) || !FMath::IsFinite(AP) || AD < 0 || AP < 0) return false;
    FUmbraSkillDamageSnapshot Cast;
    if (!UmbraSkillDamage::Capture(D, Source, SkillSlot.InputTag, Level, Cast)) return false;
    if (Cast.bEnabled)
    {
        const auto Add = [&](const FUmbraResolvedSkillDamage& F, EUmbraWeaponDamageType Type, bool Magical)
        {
            auto& C = Out.AddDefaulted_GetRef(); C.Type = Type;
            C.ADCoefficient = Magical ? 0.f : F.Coefficient; C.APCoefficient = Magical ? F.Coefficient : 0.f;
            C.Minimum = double(F.Minimum) + double(Magical ? AP : AD) * F.Coefficient;
            C.Maximum = double(F.Maximum) + double(Magical ? AP : AD) * F.Coefficient;
            if (Magical) { C.ADCoefficient = F.AdditionalAD; C.Minimum += AD * F.AdditionalAD; C.Maximum += AD * F.AdditionalAD; }
        };
        Add(Cast.Physical, Cast.PhysicalType, false);
        if (Cast.bHasEnchantment)
        {
            Add(Cast.Enchantment, Cast.Element, true);
            auto& C = Out.Last(); C.SourceId=TEXT("Enchantment"); C.bPeriodic = Cast.EnchantmentDelivery == EUmbraEnchantmentDelivery::Periodic;
            C.Duration = Cast.PeriodicDuration; C.Interval = Cast.PeriodicInterval;
        }
    }
    else if (D->Damage.Typed.Model == EUmbraDamageModel::WeaponChannels)
    {
        const auto* Derived = Source->GetOwnerActor() ? Source->GetOwnerActor()->FindComponentByClass<UUmbraDerivedStatsComponent>() : nullptr;
        // The completed snapshot is broadcast while the refresh guard remains set.
        // UI is a read-only consumer; the GAS/snapshot equality check below rejects intermediate states.
        if (!Derived || !Derived->IsDerivedPowerActive()) return false;
        const auto Snapshot = Derived->GetSnapshot();
        if (!Snapshot.bValid || AD != Snapshot.AttackPower || AP != Snapshot.AbilityPower
            || !D->Damage.Typed.Channels.IsEmpty() || !FMath::IsFinite(D->Damage.Typed.WeaponMultiplier)
            || D->Damage.Typed.WeaponMultiplier<0.f) return false;
        for (const auto& Channel : Snapshot.Channels)
        {
            auto& C = Out.AddDefaulted_GetRef(); C.Type = Channel.Type;
            C.SourceId=TEXT("Weapon"); C.WeaponContribution=double(Channel.ScalingDamage)*D->Damage.Typed.WeaponMultiplier;
            C.Minimum = (Channel.MinBaseDamage == Channel.MaxBaseDamage ? double(Channel.Damage)
                : double(Channel.MinBaseDamage) + Channel.ScalingDamage) * D->Damage.Typed.WeaponMultiplier;
            C.Maximum = (Channel.MinBaseDamage == Channel.MaxBaseDamage ? double(Channel.Damage)
                : double(Channel.MaxBaseDamage) + Channel.ScalingDamage) * D->Damage.Typed.WeaponMultiplier;
        }
    }
    else if (D->Damage.Typed.Model == EUmbraDamageModel::ExplicitChannels)
    {
        for (const auto& Channel : D->Damage.Typed.Channels)
        {
            if (!FMath::IsFinite(Channel.BaseDamage) || Channel.BaseDamage<0.f) { Out.Reset(); return false; }
            auto& C = Out.AddDefaulted_GetRef(); C.Type = Channel.Type;
            C.ADCoefficient = Channel.AttackPowerCoefficient; C.APCoefficient = Channel.AbilityPowerCoefficient;
            C.Minimum = C.Maximum = double(Channel.BaseDamage) + double(AD) * C.ADCoefficient + double(AP) * C.APCoefficient;
        }
    }
    else return false; // Custom legacy GEs cannot be faithfully previewed from a definition alone.
    if(D->Execution==EUmbraSkillExecution::StoneRecovery && D->bRecoveryLava && D->RecoveryLavaDuration>0.f && (!D->bSchoolGatedFire || (Cast.bHasEnchantment && Cast.Element==EUmbraWeaponDamageType::Fire)))
    {
        const auto F=UmbraSkillDamage::ResolveLava(D,Level,D->RecoveryLavaDuration);
        auto& C=Out.AddDefaulted_GetRef(); C.SourceId=TEXT("Lava"); C.Type=F.Type;
        C.APCoefficient=F.AbilityPowerCoefficient;
        C.Minimum=C.Maximum=double(F.BaseDamage)+double(AP)*C.APCoefficient;
        C.bPeriodic=true; C.Duration=D->RecoveryLavaDuration; C.Interval=D->RecoveryBurnInterval;
    }
    for(auto& C:Out)
    {
        C.AttackContribution=double(AD)*C.ADCoefficient;
        C.AbilityContribution=double(AP)*C.APCoefficient;
        C.BaseMinimum=C.Minimum-C.AttackContribution-C.AbilityContribution-C.WeaponContribution;
        C.BaseMaximum=C.Maximum-C.AttackContribution-C.AbilityContribution-C.WeaponContribution;
    }
    TSet<FString> Seen;
    for (const auto& C : Out)
    {
        if (!FMath::IsFinite(C.Minimum) || !FMath::IsFinite(C.Maximum) || C.Minimum < 0 || C.Maximum < C.Minimum
            || C.Maximum > MAX_flt || uint8(C.Type) > 8 || Seen.Contains(C.SourceId.ToString()+FString::FromInt(int32(C.Type)))
            || !FMath::IsFinite(C.ADCoefficient) || !FMath::IsFinite(C.APCoefficient)
            || C.ADCoefficient<0.f || C.APCoefficient<0.f) { Out.Reset(); return false; }
        Seen.Add(C.SourceId.ToString()+FString::FromInt(int32(C.Type)));
    }
    return true;
}

bool UmbraSkillPreview::Read(const FUmbraSkillSlot& SkillSlot,UAbilitySystemComponent* Source,TArray<FUmbraSkillPreviewChannel>& Out)
{ return ReadSkillEndpoints(SkillSlot,Source,Out,false); }

bool UmbraSkillPreview::ReadNextLevel(const FUmbraSkillSlot& SkillSlot,UAbilitySystemComponent* Source,TArray<FUmbraSkillPreviewChannel>& Out)
{ return ReadSkillEndpoints(SkillSlot,Source,Out,true); }
