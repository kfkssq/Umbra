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

UBlendSpace* UUmbraSkillEditorLibrary::CreateBowDirectionSpace(const TArray<UAnimSequence*>& Directions,const FString& Path)
{
    if (!Path.StartsWith(TEXT("/Game/Characters/Rogue/Review/BS_MobileBow")) || FPackageName::DoesPackageExist(Path) || Directions.Num()!=5 || !Directions[0]) return nullptr;
    for (auto* A:Directions) if (!A || A->GetSkeleton()!=Directions[0]->GetSkeleton() || A->IsValidAdditive()) return nullptr;
    auto* B=NewObject<UBlendSpace1D>(CreatePackage(*Path),*FPackageName::GetLongPackageAssetName(Path),RF_Public|RF_Standalone);
    B->SetSkeleton(Directions[0]->GetSkeleton());
    auto* P=FindFProperty<FStructProperty>(UBlendSpace::StaticClass(),TEXT("BlendParameters"));if(!P)return nullptr;
    auto* Axis=P->ContainerPtrToValuePtr<FBlendParameter>(B);Axis->DisplayName=TEXT("Direction");Axis->Min=-180.f;Axis->Max=180.f;Axis->GridNum=4;Axis->bWrapInput=true;
    for(int32 I=0;I<5;++I)if(B->AddSample(Directions[I],FVector(-180.f+I*90.f,0,0))==INDEX_NONE)return nullptr;
    B->ValidateSampleData();B->ResampleData();B->PostEditChange();FAssetRegistryModule::AssetCreated(B);B->MarkPackageDirty();return B;
}

bool UUmbraSkillEditorLibrary::ConfigureBowPhaseMontage(UAnimMontage* M,UAnimSequence* RaiseLower,UAnimSequence* Draw,UAnimSequence* Fire,bool bPenetrating)
{
    if (!M || !RaiseLower || !Draw || !Fire || !M->GetPathName().StartsWith(TEXT("/Game/Skills/Rogue/"))) return false;
    M->Modify(); M->SlotAnimTracks.SetNum(1); M->SlotAnimTracks[0].SlotName=TEXT("UpperBody");
    auto& Track=M->SlotAnimTracks[0].AnimTrack; Track.AnimSegments.Reset(); M->CompositeSections.Reset();
    float Cursor=0.f;
    auto Add=[&](UAnimSequence* Seq,float A,float B)
    { FAnimSegment S;S.SetAnimReference(Seq,true);S.StartPos=Cursor;S.AnimStartTime=A;S.AnimEndTime=B;S.AnimPlayRate=1.f;S.LoopingCount=1;Track.AnimSegments.Add(S);Cursor+=B-A; };
    auto Section=[&](FName Name){M->AddAnimCompositeSection(Name,Cursor);};
    Section(TEXT("Prepare")); Add(RaiseLower,0.f,.1f);
    Section(TEXT("Draw"));
    if (bPenetrating) { Add(Draw,0.f,1.8f);Add(Fire,0.f,.075f); }
    else { Add(Fire,.4f,.6f);Add(Fire,0.f,1.f/30.f); }
    Section(TEXT("Release")); Add(Fire,bPenetrating?.075f:1.f/30.f,bPenetrating?.4f:.13f);
    Section(TEXT("Recover")); Add(Fire,bPenetrating?.4f:.13f,bPenetrating?.8f:.4f);
    Section(TEXT("Hold")); Add(Fire,bPenetrating?.8f:.4f,bPenetrating?.9f:.5f);
    Section(TEXT("Lower")); Add(RaiseLower,.766667f,1.1f);
    M->SetCompositeLength(M->CalculateSequenceLength());
    for (int32 I=0;I<4;++I) M->CompositeSections[I].NextSectionName=M->CompositeSections[I].SectionName;
    M->CompositeSections[4].NextSectionName=TEXT("Lower");M->CompositeSections[5].NextSectionName=NAME_None;
    M->BlendIn.SetBlendTime(.04f);M->BlendOut.SetBlendTime(.08f);M->BlendOutTriggerTime=0.f;
    M->PostEditChange();M->MarkPackageDirty();return true;
}

bool UUmbraSkillEditorLibrary::ConfigureBowMobileGraph(UAnimBlueprint* BP,UBlendSpace* Start,UBlendSpace* Run,UBlendSpace* Stop)
{
    if (!BP || !Start || !Run || !Stop || BP->GetPathName()!=TEXT("/Game/Characters/Rogue/Review/ABP_SparrowMobileCore.ABP_SparrowMobileCore")) return false;
    TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);
    UEdGraph* Event=nullptr;UEdGraph* Anim=nullptr;UK2Node_Event* Update=nullptr;UAnimGraphNode_BlendListByBool* FullBody=nullptr;
    bool bAlreadyConfigured=false;
    for (auto* G:Graphs)
    {
        if (G->GetFName()==TEXT("EventGraph")) {Event=G;for(UEdGraphNode* N:G->Nodes) if(auto* E=Cast<UK2Node_Event>(N);E && E->EventReference.GetMemberName()==TEXT("BlueprintUpdateAnimation")) Update=E;}
        if (G->GetFName()==TEXT("AnimGraph")) {Anim=G;for(UEdGraphNode* N:G->Nodes) if(auto* B=Cast<UAnimGraphNode_BlendListByBool>(N); B && B->GetFName()==TEXT("AnimGraphNode_BlendListByBool_16")) FullBody=B;}
        for(UEdGraphNode* N:G->Nodes) if(N->NodeComment==TEXT("Umbra core bow input cache")) bAlreadyConfigured=true;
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
            return Core && Core->VariableReference.GetMemberName()==TEXT("CoreBowLayer");
        auto* Not=Cast<UK2Node_CallFunction>(B->LinkedTo[0]->GetOwningNode());
        if(Condition->FunctionReference.GetMemberName()!=TEXT("BooleanAND") || !Not
            || Not->FunctionReference.GetMemberName()!=TEXT("Not_PreBool"))return false;
        auto* A=Not->FindPin(TEXT("A"));
        if(!A || A->LinkedTo.Num()!=1)return false;
        Core=Cast<UK2Node_VariableGet>(A->LinkedTo[0]->GetOwningNode());
        if(!Core || Core->VariableReference.GetMemberName()!=TEXT("CoreBowLayer"))return false;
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
    const FName Vars[]={TEXT("CoreBowLayer"),TEXT("CoreBowDirection"),TEXT("CoreBowRate")};
    const FName Funcs[]={TEXT("IsCoreBowPresentation"),TEXT("GetBowMovementDirection"),TEXT("GetCastMovementPlayRate")};
    for(int32 I=0;I<3;++I){FEdGraphPinType T;T.PinCategory=I==0?UEdGraphSchema_K2::PC_Boolean:UEdGraphSchema_K2::PC_Real;if(I)T.PinSubCategory=UEdGraphSchema_K2::PC_Float;if(!FBlueprintEditorUtils::AddMemberVariable(BP,Vars[I],T))return false;}
    auto* Seq=NewObject<UK2Node_ExecutionSequence>(Event);Add(Event,Seq);Seq->NodeComment=TEXT("Umbra core bow input cache");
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
    // Keep the original state machine and transition rules. Each state gains a directional pose alternative.
    int32 Changed=0;
    for(auto* G:Graphs)
    {
        const int32 Index=G->GetFName()==TEXT("JogStart")?0:G->GetFName()==TEXT("Run")?1:G->GetFName()==TEXT("JogStop")?2:-1;
        if(Index<0)continue;
        UAnimGraphNode_StateResult* Result=nullptr;float Entry=0.f;
        for(UEdGraphNode* N:G->Nodes){if(auto* R=Cast<UAnimGraphNode_StateResult>(N))Result=R;if(auto* P=Cast<UAnimGraphNode_SequencePlayer>(N))Entry=P->Node.GetSequence() ? P->Node.GetStartPosition()/P->Node.GetSequence()->GetPlayLength() : 0.f;}
        if(!Result)continue;auto* Input=Result->FindPin(TEXT("Result"));if(!Input||Input->LinkedTo.Num()!=1)return false;
        auto* Prior=Input->LinkedTo[0];Input->BreakAllPinLinks();
        auto* Player=NewObject<UAnimGraphNode_BlendSpacePlayer>(G);Player->Node.SetBlendSpace(Index==0?Start:Index==1?Run:Stop);Player->Node.SetLoop(Index==1);FindFProperty<FFloatProperty>(FAnimNode_BlendSpacePlayer::StaticStruct(),TEXT("StartPosition"))->SetPropertyValue_InContainer(&Player->Node,Entry);Add(G,Player);
        for(int32 I=0;I<Player->ShowPinForProperties.Num();++I)if(Player->ShowPinForProperties[I].PropertyName==TEXT("PlayRate"))Player->SetPinVisibility(true,I);
        auto* Blend=NewObject<UAnimGraphNode_BlendListByBool>(G);Add(G,Blend);Blend->FindPin(TEXT("BlendTime_0"))->DefaultValue=TEXT("0.08");Blend->FindPin(TEXT("BlendTime_1"))->DefaultValue=TEXT("0.08");
        if(!Link(Get(G,Vars[1]),Player->FindPin(TEXT("X")))||!Link(Get(G,Vars[0]),Blend->FindPin(TEXT("bActiveValue")))||!Link(Player->FindPin(TEXT("Pose")),Blend->FindPin(TEXT("BlendPose_0")))||!Link(Prior,Blend->FindPin(TEXT("BlendPose_1")))||!Link(Blend->FindPin(TEXT("Pose")),Input))return false;
        if(Index==1&&!Link(Get(G,Vars[2]),Player->FindPin(TEXT("PlayRate"))))return false;
        ++Changed;
    }
    if(Changed!=3)return false;
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);BP->MarkPackageDirty();return BP->Status!=BS_Error;
}

