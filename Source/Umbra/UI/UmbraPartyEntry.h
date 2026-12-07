#pragma once
#include "Blueprint/UserWidget.h"
#include "UmbraPartyEntry.generated.h"

/** Runtime binding for a complete, Designer-authored Fantasy GUI nameplate. */
UCLASS()
class UMBRA_API UUmbraPartyEntry : public UUserWidget
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Party") int32 CharacterIndex = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Party") FText CharacterLabel;
    /** HUD uses live captures; shop keeps its authored static portrait fallback. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Party|Preview") bool bUseDynamicPortrait = true;
    /** Legacy Greystone uses an authored HUD capture rather than PlayerState overrides. */
    UPROPERTY(EditDefaultsOnly, Category="Party|Preview") TSubclassOf<AActor> FallbackCaptureClass;
    UPROPERTY(EditDefaultsOnly, Category="Party|Preview") TObjectPtr<class UMaterialInterface> FallbackPortraitMaterial;
    UPROPERTY(BlueprintReadOnly, Transient, Category="Party") bool bSelected = false;
    UFUNCTION(BlueprintCallable, Category="Party") bool SelectCharacter();
public:
    void Refresh();
protected:
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
private:
    void ReleasePreview();
    UFUNCTION() void Clicked();
    UPROPERTY(Transient) TObjectPtr<AActor> PreviewActor;
    UPROPERTY(Transient) TObjectPtr<class UUmbraCharacterPreviewComponent> Preview;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> PortraitMaterial;
    FTimerHandle RefreshTimer;
};
