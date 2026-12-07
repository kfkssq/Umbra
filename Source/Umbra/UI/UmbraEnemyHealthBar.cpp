#include "UI/UmbraEnemyHealthBar.h"
#include "UI/UmbraStatusPresentation.h"
#include "TimerManager.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "Components/ProgressBar.h"
#include "Components/Image.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/StructOnScope.h"
#include "UObject/UnrealType.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"

void UUmbraEnemyHealthBar::SetEnemy(AUmbraEnemyCharacter* InEnemy)
{
	if (Enemy.Get() != InEnemy)
	{
		Shutdown();
		Enemy = InEnemy;
	}
	Bind();
}

void UUmbraEnemyHealthBar::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(false);
	Bind();
    GetWorld()->GetTimerManager().SetTimer(PresentationTimer, this, &ThisClass::Refresh, .05f, true);
}

void UUmbraEnemyHealthBar::NativeDestruct()
{
	// Keep the weak target for a later Slate reconstruction, but release every listener.
	Shutdown();
	Super::NativeDestruct();
}

void UUmbraEnemyHealthBar::UnbindASC()
{
	if (auto* ASC = BoundASC.Get())
	{
        const FGameplayAttribute Attributes[] = {UUmbraAttributeSet::GetPhysicalResilienceAttribute(), UUmbraAttributeSet::GetMaxPhysicalResilienceAttribute(), UUmbraAttributeSet::GetMagicalToleranceAttribute(), UUmbraAttributeSet::GetMaxMagicalToleranceAttribute(), UUmbraAttributeSet::GetToughnessAttribute(), UUmbraAttributeSet::GetMaxToughnessAttribute(), UUmbraAttributeSet::GetToughnessLayerSizeAttribute()};
        for (int32 I=0; I<DefenseAttributeHandles.Num(); ++I)
            ASC->GetGameplayAttributeValueChangeDelegate(Attributes[I]).Remove(DefenseAttributeHandles[I]);
		ASC->RegisterGameplayTagEvent(UmbraGameplayTags::State_Burning, EGameplayTagEventType::NewOrRemoved).Remove(BurningHandle);
		ASC->RegisterGameplayTagEvent(UmbraGameplayTags::State_Poisoned, EGameplayTagEventType::NewOrRemoved).Remove(PoisonedHandle);
		ASC->RegisterGameplayTagEvent(UmbraGameplayTags::State_Frozen, EGameplayTagEventType::NewOrRemoved).Remove(FrozenHandle);
		ASC->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(HealthHandle);
		ASC->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetMaxHealthAttribute()).Remove(MaxHealthHandle);
	}
    DefenseAttributeHandles.Reset();
    if (Enemy.IsValid() && Enemy->Defenses) Enemy->Defenses->OnChanged.Remove(DefensePhaseHandle);
    DefensePhaseHandle.Reset();
	BurningHandle.Reset();
	PoisonedHandle.Reset();
	FrozenHandle.Reset();
	BoundASC.Reset();
	HealthHandle.Reset();
	MaxHealthHandle.Reset();
}

void UUmbraEnemyHealthBar::Shutdown()
{
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(PresentationTimer);
	UnbindASC();
	UUmbraAbilitySystemComponent::OnLifecycleChanged.Remove(LifecycleHandle);
	LifecycleHandle.Reset();
	if (Enemy.IsValid()) Enemy->OnEndPlay.RemoveDynamic(this, &ThisClass::OnEnemyEndPlay);
	SetVisibility(ESlateVisibility::Collapsed);
}

void UUmbraEnemyHealthBar::Bind()
{
    if (GetWorld() && !GetWorld()->GetTimerManager().IsTimerActive(PresentationTimer))
        GetWorld()->GetTimerManager().SetTimer(PresentationTimer, this, &ThisClass::Refresh, .05f, true);
	if (!Enemy.IsValid()) { Refresh(); return; }
	Enemy->OnEndPlay.AddUniqueDynamic(this, &ThisClass::OnEnemyEndPlay);
	if (!LifecycleHandle.IsValid())
		LifecycleHandle = UUmbraAbilitySystemComponent::OnLifecycleChanged.AddUObject(this, &ThisClass::OnLifecycle);
	auto* ASC = Enemy->GetUmbraAbilitySystemComponent();
	if (!ASC || !ASC->IsActorInfoReady() || !ASC->GetSet<UUmbraAttributeSet>())
	{
		UnbindASC();
		Refresh();
		return;
	}
	if (BoundASC.Get() != ASC)
	{
		UnbindASC();
		BoundASC = ASC;
        for (const auto Attribute : {UUmbraAttributeSet::GetPhysicalResilienceAttribute(), UUmbraAttributeSet::GetMaxPhysicalResilienceAttribute(), UUmbraAttributeSet::GetMagicalToleranceAttribute(), UUmbraAttributeSet::GetMaxMagicalToleranceAttribute(), UUmbraAttributeSet::GetToughnessAttribute(), UUmbraAttributeSet::GetMaxToughnessAttribute(), UUmbraAttributeSet::GetToughnessLayerSizeAttribute()})
            DefenseAttributeHandles.Add(ASC->GetGameplayAttributeValueChangeDelegate(Attribute).AddUObject(this, &ThisClass::OnAttributeChanged));
        if (Enemy->Defenses) DefensePhaseHandle = Enemy->Defenses->OnChanged.AddUObject(this, &ThisClass::Refresh);
		BurningHandle = ASC->RegisterGameplayTagEvent(UmbraGameplayTags::State_Burning, EGameplayTagEventType::NewOrRemoved).AddUObject(this, &ThisClass::OnBurningChanged);
		PoisonedHandle = ASC->RegisterGameplayTagEvent(UmbraGameplayTags::State_Poisoned, EGameplayTagEventType::NewOrRemoved).AddUObject(this, &ThisClass::OnBurningChanged);
		FrozenHandle = ASC->RegisterGameplayTagEvent(UmbraGameplayTags::State_Frozen, EGameplayTagEventType::NewOrRemoved).AddUObject(this, &ThisClass::OnBurningChanged);
		HealthHandle = ASC->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute())
			.AddUObject(this, &ThisClass::OnAttributeChanged);
		MaxHealthHandle = ASC->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetMaxHealthAttribute())
			.AddUObject(this, &ThisClass::OnAttributeChanged);
	}
	Refresh();
}

void UUmbraEnemyHealthBar::OnLifecycle(UUmbraAbilitySystemComponent* ASC, bool bReady)
{
	if (!Enemy.IsValid() || ASC != Enemy->GetUmbraAbilitySystemComponent()) return;
	if (bReady) Bind();
	else { UnbindASC(); Refresh(); }
}

void UUmbraEnemyHealthBar::OnEnemyEndPlay(AActor* Actor, EEndPlayReason::Type Reason)
{
	Shutdown();
	Enemy.Reset();
}

void UUmbraEnemyHealthBar::OnAttributeChanged(const FOnAttributeChangeData& Data)
{
	Refresh();
}

void UUmbraEnemyHealthBar::OnBurningChanged(const FGameplayTag Tag, int32 Count)
{
	Refresh();
}

void UUmbraEnemyHealthBar::Refresh()
{
	const auto* ASC = BoundASC.Get();
	const auto* Attributes = ASC ? ASC->GetSet<UUmbraAttributeSet>() : nullptr;
	FUmbraEnemyHealthBarViewState State;
	State.Health = Attributes ? Attributes->GetHealth() : 0.f;
	State.MaxHealth = Attributes ? Attributes->GetMaxHealth() : 0.f;
	State.HealthNormalized = FMath::IsFinite(State.Health) && FMath::IsFinite(State.MaxHealth) && State.MaxHealth > 0.f
		? FMath::Clamp(State.Health / State.MaxHealth, 0.f, 1.f) : 0.f;
	State.bVisible = Enemy.IsValid() && FMath::IsFinite(State.Health) && State.Health > 0.f;

	State.bBurning = State.bVisible && ASC && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning);
	State.bPoisoned = State.bVisible && ASC && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned);
	State.bFrozen = State.bVisible && ASC && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen);

	// Optional world-bar slots are authored in the WBP; target cards keep their own layout.
	const TCHAR* StatusNames[] = {TEXT("OverheadBurning"), TEXT("OverheadFrozen"), TEXT("OverheadPoisoned")};
	const bool Active[] = {State.bBurning, State.bFrozen, State.bPoisoned};
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(StatusNames); ++Index)
		if (auto* StatusWidget = GetWidgetFromName(StatusNames[Index]))
        {
            const FGameplayTag Tags[] = {UmbraGameplayTags::State_Burning, UmbraGameplayTags::State_Frozen, UmbraGameplayTags::State_Poisoned};
            UmbraStatusPresentation::Apply(StatusWidget, Active[Index], UmbraStatusPresentation::Remaining(ASC, Tags[Index]));
        }
	if (auto* Row = GetWidgetFromName(TEXT("OverheadStatuses")))
		Row->SetVisibility((State.bBurning || State.bFrozen || State.bPoisoned) ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);

    State.Toughness = Attributes ? Attributes->GetToughness() : 0.f;
    State.MaxToughness = Attributes ? Attributes->GetMaxToughness() : 0.f;
    const float Layer = Attributes ? Attributes->GetToughnessLayerSize() : 0.f;
    const float Layers = Layer > 0.f ? FMath::Clamp(State.Toughness/Layer,0.f,16.f) : 0.f;
    State.ToughnessLayersRemaining = FMath::CeilToInt(Layers);
    State.ToughnessLayerNormalized = Layers > 0.f ? Layers - (State.ToughnessLayersRemaining-1) : 0.f;
    if (auto* Overlay = Cast<UImage>(GetWidgetFromName(TEXT("ToughnessOverlay"))))
    {
        if (auto* MID = Overlay->GetDynamicMaterial())
        {
            MID->SetScalarParameterValue(TEXT("Fill"),State.ToughnessLayerNormalized);
            MID->SetScalarParameterValue(TEXT("Layers"),float(State.ToughnessLayersRemaining));
        }
    }
    State.PhysicalResilience = Attributes ? Attributes->GetPhysicalResilience() : 0.f;
    State.MaxPhysicalResilience = Attributes ? Attributes->GetMaxPhysicalResilience() : 0.f;
    State.MagicalTolerance = Attributes ? Attributes->GetMagicalTolerance() : 0.f;
    State.MaxMagicalTolerance = Attributes ? Attributes->GetMaxMagicalTolerance() : 0.f;
    State.PhysicalNormalized = State.MaxPhysicalResilience > 0.f ? FMath::Clamp(State.PhysicalResilience / State.MaxPhysicalResilience, 0.f, 1.f) : 0.f;
    State.MagicalNormalized = State.MaxMagicalTolerance > 0.f ? FMath::Clamp(State.MagicalTolerance / State.MaxMagicalTolerance, 0.f, 1.f) : 0.f;
    if (Enemy.IsValid() && Enemy->Defenses)
    {
        State.PhysicalPhase = Enemy->Defenses->PhysicalPhase;
        State.MagicalPhase = Enemy->Defenses->MagicalPhase;
    }
    const auto ApplyDefense = [&](const TCHAR* Name, float Ratio, EUmbraDefensePhase Phase)
    {
        auto* Widget = GetWidgetFromName(Name);
        if (!Widget) return;
        Widget->SetRenderOpacity(Phase == EUmbraDefensePhase::Recovering ? .45f : 1.f);
        if (auto* Bar = Cast<UProgressBar>(Widget)) Bar->SetPercent(Ratio);
    };
    ApplyDefense(TEXT("PhysicalResilienceBar"), State.PhysicalNormalized, State.PhysicalPhase);
    ApplyDefense(TEXT("MagicalToleranceBar"), State.MagicalNormalized, State.MagicalPhase);
	// HitTestInvisible applies to this widget AND all descendants.
	SetVisibility(State.bVisible ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	BP_ApplyViewState(State);
	ApplyNativeViewState(State);
}
