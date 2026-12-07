#pragma once
#include "Blueprint/UserWidget.h"
#include "UmbraPortrait.generated.h"

/** Projects optional character artwork while preserving the Designer frame and layout. */
UCLASS()
class UMBRA_API UUmbraPortrait : public UUserWidget
{
    GENERATED_BODY()
public:
    static void ApplyTexture(class UImage* Image, class UTexture2D* Texture, const class AUmbraPlayerState* Identity = nullptr);
    void RefreshPortrait();
    UPROPERTY(EditDefaultsOnly, Category="Character Identity") FName PortraitImageName;
protected:
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
private:
    UPROPERTY(Transient) FSlateBrush AuthoredPortraitBrush;
    bool bCachedPortraitBrush = false;
    void ReleasePreview();
    UPROPERTY(Transient) TObjectPtr<AActor> PreviewActor;
    UPROPERTY(Transient) TObjectPtr<class UUmbraCharacterPreviewComponent> Preview;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> PreviewMaterial;
    TWeakObjectPtr<APawn> PreviewSource;
    FTimerHandle RefreshTimer;
};
