#include "UmbraArrowVisualAuthoring.h"
#include "NiagaraSystem.h"
#include "NiagaraEmitter.h"
#include "NiagaraRendererProperties.h"
#include "NiagaraSpriteRendererProperties.h"
#include "NiagaraRibbonRendererProperties.h"
#include "NiagaraMeshRendererProperties.h"
#include "Engine/StaticMesh.h"
#include "UObject/UnrealType.h"

TArray<UObject*> UUmbraArrowVisualAuthoring::GetRenderers(UNiagaraSystem* System)
{
    TArray<UObject*> Result;
    if (!System) return Result;
    for (const auto& Handle:System->GetEmitterHandles())
        if (const auto* Data=Handle.GetEmitterData())
            for (auto* Renderer:Data->GetRenderers()) Result.Add(Renderer);
    return Result;
}

TArray<UMaterialInterface*> UUmbraArrowVisualAuthoring::GetMaterials(UNiagaraSystem* System)
{
    TArray<UMaterialInterface*> Result;
    for (auto* Object:GetRenderers(System))
    {
        TArray<UMaterialInterface*> Used;
        CastChecked<UNiagaraRendererProperties>(Object)->GetUsedMaterials(nullptr,Used);
        for (auto* M:Used) if(M) Result.AddUnique(M);
    }
    return Result;
}
bool UUmbraArrowVisualAuthoring::RemapMaterials(UNiagaraSystem* System,const TMap<UMaterialInterface*,UMaterialInterface*>& Replacements)
{
    if(!System || !System->GetPathName().StartsWith(TEXT("/Game/Skills/Rogue/ArrowComparison/"))) return false;
    for(auto* Object:GetRenderers(System)) if(!Object->IsIn(System)) return false;
    const auto Replace=[&](UMaterialInterface* M){auto* Found=Replacements.Find(M);return Found?*Found:M;};
    System->Modify();
    // User material bindings take precedence over renderer ExplicitMat.
    // Remap defaults on this project copy as well, preserving the authored binding.
    auto& Parameters=System->GetExposedParameters();
    TArray<FNiagaraVariable> Variables;
    Parameters.GetParameters(Variables);
    for(const auto& Variable:Variables)
        if(Variable.IsUObject())
            if(auto* Material=Cast<UMaterialInterface>(Parameters.GetUObject(Variable).Get()))
                if(auto* Replacement=Replacements.Find(Material)) Parameters.SetUObject(*Replacement,Variable);
    for (auto* Object:GetRenderers(System))
    {
        Object->Modify();
        if(auto* S=Cast<UNiagaraSpriteRendererProperties>(Object))
        {
            S->Material=Replace(S->Material); S->MICMaterial=nullptr;
            FPropertyChangedEvent Change(FindFProperty<FProperty>(S->GetClass(),TEXT("Material")),EPropertyChangeType::ValueSet);
            S->PostEditChangeProperty(Change);
        }
        else if(auto* R=Cast<UNiagaraRibbonRendererProperties>(Object))
        {
            R->Material=Replace(R->Material); R->MICMaterial=nullptr;
            FPropertyChangedEvent Change(FindFProperty<FProperty>(R->GetClass(),TEXT("Material")),EPropertyChangeType::ValueSet);
            R->PostEditChangeProperty(Change);
        }
        else if(auto* Mesh=Cast<UNiagaraMeshRendererProperties>(Object))
        {
            if(Mesh->Meshes.Num()==1 && Mesh->Meshes[0].Mesh)
            {
                Mesh->bOverrideMaterials=true;
                const auto& Slots=Mesh->Meshes[0].Mesh->GetStaticMaterials();
                // An enabled but empty/null override still falls back to the mesh's material.
                if(Mesh->OverrideMaterials.Num()<Slots.Num()) Mesh->OverrideMaterials.SetNum(Slots.Num());
                for(int32 Index=0;Index<Mesh->OverrideMaterials.Num();++Index)
                {
                    auto& Override=Mesh->OverrideMaterials[Index];
                    UMaterialInterface* Material=Override.ExplicitMat;
                    if(!Material && Slots.IsValidIndex(Index)) Material=Slots[Index].MaterialInterface;
                    Override.ExplicitMat=Replace(Material);
                }
            }
            else return false;
            Mesh->MICOverrideMaterials.Reset();Mesh->UpdateMICs();
        }
        Object->PostEditChange();
    }
    System->PostEditChange();System->MarkPackageDirty();return true;
}
