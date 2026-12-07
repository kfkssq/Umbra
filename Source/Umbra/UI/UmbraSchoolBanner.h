#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Engine/DataAsset.h"
#include "Equipment/UmbraSchoolRules.h"
#include "UmbraSchoolBanner.generated.h"

class UImage;
class USizeBox;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UTexture2D;

USTRUCT(BlueprintType)
struct FUmbraBannerStyle
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor ClothTint = FLinearColor::White;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0",ClampMax="1")) float TintStrength = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float ClothBrightness = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0.1")) float ClothContrast = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UTexture2D> Emblem;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor EmblemColor = FLinearColor::White;
    /** Painted textures carry their own palette; EmblemColor remains the shared school accent. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bUseOriginalEmblemColors = false;
    /** Source-image pixels on the 1024 square design canvas, before uniform scaling. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector2D EmblemSize = FVector2D(190,190);
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector2D EmblemOffset = FVector2D(0,-30);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0",ClampMax="1")) float EmblemOpacity = .86f;
};

/** Presentation only. This asset never decides a school or modifies equipment/GAS. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraSchoolBannerStyles : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UMaterialInterface> BannerMaterial;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<EUmbraWeaponDamageType,FUmbraBannerStyle> Schools;
};

/** Independent Overlay layers; one dynamic material reused for the lifetime of this view. */
UCLASS()
class UMBRA_API UUmbraSchoolBanner : public UUserWidget
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="School Banner") TObjectPtr<UUmbraSchoolBannerStyles> Styles;
    UFUNCTION(BlueprintCallable, Category="School Banner") void SetSchool(const FUmbraSchoolResult& School);
    UPROPERTY(BlueprintReadOnly, Transient, Category="School Banner") FUmbraSchoolResult DisplayedSchool;
    UPROPERTY(BlueprintReadOnly, Transient, Category="School Banner") TObjectPtr<UMaterialInstanceDynamic> BannerMID;
protected:
    virtual void NativePreConstruct() override;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UImage> BannerImage;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UImage> EmblemImage;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<USizeBox> EmblemSizeBox;
};
