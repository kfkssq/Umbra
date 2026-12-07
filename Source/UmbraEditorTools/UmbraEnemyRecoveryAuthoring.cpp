#include "UmbraEnemyRecoveryEditorLibrary.h"
#include "Animation/UmbraEnemyRecoveryAnimInstance.h"
#include "Animation/UmbraAnimNotifyState_AttackHitWindow.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimBlueprintGeneratedClass.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimMontage.h"
#include "Animation/Skeleton.h"
#include "Animation/AnimData/IAnimationDataModel.h"
#include "Animation/AnimData/IAnimationDataController.h"
#include "AnimGraphNode_Root.h"
#include "AnimGraphNode_SequencePlayer.h"
#include "AnimGraphNode_SequenceEvaluator.h"
#include "AnimGraphNode_BlendListByBool.h"
#include "AnimGraphNode_Slot.h"
#include "K2Node_VariableGet.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"
#include "Misc/PackageName.h"
#include "UObject/SavePackage.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "EditorBuildUtils.h"
#include "Engine/World.h"
#include "NavigationSystem.h"
#include "NavMesh/RecastNavMesh.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"

bool UUmbraEnemyRecoveryEditorLibrary::RebuildBossTestNavigation(UObject* WorldContext)
{
    UWorld* World=WorldContext ? WorldContext->GetWorld() : nullptr;
    if(!World || World->WorldType!=EWorldType::Editor || World->GetPackage()->GetName()!=TEXT("/Game/Maps/L_Prototype"))return false;
    auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
    if(!Nav || Nav->GetSupportedAgents().IsEmpty())return false;
    for(TActorIterator<ARecastNavMesh> It(World);It;++It)
    {
        const auto& Supported=Nav->GetSupportedAgents()[0];
        UE_LOG(LogTemp,Display,TEXT("BossNav configuration: stored radius %.1f height %.1f; project radius %.1f height %.1f"),
            It->GetConfig().AgentRadius,It->GetConfig().AgentHeight,Supported.AgentRadius,Supported.AgentHeight);
        It->Modify();It->SetConfig(Supported);It->PostEditChange();It->MarkPackageDirty();
    }
    return FEditorBuildUtils::EditorBuild(World,FBuildOptions::BuildAIPaths);
}

namespace
{
    // Author only project enemy derivatives; never save into either vendor pack.
    bool EnemyDerivative(const FString& Path)
    {
        return Path.StartsWith(TEXT("/Game/Enemies/DarkKnight/")) || Path.StartsWith(TEXT("/Game/Enemies/Skeleton/")) || Path.StartsWith(TEXT("/Game/Enemies/CaveTroll/Boss/"));
    }
    bool EnemyAnimation(const FString& Path)
    {
        return Path.StartsWith(TEXT("/Game/Enemies/DarkKnight/Animation/")) || Path.StartsWith(TEXT("/Game/Enemies/Skeleton/Animation/"));
    }
    bool Allowed(const FString& Path) { return EnemyDerivative(Path) && !FPackageName::DoesPackageExist(Path); }
    bool Save(UObject* Asset)
    {
        FAssetRegistryModule::AssetCreated(Asset); Asset->MarkPackageDirty();
        FSavePackageArgs Args; Args.TopLevelFlags=RF_Public|RF_Standalone;
        return UPackage::SavePackage(Asset->GetOutermost(),Asset,
            *FPackageName::LongPackageNameToFilename(Asset->GetOutermost()->GetName(),FPackageName::GetAssetPackageExtension()),Args);
    }
}
UStaticMesh* UUmbraEnemyRecoveryEditorLibrary::CreateTrollReviewClub(UStaticMesh* Source,const FString& Path,float GripEnd,float DistalLengthScale)
{
    if(!Source || !Path.StartsWith(TEXT("/Game/Enemies/CaveTroll/Boss/Repair/")) || !Allowed(Path)
        || !FMath::IsFinite(GripEnd) || !FMath::IsFinite(DistalLengthScale) || DistalLengthScale<=0.f || DistalLengthScale>1.f)return nullptr;
    auto* Mesh=DuplicateObject<UStaticMesh>(Source,CreatePackage(*Path),*FPackageName::GetLongPackageAssetName(Path));
    int32 Edited=0;
    for(int32 LOD=0;LOD<Source->GetNumSourceModels();++LOD)
    {
        const auto* Original=Source->GetMeshDescription(LOD);if(!Original)continue;
        auto* Description=Mesh->CreateMeshDescription(LOD,*Original);
        FStaticMeshAttributes Attributes(*Description);auto Positions=Attributes.GetVertexPositions();
        for(const FVertexID Vertex:Description->Vertices().GetElementIDs())
        {
            auto& P=Positions[Vertex];if(P.Z>GripEnd)P.Z=GripEnd+(P.Z-GripEnd)*DistalLengthScale;
        }
        auto& Settings=Mesh->GetSourceModel(LOD).BuildSettings;
        Settings.bRecomputeNormals=true;Settings.bRecomputeTangents=true;
        Mesh->CommitMeshDescription(LOD);++Edited;
    }
    if(Edited==0)return nullptr;
    if(const auto* Original=Source->GetHiResMeshDescription())
    {
        auto* Description=Mesh->CreateHiResMeshDescription(*Original);
        FStaticMeshAttributes Attributes(*Description);auto Positions=Attributes.GetVertexPositions();
        for(const FVertexID Vertex:Description->Vertices().GetElementIDs())
        {
            auto& P=Positions[Vertex];if(P.Z>GripEnd)P.Z=GripEnd+(P.Z-GripEnd)*DistalLengthScale;
        }
        Mesh->CommitHiResMeshDescription();
    }
    Mesh->Build(false);Mesh->PostEditChange();return Save(Mesh) ? Mesh : nullptr;
}

bool UUmbraEnemyRecoveryEditorLibrary::EnsureRecoveryMontageSection(UAnimMontage* Montage)
{
    if (!Montage || !EnemyAnimation(Montage->GetPathName())) return false;
    if (Montage->CompositeSections.IsEmpty()) Montage->AddAnimCompositeSection(TEXT("Default"),0.f);
    Montage->PostEditChange(); Montage->MarkPackageDirty(); FSavePackageArgs Args; Args.TopLevelFlags=RF_Public|RF_Standalone;
    return UPackage::SavePackage(Montage->GetOutermost(),Montage,*FPackageName::LongPackageNameToFilename(Montage->GetOutermost()->GetName(),FPackageName::GetAssetPackageExtension()),Args);
}
bool UUmbraEnemyRecoveryEditorLibrary::FixRecoveryWeaponTrack(UAnimSequence* Clip,UAnimSequence* GripPose)
{
    if (!Clip || !GripPose || !EnemyAnimation(Clip->GetPathName()) || Clip->GetSkeleton()!=GripPose->GetSkeleton()) return false;
    const auto& Ref=Clip->GetSkeleton()->GetReferenceSkeleton();
    auto Global=[&Ref](UAnimSequence* Anim,FName Bone,int32 Frame)
    {
        FTransform Result=FTransform::Identity;
        for (int32 Index=Ref.FindBoneIndex(Bone);Index!=INDEX_NONE;Index=Ref.GetParentIndex(Index))
        {
            TArray<FTransform> Keys;
            if (Anim->GetDataModel()->IsValidBoneTrackName(Ref.GetBoneName(Index))) Anim->GetDataModel()->GetBoneTrackTransforms(Ref.GetBoneName(Index),Keys);
            Result=Result*(Keys.IsEmpty() ? Ref.GetRefBonePose()[Index] : Keys[FMath::Min(Frame,Keys.Num()-1)]);
        }
        return Result;
    };
    if (Ref.FindBoneIndex(TEXT("ik_hand_gun"))==INDEX_NONE) return false;
    const FTransform Grip=Global(GripPose,TEXT("ik_hand_gun"),0).GetRelativeTransform(Global(GripPose,TEXT("hand_r"),0));
    TArray<FVector> P,S; TArray<FQuat> R;
    for (int32 Frame=0;Frame<=Clip->GetDataModel()->GetNumberOfFrames();++Frame)
    {
        const FTransform Pose=(Grip*Global(Clip,TEXT("hand_r"),Frame)).GetRelativeTransform(Global(Clip,TEXT("ik_hand_root"),Frame));
        P.Add(Pose.GetTranslation()); R.Add(Pose.GetRotation()); S.Add(Pose.GetScale3D());
    }
    auto& C=Clip->GetController(); C.OpenBracket(NSLOCTEXT("Umbra","RecoveryGrip","Align recovery weapon grip"));
    const bool OK=C.SetBoneTrackKeys(TEXT("ik_hand_gun"),P,R,S); C.CloseBracket(); Clip->PostEditChange();
    // Weapon vertices may be bound to the IK hand child, not just the gun parent.
    for (const auto& Pair : {TPair<FName,FName>(TEXT("ik_hand_r"),TEXT("hand_r")),TPair<FName,FName>(TEXT("ik_hand_l"),TEXT("hand_l"))})
    {
        const FTransform Offset=Global(GripPose,Pair.Key,0).GetRelativeTransform(Global(GripPose,Pair.Value,0));
        P.Reset();R.Reset();S.Reset();
        for (int32 Frame=0;Frame<=Clip->GetDataModel()->GetNumberOfFrames();++Frame)
        {
            const FTransform Pose=(Offset*Global(Clip,Pair.Value,Frame)).GetRelativeTransform(Global(Clip,TEXT("ik_hand_gun"),Frame));
            P.Add(Pose.GetTranslation());R.Add(Pose.GetRotation());S.Add(Pose.GetScale3D());
        }
        C.SetBoneTrackKeys(Pair.Key,P,R,S);
    }
    Clip->MarkPackageDirty(); FSavePackageArgs Args; Args.TopLevelFlags=RF_Public|RF_Standalone;
    return OK && UPackage::SavePackage(Clip->GetOutermost(),Clip,*FPackageName::LongPackageNameToFilename(Clip->GetOutermost()->GetName(),FPackageName::GetAssetPackageExtension()),Args);
}
UAnimSequence* UUmbraEnemyRecoveryEditorLibrary::BakeClip(UAnimSequence* Source,const FString& Path,float Start,float End,float Rate)
{
    if (!Source || !Allowed(Path) || Start<0 || End>Source->GetPlayLength()+.001f || End<=Start || Rate<=0) return nullptr;
    auto* Dest=NewObject<UAnimSequence>(CreatePackage(*Path),*FPackageName::GetLongPackageAssetName(Path),RF_Public|RF_Standalone);
    Dest->SetSkeleton(Source->GetSkeleton());
    auto& Controller=Dest->GetController(); Controller.InitializeModel();
    Controller.OpenBracket(NSLOCTEXT("Umbra","RecoveryClip","Bake recovery clip"));
    Controller.SetFrameRate(FFrameRate(30,1));
    const int32 Frames=FMath::Max(1,FMath::RoundToInt((End-Start)*30/Rate));
    Controller.SetNumberOfFrames(FFrameNumber(Frames));
    const auto& Ref=Source->GetSkeleton()->GetReferenceSkeleton();
    bool bOK=true;
    for (int32 Bone=0;Bone<Ref.GetRawBoneNum();++Bone)
    {
        const FName Name=Ref.GetBoneName(Bone); TArray<FTransform> Keys;
        if (Source->GetDataModel()->IsValidBoneTrackName(Name)) Source->GetDataModel()->GetBoneTrackTransforms(Name,Keys);
        TArray<FVector> Positions,Scales; TArray<FQuat> Rotations;
        for (int32 Frame=0;Frame<=Frames;++Frame)
        {
            const float Time=FMath::Lerp(Start,End,float(Frame)/Frames);
            FTransform Pose=Ref.GetRefBonePose()[Bone];
            if (!Keys.IsEmpty())
            {
                const float Index=FMath::Clamp(Time/Source->GetPlayLength(),0.f,1.f)*(Keys.Num()-1);
                const int32 A=FMath::FloorToInt(Index), B=FMath::Min(A+1,Keys.Num()-1);
                Pose.Blend(Keys[A],Keys[B],Index-A);
            }
            // Source raw tracks contain absolute poses even when the sequence is flagged additive.
            // Remove root travel only; pelvis height and articulated fall/get-up poses remain authored.
            if (Name==TEXT("root")) { Pose.SetTranslation(FVector::ZeroVector); Pose.SetRotation(FQuat::Identity); }
            Positions.Add(Pose.GetTranslation());Rotations.Add(Pose.GetRotation());Scales.Add(Pose.GetScale3D());
        }
        bOK &= Controller.AddBoneCurve(Name);
        bOK &= Controller.SetBoneTrackKeys(Name,Positions,Rotations,Scales);
    }
    Dest->AdditiveAnimType=AAT_None; Dest->bEnableRootMotion=false; Dest->bForceRootLock=true;
    Controller.NotifyPopulated(); Controller.CloseBracket(); Dest->PostEditChange();
    return bOK && Save(Dest) ? Dest : nullptr;
}
UAnimSequence* UUmbraEnemyRecoveryEditorLibrary::BakeRecoilOnIdle(UAnimSequence* Source,UAnimSequence* Idle,const FString& Path)
{
    if (!Source || !Idle || Source->GetSkeleton()!=Idle->GetSkeleton() || Source->IsValidAdditive() || Idle->IsValidAdditive()) return nullptr;
    auto* Dest=BakeClip(Source,Path,0.f,Source->GetPlayLength(),1.f);
    if (!Dest) return nullptr;
    auto& Controller=Dest->GetController();
    Controller.OpenBracket(NSLOCTEXT("Umbra","RecoilStance","Match recoil to native idle stance"));
    const auto& Ref=Dest->GetSkeleton()->GetReferenceSkeleton();bool OK=true;
    for (int32 Bone=0;Bone<Ref.GetRawBoneNum();++Bone)
    {
        const FName Name=Ref.GetBoneName(Bone);if (Name==TEXT("root")) continue;
        TArray<FTransform> Keys,IdleKeys;
        Dest->GetDataModel()->GetBoneTrackTransforms(Name,Keys);
        if (Keys.IsEmpty()) continue;
        if (Idle->GetDataModel()->IsValidBoneTrackName(Name)) Idle->GetDataModel()->GetBoneTrackTransforms(Name,IdleKeys);
        const FTransform Base=Keys[0],Stance=IdleKeys.IsEmpty() ? Ref.GetRefBonePose()[Bone] : IdleKeys[0];
        TArray<FVector> Positions,Scales;TArray<FQuat> Rotations;
        for (const auto& Pose:Keys)
        {
            // Delta first, then native stance: preserve the hit motion without importing the
            // knight's upright neutral posture into the hunched skeleton's entry and exit.
            Positions.Add(Stance.GetTranslation()+Pose.GetTranslation()-Base.GetTranslation());
            Rotations.Add((Pose.GetRotation()*Base.GetRotation().Inverse()*Stance.GetRotation()).GetNormalized());
            Scales.Add(Stance.GetScale3D()*Pose.GetScale3D()*FTransform::GetSafeScaleReciprocal(Base.GetScale3D()));
        }
        OK &= Controller.SetBoneTrackKeys(Name,Positions,Rotations,Scales);
    }
    Controller.CloseBracket();Dest->PostEditChange();Dest->MarkPackageDirty();
    FSavePackageArgs Args;Args.TopLevelFlags=RF_Public|RF_Standalone;
    return OK && UPackage::SavePackage(Dest->GetOutermost(),Dest,*FPackageName::LongPackageNameToFilename(Dest->GetOutermost()->GetName(),FPackageName::GetAssetPackageExtension()),Args) ? Dest : nullptr;
}
UAnimBlueprint* UUmbraEnemyRecoveryEditorLibrary::CreateRecoveryAnimBlueprint(UAnimSequence* Idle,UAnimSequence* Run,const FString& Path)
{
    if (!Idle || !Run || Idle->GetSkeleton()!=Run->GetSkeleton() || !Allowed(Path)) return nullptr;
    auto* BP=Cast<UAnimBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraEnemyRecoveryAnimInstance::StaticClass(),CreatePackage(*Path),
        *FPackageName::GetLongPackageAssetName(Path),BPTYPE_Normal,UAnimBlueprint::StaticClass(),UAnimBlueprintGeneratedClass::StaticClass()));
    BP->TargetSkeleton=Idle->GetSkeleton();
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs); UAnimGraphNode_Root* Root=nullptr;
    for (auto* Graph:Graphs) for (UEdGraphNode* Node:Graph->Nodes) if (auto* Found=Cast<UAnimGraphNode_Root>(Node)) Root=Found;
    if (!Root) return nullptr;
    auto* Graph=Root->GetGraph();
    auto Add=[Graph](UEdGraphNode* Node,int X,int Y)
    { Graph->AddNode(Node,false,false);Node->CreateNewGuid();Node->PostPlacedNewNode();Node->AllocateDefaultPins();Node->NodePosX=X;Node->NodePosY=Y; };
    auto Variable=[&](FName Name,int X,int Y)
    { auto* N=NewObject<UK2Node_VariableGet>(Graph);N->VariableReference.SetSelfMember(Name);Add(N,X,Y);return N; };
    auto* I=NewObject<UAnimGraphNode_SequencePlayer>(Graph);I->Node.SetSequence(Idle);I->Node.SetLoopAnimation(true);Add(I,-1000,300);
    auto* R=NewObject<UAnimGraphNode_SequencePlayer>(Graph);R->Node.SetSequence(Run);R->Node.SetLoopAnimation(true);Add(R,-1000,150);
    auto* Loco=NewObject<UAnimGraphNode_BlendListByBool>(Graph);Add(Loco,-700,200);
    auto* Slot=NewObject<UAnimGraphNode_Slot>(Graph);Slot->Node.SlotName=TEXT("DefaultSlot");Add(Slot,-450,200);
    auto* Eval=NewObject<UAnimGraphNode_SequenceEvaluator>(Graph);Eval->Node.SetSequence(Idle);Add(Eval,-450,-100);
    for (int32 IProp=0;IProp<Eval->ShowPinForProperties.Num();++IProp)
        if (Eval->ShowPinForProperties[IProp].PropertyName==TEXT("Sequence")) Eval->SetPinVisibility(true,IProp);
    auto* Blend=NewObject<UAnimGraphNode_BlendListByBool>(Graph);Add(Blend,-100,100);
    auto Link=[Graph](UEdGraphNode* A,const TCHAR* AP,UEdGraphNode* B,const TCHAR* BPName)
    { auto* From=A->FindPin(AP);auto* To=B->FindPin(BPName);return From && To && Graph->GetSchema()->TryCreateConnection(From,To); };
    bool OK=Link(R,TEXT("Pose"),Loco,TEXT("BlendPose_0")) && Link(I,TEXT("Pose"),Loco,TEXT("BlendPose_1"))
        && Link(Variable(TEXT("bMoving"),-1000,0),TEXT("bMoving"),Loco,TEXT("bActiveValue"))
        && Link(Loco,TEXT("Pose"),Slot,TEXT("Source"))
        && Link(Slot,TEXT("Pose"),Blend,TEXT("BlendPose_1"))
        && Link(Eval,TEXT("Pose"),Blend,TEXT("BlendPose_0"))
        && Link(Variable(TEXT("ControlAnimation"),-800,-200),TEXT("ControlAnimation"),Eval,TEXT("Sequence"))
        && Link(Variable(TEXT("ControlTime"),-800,-100),TEXT("ControlTime"),Eval,TEXT("ExplicitTime"))
        && Link(Variable(TEXT("bControlPose"),-450,-300),TEXT("bControlPose"),Blend,TEXT("bActiveValue"))
        && Link(Blend,TEXT("Pose"),Root,TEXT("Result"));
    if (!OK) return nullptr;
    FKismetEditorUtilities::CompileBlueprint(BP);
    return BP->Status!=BS_Error && Save(BP) ? BP : nullptr;
}
UAnimMontage* UUmbraEnemyRecoveryEditorLibrary::CreateRecoveryMontage(UAnimSequence* Sequence,const FString& Path,float HitStart,float HitEnd)
{
    if (!Sequence || !Allowed(Path)) return nullptr;
    auto* M=NewObject<UAnimMontage>(CreatePackage(*Path),*FPackageName::GetLongPackageAssetName(Path),RF_Public|RF_Standalone);
    M->SetSkeleton(Sequence->GetSkeleton());
    FSlotAnimationTrack Track; Track.SlotName=TEXT("DefaultSlot");
    FAnimSegment Seg;Seg.SetAnimReference(Sequence);Seg.AnimStartTime=0;Seg.AnimEndTime=Sequence->GetPlayLength();Seg.AnimPlayRate=1;Seg.LoopingCount=1;
    Track.AnimTrack.AnimSegments.Add(Seg);M->SlotAnimTracks.Reset();M->SlotAnimTracks.Add(Track);M->SetCompositeLength(M->CalculateSequenceLength());
    if (HitStart>=0 && HitEnd>HitStart && HitEnd<=Sequence->GetPlayLength())
    {
        FAnimNotifyEvent Event;Event.NotifyName=TEXT("DarkKnightAttackWindow");
        Event.NotifyStateClass=NewObject<UUmbraAnimNotifyState_AttackHitWindow>(M);
        Event.Link(M,HitStart);Event.SetDuration(HitEnd-HitStart);Event.EndLink.Link(M,HitEnd);M->Notifies.Add(Event);
    }
    M->AddAnimCompositeSection(TEXT("Default"),0.f);
    M->PostEditChange();return Save(M) ? M : nullptr;
}
