#include "UI/UmbraEnemyTargetPanel.h"
#include "UI/UmbraStatusPresentation.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "UI/UmbraSchoolStyle.h"
#include "UmbraPlayerController.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/ProgressBar.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/StructOnScope.h"
#include "UObject/UnrealType.h"

void UUmbraEnemyTargetPanel::NativeConstruct()
{
 Super::NativeConstruct();
 // Presentation is authored entirely in the copied WBP tree; runtime only supplies data.
 EnemyName=Cast<UTextBlock>(GetWidgetFromName(TEXT("TextBlock_0")));
 EnemyLevel=Cast<UTextBlock>(GetWidgetFromName(TEXT("TextBlock_5")));
 if(auto* Icon=Cast<UUserWidget>(GetWidgetFromName(TEXT("W_EnemyIcon_2"))))
  Portrait=Cast<UImage>(Icon->GetWidgetFromName(TEXT("item_icon")));
 TemplateHealthBar=Cast<UProgressBar>(GetWidgetFromName(TEXT("W_ProgressBar_Parent")));
 ObservedController = Cast<AUmbraPlayerController>(GetOwningPlayer());
 if (ObservedController.IsValid()) ObservedController->OnHighlightedTargetChanged.AddUniqueDynamic(this, &ThisClass::RefreshTarget);
 StatusArea=GetWidgetFromName(TEXT("Buffs"));
 BurningSlot=Cast<UUserWidget>(GetWidgetFromName(TEXT("W_Buff")));
 FrozenSlot=Cast<UUserWidget>(GetWidgetFromName(TEXT("W_Buff_0")));
 PoisonedSlot=Cast<UUserWidget>(GetWidgetFromName(TEXT("W_Buff_1")));
 RefreshTarget();
}
void UUmbraEnemyTargetPanel::NativeDestruct()
{
 if (ObservedController.IsValid()) ObservedController->OnHighlightedTargetChanged.RemoveDynamic(this, &ThisClass::RefreshTarget);
 ObservedController.Reset();
 Super::NativeDestruct();
}
void UUmbraEnemyTargetPanel::RefreshTarget()
{
 SetEnemy(ObservedController.IsValid() ? Cast<AUmbraEnemyCharacter>(ObservedController->GetHighlightedEnemyForUI()) : nullptr);
}
void UUmbraEnemyTargetPanel::ApplyNativeViewState(const FUmbraEnemyHealthBarViewState& State)
{
 if (StatusArea) StatusArea->SetVisibility((State.bBurning || State.bFrozen || State.bPoisoned) ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
 const auto ApplyStatus = [](UUserWidget* StatusSlot, bool bActive, UTexture2D* Texture, const FText& Label, EUmbraWeaponDamageType Element)
 {
  if (!StatusSlot) return;
  StatusSlot->SetVisibility(bActive ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
  StatusSlot->SetToolTipText(Label);
  if (auto* Icon = Cast<UImage>(StatusSlot->GetWidgetFromName(TEXT("item_icon"))))
  {
   // Never show a vendor sample icon when this status has no approved art yet.
   Icon->SetVisibility(Texture ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
   if (Texture)
   {
    const FLinearColor Color = GetDefault<UUmbraSchoolStyle>()->Color(Element);
    if (auto* Material = Icon->GetDynamicMaterial())
    {
     Material->SetTextureParameterValue(TEXT("IconTexture"), Texture);
     Material->SetVectorParameterValue(TEXT("IconColor"), Color);
     // The material owns the school tint; avoid multiplying it by a template tint.
     Icon->SetColorAndOpacity(FLinearColor::White);
    }
    else { Icon->SetBrushFromTexture(Texture); Icon->SetColorAndOpacity(Color); }
   }
  }
 };
 ApplyStatus(BurningSlot, State.bBurning, BurningIcon, NSLOCTEXT("Umbra", "BurningStatus", "燃烧"), EUmbraWeaponDamageType::Fire);
 ApplyStatus(FrozenSlot, State.bFrozen, FrozenIcon, NSLOCTEXT("Umbra", "FrozenStatus", "冻结"), EUmbraWeaponDamageType::Cold);
 ApplyStatus(PoisonedSlot, State.bPoisoned, PoisonedIcon, NSLOCTEXT("Umbra", "PoisonedStatus", "中毒"), EUmbraWeaponDamageType::Poison);
 const auto* Target = GetObservedEnemy();
 const auto* StatusASC = UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetObservedEnemy());
 UmbraStatusPresentation::Apply(BurningSlot, State.bBurning, UmbraStatusPresentation::Remaining(StatusASC, UmbraGameplayTags::State_Burning));
 UmbraStatusPresentation::Apply(FrozenSlot, State.bFrozen, UmbraStatusPresentation::Remaining(StatusASC, UmbraGameplayTags::State_Frozen));
 UmbraStatusPresentation::Apply(PoisonedSlot, State.bPoisoned, UmbraStatusPresentation::Remaining(StatusASC, UmbraGameplayTags::State_Poisoned));
 if (!Target) return;
 if (EnemyName) EnemyName->SetText(Target->EnemyDisplayName);
 if (EnemyLevel) EnemyLevel->SetText(FText::AsNumber(Target->EnemyDisplayLevel));
 if (TemplateHealthBar) TemplateHealthBar->SetPercent(State.HealthNormalized);

 if (HealthText) HealthText->SetText(FText::Format(NSLOCTEXT("Umbra", "TargetHealth", "{0} / {1}"), FText::AsNumber(FMath::CeilToInt(State.Health)), FText::AsNumber(FMath::CeilToInt(State.MaxHealth))));
 if (Portrait)
 {
  auto* Texture=Target->EnemyPortrait ? Target->EnemyPortrait.Get() : FallbackPortrait.Get();
  if(Texture)
  {
   if(auto* Material=Portrait->GetDynamicMaterial()) Material->SetTextureParameterValue(TEXT("IconTexture"),Texture);
   else Portrait->SetBrushFromTexture(Texture);
  }
 }
}
