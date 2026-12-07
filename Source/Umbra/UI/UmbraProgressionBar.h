#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "UmbraProgressionBar.generated.h"

/** Read-only progression presentation: an unlabeled strip or a separate level badge. */
UCLASS(Abstract, Blueprintable)
class UMBRA_API UUmbraProgressionBar : public UUserWidget
{
	GENERATED_BODY()
public:
    void Refresh();
protected:
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	UPROPERTY(EditDefaultsOnly, Category="Progression|Presentation") FName ProgressWidgetName = TEXT("W_ProgressBar_Red");
	UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<class UTextBlock> LevelText;
	/** Retained for imported strip compatibility; never displays summary text. */
	UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<class UTextBlock> ValueText;
private:
	FTimerHandle RefreshTimer;
};
