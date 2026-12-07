#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "UmbraHeroInfo.generated.h"

/** Character identity and progression projection; Blueprint owns artwork and layout. */
UCLASS(Blueprintable, meta=(DisableNativeTick))
class UMBRA_API UUmbraHeroInfo : public UUserWidget
{
    GENERATED_BODY()
public:
    void RefreshIdentity();
protected:
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> CharacterNameText;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> CharacterClassText;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> CharacterLevelText;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> CharacterExperienceText;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<class UProgressBar> CharacterExperienceBar;
private:
    UPROPERTY(Transient) FSlateBrush AuthoredPortraitBrush;
    bool bCachedPortraitBrush = false;
    FTimerHandle IdentityTimer;
};
