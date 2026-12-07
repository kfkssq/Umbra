#include "UI/UmbraProgressionBar.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "Components/TextBlock.h"
#include "Components/ProgressBar.h"
#include "TimerManager.h"
#include "Engine/World.h"
#include "UObject/StructOnScope.h"
#include "UObject/UnrealType.h"
#include "Materials/MaterialInstanceDynamic.h"

void UUmbraProgressionBar::NativeConstruct()
{
	Super::NativeConstruct();
	if (ValueText) { ValueText->SetText(FText::GetEmpty()); ValueText->SetVisibility(ESlateVisibility::Collapsed); }
	// Also handles late PlayerState replication and widget recreation.
	GetWorld()->GetTimerManager().SetTimer(RefreshTimer, this, &ThisClass::Refresh, .2f, true);
	Refresh();
}
void UUmbraProgressionBar::NativeDestruct()
{
	if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(RefreshTimer);
	Super::NativeDestruct();
}
void UUmbraProgressionBar::Refresh()
{
	const auto* PS = GetOwningPlayerState<AUmbraPlayerState>();
	const auto* P = PS ? PS->GetProgressionComponent() : nullptr;
	if (!P) return;
	const int32 Required = P->GetRequiredExperience();
	const float Fraction = Required > 0 ? FMath::Clamp(float(P->Experience) / Required, 0.f, 1.f) : 1.f;
	auto* Bar = GetWidgetFromName(ProgressWidgetName);
	if (auto* Progress = Cast<UProgressBar>(Bar)) Progress->SetPercent(Fraction);
	else if (Bar)
	{
		bool bNeedsUpdate = true;
		if (auto* Property = FindFProperty<FObjectPropertyBase>(Bar->GetClass(), TEXT("DynamicMaterial")))
			if (auto* Material = Cast<UMaterialInstanceDynamic>(Property->GetObjectPropertyValue_InContainer(Bar)))
			{
				float CurrentValue = 0.f;
				bNeedsUpdate = !Material->GetScalarParameterValue(FMaterialParameterInfo(TEXT("Value")), CurrentValue)
					|| !FMath::IsNearlyEqual(CurrentValue, Fraction, UE_SMALL_NUMBER);
			}
		// The original pack widget owns its animated material; feed it the same progression ratio.
		// Unchanged timer refreshes must not restart the pack's edge-glow pulse.
		if (UFunction* Function = bNeedsUpdate ? Bar->FindFunction(TEXT("SetProgressValue")) : nullptr)
		{
			FStructOnScope Params(Function);
			if (auto* Value = FindFProperty<FNumericProperty>(Function, TEXT("Value")))
			{
				Value->SetFloatingPointPropertyValue(Value->ContainerPtrToValuePtr<void>(Params.GetStructMemory()), Fraction);
				Bar->ProcessEvent(Function, Params.GetStructMemory());
			}
		}
	}
	if (LevelText) LevelText->SetText(FText::AsNumber(P->Level));
}
