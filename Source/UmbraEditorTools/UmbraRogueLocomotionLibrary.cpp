#include "UmbraRogueLocomotionLibrary.h"
#include "Animation/AnimBlueprint.h"
#include "AnimGraphNode_BlendListByBool.h"
#include "AnimGraphNode_TwoWayBlend.h"
#include "K2Node_VariableGet.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"

bool UUmbraRogueLocomotionLibrary::ConfigureSpeedBlend(UAnimBlueprint* BP)
{
    if (!BP || BP->GetPathName() != TEXT("/Game/Characters/Rogue/ABP_RogueBowDown.ABP_RogueBowDown")) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    UAnimGraphNode_BlendListByBool* Old = nullptr;
    for (auto* G : Graphs) for (UEdGraphNode* N : G->Nodes)
    {
        if (N->NodeComment == TEXT("Rogue measured speed blend")) return true;
        if (auto* B = Cast<UAnimGraphNode_BlendListByBool>(N))
        {
            if (Old) return false;
            Old = B;
        }
    }
    if (!Old) return false;
    auto* Run = Old->FindPin(TEXT("BlendPose_0"));
    auto* Idle = Old->FindPin(TEXT("BlendPose_1"));
    auto* Output = Old->FindPin(TEXT("Pose"));
    if (!Run || !Idle || !Output || Run->LinkedTo.Num()!=1 || Idle->LinkedTo.Num()!=1 || Output->LinkedTo.Num()!=1) return false;
    auto* RunPose = Run->LinkedTo[0]; auto* IdlePose = Idle->LinkedTo[0]; auto* Destination = Output->LinkedTo[0];
    auto* Graph = Old->GetGraph();
    BP->Modify(); Graph->Modify();
    const auto Add = [Graph](UEdGraphNode* N, int32 X, int32 Y)
    { Graph->AddNode(N,false,false); N->CreateNewGuid(); N->PostPlacedNewNode(); N->AllocateDefaultPins(); N->NodePosX=X; N->NodePosY=Y; };
    auto* Blend = NewObject<UAnimGraphNode_TwoWayBlend>(Graph);
    Blend->NodeComment = TEXT("Rogue measured speed blend"); Add(Blend,Old->NodePosX,Old->NodePosY);
    auto* Alpha = NewObject<UK2Node_VariableGet>(Graph);
    Alpha->VariableReference.SetSelfMember(TEXT("MovementBlendAlpha")); Add(Alpha,Old->NodePosX-250,Old->NodePosY+250);
    Old->BreakAllNodeLinks();
    const auto Link = [Graph](UEdGraphPin* A,UEdGraphPin* B) { return A && B && Graph->GetSchema()->TryCreateConnection(A,B); };
    if (!Link(IdlePose,Blend->FindPin(TEXT("A"))) || !Link(RunPose,Blend->FindPin(TEXT("B")))
        || !Link(Alpha->FindPin(TEXT("MovementBlendAlpha")),Blend->FindPin(TEXT("Alpha")))
        || !Link(Blend->FindPin(TEXT("Pose")),Destination)) return false;
    Graph->RemoveNode(Old);
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status != BS_Error;
}
