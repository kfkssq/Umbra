#include "UI/UmbraPlayerStatusBar.h"
#include "UI/UmbraStatusPresentation.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSweepAbility.h"
#include "Components/Image.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TimerManager.h"

void UUmbraPlayerStatusBar::ApplyIcon()
{
    if (auto* Guard=Cast<UUserWidget>(GetWidgetFromName(TEXT("GuardStatusVisual"))))
        if (auto* Icon=Cast<UImage>(Guard->GetWidgetFromName(TEXT("item_icon"))); Icon && GuardIcon)
        {
            if (auto* Material=Icon->GetDynamicMaterial()) Material->SetTextureParameterValue(TEXT("IconTexture"),GuardIcon);
            else Icon->SetBrushFromTexture(GuardIcon);
        }
    if (auto* Icon=Cast<UImage>(GetWidgetFromName(TEXT("item_icon"))); Icon && RageIcon)
    {
        if (auto* Material=Icon->GetDynamicMaterial())
            Material->SetTextureParameterValue(TEXT("IconTexture"), RageIcon);
        else Icon->SetBrushFromTexture(RageIcon);
    }
}

void UUmbraPlayerStatusBar::NativePreConstruct()
{
    Super::NativePreConstruct();
    ApplyIcon();
}

void UUmbraPlayerStatusBar::NativeConstruct()
{
    Super::NativeConstruct();
    ApplyIcon();
    RefreshStatus();
    // Same read-only refresh cadence as the skill UI; also handles late PlayerState replication.
    GetWorld()->GetTimerManager().SetTimer(RefreshTimer, this, &ThisClass::RefreshStatus, .1f, true);
}

void UUmbraPlayerStatusBar::NativeDestruct()
{
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(RefreshTimer);
    Super::NativeDestruct();
}

void UUmbraPlayerStatusBar::RefreshStatus()
{
    ApplyIcon();
    const auto* State=GetOwningPlayerState<AUmbraPlayerState>();
    const auto* ASC=State ? State->GetUmbraAbilitySystemComponent() : nullptr;
    bool bActive=false;
    bool bGuard=false;
    float Remaining=0.f;
    if (ASC && ASC->IsActorInfoReady() && ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) > 0.f)
    {
        FGameplayEffectQuery Query;
        Query.EffectDefinition=UUmbraSkillFocusEffect::StaticClass();
        bActive=!ASC->GetActiveEffects(Query).IsEmpty();
        for (float Time : ASC->GetActiveEffectsTimeRemaining(Query)) Remaining=FMath::Max(Remaining,Time);
        bGuard=ASC->GetGuardRemainingTime()>0.f;
    }
    auto* Focus=GetWidgetFromName(TEXT("StatusSize"));
    UmbraStatusPresentation::Apply(Focus,bActive,Remaining);
    if (Focus) Focus->SetToolTipText(NSLOCTEXT("Umbra", "FocusStatus", "战意"));
    auto* Guard=GetWidgetFromName(TEXT("GuardStatusSlot"));
    UmbraStatusPresentation::Apply(Guard,bGuard,ASC ? ASC->GetGuardRemainingTime() : 0.f);
    if (Guard) Guard->SetToolTipText(NSLOCTEXT("Umbra", "GuardStatus", "护盾"));
    SetVisibility(bActive || bGuard ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Collapsed);
}
