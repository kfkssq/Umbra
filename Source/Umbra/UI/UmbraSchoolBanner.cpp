#include "UI/UmbraSchoolBanner.h"
#include "Components/Image.h"
#include "Components/SizeBox.h"
#include "Materials/MaterialInstanceDynamic.h"

void UUmbraSchoolBanner::NativePreConstruct()
{
    Super::NativePreConstruct();
    SetSchool(DisplayedSchool);
}

void UUmbraSchoolBanner::SetSchool(const FUmbraSchoolResult& School)
{
    DisplayedSchool=School;
    if(!BannerImage || !EmblemImage || !EmblemSizeBox || !Styles || !Styles->BannerMaterial)return;
    if(!BannerMID)
        BannerMID=UMaterialInstanceDynamic::Create(Styles->BannerMaterial,this);
    BannerImage->SetBrushFromMaterial(BannerMID);
    BannerImage->SetColorAndOpacity(FLinearColor::White);
    const auto* Style=School.bHasSchool ? Styles->Schools.Find(School.Element) : nullptr;
    BannerMID->SetScalarParameterValue(TEXT("TintStrength"),Style ? Style->TintStrength : 0.f);
    BannerMID->SetScalarParameterValue(TEXT("ClothBrightness"),Style ? Style->ClothBrightness : 1.f);
    BannerMID->SetScalarParameterValue(TEXT("ClothContrast"),Style ? Style->ClothContrast : 1.f);
    BannerMID->SetVectorParameterValue(TEXT("ClothTint"),Style ? Style->ClothTint : FLinearColor::White);
    const bool bShow=Style && Style->Emblem;
    EmblemImage->SetVisibility(bShow ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
    if(bShow)
    {
        EmblemImage->SetBrushFromTexture(Style->Emblem);
        EmblemImage->SetColorAndOpacity(Style->bUseOriginalEmblemColors ? FLinearColor::White : Style->EmblemColor);
        EmblemImage->SetRenderOpacity(Style->EmblemOpacity);
        EmblemSizeBox->SetWidthOverride(Style->EmblemSize.X);
        EmblemSizeBox->SetHeightOverride(Style->EmblemSize.Y);
        EmblemSizeBox->SetRenderTranslation(Style->EmblemOffset);
    }
}
