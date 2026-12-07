#include "UI/UmbraPlayerAttributeBar.h"

#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Player/UmbraPlayerState.h"
#include "UI/Combat/UmbraCombatStatData.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "TimerManager.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Fonts/FontMeasure.h"
#include "UObject/UnrealType.h"

namespace
{
	FGameplayAttribute CurrentAttribute(EUmbraPlayerAttributeBarType Type)
	{
		return Type == EUmbraPlayerAttributeBarType::Resource
			? UUmbraAttributeSet::GetResourceAttribute()
			: UUmbraAttributeSet::GetHealthAttribute();
	}

	FGameplayAttribute MaxAttribute(EUmbraPlayerAttributeBarType Type)
	{
		return Type == EUmbraPlayerAttributeBarType::Resource
			? UUmbraAttributeSet::GetMaxResourceAttribute()
			: UUmbraAttributeSet::GetMaxHealthAttribute();
	}
}

void UUmbraPlayerAttributeBar::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(false);
    // Retainer material updates can reorder cached sibling layers. Paint numbers last each frame.
    ForceVolatile(true);
    if (auto* Value = GetWidgetFromName(TEXT("ValueText"))) Value->SetRenderOpacity(0.f);
	Bind();
    GetWorld()->GetTimerManager().SetTimer(PresentationTimer, this, &ThisClass::Refresh, .05f, true);
}

void UUmbraPlayerAttributeBar::NativeDestruct()
{
	Shutdown();
	Super::NativeDestruct();
}

void UUmbraPlayerAttributeBar::NotifyPlayerContextChanged()
{
	Bind();
}

void UUmbraPlayerAttributeBar::Shutdown()
{
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(PresentationTimer);
	UnbindASC();
	UUmbraAbilitySystemComponent::OnLifecycleChanged.Remove(LifecycleHandle);
	LifecycleHandle.Reset();
	BoundPlayerState.Reset();
	SetVisibility(ESlateVisibility::Collapsed);
}

void UUmbraPlayerAttributeBar::Bind()
{
	AUmbraPlayerState* PlayerState = GetOwningPlayerState<AUmbraPlayerState>();
	if (BoundPlayerState.Get() != PlayerState)
	{
		UnbindASC();
		BoundPlayerState = PlayerState;
	}

	if (!LifecycleHandle.IsValid())
	{
		LifecycleHandle = UUmbraAbilitySystemComponent::OnLifecycleChanged.AddUObject(this, &ThisClass::OnLifecycle);
	}

	UUmbraAbilitySystemComponent* ASC = PlayerState ? PlayerState->GetUmbraAbilitySystemComponent() : nullptr;
	if (!ASC || !ASC->IsActorInfoReady() || !ASC->GetSet<UUmbraAttributeSet>())
	{
		UnbindASC();
		Refresh();
		return;
	}

	if (BoundASC.Get() != ASC || !bHasBoundAttributeType || BoundAttributeType != AttributeType)
	{
		UnbindASC();
		BoundASC = ASC;
		BoundAttributeType = AttributeType;
		bHasBoundAttributeType = true;
		CurrentValueHandle = ASC->GetGameplayAttributeValueChangeDelegate(CurrentAttribute(BoundAttributeType))
			.AddUObject(this, &ThisClass::OnAttributeChanged);
		MaxValueHandle = ASC->GetGameplayAttributeValueChangeDelegate(MaxAttribute(BoundAttributeType))
			.AddUObject(this, &ThisClass::OnAttributeChanged);
	}

	Refresh();
}

void UUmbraPlayerAttributeBar::UnbindASC()
{
    bHasAppliedState = false;
	if (UUmbraAbilitySystemComponent* ASC = BoundASC.Get(); ASC && bHasBoundAttributeType)
	{
		ASC->GetGameplayAttributeValueChangeDelegate(CurrentAttribute(BoundAttributeType)).Remove(CurrentValueHandle);
		ASC->GetGameplayAttributeValueChangeDelegate(MaxAttribute(BoundAttributeType)).Remove(MaxValueHandle);
	}
	BoundASC.Reset();
	bHasBoundAttributeType = false;
	CurrentValueHandle.Reset();
	MaxValueHandle.Reset();
}

void UUmbraPlayerAttributeBar::OnLifecycle(UUmbraAbilitySystemComponent* ASC, bool bReady)
{
	AUmbraPlayerState* PlayerState = GetOwningPlayerState<AUmbraPlayerState>();
	if (!PlayerState || ASC != PlayerState->GetUmbraAbilitySystemComponent())
	{
		return;
	}
	if (bReady)
	{
		Bind();
	}
	else if (BoundASC.Get() == ASC)
	{
		UnbindASC();
		Refresh();
	}
}

void UUmbraPlayerAttributeBar::OnAttributeChanged(const FOnAttributeChangeData& Data)
{
	Refresh();
}

FUmbraPlayerAttributeBarViewState UUmbraPlayerAttributeBar::MakeViewState(
	const UUmbraAttributeSet* Attributes, bool bReady, EUmbraPlayerAttributeBarType Type)
{
	FUmbraPlayerAttributeBarViewState State;
	State.AttributeType = Type;
	State.bReady = bReady && Attributes;
	if (!Attributes)
	{
		return State;
	}

	if (Type == EUmbraPlayerAttributeBarType::Resource)
	{
		State.CurrentValue = Attributes->GetResource();
		State.MaxValue = Attributes->GetMaxResource();
	}
	else
	{
		State.CurrentValue = Attributes->GetHealth();
		State.MaxValue = Attributes->GetMaxHealth();
	}

	State.Normalized = FMath::IsFinite(State.CurrentValue) && FMath::IsFinite(State.MaxValue) && State.MaxValue > 0.f
		? FMath::Clamp(State.CurrentValue / State.MaxValue, 0.f, 1.f) : 0.f;
	return State;
}

void UUmbraPlayerAttributeBar::Refresh()
{
	const UUmbraAbilitySystemComponent* ASC = BoundASC.Get();
	const UUmbraAttributeSet* Attributes = ASC ? ASC->GetSet<UUmbraAttributeSet>() : nullptr;
	const FUmbraPlayerAttributeBarViewState State = MakeViewState(
		Attributes, ASC && ASC->IsActorInfoReady(), AttributeType);
	SetVisibility(State.bReady ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Collapsed);
    const bool bChanged = !bHasAppliedState || State.bReady != LastAppliedState.bReady
        || State.AttributeType != LastAppliedState.AttributeType || State.CurrentValue != LastAppliedState.CurrentValue
        || State.MaxValue != LastAppliedState.MaxValue;
    if (bChanged)
    {
        // The vendor setter restarts its edge flash unconditionally. Only value loss may do that;
        // regeneration preserves any existing decay instead of retriggering it every recovery pulse.
        auto* Bar = Cast<UUserWidget>(GetWidgetFromName(TEXT("W_ProgressBar_Red")));
        // Blueprint Real may be double in UE5; accept either numeric floating-point storage.
        auto* Glow = Bar ? FindFProperty<FNumericProperty>(Bar->GetClass(), TEXT("EdgeGlowIntensity_current")) : nullptr;
        if (Glow && !Glow->IsFloatingPoint()) Glow = nullptr;
        void* GlowValue = Glow ? Glow->ContainerPtrToValuePtr<void>(Bar) : nullptr;
        const double PreviousGlow = Glow && bHasAppliedState ? Glow->GetFloatingPointPropertyValue(GlowValue) : 0.;
        const bool bLoss = bHasAppliedState && State.bReady && LastAppliedState.bReady
            && State.MaxValue == LastAppliedState.MaxValue && State.CurrentValue < LastAppliedState.CurrentValue;
        BP_ApplyViewState(State);
        if (!bLoss && Glow)
        {
            Glow->SetFloatingPointPropertyValue(GlowValue, PreviousGlow);
            if (auto* MaterialProperty = FindFProperty<FObjectPropertyBase>(Bar->GetClass(), TEXT("DynamicMaterial")))
                if (auto* MID = Cast<UMaterialInstanceDynamic>(MaterialProperty->GetObjectPropertyValue_InContainer(Bar)))
                    MID->SetScalarParameterValue(TEXT("FluidEdgeGlowIntensity"), PreviousGlow);
        }
        LastAppliedState = State;
        bHasAppliedState = true;
    }
    const bool bAlive = State.bReady && Attributes->GetHealth() > 0.f && !ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead);
    const bool bHealth = AttributeType == EUmbraPlayerAttributeBarType::Health;
    const auto Recovery = UmbraCombatStats::Read(BoundPlayerState.Get(), bHealth ? EUmbraCombatStat::HealthRegeneration : EUmbraCombatStat::ResourceRegeneration);
    const bool bRecovering = bAlive && State.CurrentValue < State.MaxValue && FMath::IsFinite(Recovery.Value) && Recovery.Value > 0.;
    if (auto* Text = Cast<UTextBlock>(GetWidgetFromName(TEXT("RecoveryText"))))
    {
        if (bRecovering) Text->SetText(FText::Format(NSLOCTEXT("Umbra", "RecoveryRate", "+{0}"), Recovery.Text));
        RecoveryOpacity = bRecovering ? 1.f : (bAlive ? FMath::Max(0.f, RecoveryOpacity - .25f) : 0.f);
        Text->SetRenderOpacity(RecoveryOpacity);
        Text->SetVisibility(RecoveryOpacity > 0.f ? ESlateVisibility::Visible : ESlateVisibility::Hidden);
    }
    if (auto* Shield = Cast<UImage>(GetWidgetFromName(TEXT("ShieldOverlay"))))
    {
        const float Initial = ASC ? ASC->GetGuardInitialShield() : 0.f;
        const bool bShield = bHealth && bAlive && Initial > 0.f && ASC->GetGuardRemainingTime() > 0.f;
        Shield->SetVisibility(bShield ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
        if (auto* MID = Shield->GetDynamicMaterial())
            MID->SetScalarParameterValue(TEXT("Fill"), bShield ? FMath::Clamp(Attributes->GetShield() / Initial, 0.f, 1.f) : 0.f);
    }
}

int32 UUmbraPlayerAttributeBar::NativePaint(const FPaintArgs& Args, const FGeometry& Geometry,
    const FSlateRect& CullingRect, FSlateWindowElementList& Elements, int32 Layer,
    const FWidgetStyle& Style, bool bParentEnabled) const
{
    const int32 Base = Super::NativePaint(Args, Geometry, CullingRect, Elements, Layer, Style, bParentEnabled);
    const auto* Value = Cast<UTextBlock>(GetWidgetFromName(TEXT("ValueText")));
    const auto Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
    if (Value && bHasAppliedState && LastAppliedState.bReady)
    {
        const auto Font = Value->GetFont();
        const FVector2D TextSize = Measure->Measure(Value->GetText(), Font);
        const auto& VG = Value->GetCachedGeometry();
        const FVector2D Centre = VG.GetLocalSize().IsNearlyZero()
            ? Geometry.GetLocalSize()*.5-FVector2D(0,1.5)
            : Geometry.AbsoluteToLocal(VG.LocalToAbsolute(VG.GetLocalSize()*.5));
        FSlateDrawElement::MakeText(Elements, Base+1,
            Geometry.ToPaintGeometry(TextSize,FSlateLayoutTransform(Centre-TextSize*.5)),
            Value->GetText(),Font,ESlateDrawEffect::None,
            Value->GetColorAndOpacity().GetColor(Style)*Style.GetColorAndOpacityTint());
    }
    const int32 Foreground = Base+1;
    const auto* ASC = BoundASC.Get();
    const auto* Attributes = ASC ? ASC->GetSet<UUmbraAttributeSet>() : nullptr;
    if (AttributeType != EUmbraPlayerAttributeBarType::Health || !Attributes || Attributes->GetHealth() <= 0.f
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || ASC->GetGuardRemainingTime() <= 0.f
        || !FMath::IsFinite(Attributes->GetShield()) || Attributes->GetShield() <= 0.f) return Foreground;
    const auto* Recovery = Cast<UTextBlock>(GetWidgetFromName(TEXT("RecoveryText")));
    if (!Value || !Recovery || Geometry.GetLocalSize().IsNearlyZero()) return Foreground;

    // Use the actual laid-out health label. Never move its approved centre alignment.
    const FGeometry& ValueGeometry = Value->GetCachedGeometry();
    const FVector2D ValueRight = Geometry.AbsoluteToLocal(ValueGeometry.LocalToAbsolute(ValueGeometry.GetLocalSize()));
    const FVector2D RecoverySize = Measure->Measure(Recovery->GetText(), Recovery->GetFont());
    // Reserve the right-hand regeneration area even when hidden, with a separate 12-unit gap.
    const float Left = float(ValueRight.X) + 8.f;
    const float Right = float(Geometry.GetLocalSize().X) - 12.f - FMath::Max(50.f, float(RecoverySize.X)) - 12.f;
    const float Available = Right - Left;
    if (Available <= 0.f) return Foreground;
    FNumberFormattingOptions NumberFormat; NumberFormat.SetUseGrouping(false); NumberFormat.SetMaximumFractionalDigits(0);
    const FText Label = FText::Format(NSLOCTEXT("Umbra", "ShieldAmount", "+{0}"),
        FText::AsNumber(FMath::CeilToDouble(double(Attributes->GetShield())), &NumberFormat));
    auto Font = Value->GetFont(); Font.OutlineSettings.OutlineSize = 1;
    Font.OutlineSettings.OutlineColor = FLinearColor(.025f,.025f,.025f,1.f);
    const FVector2D TextSize = Measure->Measure(Label, Font);
    // Large shield values shrink inside their own interval instead of entering the regen area.
    const float Scale = FMath::Min(1.f, Available / FMath::Max(1.f,float(TextSize.X)+2.f));
    const FVector2D ValueCentre = Geometry.AbsoluteToLocal(ValueGeometry.LocalToAbsolute(ValueGeometry.GetLocalSize()*.5));
    const FVector2D Position(Left, ValueCentre.Y - TextSize.Y*Scale*.5);
    FSlateDrawElement::MakeText(Elements, Foreground+1,
        Geometry.ToPaintGeometry(TextSize,FSlateLayoutTransform(Scale,Position)), Label, Font,
        ESlateDrawEffect::None,FLinearColor(.8f,.8f,.8f,Style.GetColorAndOpacityTint().A));
    return Foreground+1;
}
