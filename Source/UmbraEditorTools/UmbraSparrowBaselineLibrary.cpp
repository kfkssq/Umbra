#include "UmbraSparrowBaselineLibrary.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimNode_StateMachine.h"
#include "Animation/AnimSequence.h"
#include "AnimGraphNode_SequencePlayer.h"
#include "AnimGraphNode_BlendSpacePlayer.h"
#include "Animation/BlendSpace.h"
#include "AnimStateTransitionNode.h"
#include "AnimStateNode.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphPin.h"
#include "EdGraphSchema_K2.h"
#include "K2Node_Event.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "AnimNodes/AnimNode_LayeredBoneBlend.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/Skeleton.h"
#include "UObject/UnrealType.h"
#include "AnimGraphNode_TransitionResult.h"
#include "K2Node_CallFunction.h"
#include "K2Node_VariableGet.h"
#include "Kismet/KismetMathLibrary.h"

bool UUmbraSparrowBaselineLibrary::ConfigureMobileStopExit(UAnimBlueprint* BP)
{
    if (!BP || BP->GetPathName()!=TEXT("/Game/Characters/Rogue/Review/ABP_SparrowMobileCore.ABP_SparrowMobileCore"))return false;
    TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);
    UAnimStateTransitionNode* Exit=nullptr;UAnimGraphNode_SequencePlayer* Stop=nullptr;
    for(auto* G:Graphs)for(UEdGraphNode* N:G->Nodes)
    {
        if(G->GetFName()==TEXT("JogStop"))if(auto* P=Cast<UAnimGraphNode_SequencePlayer>(N))Stop=P;
        if(auto* T=Cast<UAnimStateTransitionNode>(N))
            if(T->GetPreviousState() && T->GetNextState() && T->GetPreviousState()->GetStateName()==TEXT("JogStop")
                && T->GetNextState()->GetStateName()==TEXT("Idle"))Exit=T;
    }
    if(!Exit || !Stop)return false;
    auto* G=Exit->GetBoundGraph();UAnimGraphNode_TransitionResult* Result=nullptr;
    for(UEdGraphNode* N:G->Nodes)if(auto* R=Cast<UAnimGraphNode_TransitionResult>(N))Result=R;
    if(!Result)return false;
    for(UEdGraphNode* N:G->Nodes)if(N->NodeComment==TEXT("Umbra stop waits for actual rest"))return true;
    BP->Modify();Exit->Modify();Stop->Modify();Result->Modify();
    // The automatic remaining-time threshold belonged to the longer travel clip.
    // Reusing it with directional JogStop immediately selected Idle while still coasting.
    Exit->bAutomaticRuleBasedOnSequencePlayerInState=false;Exit->CrossfadeDuration=.08f;
    Stop->Node.SetPlayRate(2.6f); // .85 -> 1.50 source window over the current .25 s braking window.
    auto Add=[&](UEdGraphNode* N){G->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->AllocateDefaultPins();};
    auto* Speed=NewObject<UK2Node_VariableGet>(G);Speed->VariableReference.SetSelfMember(TEXT("Speed"));Add(Speed);
    auto* Less=NewObject<UK2Node_CallFunction>(G);Less->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("Less_DoubleDouble")));Add(Less);
    Less->NodeComment=TEXT("Umbra stop waits for actual rest");Less->FindPinChecked(TEXT("B"))->DefaultValue=TEXT("3.0");
    auto* Input=Result->FindPinChecked(TEXT("bCanEnterTransition"));Input->BreakAllPinLinks();
    if(!G->GetSchema()->TryCreateConnection(Speed->FindPinChecked(TEXT("Speed")),Less->FindPinChecked(TEXT("A")))
        || !G->GetSchema()->TryCreateConnection(Less->FindPinChecked(TEXT("ReturnValue")),Input))return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);BP->MarkPackageDirty();return BP->Status!=BS_Error;
}

bool UUmbraSparrowBaselineLibrary::ReplaceTravelPose(UAnimBlueprint* BP, FName State, UAnimationAsset* Animation)
{
    if (!BP || !Animation || !BP->GetPathName().StartsWith(TEXT("/Game/Characters/Rogue/Review/ABP_SparrowTravelStep"))
        || BP->ParentClass != UAnimInstance::StaticClass() || BP->TargetSkeleton != Animation->GetSkeleton()) return false;
    if (State != TEXT("Idle") && State != TEXT("JogStart") && State != TEXT("Run") && State != TEXT("JogStop")) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    TArray<UEdGraphNode*> Players;
    for (UEdGraph* Graph : Graphs)
        if (Graph->GetFName() == State)
            for (UEdGraphNode* Node : Graph->Nodes)
                if ((State == TEXT("Run") && Cast<UAnimGraphNode_BlendSpacePlayer>(Node))
                    || (State != TEXT("Run") && Cast<UAnimGraphNode_SequencePlayer>(Node))) Players.Add(Node);
    if (Players.Num() != 1) return false;
    auto* Sequence = Cast<UAnimSequence>(Animation);
    auto* Blend = Cast<UBlendSpace>(Animation);
    if ((State == TEXT("Run") && !Blend) || (State != TEXT("Run") && !Sequence)) return false;
    // AutomaticRuleTriggerTime is a remaining-time threshold. Preserve the source-time
    // exit when exchanging clips of different lengths, rather than skipping the start.
    UAnimStateTransitionNode* Exit = nullptr;
    float NewRemaining = -1.f;
    if (Sequence && (State == TEXT("JogStart") || State == TEXT("JogStop")))
    {
        auto* Previous = CastChecked<UAnimGraphNode_SequencePlayer>(Players[0])->Node.GetSequence();
        if (!Previous) return false;
        for (UEdGraph* Graph : Graphs)
            if (Graph->GetFName() == TEXT("Ground Locomotion"))
                for (UEdGraphNode* Node : Graph->Nodes)
                    if (auto* T = Cast<UAnimStateTransitionNode>(Node))
                        if (T->GetPreviousState() && T->GetNextState()
                            && T->GetPreviousState()->GetStateName() == State.ToString()
                            && T->GetNextState()->GetStateName() == (State == TEXT("JogStart") ? TEXT("Run") : TEXT("Idle"))
                            && T->bAutomaticRuleBasedOnSequencePlayerInState && T->AutomaticRuleTriggerTime >= 0.f)
                        {
                            const float ExitTime = Previous->GetPlayLength() - T->AutomaticRuleTriggerTime;
                            if (ExitTime < 0.f || ExitTime + T->CrossfadeDuration >= Sequence->GetPlayLength()) return false;
                            Exit = T; NewRemaining = Sequence->GetPlayLength() - ExitTime;
                        }
    }
    BP->Modify(); Players[0]->Modify();
    if (Exit) { Exit->Modify(); Exit->AutomaticRuleTriggerTime = NewRemaining; }
    if (auto* Player = Cast<UAnimGraphNode_SequencePlayer>(Players[0])) Player->Node.SetSequence(Sequence);
    else CastChecked<UAnimGraphNode_BlendSpacePlayer>(Players[0])->Node.SetBlendSpace(Blend);
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status != BS_Error;
}

bool UUmbraSparrowBaselineLibrary::ConfigureGroundExit(UAnimBlueprint* BP, FName State, float SourceExitTime, float BlendSeconds)
{
    const bool bStart = State == TEXT("JogStart");
    const FString Expected = bStart
        ? TEXT("/Game/Characters/Rogue/Review/ABP_SparrowStartExit.ABP_SparrowStartExit")
        : TEXT("/Game/Characters/Rogue/Review/ABP_SparrowStopExit.ABP_SparrowStopExit");
    if (!BP || BP->GetPathName() != Expected || (!bStart && State != TEXT("JogStop"))
        || !FMath::IsFinite(SourceExitTime) || !FMath::IsFinite(BlendSeconds)
        || SourceExitTime <= 0.f || BlendSeconds <= 0.f || BlendSeconds > .4f) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    UAnimSequenceBase* Sequence = nullptr;
    UAnimStateTransitionNode* Exit = nullptr;
    float Entry = 0.f;
    for (UEdGraph* Graph : Graphs)
    {
        for (UEdGraphNode* Node : Graph->Nodes)
        {
            if (Graph->GetFName() == State)
                if (auto* Player = Cast<UAnimGraphNode_SequencePlayer>(Node))
                { Sequence = Player->Node.GetSequence(); Entry = Player->Node.GetStartPosition(); }
            if (Graph->GetFName() == TEXT("Ground Locomotion"))
                if (auto* Transition = Cast<UAnimStateTransitionNode>(Node))
                    if (Transition->GetPreviousState() && Transition->GetNextState()
                        && Transition->GetPreviousState()->GetStateName() == State.ToString()
                        && Transition->GetNextState()->GetStateName() == (bStart ? TEXT("Run") : TEXT("Idle")))
                        Exit = Transition;
        }
    }
    if (!Sequence || !Exit || SourceExitTime <= Entry || SourceExitTime + BlendSeconds >= Sequence->GetPlayLength()) return false;
    BP->Modify(); Exit->Modify();
    // One controlled timing change; preserve EventGraph, sequence, entry phase and playback rate.
    Exit->bAutomaticRuleBasedOnSequencePlayerInState = true;
    Exit->AutomaticRuleTriggerTime = Sequence->GetPlayLength() - SourceExitTime;
    Exit->CrossfadeDuration = BlendSeconds;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status != BS_Error;
}

FString UUmbraSparrowBaselineLibrary::ReadGroundPlayback(UAnimInstance* Instance)
{
    if (!Instance) return TEXT("");
    const FName Name(TEXT("Ground Locomotion"));
    const auto* Machine = Instance->GetStateMachineInstanceFromName(Name);
    if (!Machine) return TEXT("");
    const int32 Index = Instance->GetStateMachineIndex(Name);
    return FString::Printf(TEXT("%s|%.6f"), *Instance->GetCurrentStateName(Index).ToString(),
        Instance->GetRelevantAnimTime(Index, Machine->GetCurrentState()));
}

FString UUmbraSparrowBaselineLibrary::ReadMobilePoseFlow(UAnimInstance* Instance)
{
    if (!Instance) return TEXT("");
    FNodeDebugData Debug(Instance);
    Instance->GatherDebugData(Debug);
    FString Result;
    for (const auto& Row : Debug.GetFlattenedDebugData())
        Result += FString::Printf(TEXT("%.6f|%s\n"), Row.AbsoluteWeight, *Row.DebugLine);
    // Read the engine's rebuilt skeleton-space mask, never infer it from slot names.
    const auto* Mesh = Instance->GetSkelMeshComponent();
    const auto* Asset = Mesh ? Mesh->GetSkeletalMeshAsset() : nullptr;
    const auto* Skeleton = Asset ? Asset->GetSkeleton() : nullptr;
    auto* Weights = FindFProperty<FArrayProperty>(FAnimNode_LayeredBoneBlend::StaticStruct(), TEXT("PerBoneBlendWeights"));
    if (Skeleton && Weights)
        for (TFieldIterator<FStructProperty> It(Instance->GetClass()); It; ++It)
            if (It->Struct == FAnimNode_LayeredBoneBlend::StaticStruct())
            {
                auto* Node = It->ContainerPtrToValuePtr<FAnimNode_LayeredBoneBlend>(Instance);
                FScriptArrayHelper Values(Weights, Weights->ContainerPtrToValuePtr<void>(Node));
                Result += FString::Printf(TEXT("MASK|%s layer0=%.6f"), *It->GetName(), Node->BlendWeights.IsEmpty() ? 0.f : Node->BlendWeights[0]);
                for (const FName Bone : {FName(TEXT("pelvis")),FName(TEXT("thigh_l")),FName(TEXT("calf_l")),FName(TEXT("foot_l")),FName(TEXT("thigh_r")),FName(TEXT("calf_r")),FName(TEXT("foot_r")),FName(TEXT("spine_03"))})
                {
                    const int32 Index = Skeleton->GetReferenceSkeleton().FindBoneIndex(Bone);
                    if (Values.IsValidIndex(Index))
                        Result += FString::Printf(TEXT(" %s=%.6f"), *Bone.ToString(), reinterpret_cast<const FPerBoneBlendWeight*>(Values.GetRawPtr(Index))->BlendWeight);
                }
                Result += TEXT("\n");
            }
    return Result;
}

bool UUmbraSparrowBaselineLibrary::DisconnectSparrowDemoEvents(UAnimBlueprint* BP)
{
    if (!BP || BP->GetPathName() != TEXT("/Game/Characters/Rogue/Review/ABP_SparrowEventGraphControl.ABP_SparrowEventGraphControl")
        || BP->ParentClass != UAnimInstance::StaticClass()) return false;

    // The generic owner update already works with Umbra's Character. Only demo entry
    // points are disconnected, as in Greystone; never replace BlueprintUpdateAnimation.
    const TArray<FName> DemoEvents = {
        TEXT("BlueprintInitializeAnimation"), TEXT("BlueprintBeginPlay"),
        TEXT("AnimNotify_SaveAttack"), TEXT("AnimNotify_ResetCombo")};
    TArray<UEdGraph*> Graphs;
    BP->GetAllGraphs(Graphs);
    TArray<UEdGraphPin*> Pins;
    TSet<FName> Found;
    bool bHasUpdate = false;
    for (UEdGraph* Graph : Graphs)
    {
        if (Graph->GetFName() != TEXT("EventGraph")) continue;
        for (UEdGraphNode* Node : Graph->Nodes)
        {
            UK2Node_Event* Event = Cast<UK2Node_Event>(Node);
            if (!Event) continue;
            const FName Name = Event->EventReference.GetMemberName();
            UEdGraphPin* Then = Event->FindPin(UEdGraphSchema_K2::PN_Then);
            if (Name == TEXT("BlueprintUpdateAnimation"))
                bHasUpdate = Then && !Then->LinkedTo.IsEmpty();
            if (DemoEvents.Contains(Name))
            {
                if (!Then || Found.Contains(Name)) return false;
                Found.Add(Name);
                Pins.Add(Then);
            }
        }
    }
    // Fail before mutation if the source differs from the inspected official export.
    if (!bHasUpdate || Found.Num() != DemoEvents.Num()) return false;
    BP->Modify();
    for (UEdGraphPin* Pin : Pins)
    {
        Pin->GetOwningNode()->Modify();
        Pin->BreakAllPinLinks();
    }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status != BS_Error;
}

#include "K2Node_CallFunction.h"
#include "K2Node_DynamicCast.h"
#include "K2Node_VariableSet.h"
#include "K2Node_VariableGet.h"
#include "Kismet/KismetMathLibrary.h"
#include "Characters/UmbraPlayerCharacter.h"

bool UUmbraSparrowBaselineLibrary::ConfigureTravelPace(UAnimBlueprint* BP, float ReferenceSpeed)
{
    if (!BP || BP->GetPathName() != TEXT("/Game/Characters/Rogue/Review/ABP_SparrowTravelStep5.ABP_SparrowTravelStep5")
        || !FMath::IsFinite(ReferenceSpeed) || ReferenceSpeed < 100.f) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    UEdGraph* Event = nullptr; UEdGraph* Run = nullptr; UK2Node_VariableSet* Tail = nullptr;
    UAnimGraphNode_BlendSpacePlayer* Player = nullptr;
    for (auto* G : Graphs)
    {
        if (G->GetFName() == TEXT("EventGraph"))
        {
            Event = G;
            for (UEdGraphNode* N : G->Nodes)
                if (auto* Set = Cast<UK2Node_VariableSet>(N))
                    if (Set->VariableReference.GetMemberName() == TEXT("FullBody")) Tail = Set;
        }
        if (G->GetFName() == TEXT("Run"))
        {
            Run = G;
            for (UEdGraphNode* N : G->Nodes) if (auto* P = Cast<UAnimGraphNode_BlendSpacePlayer>(N)) Player = P;
        }
    }
    if (!Event || !Run || !Player || !Tail || !Tail->FindPin(TEXT("then")) || !Tail->FindPin(TEXT("then"))->LinkedTo.IsEmpty()) return false;
    const FName Variable(TEXT("TravelRunPlayRate"));
    if (FBlueprintEditorUtils::FindNewVariableIndex(BP, Variable) != INDEX_NONE) return false;
    const float Scale = 500.f / ReferenceSpeed;
    FEdGraphPinType Type; Type.PinCategory = UEdGraphSchema_K2::PC_Real; Type.PinSubCategory = UEdGraphSchema_K2::PC_Double;
    BP->Modify(); Event->Modify(); Run->Modify();
    if (!FBlueprintEditorUtils::AddMemberVariable(BP, Variable, Type, FString::SanitizeFloat(Scale))) return false;
    auto Add=[](UEdGraph* G, UEdGraphNode* N) { G->AddNode(N,false,false); N->CreateNewGuid(); N->PostPlacedNewNode(); N->AllocateDefaultPins(); };
    auto* Owner=NewObject<UK2Node_CallFunction>(Event);
    Owner->SetFromFunction(UAnimInstance::StaticClass()->FindFunctionByName(TEXT("TryGetPawnOwner"))); Add(Event,Owner);
    auto* CastPawn=NewObject<UK2Node_DynamicCast>(Event); CastPawn->TargetType=AUmbraPlayerCharacter::StaticClass(); Add(Event,CastPawn);
    auto* Rate=NewObject<UK2Node_CallFunction>(Event);
    Rate->SetFromFunction(AUmbraPlayerCharacter::StaticClass()->FindFunctionByName(TEXT("GetLocomotionAnimationPlayRate"))); Add(Event,Rate);
    auto* ScaleNode=NewObject<UK2Node_CallFunction>(Event);
    ScaleNode->SetFromFunction(UKismetMathLibrary::StaticClass()->FindFunctionByName(TEXT("Multiply_DoubleDouble"))); Add(Event,ScaleNode);
    ScaleNode->FindPinChecked(TEXT("B"))->DefaultValue=FString::SanitizeFloat(Scale);
    auto* Set=NewObject<UK2Node_VariableSet>(Event); Set->VariableReference.SetSelfMember(Variable); Add(Event,Set);
    const auto* Schema=Event->GetSchema();
    if (!Schema->TryCreateConnection(Tail->FindPin(TEXT("then")),CastPawn->FindPin(TEXT("execute")))
        || !Schema->TryCreateConnection(Owner->FindPin(TEXT("ReturnValue")),CastPawn->FindPin(TEXT("Object")))
        || !Schema->TryCreateConnection(CastPawn->GetCastResultPin(),Rate->FindPin(TEXT("self")))
        || !Schema->TryCreateConnection(Rate->FindPin(TEXT("ReturnValue")),ScaleNode->FindPin(TEXT("A")))
        || !Schema->TryCreateConnection(ScaleNode->FindPin(TEXT("ReturnValue")),Set->FindPin(Variable))
        || !Schema->TryCreateConnection(CastPawn->FindPin(TEXT("then")),Set->FindPin(TEXT("execute")))) return false;
    int32 X=Tail->NodePosX+350;
    for (UEdGraphNode* N : TArray<UEdGraphNode*>{Owner,CastPawn,Rate,ScaleNode,Set})
    { N->NodePosX=X; N->NodePosY=Tail->NodePosY; X+=280; }
    Player->Modify();
    for (int32 I=0; I<Player->ShowPinForProperties.Num(); ++I)
        if (Player->ShowPinForProperties[I].PropertyName==TEXT("PlayRate")) Player->SetPinVisibility(true,I);
    auto* Pin=Player->FindPin(TEXT("PlayRate")); if (!Pin || !Pin->LinkedTo.IsEmpty()) return false;
    auto* Get=NewObject<UK2Node_VariableGet>(Run); Get->VariableReference.SetSelfMember(Variable); Add(Run,Get);
    Get->NodePosX=Player->NodePosX-250; Get->NodePosY=Player->NodePosY;
    if (!Run->GetSchema()->TryCreateConnection(Get->FindPin(Variable),Pin)) return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP); FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status!=BS_Error;
}

bool UUmbraSparrowBaselineLibrary::ConfigureTravelStopWindow(UAnimBlueprint* BP, float Entry, float ExitTime)
{
    if (!BP || BP->GetPathName()!=TEXT("/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6.ABP_SparrowTravelStep6")
        || !FMath::IsFinite(Entry) || !FMath::IsFinite(ExitTime) || Entry<0.f || ExitTime<=Entry) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    UAnimGraphNode_SequencePlayer* Player=nullptr; UAnimStateTransitionNode* Exit=nullptr; UAnimStateNode* State=nullptr;
    for (auto* G:Graphs) for (UEdGraphNode* N:G->Nodes)
    {
        if (G->GetFName()==TEXT("JogStop")) if (auto* P=Cast<UAnimGraphNode_SequencePlayer>(N)) Player=P;
        if (G->GetFName()!=TEXT("Ground Locomotion")) continue;
        if (auto* S=Cast<UAnimStateNode>(N); S && S->GetStateName()==TEXT("JogStop")) State=S;
        if (auto* T=Cast<UAnimStateTransitionNode>(N); T && T->GetPreviousState() && T->GetNextState()
            && T->GetPreviousState()->GetStateName()==TEXT("JogStop") && T->GetNextState()->GetStateName()==TEXT("Idle")) Exit=T;
    }
    if (!Player || !Exit || !State || !Player->Node.GetSequence() || ExitTime+.2f>=Player->Node.GetSequence()->GetPlayLength()) return false;
    BP->Modify(); Player->Modify(); Exit->Modify(); State->Modify();
    Player->Node.SetStartPosition(Entry); State->bAlwaysResetOnEntry=true;
    Exit->bAutomaticRuleBasedOnSequencePlayerInState=true;
    Exit->AutomaticRuleTriggerTime=Player->Node.GetSequence()->GetPlayLength()-ExitTime;
    Exit->CrossfadeDuration=.2f;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP); FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status!=BS_Error;
}

