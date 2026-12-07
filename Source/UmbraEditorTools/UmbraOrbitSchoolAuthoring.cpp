#include "UmbraSkillEditorLibrary.h"
#include "NiagaraSystem.h"
#include "NiagaraEmitter.h"
#include "NiagaraScript.h"
#include "NiagaraScriptSource.h"
#include "NiagaraGraph.h"
#include "NiagaraNodeFunctionCall.h"
#include "ViewModels/Stack/NiagaraStackGraphUtilities.h"

bool UUmbraSkillEditorLibrary::ConfigureOrbitSchoolAura(UNiagaraSystem* System)
{
    if(!System || !System->GetPathName().StartsWith(TEXT("/Game/Skills/Greystone/FX/")))return false;
    const FNiagaraVariable Color(FNiagaraTypeDefinition::GetColorDef(),TEXT("User.Color"));
    System->GetExposedParameters().AddParameter(Color);
    const FLinearColor Default(3.f,3.f,3.f,1.f);
    System->GetExposedParameters().SetParameterData(reinterpret_cast<const uint8*>(&Default),Color);
    for(auto& Handle:System->GetEmitterHandles())
    {
        auto* Data=Handle.GetEmitterData();if(!Data || !Handle.GetIsEnabled())continue;
        // Sword-attached aura follows the orbit without leaving detached particles in world space.
        Data->bLocalSpace=true;
        auto* Source=Cast<UNiagaraScriptSource>(Data->GraphSource);
        if(!Source || !Source->NodeGraph)continue;
        TArray<UNiagaraNodeFunctionCall*> Nodes;Source->NodeGraph->GetNodesOfClass(Nodes);
        for(auto* Node:Nodes)
        {
            if(!Node->GetFunctionName().StartsWith(TEXT("Color")))continue;
            auto& Pin=FNiagaraStackGraphUtilities::GetOrCreateStackFunctionInputOverridePin(*Node,
                FNiagaraParameterHandle(FName(*(Node->GetFunctionName()+TEXT(".Color")))),FNiagaraTypeDefinition::GetColorDef(),FGuid(),FGuid());
            Pin.BreakAllPinLinks();TSet<FNiagaraVariableBase> Known;Known.Add(Color);
            FNiagaraStackGraphUtilities::SetLinkedParameterValueForFunctionInput(Pin,Color,Known);
        }
        TArray<UNiagaraScript*> Scripts;Data->GetScripts(Scripts);
        for(auto* Script:Scripts)
        {
            TArray<FNiagaraVariable> Variables;Script->RapidIterationParameters.GetParameters(Variables);
            for(const auto& V:Variables)
            {
                // Pack sword shapes are centered using an offset; the runtime already centers the component.
                if(V.GetName().ToString().EndsWith(TEXT("ShapeLocation001.Offset")) && V.GetType()==FNiagaraTypeDefinition::GetVec3Def())
                { const FVector3f Zero(0);Script->RapidIterationParameters.SetParameterData(reinterpret_cast<const uint8*>(&Zero),V); }
            }
        }
        Source->NodeGraph->Modify();
    }
    System->RequestCompile(true);System->WaitForCompilationComplete();System->MarkPackageDirty();return true;
}
