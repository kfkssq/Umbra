#include "UI/Combat/UmbraCombatStatEntry.h"
#include "Stats/UmbraStatTestingComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Components/Button.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

void UUmbraCombatStatEntry::NativePreConstruct()
{
	Super::NativePreConstruct();
	if (IsDesignTime()) SetDisplayValue(TestValue);
	else ApplyCombatValue(CombatValue);
}

EUmbraCombatStat UUmbraCombatStatEntry::ResolveCombatStat() const
{
	if (CombatStat != EUmbraCombatStat::None) return CombatStat;
	const int64 Value = StaticEnum<EUmbraCombatStat>()->GetValueByNameString(GetName());
	return Value == INDEX_NONE ? EUmbraCombatStat::None : EUmbraCombatStat(Value);
}

void UUmbraCombatStatEntry::ApplyCombatValue(const FUmbraCombatStatValue& Value)
{
	CombatValue = Value;
	Description = Value.Explanation;
	if (UUmbraStatTestingComponent::IsAvailable(GetOwningPlayerState<AUmbraPlayerState>()))
		Description=FText::Format(NSLOCTEXT("StatTests","Hint","{0}\n{1}"),Description,UUmbraStatTestingComponent::Hint(ResolveCombatStat()));
	SetDisplayValue(Value.Text);
}

void UUmbraCombatStatEntry::ChangePoints(int32 Direction)
{
 if(auto* Tests=UUmbraStatTestingComponent::FindOrAdd(GetOwningPlayerState<AUmbraPlayerState>()))
 {
  const auto* PC=GetOwningPlayer();
  const bool Fast=PC&&(PC->IsInputKeyDown(EKeys::LeftShift)||PC->IsInputKeyDown(EKeys::RightShift));
  Tests->Adjust(ResolveCombatStat(),Direction*(Fast?10:1));
  RefreshAdjustmentButtons();
 }
}
void UUmbraCombatStatEntry::RefreshAdjustmentButtons()
{
 auto* Tests=UUmbraStatTestingComponent::FindOrAdd(GetOwningPlayerState<AUmbraPlayerState>());
 const bool Visible=IsDesignTime()||Tests;
 if(AdjustmentControls)AdjustmentControls->SetVisibility(Visible?ESlateVisibility::SelfHitTestInvisible:ESlateVisibility::Collapsed);
 for(auto* B:{AllocateButton.Get(),DeallocateButton.Get()})if(B)B->SetVisibility(Visible?ESlateVisibility::Visible:ESlateVisibility::Collapsed);
 if(AllocateButton)AllocateButton->SetIsEnabled(Tests&&Tests->CanAdjust(ResolveCombatStat(),1));
 if(DeallocateButton)DeallocateButton->SetIsEnabled(Tests&&Tests->CanAdjust(ResolveCombatStat(),-1));
}
