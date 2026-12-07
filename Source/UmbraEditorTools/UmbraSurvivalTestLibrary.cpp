#include "UmbraSurvivalTestLibrary.h"
#include "Loot/UmbraPotionPickup.h"
#include "NiagaraSystem.h"
#include "NiagaraEmitter.h"
#include "NiagaraDataInterfaceSkeletalMesh.h"
#include "UObject/UObjectHash.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"

bool UUmbraSurvivalTestLibrary::CaptureSurvivalViewport(AActor* Player,const FString& Filename)
{
    if(!Player || Player->GetWorld()->WorldType!=EWorldType::PIE)return false;
    auto* Client=Player->GetWorld()->GetGameViewport();
    if(!Client || !Client->Viewport)return false;
    TArray<FColor> Pixels;if(!Client->Viewport->ReadPixels(Pixels))return false;
    const FIntPoint Size=Client->Viewport->GetSizeXY();TArray<uint8> PNG;
    FImageUtils::CompressImageArray(Size.X,Size.Y,Pixels,PNG);
    return FFileHelper::SaveArrayToFile(PNG,*Filename);
}

AActor* UUmbraSurvivalTestLibrary::SpawnPotionFixture(AActor* Player,FVector Location)
{
    if(!Player || !Player->HasAuthority() || Player->GetWorld()->WorldType!=EWorldType::PIE)return nullptr;
    auto* Class=LoadClass<AUmbraPotionPickup>(nullptr,TEXT("/Game/Skills/Survival/BP_HealthPotionPickup.BP_HealthPotionPickup_C"));
    return Class?Player->GetWorld()->SpawnActor<AUmbraPotionPickup>(Class,Location,FRotator::ZeroRotator):nullptr;
}
FString UUmbraSurvivalTestLibrary::InspectNiagaraSources(UNiagaraSystem* System)
{
    if(!System)return TEXT("missing");
    // Rendered fixtures must wait for imported GPU emitters before the first short dash.
    System->RequestCompile(false);
    System->WaitForCompilationComplete(true,false);
    FString Result;
    TArray<UObject*> Objects;GetObjectsWithOuter(System,Objects,true);
    for(const auto& H:System->GetEmitterHandles())if(H.GetInstance().Emitter)GetObjectsWithOuter(H.GetInstance().Emitter,Objects,true);
    for(auto* Object:Objects)
    {
        const FString Name=Object->GetClass()->GetName();
        if(!Name.Contains(TEXT("DataInterface")) && !Name.Contains(TEXT("RendererProperties")))continue;
        Result+=Object->GetPathName()+TEXT(" ")+Name+TEXT("\n");
        for(TFieldIterator<FProperty> P(Object->GetClass());P;++P)
        {
            const FString N=P->GetName();if(!N.Contains(TEXT("Source"))&&!N.Contains(TEXT("Mesh"))&&!N.Contains(TEXT("Mode")))continue;
            FString Value;P->ExportText_InContainer(0,Value,Object,Object,Object,PPF_None);Result+=N+TEXT("=")+Value+TEXT("\n");
        }
    }
    return Result;
}
