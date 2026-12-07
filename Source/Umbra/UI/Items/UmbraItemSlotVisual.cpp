#include "UI/Items/UmbraItemSlotVisual.h"
#include "Components/Image.h"
#include "Engine/Texture2D.h"

void FUmbraItemSlotVisual::CaptureDefaults(UImage* Background, UImage* Frame)
{
	if (Background && !bBackgroundCaptured)
	{
		BackgroundBrush = Background->GetBrush(); BackgroundColor = Background->GetColorAndOpacity(); bBackgroundCaptured = true;
	}
	if (Frame && !bFrameCaptured) { FrameBrush = Frame->GetBrush(); bFrameCaptured = true; }
}

void FUmbraItemSlotVisual::Apply(const FUmbraEquipmentItemDisplay& Item, UImage* Icon, UImage* Background, UImage* Frame) const
{
	const bool bHasItem = IsValid(Item.Item);
	if (Icon)
	{
		Icon->SetBrush(bHasItem ? Item.Icon : FSlateBrush());
		Icon->SetColorAndOpacity(FLinearColor::White);
		Icon->SetRenderScale(Item.bIsCurrency ? FVector2D(.62f, .62f) : FVector2D(1.f, 1.f));
		Icon->SetVisibility(bHasItem && Item.Icon.GetResourceObject() ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}
	auto ApplyArt = [](UImage* Image, UTexture2D* Texture)
	{
		FSlateBrush Brush;
		Brush.SetResourceObject(Texture);
		Brush.DrawAs = ESlateBrushDrawType::Image;
		Image->SetBrush(Brush);
		Image->SetColorAndOpacity(FLinearColor::White);
	};
	if (Background)
	{
		if (bHasItem && !Item.bIsCurrency && Item.SlotBackgroundTexture) ApplyArt(Background, Item.SlotBackgroundTexture);
		else { Background->SetBrush(BackgroundBrush); Background->SetColorAndOpacity(
			bHasItem && !Item.bIsCurrency && Item.bUseRarityBackgroundColor ? Item.RarityColor : BackgroundColor); }
		Background->SetVisibility(ESlateVisibility::Visible);
		if (bHasItem && !Item.bIsCurrency && Item.bUseRarityBackgroundColor) Background->SetColorAndOpacity(Item.RarityColor);
	}
	if (Frame)
	{
		if (bHasItem && Item.RarityFrameTexture) ApplyArt(Frame, Item.RarityFrameTexture);
		else { Frame->SetBrush(FrameBrush); Frame->SetColorAndOpacity(bHasItem ? Item.RarityColor : FLinearColor::White); }
		Frame->SetVisibility(bHasItem && !Item.bIsCurrency ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		// A configured frame is authored quality artwork; background tint must not recolor it.
	}
}
