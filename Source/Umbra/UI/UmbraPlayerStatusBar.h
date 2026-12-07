#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "UmbraPlayerStatusBar.generated.h"

/** Read-only display of the player's actual active effects; layout is owned by WBP. */
UCLASS(Blueprintable, meta=(DisableNativeTick))
class UMBRA_API UUmbraPlayerStatusBar : public UUserWidget
{
    GENERATED_BODY()
public:
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TObjectPtr<UTexture2D> RageIcon;
    UPROPERTY(EditDefaultsOnly, Category="Status|Presentation") TObjectPtr<UTexture2D> GuardIcon;
public:
    void RefreshStatus();
protected:
    virtual void NativePreConstruct() override;
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
private:
    void ApplyIcon();
    FTimerHandle RefreshTimer;
};
