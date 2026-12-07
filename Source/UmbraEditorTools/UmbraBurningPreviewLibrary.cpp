#include "UmbraBurningPreviewLibrary.h"
#include "NiagaraSystem.h"
#include "NiagaraEmitter.h"
#include "NiagaraScript.h"
#include "NiagaraSpriteRendererProperties.h"
#include "NiagaraSystemFactoryNew.h"
#include "NiagaraEditorUtilities.h"
#include "NiagaraScriptSource.h"
#include "NiagaraGraph.h"
#include "NiagaraNodeFunctionCall.h"
#include "ViewModels/Stack/NiagaraStackGraphUtilities.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "UObject/Package.h"
#include "UI/UmbraDamageNumber.h"
#include "GameFramework/PlayerController.h"

TArray<UUserWidget*> UUmbraBurningPreviewLibrary::ReviewStatusNumbers(APlayerController* Controller,
    TSubclassOf<UUmbraDamageNumber> NumberClass, FVector Position)
{
    TArray<UUserWidget*> Result;
    if (!Controller || !NumberClass) return Result;
    const float Times[] = {.08f,.35f,.65f};
    for (int32 I=0; I<3; ++I)
    {
        auto* Number=CreateWidget<UUmbraDamageNumber>(Controller,NumberClass);
        if (!Number) continue;
        Number->AddToPlayerScreen(30);
        Number->StartTyped(120.f,2,false,Position,I,3,nullptr,true);
        Number->FreezePreviewAt(Times[I]);
        Result.Add(Number);
    }
    return Result;
}

FString UUmbraBurningPreviewLibrary::ReviewPerfectFire(UNiagaraSystem* System, bool bTune)
{
    if (!System) return TEXT("Missing system");
    if (bTune && !System->GetPathName().StartsWith(TEXT("/Game/Combat/Elements/NS_PerfectFire_"))) return TEXT("Preview copies only");
    FString Report;
    const bool bLimb = System->GetName().Contains(TEXT("Limb"));
    if (bTune) System->Modify();
    TArray<FNiagaraVariable> UserVariables;
    System->GetExposedParameters().GetParameters(UserVariables);
    for (auto& V : UserVariables)
    {
        if (const uint8* Bytes = System->GetExposedParameters().GetParameterData(V)) V.SetData(Bytes);
        Report += TEXT("USER ") + V.ToString() + TEXT("\n");
    }
    for (auto& Handle : System->GetEmitterHandles())
    {
        auto* Data = Handle.GetEmitterData(); if (!Data) continue;
        if (bTune)
        {
            // These are world-space authored particles: component scale alone
            // does not reduce their authored size, travel or accumulated light.
            Data->bLocalSpace = true;
            if (Handle.GetName().ToString().Contains(TEXT("Lights")) || Handle.GetName().ToString().Contains(TEXT("Heat")))
                Handle.SetIsEnabled(false, *System, false);
        }
        Report += FString::Printf(TEXT("EMITTER %s local=%d enabled=%d\n"), *Handle.GetName().ToString(), Data->bLocalSpace, Handle.GetIsEnabled());
        for (auto* Renderer : Data->GetRenderers())
            Report += TEXT("RENDERER ") + Renderer->GetClass()->GetName() + TEXT("\n");
        TArray<UNiagaraScript*> Scripts; Data->GetScripts(Scripts);
        Scripts.AddUnique(System->GetSystemSpawnScript()); Scripts.AddUnique(System->GetSystemUpdateScript());
        for (auto* Script : Scripts)
        {
            TArray<FNiagaraVariable> Variables; Script->RapidIterationParameters.GetParameters(Variables);
            for (auto& V : Variables)
            {
                const FString Name = V.GetName().ToString();
                if (bTune && Name.Contains(TEXT("NE_Flame_")))
                {
                    if (V.GetType() == FNiagaraTypeDefinition::GetFloatDef())
                    {
                        float Value = 0.f; bool bChange = true;
                        if (Name.EndsWith(TEXT("Uniform Sprite Size Min"))) Value = bLimb ? 22.f : 32.f;
                        else if (Name.EndsWith(TEXT("Uniform Sprite Size Max"))) Value = bLimb ? 34.f : 48.f;
                        else if (Name.EndsWith(TEXT("Lifetime Min"))) Value = .6f;
                        else if (Name.EndsWith(TEXT("Lifetime Max"))) Value = .95f;
                        else if (Name.EndsWith(TEXT("InitializeParticle.Lifetime"))) Value = .75f;
                        else if (Name.EndsWith(TEXT("Sphere Radius"))) Value = bLimb ? 2.f : 4.f;
                        else if (Name.EndsWith(TEXT("SpawnRate.SpawnRate"))) Value = bLimb ? 7.f : 10.f;
                        else if (Name.EndsWith(TEXT("Color.Scale Alpha"))) Value = .8f;
                        else bChange = false;
                        if (bChange) Script->RapidIterationParameters.SetParameterData(reinterpret_cast<const uint8*>(&Value), V);
                    }
                    if (V.GetType() == FNiagaraTypeDefinition::GetVec3Def() &&
                        (Name.EndsWith(TEXT("RandomRangeVector.Minimum")) || Name.EndsWith(TEXT("RandomRangeVector.Maximum"))))
                    {
                        const bool bMax = Name.EndsWith(TEXT("Maximum"));
                        const FVector3f Value(0, 0, bLimb ? (bMax ? 40.f : 22.f) : (bMax ? 65.f : 35.f));
                        Script->RapidIterationParameters.SetParameterData(reinterpret_cast<const uint8*>(&Value), V);
                    }
                }
                if (const uint8* Bytes = Script->RapidIterationParameters.GetParameterData(V)) V.SetData(Bytes);
                Report += V.ToString() + TEXT("\n");
            }
        }
    }
    if (bTune)
    {
        System->RequestCompile(false);
        System->WaitForCompilationComplete();
        System->MarkPackageDirty();
    }
    return Report;
}

FString UUmbraBurningPreviewLibrary::BuildFireBurn(UMaterialInterface* Material)
{
    if (!Material || !Material->GetPathName().StartsWith(TEXT("/Game/Combat/Elements/"))) return TEXT("Missing project material");
    const TCHAR* Path=TEXT("/Game/Combat/Elements/NS_FireBurn_BodyPreview");
    auto* System=LoadObject<UNiagaraSystem>(nullptr,Path);
    if (!System)
    {
        auto* Template=LoadObject<UNiagaraEmitter>(nullptr,TEXT("/Niagara/DefaultAssets/Templates/Emitters/Fountain"));
        if (!Template) return TEXT("Missing Fountain template");
        System=NewObject<UNiagaraSystem>(CreatePackage(Path),TEXT("NS_FireBurn_BodyPreview"),RF_Public|RF_Standalone|RF_Transactional);
        UNiagaraSystemFactoryNew::InitializeSystem(System,true);
        FNiagaraEditorUtilities::AddEmitterToSystem(*System,*Template,Template->GetExposedVersion().VersionGuid);
        FAssetRegistryModule::AssetCreated(System);
    }
    FString Report;
    System->Modify();
    for (auto& Handle:System->GetEmitterHandles())
    {
        auto* Data=Handle.GetEmitterData(); if (!Data) continue;
        Data->bLocalSpace=true; Data->SimTarget=ENiagaraSimTarget::CPUSim;
        for (auto* Renderer:Data->GetRenderers()) if (auto* Sprite=Cast<UNiagaraSpriteRendererProperties>(Renderer))
        {
            Sprite->Material=Material; Sprite->SubImageSize=FVector2D(1,1);
            Sprite->Alignment=ENiagaraSpriteAlignment::Unaligned;
            Sprite->FacingMode=ENiagaraSpriteFacingMode::FaceCamera;
        }
        if (auto* Source=Cast<UNiagaraScriptSource>(Data->GraphSource); Source && Source->NodeGraph)
        {
            TArray<UNiagaraNodeFunctionCall*> Nodes; Source->NodeGraph->GetNodesOfClass(Nodes);
            for (auto* Node:Nodes)
            {
                const FString Name=Node->GetFunctionName(); Report+=TEXT("MODULE ")+Name+TEXT("\n");
                if (Name.Contains(TEXT("Gravity"))) FNiagaraStackGraphUtilities::SetModuleIsEnabled(*Node,false);
            }
            Source->NodeGraph->NotifyGraphChanged();
        }
        TArray<UNiagaraScript*> Scripts; Data->GetScripts(Scripts);
        Scripts.AddUnique(System->GetSystemSpawnScript()); Scripts.AddUnique(System->GetSystemUpdateScript());
        for (auto* Script:Scripts)
        {
            TArray<FNiagaraVariable> Variables; Script->RapidIterationParameters.GetParameters(Variables);
            for (auto& Variable:Variables)
            {
                const FString Name=Variable.GetName().ToString();
                if (Variable.GetType()==FNiagaraTypeDefinition::GetFloatDef())
                {
                    float Value=0; bool Change=true;
                    if (Name.EndsWith(TEXT("Lifetime Min"))) Value=.65f;
                    else if (Name.EndsWith(TEXT("Lifetime Max"))) Value=.95f;
                    else if (Name.EndsWith(TEXT("SpawnRate.SpawnRate"))) Value=1.75f;
                    else if (Name.EndsWith(TEXT("Spawn Probability"))) Value=1.f;
                    else if (Name.Contains(TEXT("Radius"))) Value=5.f;
                    else if (Name.Contains(TEXT("Cone Angle"))) Value=12.f;
                    else if (Name.EndsWith(TEXT("Velocity Speed Scale"))) Value=1.f;
                    else if (Name.EndsWith(TEXT("Speed Falloff From Cone Axis"))) Value=0.f;
                    else if (Name.EndsWith(TEXT("RandomRangeFloat.Minimum"))) Value=20.f;
                    else if (Name.EndsWith(TEXT("RandomRangeFloat.Maximum"))) Value=32.f;
                    else if (Name.EndsWith(TEXT("Speed Limit"))) Value=40.f;
                    else if (Name.Contains(TEXT("Sprite Rotation Angle"))) Value=0.f;
                    else if (Name.Contains(TEXT("Drag"))) Value=1.f;
                    else if (Name.Contains(TEXT("Sprite Size")) || Name.Contains(TEXT("SpriteSize"))) Value=42.f;
                    else Change=false;
                    if (Change) Script->RapidIterationParameters.SetParameterData(reinterpret_cast<const uint8*>(&Value),Variable);
                }
                if (Variable.GetType()==FNiagaraTypeDefinition::GetVec2Def() && (Name.Contains(TEXT("Sprite Size")) || Name.Contains(TEXT("SpriteSize"))))
                {
                    const FVector2f Size(26.f,46.f);
                    Script->RapidIterationParameters.SetParameterData(reinterpret_cast<const uint8*>(&Size),Variable);
                }
                if (const uint8* Bytes=Script->RapidIterationParameters.GetParameterData(Variable))
                {Variable.SetData(Bytes);Report+=Variable.ToString()+TEXT("\n");}
            }
        }
    }
    System->RequestCompile(false); System->WaitForCompilationComplete(); System->MarkPackageDirty();
    return Report;
}
