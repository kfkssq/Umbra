#include "UI/UmbraAttackCursor.h"
#include "Engine/Texture2D.h"
#include "Widgets/Images/SImage.h"

void UUmbraAttackCursor::Configure(UTexture2D* Texture, float Size)
{
	CursorBrush.SetResourceObject(Texture);
	CursorBrush.ImageSize = FVector2D(FMath::Max(1.f, Size));
	CursorBrush.DrawAs = ESlateBrushDrawType::Image;
}

TSharedRef<SWidget> UUmbraAttackCursor::RebuildWidget()
{
	return SNew(SImage).Image(&CursorBrush).Visibility(EVisibility::HitTestInvisible);
}
