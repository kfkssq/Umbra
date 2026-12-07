#include "UmbraSkillEditorLibrary.h"
#include "Animation/UmbraBowAnimInstance.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimBlueprintGeneratedClass.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Animation/AnimData/IAnimationDataController.h"
#include "Animation/AnimData/IAnimationDataModel.h"
#include "AnimGraphNode_Root.h"
#include "AnimGraphNode_SequencePlayer.h"
#include "AnimGraphNode_BlendListByBool.h"
#include "AnimGraphNode_Slot.h"
#include "K2Node_VariableGet.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"
#include "UObject/SavePackage.h"
#include "Misc/PackageName.h"

bool UUmbraSkillEditorLibrary::AuthorRogueBowDown(UAnimSequence* Idle,UAnimSequence* Run,UAnimSequence* Draw,UAnimSequence* Fire,UAnimSequence* Destination)
{
    if (!Idle || !Run || !Draw || !Fire || !Destination
        || !Destination->GetPathName().StartsWith(TEXT("/Game/Skills/Rogue/"))) return false;
    for (auto* Clip : {Run,Draw,Fire,Destination}) if (Clip->GetSkeleton()!=Idle->GetSkeleton()) return false;
    const auto& Ref=Idle->GetSkeleton()->GetReferenceSkeleton();
    Destination->Modify();
    auto& Controller=Destination->GetController();
    Controller.OpenBracket(NSLOCTEXT("Umbra","BowDownBake","Author low-bow raise, release and lower"));
    // The source uses a nonstandard frame rate; a fresh model avoids resampling old keys/curves.
    Controller.ResetModel(); Controller.SetFrameRate(FFrameRate(60,1));
    constexpr int32 Frames=66; // 1.1s; release is at .466667, lower begins .766667.
    Controller.SetNumberOfFrames(FFrameNumber(Frames));
    bool OK=true;
    // The official-graph variant uses only the observed active draw, excluding the held-aim tail.
    const bool bReviewedDraw=Destination->GetFName()==TEXT("A_BasicBowOfficial");
    const float RaiseEnd=bReviewedDraw ? .10f : .15f;
    const float DrawEnd=bReviewedDraw ? .60f : 1.8f;
    const auto Ease=[](float X) { X=FMath::Clamp(X,0.f,1.f); return X*X*(3.f-2.f*X); };
    for (int32 Bone=0;Bone<Ref.GetRawBoneNum();++Bone)
    {
        const FName Name=Ref.GetBoneName(Bone);
        TArray<FTransform> Keys[3];
        UAnimSequence* Clips[]={Idle,Draw,Fire};
        for (int32 I=0;I<3;++I)
            if (Clips[I]->GetDataModel()->IsValidBoneTrackName(Name)) Clips[I]->GetDataModel()->GetBoneTrackTransforms(Name,Keys[I]);
        const auto Sample=[&](int32 I,float Time)
        {
            if (Keys[I].IsEmpty()) return Ref.GetRefBonePose()[Bone];
            const float P=FMath::Clamp(Time/Clips[I]->GetPlayLength(),0.f,1.f)*(Keys[I].Num()-1);
            const int32 A=FMath::FloorToInt(P),B=FMath::Min(A+1,Keys[I].Num()-1);
            FTransform Pose; Pose.Blend(Keys[I][A],Keys[I][B],P-A); return Pose;
        };
        TArray<FVector> Positions,Scales; TArray<FQuat> Rotations;
        for (int32 F=0;F<=Frames;++F)
        {
            const float T=F/60.f;
            FTransform Pose;
            if (T<RaiseEnd) Pose.Blend(Sample(0,T),Sample(1,0.f),Ease(T/RaiseEnd));
            else if (T<.40f) Pose=Sample(1,(T-RaiseEnd)/(.40f-RaiseEnd)*DrawEnd);
            else if (T<.4333333f) Pose.Blend(Sample(1,DrawEnd),Sample(2,0.f),Ease((T-.40f)/.0333333f));
            else if (T<.7666667f) Pose=Sample(2,T-.4333333f);
            else Pose.Blend(Sample(2,.3333334f),Sample(0,T),Ease((T-.7666667f)/.3333333f));
            // Gameplay movement owns root translation. Preserve authored posture, not root travel.
            if (Name==TEXT("root")) Pose=Sample(0,0.f);
            Positions.Add(Pose.GetTranslation());Rotations.Add(Pose.GetRotation());Scales.Add(Pose.GetScale3D());
        }
        OK &= Controller.AddBoneCurve(Name);
        OK &= Controller.SetBoneTrackKeys(Name,Positions,Rotations,Scales);
    }
    Controller.NotifyPopulated(); // Synchronize compression sampling rate with the authored data model.
    Controller.CloseBracket(); Destination->Notifies.Reset();
    Destination->bEnableRootMotion=false; Destination->bForceRootLock=true;
    Destination->PostEditChange(); Destination->MarkPackageDirty();
    if (!OK) return false;

    const FString Path=TEXT("/Game/Characters/Rogue/ABP_RogueBowDown");
    auto* BP=LoadObject<UAnimBlueprint>(nullptr,*Path);
    if (BP) return BP->ParentClass==UUmbraBowAnimInstance::StaticClass(); // Preserve subsequent manual graph tuning.
    UPackage* Package=CreatePackage(*Path);
    BP=Cast<UAnimBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraBowAnimInstance::StaticClass(),Package,
        TEXT("ABP_RogueBowDown"),BPTYPE_Normal,UAnimBlueprint::StaticClass(),UAnimBlueprintGeneratedClass::StaticClass()));
    if (!BP) return false;
    BP->TargetSkeleton=Idle->GetSkeleton();
    TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);
    UAnimGraphNode_Root* Root=nullptr;
    for (auto* G:Graphs) for (UEdGraphNode* N:G->Nodes) if (auto* R=Cast<UAnimGraphNode_Root>(N)) Root=R;
    if (!Root) return false;
    auto* G=Root->GetGraph();
    const auto Add=[G](UEdGraphNode* N,int32 X,int32 Y)
    { G->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->AllocateDefaultPins();N->NodePosX=X;N->NodePosY=Y; };
    const auto Link=[G](UEdGraphNode* A,const TCHAR* AP,UEdGraphNode* B,const TCHAR* BPName)
    { auto* P=A->FindPin(AP);auto* Q=B->FindPin(BPName);return P&&Q&&G->GetSchema()->TryCreateConnection(P,Q); };
    auto* I=NewObject<UAnimGraphNode_SequencePlayer>(G);I->Node.SetSequence(Idle);I->Node.SetLoopAnimation(true);Add(I,-650,250);
    auto* R=NewObject<UAnimGraphNode_SequencePlayer>(G);R->Node.SetSequence(Run);R->Node.SetLoopAnimation(true);Add(R,-650,0);
    for (int32 J=0;J<R->ShowPinForProperties.Num();++J) if (R->ShowPinForProperties[J].PropertyName==TEXT("PlayRate")) R->SetPinVisibility(true,J);
    auto* Rate=NewObject<UK2Node_VariableGet>(G);Rate->VariableReference.SetSelfMember(TEXT("RunPlayRate"));Add(Rate,-950,0);
    auto* Moving=NewObject<UK2Node_VariableGet>(G);Moving->VariableReference.SetSelfMember(TEXT("bMoving"));Add(Moving,-650,-150);
    auto* Blend=NewObject<UAnimGraphNode_BlendListByBool>(G);Add(Blend,-350,100);
    Blend->FindPin(TEXT("BlendTime_0"))->DefaultValue=TEXT("0.16");
    Blend->FindPin(TEXT("BlendTime_1"))->DefaultValue=TEXT("0.20");
    auto* Slot=NewObject<UAnimGraphNode_Slot>(G);Slot->Node.SlotName=TEXT("UpperBody");
    Add(Slot,-100,100);
    if (!Link(Rate,TEXT("RunPlayRate"),R,TEXT("PlayRate")) || !Link(R,TEXT("Pose"),Blend,TEXT("BlendPose_0"))
        || !Link(I,TEXT("Pose"),Blend,TEXT("BlendPose_1")) || !Link(Moving,TEXT("bMoving"),Blend,TEXT("bActiveValue"))
        || !Link(Blend,TEXT("Pose"),Slot,TEXT("Source")) || !Link(Slot,TEXT("Pose"),Root,TEXT("Result"))) return false;
    FKismetEditorUtilities::CompileBlueprint(BP);
    if (BP->Status==BS_Error) return false;
    FSavePackageArgs Args;Args.TopLevelFlags=RF_Public|RF_Standalone;
    return UPackage::SavePackage(Package,BP,*FPackageName::LongPackageNameToFilename(Path,FPackageName::GetAssetPackageExtension()),Args);
}
