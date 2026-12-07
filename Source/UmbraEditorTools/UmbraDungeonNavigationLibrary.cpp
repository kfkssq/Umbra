#include "UmbraDungeonNavigationLibrary.h"
#include "Builders/CubeBuilder.h"
#include "ActorFactories/ActorFactory.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "NavMesh/RecastNavMesh.h"
#include "NavigationSystem.h"
#include "EngineUtils.h"
#include "UObject/UnrealType.h"
#include "EditorBuildUtils.h"

bool UUmbraDungeonNavigationLibrary::ConfigureDungeonNavigation(UObject* WorldContext, const TArray<FBox>& Regions)
{
    UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
    if (!World || World->WorldType != EWorldType::Editor || World->GetPackage()->GetName() != TEXT("/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main") || Regions.IsEmpty()) return false;
    auto* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
    if (!Nav) return false;
    for (int32 Index=0;Index<Regions.Num();++Index)
    {
        const FBox& Box = Regions[Index];
        if (!Box.IsValid || Box.GetSize().GetMin() <= 0) return false;
        const FName Tag(*FString::Printf(TEXT("UmbraDungeonNav_%d"),Index));
        ANavMeshBoundsVolume* Bounds = nullptr;
        for (TActorIterator<ANavMeshBoundsVolume> It(World);It;++It) if (It->ActorHasTag(Tag)) { Bounds=*It;break; }
        if (!Bounds)
        {
            FActorSpawnParameters Params;Params.OverrideLevel=World->PersistentLevel;
            Bounds=World->SpawnActor<ANavMeshBoundsVolume>(Params);
            Bounds->Tags.Add(Tag);
        }
        Bounds->Modify();
        Bounds->SetActorLocation(Box.GetCenter());
        Bounds->SetActorScale3D(FVector::OneVector);
        auto* Builder=NewObject<UCubeBuilder>(Bounds);
        Builder->X=Box.GetSize().X;Builder->Y=Box.GetSize().Y;Builder->Z=Box.GetSize().Z;
        UActorFactory::CreateBrushForVolumeActor(Bounds,Builder);
        Bounds->SetActorLabel(Tag.ToString());Bounds->SetFolderPath(TEXT("Umbra/Navigation"));Bounds->PostEditChange();
        Bounds->MarkPackageDirty();Nav->OnNavigationBoundsUpdated(Bounds);
    }
    for (TActorIterator<ARecastNavMesh> It(World);It;++It)
    {
        It->Modify();
        if (!Nav->GetSupportedAgents().IsEmpty()) It->SetConfig(Nav->GetSupportedAgents()[0]);
        if (auto* Property=FindFProperty<FEnumProperty>(It->GetClass(),TEXT("RuntimeGeneration")))
            Property->GetUnderlyingProperty()->SetIntPropertyValue(Property->ContainerPtrToValuePtr<void>(*It),static_cast<int64>(ERuntimeGenerationType::Static));
        It->PostEditChange();
        It->MarkPackageDirty();
    }
    // Manual editor build honors/re-enters the editor's auto-update lock correctly.
    return FEditorBuildUtils::EditorBuild(World,FBuildOptions::BuildAIPaths);
}
