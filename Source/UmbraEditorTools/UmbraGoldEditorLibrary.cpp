#include "UmbraGoldEditorLibrary.h"
#include "Engine/TextureRenderTarget2D.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "RenderingThread.h"

bool UUmbraGoldEditorLibrary::ExportIcon(UTextureRenderTarget2D* Color, UTextureRenderTarget2D* Mask, const FString& Filename)
{
	if (!Color || !Mask || Color->SizeX != Mask->SizeX || Color->SizeY != Mask->SizeY) return false;
	FlushRenderingCommands();
	TArray<FColor> Pixels;
	TArray<FLinearColor> Coverage;
	if (!Color->GameThread_GetRenderTargetResource()->ReadPixels(Pixels)
		|| !Mask->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(Coverage) || Pixels.Num() != Coverage.Num()) return false;
	for (int32 Index = 0; Index < Pixels.Num(); ++Index)
		Pixels[Index].A = uint8(FMath::RoundToInt(255.f * FMath::Clamp(1.f - Coverage[Index].A, 0.f, 1.f)));
	TArray64<uint8> PNG;
	FImageUtils::PNGCompressImageArray(Color->SizeX, Color->SizeY, Pixels, PNG);
	return FFileHelper::SaveArrayToFile(PNG, *Filename);
}
