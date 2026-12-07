#pragma once
#include "CoreMinimal.h"
#include "Skills/UmbraSkillDamage.h"

struct FUmbraSkillSlot;

/** Read-only source endpoints, before A/X, critical, target state, defenses and block.
 * Never rolls damage, creates a GE or applies a gameplay effect. */
struct FUmbraSkillPreviewChannel
{
    FName SourceId = TEXT("Hit");
    double WeaponContribution = 0.;
    EUmbraWeaponDamageType Type;
    double Minimum = 0., Maximum = 0.;
    double BaseMinimum = 0., BaseMaximum = 0., AttackContribution = 0., AbilityContribution = 0.;
    float ADCoefficient = 0.f, APCoefficient = 0.f;
    bool bPeriodic = false;
    float Duration = 0.f, Interval = 0.f;
};

namespace UmbraSkillPreview
{
    bool Read(const FUmbraSkillSlot& SkillSlot, UAbilitySystemComponent* Source,
        TArray<FUmbraSkillPreviewChannel>& Out);
    /** Curve sample only, not an upgrade permission. Reject missing rows and extrapolation. */
    bool ReadNextLevel(const FUmbraSkillSlot& SkillSlot, UAbilitySystemComponent* Source,
        TArray<FUmbraSkillPreviewChannel>& Out);
}
