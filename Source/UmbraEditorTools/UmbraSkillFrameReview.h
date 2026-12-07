#pragma once

#include "CoreMinimal.h"
#include "UI/UmbraSkillBar.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraSkillFrameReview.generated.h"

/** Editor-only visual study. Never reads or mutates live abilities, cooldowns or equipment. */
UCLASS()
class UMBRAEDITORTOOLS_API UUmbraSkillFrameReview : public UUmbraSkillSlotWidget
{
    GENERATED_BODY()
public:
    /** 0 original, 1 timed effect, 2 toggle, 3 cooldown, 4 both, 5 blocked, 6 resource. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Review", meta=(ClampMin="0",ClampMax="6")) int32 ReviewMode=4;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Review") float ReviewSeconds=2.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Review") bool bAnimateReview=false;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Review") bool bAnimateToggle=true;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Review") bool bEffectEnded=false;
    UFUNCTION(BlueprintCallable, Category="Review") void SetReviewTime(float Seconds);
    UFUNCTION(BlueprintCallable, Category="Review") void EndReviewEffect();
    UFUNCTION(BlueprintCallable, Category="Review") void RefreshReview();
protected:
    virtual void NativePreConstruct() override;
    virtual void NativeConstruct() override;
    virtual void NativeTick(const FGeometry& Geometry,float DeltaTime) override;
    virtual void NativeOnMouseEnter(const FGeometry& Geometry,const FPointerEvent& Event) override;
    virtual void NativeOnMouseLeave(const FPointerEvent& Event) override;
private:
    float AnimationSeconds=0.f;
};

UCLASS()
class UMBRAEDITORTOOLS_API UUmbraSkillFrameReviewLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    /** Only creates/modifies /Game/UI/Review/SkillFrame assets. */
    UFUNCTION(BlueprintCallable, Category="Review") static bool AuthorReview(class UMaterialInterface* CooldownMaterial,class UMaterialInterface* EdgeMaterial);
    UFUNCTION(BlueprintCallable, Category="Review") static UUserWidget* ShowReview(class APlayerController* Player);
    UFUNCTION(BlueprintCallable, Category="Review") static void SetBoardTime(UUserWidget* Board,float Seconds,bool bAnimate);
};
