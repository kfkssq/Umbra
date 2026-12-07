#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "UmbraAttackCursor.generated.h"

/** Presentation only; the controller owns the hover decision and configured texture. */
UCLASS()
class UMBRA_API UUmbraAttackCursor : public UUserWidget
{
	GENERATED_BODY()
public:
	void Configure(class UTexture2D* Texture, float Size);
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
private:
	UPROPERTY(Transient) FSlateBrush CursorBrush;
};
