#include "UmbraSkillEditorLibrary.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "Animation/BlendSpace.h"
#include "AnimGraphNode_BlendSpacePlayer.h"
#include "AnimGraphNode_BlendListByBool.h"
#include "AnimGraphNode_LayeredBoneBlend.h"
#include "AnimGraphNode_SequencePlayer.h"
#include "AnimGraphNode_StateResult.h"
#include "K2Node_Event.h"
#include "K2Node_ExecutionSequence.h"
#include "K2Node_CallFunction.h"
#include "K2Node_DynamicCast.h"
#include "K2Node_VariableGet.h"
#include "K2Node_VariableSet.h"
#include "Kismet/KismetMathLibrary.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "EdGraphSchema_K2.h"
#include "Animation/BlendSpace1D.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Misc/PackageName.h"
#include "UObject/UnrealType.h"
#include "AnimStateTransitionNode.h"
#include "AnimStateNode.h"
#include "AnimGraphNode_TransitionResult.h"

static bool ConfigureWaveStop(UAnimBlueprint* BP)
{
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    UAnimStateTransitionNode* Original=nullptr;
    for(auto* G:Graphs) for(UEdGraphNode* N:G->Nodes)
    {
        if(N->NodeComment==TEXT("Umbra wave physical stop exit"))return true;
        if(auto* T=Cast<UAnimStateTransitionNode>(N);T && T->GetPreviousState() && T->GetNextState()
            && T->GetPreviousState()->GetStateName()==TEXT("JogStop") && T->GetNextState()->GetStateName()==TEXT("Idle"))Original=T;
    }
    if(!Original)return false;
    auto* Machine=Original->GetGraph();BP->Modify();
    auto* Exit=NewObject<UAnimStateTransitionNode>(Machine);Machine->AddNode(Exit,false,false);
    Exit->CreateNewGuid();Exit->PostPlacedNewNode();Exit->AllocateDefaultPins();
    Exit->CreateConnections(Original->GetPreviousState(),Original->GetNextState());
    Exit->PriorityOrder=0;Exit->CrossfadeDuration=.10f;Exit->NodeComment=TEXT("Umbra wave physical stop exit");
    auto* G=Exit->GetBoundGraph();UAnimGraphNode_TransitionResult* Result=nullptr;
    for(UEdGraphNode* N:G->Nodes)if(auto* R=Cast<UAnimGraphNode_TransitionResult>(N))Result=R;
    if(!Result)return false;
    auto Add=[&](UEdGraphNode* N){G->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->AllocateDefaultPins();};
    auto Get=[&](FName Name){auto* N=NewObject<UK2Node_VariableGet>(G);N->VariableReference.SetSelfMember(Name);Add(N);return N->FindPin(Name);};
    auto* Less=NewObject<UK2Node_CallFunction>(G);Less->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("Less_DoubleDouble")));Add(Less);Less->FindPinChecked(TEXT("B"))->DefaultValue=TEXT("3.0");
    auto* And=NewObject<UK2Node_CallFunction>(G);And->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("BooleanAND")));Add(And);
    auto Link=[&](UEdGraphPin* A,UEdGraphPin* B){return G->GetSchema()->TryCreateConnection(A,B);};
    if(!Link(Get(TEXT("Speed")),Less->FindPinChecked(TEXT("A"))) || !Link(Less->FindPinChecked(TEXT("ReturnValue")),And->FindPinChecked(TEXT("A")))
        || !Link(Get(TEXT("MobileWaveLayer")),And->FindPinChecked(TEXT("B"))) || !Link(And->FindPinChecked(TEXT("ReturnValue")),Result->FindPinChecked(TEXT("bCanEnterTransition"))))return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);BP->MarkPackageDirty();return BP->Status!=BS_Error;
}

bool UUmbraSkillEditorLibrary::ConfigureGreystoneMobileGraph(UAnimBlueprint* BP,UBlendSpace* Movement)
{
    if (!BP || !Movement || BP->GetPathName()!=TEXT("/Game/Blueprints/Player/Greystone_AnimBlueprint.Greystone_AnimBlueprint")) return false;
    TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);
    UEdGraph* Event=nullptr;UEdGraph* Anim=nullptr;UK2Node_Event* Update=nullptr;UAnimGraphNode_BlendListByBool* FullBody=nullptr;
    bool bAlreadyConfigured=false;
    for (auto* G:Graphs)
    {
        if (G->GetFName()==TEXT("EventGraph")) {Event=G;for(UEdGraphNode* N:G->Nodes) if(auto* E=Cast<UK2Node_Event>(N);E && E->EventReference.GetMemberName()==TEXT("BlueprintUpdateAnimation")) Update=E;}
        if (G->GetFName()==TEXT("AnimGraph")) {Anim=G;for(UEdGraphNode* N:G->Nodes) if(auto* B=Cast<UAnimGraphNode_BlendListByBool>(N); B && B->GetFName()==TEXT("AnimGraphNode_BlendListByBool_16")) FullBody=B;}
        for(UEdGraphNode* N:G->Nodes) if(N->NodeComment==TEXT("Umbra mobile wave input cache")) bAlreadyConfigured=true;
    }
    if(!Event||!Anim||!Update||!FullBody)return false;
    // True selects the existing layered pose; false selects the full-body montage.
    // Refuse unknown graph layouts rather than overwriting an artist's routing.
    auto* TruePose=FullBody->FindPin(TEXT("BlendPose_0"));
    auto* Selector=FullBody->FindPin(TEXT("bActiveValue"));
    if(!TruePose || TruePose->LinkedTo.Num()!=1 || !Cast<UAnimGraphNode_LayeredBoneBlend>(TruePose->LinkedTo[0]->GetOwningNode())
        || !Selector || Selector->LinkedTo.Num()!=1)return false;
    if(bAlreadyConfigured)
    {
        auto* Condition=Cast<UK2Node_CallFunction>(Selector->LinkedTo[0]->GetOwningNode());
        if(!Condition)return false;
        auto* B=Condition->FindPin(TEXT("B"));
        if(!B || B->LinkedTo.Num()!=1)return false;
        auto* Core=Cast<UK2Node_VariableGet>(B->LinkedTo[0]->GetOwningNode());
        if(Condition->FunctionReference.GetMemberName()==TEXT("BooleanOR"))
            return Core && Core->VariableReference.GetMemberName()==TEXT("MobileWaveLayer") && ConfigureWaveStop(BP);
        auto* Not=Cast<UK2Node_CallFunction>(B->LinkedTo[0]->GetOwningNode());
        if(Condition->FunctionReference.GetMemberName()!=TEXT("BooleanAND") || !Not
            || Not->FunctionReference.GetMemberName()!=TEXT("Not_PreBool"))return false;
        auto* A=Not->FindPin(TEXT("A"));
        if(!A || A->LinkedTo.Num()!=1)return false;
        Core=Cast<UK2Node_VariableGet>(A->LinkedTo[0]->GetOwningNode());
        if(!Core || Core->VariableReference.GetMemberName()!=TEXT("MobileWaveLayer"))return false;
        BP->Modify();Condition->Modify();Not->Modify();
        // AND/OR have identical boolean pin signatures. Reconstruct preserves A and output links.
        Condition->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("BooleanOR")));
        Condition->ReconstructNode();B=Condition->FindPin(TEXT("B"));B->BreakAllPinLinks();
        if(!Anim->GetSchema()->TryCreateConnection(A->LinkedTo[0],B))return false;
        // Leave the now-unused NOT node in place; no official nodes or EventGraph are removed.
        FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
        FKismetEditorUtilities::CompileBlueprint(BP);BP->MarkPackageDirty();return BP->Status!=BS_Error;
    }
    BP->Modify();
    auto Add=[](UEdGraph* G,UEdGraphNode* N){G->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->AllocateDefaultPins();};
    auto Link=[](UEdGraphPin* A,UEdGraphPin* B){return A && B && A->GetOwningNode()->GetGraph()->GetSchema()->TryCreateConnection(A,B);};
    const FName Vars[]={TEXT("MobileWaveLayer"),TEXT("MobileWaveDirection"),TEXT("MobileWaveRate")};
    const FName Funcs[]={TEXT("IsMobileWavePresentation"),TEXT("GetBowMovementDirection"),TEXT("GetCastMovementPlayRate")};
    for(int32 I=0;I<3;++I){FEdGraphPinType T;T.PinCategory=I==0?UEdGraphSchema_K2::PC_Boolean:UEdGraphSchema_K2::PC_Real;if(I)T.PinSubCategory=UEdGraphSchema_K2::PC_Float;if(!FBlueprintEditorUtils::AddMemberVariable(BP,Vars[I],T))return false;}
    auto* Seq=NewObject<UK2Node_ExecutionSequence>(Event);Add(Event,Seq);Seq->NodeComment=TEXT("Umbra mobile wave input cache");
    auto* Exec=Update->FindPin(TEXT("then"));const auto Old=Exec->LinkedTo;Exec->BreakAllPinLinks();
    if(!Link(Exec,Seq->GetExecPin()))return false;for(auto* P:Old)if(!Link(Seq->GetThenPinGivenIndex(0),P))return false;
    auto* Owner=NewObject<UK2Node_CallFunction>(Event);Owner->SetFromFunction(UAnimInstance::StaticClass()->FindFunctionByName(TEXT("TryGetPawnOwner")));Add(Event,Owner);
    auto* CastPawn=NewObject<UK2Node_DynamicCast>(Event);CastPawn->TargetType=AUmbraPlayerCharacter::StaticClass();Add(Event,CastPawn);
    if(!Link(Owner->FindPin(TEXT("ReturnValue")),CastPawn->FindPin(TEXT("Object")))||!Link(Seq->GetThenPinGivenIndex(1),CastPawn->FindPin(TEXT("execute"))))return false;
    Exec=CastPawn->FindPin(TEXT("then"));
    for(int32 I=0;I<3;++I){auto* Call=NewObject<UK2Node_CallFunction>(Event);Call->SetFromFunction(AUmbraPlayerCharacter::StaticClass()->FindFunctionByName(Funcs[I]));Add(Event,Call);auto* Set=NewObject<UK2Node_VariableSet>(Event);Set->VariableReference.SetSelfMember(Vars[I]);Add(Event,Set);if(!Link(CastPawn->GetCastResultPin(),Call->FindPin(TEXT("self")))||!Link(Call->FindPin(TEXT("ReturnValue")),Set->FindPin(Vars[I]))||!Link(Exec,Set->FindPin(TEXT("execute"))))return false;Exec=Set->FindPin(TEXT("then"));}
    auto Get=[&](UEdGraph* G,FName Name){auto* N=NewObject<UK2Node_VariableGet>(G);N->VariableReference.SetSelfMember(Name);Add(G,N);return N->FindPin(Name);};
    // Preserve the official condition outside core casts; core casts force the masked (true) branch.
    auto* Or=NewObject<UK2Node_CallFunction>(Anim);Or->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("BooleanOR")));Add(Anim,Or);
    auto* Previous=Selector->LinkedTo[0];Selector->BreakAllPinLinks();
    if(!Link(Get(Anim,Vars[0]),Or->FindPin(TEXT("B")))||!Link(Previous,Or->FindPin(TEXT("A")))||!Link(Or->FindPin(TEXT("ReturnValue")),Selector))return false;
    // The older generic cast loop bypasses the state machine. Disable that bypass only for wave casts.
    for (UEdGraphNode* N:Anim->Nodes) if (N->NodeComment==TEXT("Umbra directional mobile cast"))
    {
        auto* Pin=N->FindPin(TEXT("bActiveValue")); if(!Pin||Pin->LinkedTo.Num()!=1)return false;
        auto* PreviousCastCondition=Pin->LinkedTo[0];Pin->BreakAllPinLinks();
        auto* Not=NewObject<UK2Node_CallFunction>(Anim);Not->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("Not_PreBool")));Add(Anim,Not);
        auto* And=NewObject<UK2Node_CallFunction>(Anim);And->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("BooleanAND")));Add(Anim,And);
        if(!Link(Get(Anim,Vars[0]),Not->FindPin(TEXT("A")))||!Link(PreviousCastCondition,And->FindPin(TEXT("A")))||!Link(Not->FindPin(TEXT("ReturnValue")),And->FindPin(TEXT("B")))||!Link(And->FindPin(TEXT("ReturnValue")),Pin))return false;
        break;
    }
    // Preserve the dedicated attack-movement asset and its pace. Keep official Start/Stop sources unchanged.
    int32 Changed=0;
    for(auto* G:Graphs)
    {
        const int32 Index=G->GetFName()==TEXT("JogStart")?0:G->GetFName()==TEXT("Run")?1:G->GetFName()==TEXT("JogStop")?2:-1;
        if(Index!=1)continue;
        UAnimGraphNode_StateResult* Result=nullptr;float Entry=0.f;
        for(UEdGraphNode* N:G->Nodes){if(auto* R=Cast<UAnimGraphNode_StateResult>(N))Result=R;if(auto* P=Cast<UAnimGraphNode_SequencePlayer>(N))Entry=P->Node.GetSequence() ? P->Node.GetStartPosition()/P->Node.GetSequence()->GetPlayLength() : 0.f;}
        if(!Result)continue;auto* Input=Result->FindPin(TEXT("Result"));if(!Input||Input->LinkedTo.Num()!=1)return false;
        auto* Prior=Input->LinkedTo[0];Input->BreakAllPinLinks();
        auto* Player=NewObject<UAnimGraphNode_BlendSpacePlayer>(G);Player->Node.SetBlendSpace(Movement);Player->Node.SetLoop(Index==1);FindFProperty<FFloatProperty>(FAnimNode_BlendSpacePlayer::StaticStruct(),TEXT("StartPosition"))->SetPropertyValue_InContainer(&Player->Node,Entry);Add(G,Player);
        Player->FindPin(TEXT("Y"))->DefaultValue=TEXT("100.0");
        for(int32 I=0;I<Player->ShowPinForProperties.Num();++I)if(Player->ShowPinForProperties[I].PropertyName==TEXT("PlayRate"))Player->SetPinVisibility(true,I);
        auto* Blend=NewObject<UAnimGraphNode_BlendListByBool>(G);Add(G,Blend);Blend->FindPin(TEXT("BlendTime_0"))->DefaultValue=TEXT("0.08");Blend->FindPin(TEXT("BlendTime_1"))->DefaultValue=TEXT("0.08");
        if(!Link(Get(G,Vars[1]),Player->FindPin(TEXT("X")))||!Link(Get(G,Vars[0]),Blend->FindPin(TEXT("bActiveValue")))||!Link(Player->FindPin(TEXT("Pose")),Blend->FindPin(TEXT("BlendPose_0")))||!Link(Prior,Blend->FindPin(TEXT("BlendPose_1")))||!Link(Blend->FindPin(TEXT("Pose")),Input))return false;
        if(Index==1&&!Link(Get(G,Vars[2]),Player->FindPin(TEXT("PlayRate"))))return false;
        ++Changed;
    }
    if(Changed!=1)return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);BP->MarkPackageDirty();return BP->Status!=BS_Error && ConfigureWaveStop(BP);
}

