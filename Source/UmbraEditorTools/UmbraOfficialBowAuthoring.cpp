#include "UmbraRogueLocomotionLibrary.h"
#include "Animation/UmbraOfficialBowAnimInstance.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimSequence.h"
#include "Animation/BlendSpace.h"
#include "Animation/Skeleton.h"
#include "Animation/AnimData/IAnimationDataController.h"
#include "Animation/AnimData/IAnimationDataModel.h"
#include "AnimGraphNode_SequencePlayer.h"
#include "AnimGraphNode_BlendSpacePlayer.h"
#include "AnimStateTransitionNode.h"
#include "AnimStateNodeBase.h"
#include "AnimStateNode.h"
#include "K2Node_VariableGet.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"

bool UUmbraRogueLocomotionLibrary::ConfigureGroundTransitionsRepair(UAnimBlueprint* BP, float StopEntryTime)
{
    if (!BP || BP->GetPathName() != TEXT("/Game/Characters/Rogue/Review/ABP_SparrowMotionRepair.ABP_SparrowMotionRepair")
        || StopEntryTime < 0.f || StopEntryTime > 1.1f) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    float StopLength = 0.f;
    for (UEdGraph* Graph : Graphs)
    {
        for (UEdGraphNode* Node : Graph->Nodes)
        {
            if (auto* Player = Cast<UAnimGraphNode_SequencePlayer>(Node))
            {
                if (Graph->GetFName() == TEXT("JogStart") || Graph->GetFName() == TEXT("JogStop"))
                {
                    // One-shot entry poses must not inherit a fading Run leader's cycle phase.
                    Player->Modify(); Player->Node.SetGroupName(NAME_None);
                    Player->Node.SetGroupMethod(EAnimSyncMethod::DoNotSync);
                    if (Graph->GetFName() == TEXT("JogStop"))
                    {
                        Player->Node.SetStartPosition(StopEntryTime);
                        StopLength = Player->Node.GetSequence()->GetPlayLength();
                    }
                }
            }
            if (auto* State = Cast<UAnimStateNode>(Node);
                State && (State->GetStateName() == TEXT("JogStart") || State->GetStateName() == TEXT("JogStop")))
            {
                State->Modify(); State->bAlwaysResetOnEntry = true;
            }
        }
    }
    if (StopLength <= StopEntryTime + .9f) return false;
    for (UEdGraph* Graph : Graphs)
        if (Graph->GetFName() == TEXT("Ground Locomotion"))
            for (UEdGraphNode* Node : Graph->Nodes)
                if (auto* Transition = Cast<UAnimStateTransitionNode>(Node);
                    Transition && Transition->GetPreviousState() && Transition->GetNextState()
                    && Transition->GetPreviousState()->GetStateName() == TEXT("JogStop")
                    && Transition->GetNextState()->GetStateName() == TEXT("Idle"))
                {
                    Transition->Modify(); Transition->CrossfadeDuration = .25f;
                    Transition->AutomaticRuleTriggerTime = StopLength - StopEntryTime - .65f;
                }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP); FKismetEditorUtilities::CompileBlueprint(BP);
    BP->MarkPackageDirty(); return BP->Status != BS_Error;
}

bool UUmbraRogueLocomotionLibrary::ConfigureTravelRunRate(UAnimBlueprint* BP)
{
    if (!BP || BP->GetPathName() != TEXT("/Game/Characters/Rogue/Review/ABP_SparrowCalibratedTravel.ABP_SparrowCalibratedTravel")) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    bool Connected = false;
    for (UEdGraph* Graph : Graphs)
        if (Graph->GetFName() == TEXT("Run"))
        {
            const auto Nodes = Graph->Nodes;
            for (UEdGraphNode* Node : Nodes)
                if (auto* Player = Cast<UAnimGraphNode_BlendSpacePlayer>(Node))
                {
                    Player->Modify();
                    for (int32 I = 0; I < Player->ShowPinForProperties.Num(); ++I)
                        if (Player->ShowPinForProperties[I].PropertyName == TEXT("PlayRate")) Player->SetPinVisibility(true, I);
                    auto* Pin = Player->FindPin(TEXT("PlayRate"));
                    if (!Pin || !Pin->LinkedTo.IsEmpty()) return false;
                    auto* Getter = NewObject<UK2Node_VariableGet>(Graph);
                    Getter->VariableReference.SetSelfMember(TEXT("RunPlayRate"));
                    Graph->AddNode(Getter, false, false); Getter->CreateNewGuid(); Getter->PostPlacedNewNode(); Getter->AllocateDefaultPins();
                    Getter->NodePosX = Player->NodePosX - 220; Getter->NodePosY = Player->NodePosY + 100;
                    Connected = Graph->GetSchema()->TryCreateConnection(Getter->FindPin(TEXT("RunPlayRate")), Pin);
                }
        }
    if (!Connected) return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP); FKismetEditorUtilities::CompileBlueprint(BP);
    BP->MarkPackageDirty(); return BP->Status != BS_Error;
}

bool UUmbraRogueLocomotionLibrary::ConfigureTravelStartTiming(UAnimBlueprint* BP, float ExitSourceTime, float BlendSeconds)
{
    if (!BP || BP->GetPathName() != TEXT("/Game/Characters/Rogue/Review/ABP_SparrowTimedTravel.ABP_SparrowTimedTravel")
        || ExitSourceTime <= 0.f || BlendSeconds <= 0.f) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    float Length = 0.f;
    for (auto* Graph : Graphs)
        if (Graph->GetFName() == TEXT("JogStart"))
            for (UEdGraphNode* Node : Graph->Nodes)
                if (auto* Player = Cast<UAnimGraphNode_SequencePlayer>(Node))
                {
                    Player->Modify(); Player->Node.SetStartPosition(0.f);
                    Length = Player->Node.GetSequence()->GetPlayLength();
                }
    if (Length <= ExitSourceTime + BlendSeconds) return false;
    for (auto* Graph : Graphs)
        if (Graph->GetFName() == TEXT("Ground Locomotion"))
            for (UEdGraphNode* Node : Graph->Nodes)
                if (auto* Transition = Cast<UAnimStateTransitionNode>(Node);
                    Transition && Transition->GetPreviousState() && Transition->GetNextState()
                    && Transition->GetPreviousState()->GetStateName() == TEXT("JogStart")
                    && Transition->GetNextState()->GetStateName() == TEXT("Run"))
                {
                    Transition->Modify(); Transition->CrossfadeDuration = BlendSeconds;
                    Transition->AutomaticRuleTriggerTime = Length - ExitSourceTime;
                }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP); BP->MarkPackageDirty();
    return BP->Status != BS_Error;
}

bool UUmbraRogueLocomotionLibrary::PrepareOfficialBaseline(UAnimBlueprint* BP, UAnimSequence* IdleOverride,
    UAnimSequence* StartOverride, UAnimSequence* StopOverride, UBlendSpace* RunOverride)
{
    if (!BP || !BP->GetPathName().StartsWith(TEXT("/Game/Characters/Rogue/Review/ABP_Sparrow"))
        || BP->ParentClass != UUmbraOfficialBowAnimInstance::StaticClass()) return false;
    BP->Modify();
    TArray<UEdGraph*> Graphs;
    BP->GetAllGraphs(Graphs);
    for (UEdGraph* Graph : Graphs)
    {
        if (Graph->GetFName() == TEXT("EventGraph"))
        {
            Graph->Modify();
            const auto Nodes = Graph->Nodes;
            for (UEdGraphNode* Node : Nodes) FBlueprintEditorUtils::RemoveNode(BP, Node, true);
        }
        else
        {
            for (UEdGraphNode* Node : Graph->Nodes)
            {
                if (auto* Player = Cast<UAnimGraphNode_SequencePlayer>(Node))
                {
                    UAnimSequence* Replacement = Graph->GetFName() == TEXT("Idle") ? IdleOverride
                        : Graph->GetFName() == TEXT("JogStart") ? StartOverride
                        : Graph->GetFName() == TEXT("JogStop") ? StopOverride : nullptr;
                    if (Replacement)
                    {
                        Player->Modify();
                        Player->Node.SetSequence(Replacement);
                    }
                }
                if (auto* Player = Cast<UAnimGraphNode_BlendSpacePlayer>(Node);
                    Player && RunOverride && Graph->GetFName() == TEXT("Run"))
                {
                    Player->Modify();
                    Player->Node.SetBlendSpace(RunOverride);
                }
            }
        }
    }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    BP->MarkPackageDirty();
    return BP->Status != BS_Error;
}

bool UUmbraRogueLocomotionLibrary::BakeLocomotionRange(UAnimSequence* Source,UAnimSequence* Destination,float StartTime,float EndTime,float Duration)
{
    if (!Source || !Destination || Source==Destination || !Destination->GetPathName().StartsWith(TEXT("/Game/Characters/Rogue/Animation/"))
        || StartTime<0 || EndTime>Source->GetPlayLength() || EndTime<=StartTime || Duration<=0) return false;
    const auto& Ref=Source->GetSkeleton()->GetReferenceSkeleton();
    auto& Controller=Destination->GetController();Destination->Modify();
    Controller.OpenBracket(NSLOCTEXT("Umbra","RogueRange","Author reviewed Sparrow locomotion range"));
    Controller.ResetModel();Controller.SetFrameRate(FFrameRate(60,1));
    const int32 Frames=FMath::Max(1,FMath::RoundToInt(Duration*60.f));Controller.SetNumberOfFrames(FFrameNumber(Frames));
    bool OK=true;
    for (int32 Bone=0;Bone<Ref.GetRawBoneNum();++Bone)
    {
        const FName Name=Ref.GetBoneName(Bone);TArray<FTransform> Keys;
        if (!Source->GetDataModel()->IsValidBoneTrackName(Name)) continue;
        Source->GetDataModel()->GetBoneTrackTransforms(Name,Keys);if(Keys.IsEmpty())continue;
        TArray<FVector> Positions,Scales;TArray<FQuat> Rotations;
        for(int32 F=0;F<=Frames;++F)
        {
            const float T=FMath::Lerp(StartTime,EndTime,float(F)/Frames);
            const float P=FMath::Clamp(T/Source->GetPlayLength(),0.f,1.f)*(Keys.Num()-1);
            const int32 A=FMath::FloorToInt(P),B=FMath::Min(A+1,Keys.Num()-1);
            FTransform Pose;Pose.Blend(Keys[A],Keys[B],P-A);
            if(Name==TEXT("root"))Pose=Keys[0];
            Positions.Add(Pose.GetTranslation());Rotations.Add(Pose.GetRotation());Scales.Add(Pose.GetScale3D());
        }
        OK &= Controller.AddBoneCurve(Name);OK &= Controller.SetBoneTrackKeys(Name,Positions,Rotations,Scales);
    }
    Controller.NotifyPopulated();Controller.CloseBracket();Destination->Notifies.Reset();
    Destination->bEnableRootMotion=false;Destination->bForceRootLock=true;
    Destination->PostEditChange();Destination->MarkPackageDirty();return OK;
}

bool UUmbraRogueLocomotionLibrary::ConfigureOfficialGraph(UAnimBlueprint* BP,UAnimSequence* Idle,UAnimSequence* Start,UAnimSequence* Stop,UBlendSpace* Run)
{
    if(!BP || !Idle || !Start || !Stop || !Run || BP->GetPathName()!=TEXT("/Game/Characters/Rogue/ABP_SparrowOfficial.ABP_SparrowOfficial")
        || BP->ParentClass!=UUmbraOfficialBowAnimInstance::StaticClass())return false;
    BP->Modify();TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);
    int32 StartCount=0,StopCount=0,RunCount=0;
    for(auto* G:Graphs)
    {
        G->Modify();
        // Official EventGraph casts/binds the third-person demo character. Native adapter supplies
        // the same graph variables from our pawn, while project foot-contact audio remains central.
        if(G->GetFName()==TEXT("EventGraph"))
        {
            const auto Nodes=G->Nodes;for(UEdGraphNode* N:Nodes)FBlueprintEditorUtils::RemoveNode(BP,N,true);
            continue;
        }
        const auto Add=[G](UEdGraphNode* N){G->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->AllocateDefaultPins();};
        const auto Rate=[&](UAnimGraphNode_Base* N,FName Property)
        {
            for(int32 I=0;I<N->ShowPinForProperties.Num();++I)
                if(N->ShowPinForProperties[I].PropertyName==TEXT("PlayRate"))N->SetPinVisibility(true,I);
            auto* Pin=N->FindPin(TEXT("PlayRate"));if(!Pin)return false;Pin->BreakAllPinLinks();
            auto* Get=NewObject<UK2Node_VariableGet>(G);Get->VariableReference.SetSelfMember(Property);Add(Get);
            Get->NodePosX=N->NodePosX-220;Get->NodePosY=N->NodePosY+100;
            return G->GetSchema()->TryCreateConnection(Get->FindPin(Property),Pin);
        };
        const auto Nodes=G->Nodes;
        for(UEdGraphNode* N:Nodes)
        {
            if(auto* P=Cast<UAnimGraphNode_SequencePlayer>(N))
            {
                if(G->GetFName()==TEXT("Idle")){P->Node.SetSequence(Idle);P->Node.SetStartPosition(0);P->Node.SetLoopAnimation(true);}
                if(G->GetFName()==TEXT("JogStart") || G->GetFName()==TEXT("JogStop"))
                {
                    const bool IsStart=G->GetFName()==TEXT("JogStart");
                    P->Node.SetSequence(IsStart?Start:Stop);P->Node.SetStartPosition(0);P->Node.SetLoopAnimation(false);
                    if(!Rate(P,TEXT("StartStopPlayRate")))return false;
                    IsStart?++StartCount:++StopCount;
                }
            }
            if(auto* P=Cast<UAnimGraphNode_BlendSpacePlayer>(N);P && G->GetFName()==TEXT("Run"))
            {P->Node.SetBlendSpace(Run);if(!Rate(P,TEXT("RunPlayRate")))return false;++RunCount;}
            if(auto* V=Cast<UK2Node_VariableGet>(N);V && G->GetFName()==TEXT("AnimGraph") && V->VariableReference.GetMemberName()==TEXT("IsAccelerating"))
            {
                auto* Old=V->FindPin(TEXT("IsAccelerating"));const auto Links=Old->LinkedTo;
                auto* Get=NewObject<UK2Node_VariableGet>(G);Get->VariableReference.SetSelfMember(TEXT("bLayerBowAttack"));Add(Get);
                Get->NodePosX=V->NodePosX;Get->NodePosY=V->NodePosY;Old->BreakAllPinLinks();
                for(auto* Link:Links)if(!G->GetSchema()->TryCreateConnection(Get->FindPin(TEXT("bLayerBowAttack")),Link))return false;
            }
            if(auto* T=Cast<UAnimStateTransitionNode>(N);T && G->GetFName()==TEXT("Ground Locomotion"))
            {
                const FString From=T->GetPreviousState()?T->GetPreviousState()->GetStateName():TEXT("");
                const FString To=T->GetNextState()?T->GetNextState()->GetStateName():TEXT("");
                T->CrossfadeDuration=.10f;
                T->bAutomaticRuleBasedOnSequencePlayerInState=(From==TEXT("JogStart") && To==TEXT("Run")) || (From==TEXT("JogStop") && To==TEXT("Idle"));
                T->AutomaticRuleTriggerTime=-1.f;
                if(To==TEXT("Idle"))T->CrossfadeDuration=.14f;
            }
        }
    }
    if(StartCount!=1 || StopCount!=1 || RunCount!=1)return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);
    BP->MarkPackageDirty();return BP->Status!=BS_Error;
}
