#include "UmbraSkillEditorLibrary.h"
#include "NiagaraSystem.h"
#include "NiagaraScript.h"
#include "NiagaraGraph.h"
#include "NiagaraNodeFunctionCall.h"
#include "NiagaraMeshRendererProperties.h"
#include "NiagaraSpriteRendererProperties.h"
#include "Materials/MaterialInterface.h"
#include "EdGraphSchema_Niagara.h"
#include "UObject/UObjectHash.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "UObject/Package.h"
#include "NiagaraEmitter.h"
#include "NiagaraScriptSource.h"
#include "ViewModels/Stack/NiagaraStackGraphUtilities.h"

static FString TunePoisonVolume(UNiagaraSystem* System, bool bReview)
{
    if (!System) return TEXT("Missing system");
    // Continuous status refresh can keep this simulation alive indefinitely. Balance
    // injection against dissipation instead of periodically resetting the visual.
    const TMap<FString, float> Values = {
        {TEXT("Grid3D_GAS_CONTROLS_SPAWN.Density Buoyancy"), 0.f},
        {TEXT("Grid3D_GAS_CONTROLS_SPAWN.Temperature Buoyancy"), 0.f},
        {TEXT("Grid3D_GAS_CONTROLS_SPAWN.Density Dissipation"), 8.f},
        {TEXT("Grid3D_GAS_CONTROLS_SPAWN.Temperature Dissipation"), 4.f},
        {TEXT("Grid3D_GAS_CONTROLS_SPAWN.Velocity Dissipation"), 2.f},
        {TEXT("Grid3D_Gas_ParticleScatterSource.Density Mult"), bReview ? 1.8f : 3.f},
        {TEXT("Grid3D_Gas_ParticleScatterSource.Temperature Mult"), bReview ? 1.8f : 3.f}
    };
    FString Report;
    TArray<UObject*> Objects;
    GetObjectsWithOuter(System, Objects, true);
    System->Modify();
    for (auto* Object : Objects)
        if (auto* Script = Cast<UNiagaraScript>(Object))
        {
            TArray<FNiagaraVariable> Variables;
            Script->RapidIterationParameters.GetParameters(Variables);
            for (const auto& Variable : Variables)
            {
                if (Variable.GetType() != FNiagaraTypeDefinition::GetFloatDef()) continue;
                for (const auto& Pair : Values)
                    if (Variable.GetName().ToString().EndsWith(TEXT(".") + Pair.Key))
                    {
                        Script->Modify();
                        Report += FString::Printf(TEXT("%s %s -> %g\n"), *Script->GetPathName(), *Variable.GetName().ToString(), Pair.Value);
                        Script->RapidIterationParameters.SetParameterData(reinterpret_cast<const uint8*>(&Pair.Value), Variable);
                    }
            }
        }
    // The legacy fluid graph reads dissipation through spawn-output aliases.
    // Author the active solver inputs explicitly so versioned inherited graphs
    // cannot silently retain the old dissipation path after compilation.
    for (auto& Handle : System->GetEmitterHandles())
    {
        auto* Data = Handle.GetEmitterData();
        if (!Data || !Handle.GetIsEnabled()) continue;
        auto* Source = Cast<UNiagaraScriptSource>(Data->GraphSource);
        if (!Source || !Source->NodeGraph) continue;
        TArray<UNiagaraNodeFunctionCall*> Nodes;
        Source->NodeGraph->GetNodesOfClass(Nodes);
        for (auto* Node : Nodes)
        {
            const FString Name = Node->GetFunctionName();
            if (!Name.StartsWith(TEXT("DissipateFloat")) && !Name.StartsWith(TEXT("DissipateVector"))) continue;
            auto& Pin = FNiagaraStackGraphUtilities::GetOrCreateStackFunctionInputOverridePin(*Node,
                FNiagaraParameterHandle(FName(*(Name + TEXT(".DissipationRate")))), FNiagaraTypeDefinition::GetFloatDef(), FGuid(), FGuid());
            Pin.BreakAllPinLinks();
            Pin.DefaultValue = bReview ? TEXT("4.0") : TEXT("3.0");
            Report += Name + TEXT(".DissipationRate = ") + Pin.DefaultValue + TEXT(" (explicit solver input)\n");
        }
        Source->NodeGraph->NotifyGraphChanged();
    }
    System->RequestCompile(true);
    System->WaitForCompilationComplete(true, false);
    System->MarkPackageDirty();
    // Graph inheritance can reopen this package while compiling. Detach its
    // linker after fully loading it so Windows permits the editor's atomic save.
    System->GetOutermost()->FullyLoad();
    ResetLoaders(System->GetOutermost());
    return Report + FString::Printf(TEXT("Valid=%d Ready=%d\n"), System->IsValid(), System->IsReadyToRun());
}

FString UUmbraSkillEditorLibrary::TunePoisonStatusVolume()
{
    return TunePoisonVolume(LoadObject<UNiagaraSystem>(nullptr, TEXT("/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison.Vfx_GpuVolumetricPoison")), false);
}

FString UUmbraSkillEditorLibrary::ConfigurePoisonCloudReview(UNiagaraSystem* System)
{
    // Restore the exact CenterBoundReview recipe selected by the user on 2026-12-01.
    // Use a fresh production-system duplicate; do not reuse later recolored variants.
    if (!System || !System->GetPathName().StartsWith(TEXT("/Game/Combat/Elements/Review/Poison/NS_PoisonCenterApproved."))) return TEXT("Approved center preview asset required");
    const TCHAR* SolverPath = TEXT("/Game/Combat/Elements/Review/Poison/NMS_PoisonCenterDensityBound.NMS_PoisonCenterDensityBound");
    auto* Solver = LoadObject<UNiagaraScript>(nullptr, SolverPath);
    if (!Solver)
    {
        auto* Original = LoadObject<UNiagaraScript>(nullptr, TEXT("/NiagaraFluids/Functions/General/DissipateFloat.DissipateFloat"));
        if (!Original) return TEXT("Missing density solver");
        Solver = DuplicateObject<UNiagaraScript>(Original, CreatePackage(TEXT("/Game/Combat/Elements/Review/Poison/NMS_PoisonCenterDensityBound")), TEXT("NMS_PoisonCenterDensityBound"));
    }
    int32 BoundPins = 0, BoundNodes = 0;
    TSet<UNiagaraGraph*> Seen;
    TFunction<void(UNiagaraGraph*)> Bind = [&](UNiagaraGraph* Graph)
    {
        if (!Graph || Seen.Contains(Graph)) return;
        Seen.Add(Graph);
        for (const auto& Raw : Graph->Nodes)
            if (auto* Node = Cast<UNiagaraNodeFunctionCall>(Raw))
            {
                if (Node->FunctionScript && (Node->FunctionScript->GetPathName().Contains(TEXT("/DissipateFloat.")) || Node->FunctionScript == Solver)
                    && Node->GetFunctionName() == TEXT("DissipateFloat"))
                {
                    auto* Source = Cast<UNiagaraScriptSource>(Solver->GetSource(Node->SelectedScriptVersion));
                    if (!Source || !Source->NodeGraph) continue;
                    for (const auto& Op : Source->NodeGraph->Nodes)
                        for (auto* Pin : Op->Pins)
                            if (Pin->PinName == TEXT("Max") && Pin->Direction == EGPD_Input)
                            { Pin->BreakAllPinLinks(); Pin->DefaultValue = TEXT("0.35"); ++BoundPins; }
                    Source->NodeGraph->NotifyGraphChanged();
                    Solver->MarkPackageDirty();
                    Node->FunctionScript = Solver;
                    ++BoundNodes;
                }
                if (auto* Source = Node->GetFunctionScriptSource(); Source && Source->IsIn(System)) Bind(Source->NodeGraph);
            }
        Graph->NotifyGraphChanged();
    };
    for (auto& Handle : System->GetEmitterHandles())
        if (auto* Data = Handle.GetEmitterData())
            if (auto* Source = Cast<UNiagaraScriptSource>(Data->GraphSource)) Bind(Source->NodeGraph);
    if (BoundPins == 0 || BoundNodes == 0) return TEXT("Density bound not connected");
    const FVector3f Size(200.f, 200.f, 160.f), Offset(0.f, 0.f, 0.f);
    System->GetExposedParameters().SetParameterValue(Size, FNiagaraVariable(FNiagaraTypeDefinition::GetVec3Def(), TEXT("User.WorldSpaceSize")));
    System->GetExposedParameters().SetParameterValue(Offset, FNiagaraVariable(FNiagaraTypeDefinition::GetVec3Def(), TEXT("User.SourceOffset")));
    // Original material bindings and source renderer are intentionally left intact.
    return TunePoisonVolume(System, true);
}

FString UUmbraSkillEditorLibrary::RefreshPoisonStatusSystem(bool bRefresh)
{
    const TCHAR* Target = TEXT("/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison.Vfx_GpuVolumetricPoison");
    UNiagaraSystem* System = nullptr;
    if (bRefresh)
    {
        // Restore through UE serialization from the original archive with NiagaraFluids
        // enabled. The first import discarded plugin data, not just graph references.
        if (FindObject<UNiagaraSystem>(nullptr, Target)) return TEXT("Run repair in a fresh editor commandlet before loading the target");
        const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("PoisonStatus/ArchiveInspection/BuffLoop/"));
        if (!FPaths::FileExists(Folder / TEXT("NS/Vfx_GpuVolumetricPoison.uasset"))) return TEXT("Missing original archive extraction");
        FPackageName::RegisterMountPoint(TEXT("/Game/BuffLoop/"), Folder);
        auto* Original = LoadObject<UNiagaraSystem>(nullptr, TEXT("/Game/BuffLoop/NS/Vfx_GpuVolumetricPoison.Vfx_GpuVolumetricPoison"));
        if (Original)
            System = DuplicateObject<UNiagaraSystem>(Original, CreatePackage(TEXT("/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison")), TEXT("Vfx_GpuVolumetricPoison"));
        FPackageName::UnRegisterMountPoint(TEXT("/Game/BuffLoop/"), Folder);
    }
    else System = LoadObject<UNiagaraSystem>(nullptr, Target);
    if (!System) return TEXT("Missing system");
    FString Report;
    TArray<UObject*> Objects;
    GetObjectsWithOuter(System, Objects, true);
    int32 Changed = 0;
    // Exact dependencies verified against the original BuffLoop archive. The imported
    // null overrides otherwise render the simulation bounds as WorldGridMaterial.
    if (bRefresh)
        for (auto* Object : Objects)
        {
            if (auto* Mesh = Cast<UNiagaraMeshRendererProperties>(Object))
            {
                bool bDebugSlice = false;
                for (const auto& Binding : Mesh->MaterialParameters.AttributeBindings)
                    bDebugSlice |= Binding.MaterialParameterName == TEXT("DebugSliceAxis");
                for (auto& Override : Mesh->OverrideMaterials)
                    if (!Override.ExplicitMat)
                    {
                        const TCHAR* Path = bDebugSlice
                            ? TEXT("/NiagaraFluids/Materials/Grid3D/Instances/MI_DebugVolumeSlice.MI_DebugVolumeSlice")
                            : TEXT("/NiagaraFluids/Materials/Grid3D/Instances/MI_RayMarch_Fire_Ramps.MI_RayMarch_Fire_Ramps");
                        Mesh->Modify();
                        Override.ExplicitMat = LoadObject<UMaterialInterface>(nullptr, Path);
                        Report += TEXT("Restored material ") + GetPathNameSafe(Override.ExplicitMat) + TEXT("\n");
                    }
            }
            if (auto* Sprite = Cast<UNiagaraSpriteRendererProperties>(Object); Sprite && !Sprite->Material)
            {
                Sprite->Modify();
                Sprite->Material = LoadObject<UMaterialInterface>(nullptr, TEXT("/NiagaraFluids/Materials/Utility/M_SolidParticle.M_SolidParticle"));
                Report += TEXT("Restored source material ") + GetPathNameSafe(Sprite->Material) + TEXT("\n");
            }
        }
    for (auto* Object : Objects)
        if (auto* Node = Cast<UNiagaraNodeFunctionCall>(Object))
        {
            Report += Node->GetPathName() + TEXT(" | ") + Node->GetFunctionName() + TEXT(" | ")
                + GetPathNameSafe(Node->FunctionScript) + TEXT("\n");
            if (bRefresh)
            {
                Node->Modify();
                if (Node->FunctionScript && Node->FunctionScript->GetPathName().StartsWith(TEXT("/Game/BuffLoop/")))
                    Node->FunctionScript = LoadObject<UNiagaraScript>(nullptr, *Node->FunctionScript->GetPathName().Replace(TEXT("/Game/BuffLoop/"), TEXT("/Game/Asset/BuffLoop/")));
                // The imported 5.2 system contains null plugin-script references. Resolve only
                // the matching named NiagaraFluids modules; data-interface/HLSL calls stay intact.
                if (!Node->FunctionScript && !Node->Signature.IsValid())
                {
                    FString Name = Node->GetFunctionName();
                    while (!Name.IsEmpty() && FChar::IsDigit(Name[Name.Len() - 1])) Name.LeftChopInline(1);
                    FString Folder;
                    if (Name.StartsWith(TEXT("Grid3D_"))) Folder = TEXT("/NiagaraFluids/Modules/Grid3D/");
                    if (Name == TEXT("Grid3D_GetGridIndexFromName") || Name == TEXT("MaxVectorByLength")) Folder = TEXT("/NiagaraFluids/DynamicInput/");
                    if (Name == TEXT("DissipateFloat") || Name == TEXT("DissipateVector")) Folder = TEXT("/NiagaraFluids/Modules/Staging/");
                    if (Name == TEXT("SetFluidSourceAttributes")) Folder = TEXT("/NiagaraFluids/Modules/");
                    if (!Folder.IsEmpty())
                    {
                        Node->FunctionScript = LoadObject<UNiagaraScript>(nullptr, *(Folder + Name + TEXT(".") + Name));
                        if (Node->FunctionScript)
                        {
                            Report += TEXT("Restored ") + Node->GetFunctionName() + TEXT(" -> ") + Node->FunctionScript->GetPathName() + TEXT("\n");
                        }
                    }
                }
                if (Node->RefreshFromExternalChanges()) ++Changed;
            }
        }
    if (bRefresh)
    {
        // Recover enum types lost when the original plugin references were stripped on import.
        // Function metadata supplies the type; do not guess enum ordinals from display names.
        for (auto* Object : Objects)
            if (auto* Call = Cast<UNiagaraNodeFunctionCall>(Object); Call && Call->FunctionScript)
                if (auto* CalledGraph = Call->GetCalledGraph())
                {
                    auto* Graph = CastChecked<UNiagaraGraph>(Call->GetGraph());
                    for (const auto& Pair : CalledGraph->GetAllMetaData())
                    {
                        if (!Pair.Key.GetType().IsEnum()) continue;
                        const FString Name = Pair.Key.GetName().ToString();
                        if (!Name.Contains(TEXT("Module."))) continue;
                        const FName Aliased(*Name.Replace(TEXT("Module."), *(Call->GetFunctionName() + TEXT("."))));
                        Graph->ChangeParameterType({FNiagaraVariable(FNiagaraTypeDefinition::GetIntDef(), Aliased)}, Pair.Key.GetType());
                    }
                    for (const auto& Switch : CalledGraph->FindStaticSwitchInputs())
                    {
                        auto* SwitchPin = Call->FindPin(Switch.GetName(), EGPD_Input);
                        if (!SwitchPin) continue;
                        const FName OverrideName(*(Call->GetFunctionName() + TEXT(".") + Switch.GetName().ToString()));
                        for (const auto& GraphNode : Graph->Nodes)
                        {
                            if (!GraphNode || GraphNode->GetClass()->GetFName() != TEXT("NiagaraNodeParameterMapSet")) continue;
                            auto* Override = GraphNode->FindPin(OverrideName, EGPD_Input);
                            if (!Override) continue;
                            Report += FString::Printf(TEXT("Switch %s value=%s links=%d\n"), *OverrideName.ToString(), *Override->DefaultValue, Override->LinkedTo.Num());
                            if (Override->LinkedTo.IsEmpty())
                            {
                                SwitchPin->DefaultValue = Override->DefaultValue;
                                GraphNode->RemovePin(Override);
                                Graph->NotifyGraphChanged();
                            }
                        }
                    }
                }
        System->RequestCompile(true);
        System->WaitForCompilationComplete(true, false);
        System->MarkPackageDirty();
    }
    Report += FString::Printf(TEXT("Changed=%d Valid=%d Ready=%d\n"), Changed, System->IsValid(), System->IsReadyToRun());
    return Report;
}
