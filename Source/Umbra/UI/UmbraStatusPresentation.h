#pragma once
#include "CoreMinimal.h"
#include "AbilitySystemComponent.h"
#include "Components/Widget.h"

namespace UmbraStatusPresentation
{
// Multiple effects granting one status keep its icon until the last effect ends.
inline float Remaining(const UAbilitySystemComponent* ASC, FGameplayTag Tag)
{
    if (!ASC) return 0.f;
    FGameplayTagContainer Tags; Tags.AddTag(Tag);
    const auto Query = FGameplayEffectQuery::MakeQuery_MatchAnyOwningTags(Tags);
    float Result = 0.f;
    for (const float Time : ASC->GetActiveEffectsTimeRemaining(Query))
    {
        if (Time < 0.f) return -1.f;
        Result = FMath::Max(Result, Time);
    }
    return Result;
}
inline void Apply(UWidget* Widget, bool bActive, float RemainingSeconds)
{
    if (!Widget) return;
    Widget->SetVisibility(bActive ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
    // Last two seconds: two smooth pulses/sec, never fully invisible until removed.
    const float Alpha = bActive && RemainingSeconds > 0.f && RemainingSeconds <= 2.f
        ? .35f + .65f * (.5f + .5f * FMath::Cos(RemainingSeconds * 4.f * PI)) : 1.f;
    Widget->SetRenderOpacity(Alpha);
}
}
