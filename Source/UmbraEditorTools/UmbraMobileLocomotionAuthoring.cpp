#include "UmbraSkillEditorLibrary.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/BlendSpace.h"
#include "AnimGraphNode_SaveCachedPose.h"
#include "AnimGraphNode_BlendSpacePlayer.h"
#include "AnimGraphNode_BlendListByBool.h"
#include "K2Node_CallFunction.h"
#include "K2Node_VariableGet.h"
#include "K2Node_VariableSet.h"
#include "EdGraphSchema_K2.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"

// Cache actor/GAS reads on the EventGraph game thread; pose evaluation only reads variables.
static bool CacheCastInputs(UAnimBlueprint* BP)
{
    const TArray<FName> Functions={TEXT("GetCastMovementDirection"),TEXT("GetCastMovementPlayRate"),TEXT("UseDirectionalCastLocomotion")};
    const TArray<FName> Variables={TEXT("CastMovementDirection"),TEXT("CastMovementPlayRate"),TEXT("CastMovementActive")};
    for (int32 I=0;I<3;++I)
    {
        FEdGraphPinType Type;Type.PinCategory=I==2 ? UEdGraphSchema_K2::PC_Boolean : UEdGraphSchema_K2::PC_Real;
        if (I!=2) Type.PinSubCategory=UEdGraphSchema_K2::PC_Float;
        if (FBlueprintEditorUtils::FindNewVariableIndex(BP,Variables[I])==INDEX_NONE)
            if (!FBlueprintEditorUtils::AddMemberVariable(BP,Variables[I],Type)) return false;
    }
    TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);UEdGraph* Event=nullptr;UEdGraph* Anim=nullptr;UK2Node_VariableSet* Tail=nullptr;bool bCached=false;
    for (auto* G:Graphs)
    {
        if (G->GetFName()==TEXT("AnimGraph")) Anim=G;
        if (G->GetFName()!=TEXT("EventGraph")) continue;
        Event=G;
        for (UEdGraphNode* N:G->Nodes) if (auto* Set=Cast<UK2Node_VariableSet>(N))
        {
            if (Set->VariableReference.GetMemberName()==Variables[2]) bCached=true;
            if (Set->VariableReference.GetMemberName()==TEXT("LocomotionAnimationPlayRate")
                && Set->FindPin(TEXT("LocomotionAnimationPlayRate"))->LinkedTo.Num()) Tail=Set;
        }
    }
    if (!Event||!Anim||!Tail) return false;
    auto Add=[](UEdGraph* G,UEdGraphNode* N){G->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->AllocateDefaultPins();};
    if (!bCached)
    {
        auto* Ref=NewObject<UK2Node_VariableGet>(Event);Ref->VariableReference.SetSelfMember(TEXT("UmbraCharacterRef"));Add(Event,Ref);
        auto* Exec=Tail->FindPin(TEXT("then"));if (!Exec || Exec->LinkedTo.Num()) return false;
        for (int32 I=0;I<3;++I)
        {
            auto* Call=NewObject<UK2Node_CallFunction>(Event);Call->SetFromFunction(AUmbraPlayerCharacter::StaticClass()->FindFunctionByName(Functions[I]));Add(Event,Call);
            auto* Set=NewObject<UK2Node_VariableSet>(Event);Set->VariableReference.SetSelfMember(Variables[I]);Add(Event,Set);
            const auto* Schema=Event->GetSchema();
            if (!Schema->TryCreateConnection(Ref->FindPin(TEXT("UmbraCharacterRef")),Call->FindPin(TEXT("self")))
                || !Schema->TryCreateConnection(Call->FindPin(TEXT("ReturnValue")),Set->FindPin(Variables[I]))
                || !Schema->TryCreateConnection(Exec,Set->FindPin(TEXT("execute")))) return false;
            Exec=Set->FindPin(TEXT("then"));Call->NodePosX=Tail->NodePosX+250+I*300;Set->NodePosX=Call->NodePosX;Set->NodePosY=Tail->NodePosY;Call->NodePosY=Tail->NodePosY+250;
        }
    }
    const auto Nodes=Anim->Nodes;
    for (UEdGraphNode* N:Nodes) if (auto* Call=Cast<UK2Node_CallFunction>(N))
    {
        const int32 I=Functions.IndexOfByKey(Call->FunctionReference.GetMemberName());if (I==INDEX_NONE) continue;
        auto* Get=NewObject<UK2Node_VariableGet>(Anim);Get->VariableReference.SetSelfMember(Variables[I]);Add(Anim,Get);
        Get->NodePosX=Call->NodePosX;Get->NodePosY=Call->NodePosY;
        const auto Links=Call->FindPin(TEXT("ReturnValue"))->LinkedTo;Call->BreakAllNodeLinks();
        for (auto* Pin:Links) if (!Anim->GetSchema()->TryCreateConnection(Get->FindPin(Variables[I]),Pin)) return false;
        FBlueprintEditorUtils::RemoveNode(BP,Call,true);
    }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);
    BP->MarkPackageDirty();return BP->Status!=BS_Error;
}

bool UUmbraSkillEditorLibrary::ConfigureDirectionalCastLocomotion(UAnimBlueprint* Blueprint,UBlendSpace* BlendSpace)
{
    if (!Blueprint || !BlendSpace || !Blueprint->GetPathName().StartsWith(TEXT("/Game/Blueprints/"))) return false;
    TArray<UEdGraph*> Graphs; Blueprint->GetAllGraphs(Graphs);
    UAnimGraphNode_SaveCachedPose* Cache=nullptr;
    for (auto* Graph:Graphs) for (UEdGraphNode* Node:Graph->Nodes)
        if (auto* C=Cast<UAnimGraphNode_SaveCachedPose>(Node); C && C->CacheName==TEXT("LocoPose")) Cache=C;
    if (!Cache) return false;
    auto* Graph=Cache->GetGraph(); auto* Input=Cache->FindPin(TEXT("Pose"));
    if (!Input || Input->LinkedTo.Num()!=1) return false;
    // Re-running this authoring step must never stack another pose layer.
    for (UEdGraphNode* N:Graph->Nodes) if (N->NodeComment==TEXT("Umbra directional mobile cast")) return CacheCastInputs(Blueprint);
    Blueprint->Modify();
    auto Add=[Graph](UEdGraphNode* N,int32 X,int32 Y)
    { Graph->AddNode(N,false,false); N->CreateNewGuid(); N->PostPlacedNewNode(); N->AllocateDefaultPins(); N->NodePosX=X; N->NodePosY=Y; };
    auto Link=[Graph](UEdGraphNode* A,const TCHAR* AP,UEdGraphNode* B,const TCHAR* BP)
    { auto* P=A->FindPin(AP);auto* Q=B->FindPin(BP);return P&&Q&&Graph->GetSchema()->TryCreateConnection(P,Q); };
    auto* Ref=NewObject<UK2Node_VariableGet>(Graph);Ref->VariableReference.SetSelfMember(TEXT("UmbraCharacterRef"));Add(Ref,-1600,900);
    auto Call=[&](FName Name,int32 Y)
    {
        auto* N=NewObject<UK2Node_CallFunction>(Graph);
        N->SetFromFunction(AUmbraPlayerCharacter::StaticClass()->FindFunctionByName(Name));Add(N,-1300,Y);
        return Link(Ref,TEXT("UmbraCharacterRef"),N,TEXT("self")) ? N : nullptr;
    };
    auto* Direction=Call(GET_FUNCTION_NAME_CHECKED(AUmbraPlayerCharacter,GetCastMovementDirection),800);
    auto* Rate=Call(GET_FUNCTION_NAME_CHECKED(AUmbraPlayerCharacter,GetCastMovementPlayRate),1000);
    auto* Active=Call(GET_FUNCTION_NAME_CHECKED(AUmbraPlayerCharacter,UseDirectionalCastLocomotion),1200);
    if (!Direction||!Rate||!Active) return false;
    auto* Player=NewObject<UAnimGraphNode_BlendSpacePlayer>(Graph);Player->Node.SetBlendSpace(BlendSpace);Add(Player,-900,800);
    for (int32 I=0;I<Player->ShowPinForProperties.Num();++I) if (Player->ShowPinForProperties[I].PropertyName==TEXT("PlayRate")) Player->SetPinVisibility(true,I);
    auto* Y=Player->FindPin(TEXT("Y"));if (!Y) return false;Y->DefaultValue=TEXT("100.0");
    auto* Blend=NewObject<UAnimGraphNode_BlendListByBool>(Graph);Add(Blend,-500,900);Blend->NodeComment=TEXT("Umbra directional mobile cast");
    Blend->FindPin(TEXT("BlendTime_0"))->DefaultValue=TEXT("0.1");Blend->FindPin(TEXT("BlendTime_1"))->DefaultValue=TEXT("0.15");
    auto* Previous=Input->LinkedTo[0];Input->BreakAllPinLinks();
    if (!Link(Direction,TEXT("ReturnValue"),Player,TEXT("X")) || !Link(Rate,TEXT("ReturnValue"),Player,TEXT("PlayRate"))
        || !Link(Active,TEXT("ReturnValue"),Blend,TEXT("bActiveValue")) || !Link(Player,TEXT("Pose"),Blend,TEXT("BlendPose_0"))
        || !Graph->GetSchema()->TryCreateConnection(Previous,Blend->FindPin(TEXT("BlendPose_1")))
        || !Graph->GetSchema()->TryCreateConnection(Blend->FindPin(TEXT("Pose")),Input)) return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(Blueprint);FKismetEditorUtilities::CompileBlueprint(Blueprint);
    Blueprint->MarkPackageDirty();return Blueprint->Status!=BS_Error && CacheCastInputs(Blueprint);
}

#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequence.h"
#include "UObject/UnrealType.h"
FString UUmbraSkillEditorLibrary::ReadCastLocomotion(AActor* Actor)
{
    auto* C=Cast<AUmbraPlayerCharacter>(Actor);auto* Instance=C ? C->GetMesh()->GetAnimInstance() : nullptr;
    if (!Instance) return TEXT("missing");
    for (TFieldIterator<FStructProperty> It(Instance->GetClass());It;++It)
        if (It->Struct==FAnimNode_BlendSpacePlayer::StaticStruct())
        {
            auto* Node=It->ContainerPtrToValuePtr<FAnimNode_BlendSpacePlayer>(Instance);
            auto* BS=Node->GetBlendSpace();if (!BS || BS->GetFName()!=TEXT("BS_Greystone_CastMovement")) continue;
            // Re-evaluate sample weights at the live node input (the engine sample cache is private).
            TArray<FBlendSampleData> Samples; int32 Triangle=INDEX_NONE;
            BS->GetSamplesFromBlendInput(Node->GetFilteredPosition(),Samples,Triangle,true);
            const FBlendSampleData* Sample=nullptr;
            for (const auto& S:Samples) if (!Sample || S.TotalWeight>Sample->TotalWeight) Sample=&S;
            const FString Name=Sample && BS->GetBlendSamples().IsValidIndex(Sample->SampleDataIndex)
                ? GetNameSafe(BS->GetBlendSample(Sample->SampleDataIndex).Animation) : TEXT("none");
            return FString::Printf(TEXT("%s|%.3f|%.3f"),*Name,Node->GetPosition().X,Node->GetPlayRate());
        }
    return TEXT("missing node");
}

