#include "UmbraSkillEditorLibrary.h"
#include "NiagaraSystem.h"
#include "NiagaraScript.h"
int32 UUmbraSkillEditorLibrary::WhitenNeutralFocus(UNiagaraSystem* System)
{
    if (!System || !System->GetPathName().StartsWith(TEXT("/Game/Skills/Greystone/FX/NS_BattleFocus_Neutral"))) return -1;
    int32 Count=0;
    auto Whiten = [&Count](FNiagaraParameterStore& Store)
    {
        TArray<FNiagaraVariable> Variables; Store.GetParameters(Variables);
        for (const auto& V : Variables)
        {
            if (!V.GetName().ToString().Contains(TEXT("Color"))) continue;
            const uint8* Data=Store.GetParameterData(V); if (!Data) continue;
            if (V.GetType()==FNiagaraTypeDefinition::GetColorDef() || V.GetType()==FNiagaraTypeDefinition::GetVec4Def())
            {
                FVector4f Value; FMemory::Memcpy(&Value,Data,sizeof(Value));
                const float Intensity=FMath::Max3(Value.X,Value.Y,Value.Z);
                Value.X=Value.Y=Value.Z=Intensity;
                Store.SetParameterData(reinterpret_cast<const uint8*>(&Value),V); ++Count;
            }
            else if(V.GetType()==FNiagaraTypeDefinition::GetVec3Def())
            {
                FVector3f Value; FMemory::Memcpy(&Value,Data,sizeof(Value));
                Value=FVector3f(FMath::Max3(Value.X,Value.Y,Value.Z));
                Store.SetParameterData(reinterpret_cast<const uint8*>(&Value),V); ++Count;
            }
        }
    };
    System->Modify(); Whiten(System->GetExposedParameters());
    TArray<UObject*> Objects; GetObjectsWithOuter(System,Objects,true);
    for(auto* O:Objects) if(auto* Script=Cast<UNiagaraScript>(O))
    { Script->Modify(); Whiten(Script->RapidIterationParameters); }
    System->RequestCompile(false); System->MarkPackageDirty(); return Count;
}
