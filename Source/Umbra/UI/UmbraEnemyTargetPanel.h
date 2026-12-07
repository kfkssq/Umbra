#pragma once
#include "CoreMinimal.h"
#include "UI/UmbraEnemyHealthBar.h"
#include "UmbraEnemyTargetPanel.generated.h"
class UTextBlock;
class UImage;
class AUmbraPlayerController;

/** Screen-space target details; all health values are observed from the existing GAS chain. */
UCLASS(Blueprintable, meta=(DisableNativeTick))
class UMBRA_API UUmbraEnemyTargetPanel : public UUmbraEnemyHealthBar
{
 GENERATED_BODY()
protected:
 virtual void NativeConstruct() override;
 virtual void NativeDestruct() override;
 virtual void ApplyNativeViewState(const FUmbraEnemyHealthBarViewState& State) override;
 UPROPERTY(EditDefaultsOnly, Category="Presentation|Status") TObjectPtr<UTexture2D> BurningIcon;
 UPROPERTY(EditDefaultsOnly, Category="Presentation|Status") TObjectPtr<UTexture2D> FrozenIcon;
 UPROPERTY(EditDefaultsOnly, Category="Presentation|Status") TObjectPtr<UTexture2D> PoisonedIcon;
 UPROPERTY(Transient) TObjectPtr<UUserWidget> FrozenSlot;
 UPROPERTY(Transient) TObjectPtr<UUserWidget> PoisonedSlot;
 UPROPERTY(Transient) TObjectPtr<UWidget> StatusArea;
 UPROPERTY(Transient) TObjectPtr<UUserWidget> BurningSlot;
 UPROPERTY(Transient) TObjectPtr<UTextBlock> EnemyName;
 UPROPERTY(Transient) TObjectPtr<UTextBlock> EnemyLevel;
 UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UTextBlock> HealthText;
 UPROPERTY(Transient) TObjectPtr<UImage> Portrait;
 UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UTexture2D> FallbackPortrait;
private:
 UPROPERTY(Transient) TObjectPtr<class UProgressBar> TemplateHealthBar;
 UFUNCTION() void RefreshTarget();
 TWeakObjectPtr<AUmbraPlayerController> ObservedController;
};
