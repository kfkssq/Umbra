#include "UmbraSurvivalTestLibrary.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "Curves/CurveFloat.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Animation/AnimData/IAnimationDataController.h"
#include "Animation/AnimData/IAnimationDataModel.h"
#include "Animation/AnimInstance.h"
#include "GameFramework/Character.h"

float UUmbraSurvivalTestLibrary::ReadEvadeMontageWeight(ACharacter* Character,UAnimMontage* Montage)
{
    auto* Anim=Character && Character->GetMesh()?Character->GetMesh()->GetAnimInstance():nullptr;
    const auto* Instance=Anim?Anim->GetInstanceForMontage(Montage):nullptr;
    return Instance?Instance->GetWeight():0.f;
}

bool UUmbraSurvivalTestLibrary::AuthorGreystoneEvade(UAnimSequence* Source,UAnimSequence* Idle,UAnimSequence* Destination,UCurveFloat* Progress)
{
    if(!Source || !Idle || !Destination || !Progress || Source==Destination
        || Source->GetSkeleton()!=Idle->GetSkeleton() || Source->GetSkeleton()!=Destination->GetSkeleton()
        || !Destination->GetPathName().StartsWith(TEXT("/Game/Skills/Survival/")))return false;
    const auto& Ref=Source->GetSkeleton()->GetReferenceSkeleton();
    auto& Controller=Destination->GetController();
    Controller.OpenBracket(NSLOCTEXT("Umbra","GreystoneEvade","Author Greystone weighted evade"));
    Controller.ResetModel();Controller.SetFrameRate(FFrameRate(60,1));Controller.SetNumberOfFrames(FFrameNumber(42));
    bool OK=true;
    for(int32 Bone=0;Bone<Ref.GetRawBoneNum();++Bone)
    {
        const FName Name=Ref.GetBoneName(Bone);const FString BoneName=Name.ToString();
        TArray<FTransform> Tracks[2];UAnimSequence* Clips[]={Source,Idle};
        for(int32 I=0;I<2;++I)if(Clips[I]->GetDataModel()->IsValidBoneTrackName(Name))
            Clips[I]->GetDataModel()->GetBoneTrackTransforms(Name,Tracks[I]);
        auto Sample=[&](int32 I,float Time)
        {
            if(Tracks[I].IsEmpty())return Ref.GetRefBonePose()[Bone];
            const float P=FMath::Clamp(Time/Clips[I]->GetPlayLength(),0.f,1.f)*(Tracks[I].Num()-1);
            const int32 A=FMath::FloorToInt(P),B=FMath::Min(A+1,Tracks[I].Num()-1);
            FTransform Pose;Pose.Blend(Tracks[I][A],Tracks[I][B],P-A);return Pose;
        };
        // Retain Greystone's closed weapon grip and restrained armed shoulders instead of Manny's unarmed swing.
        float ArmedWeight=0.f;
        for(int32 Parent=Bone;Parent!=INDEX_NONE;Parent=Ref.GetParentIndex(Parent))
        {
            const FString P=Ref.GetBoneName(Parent).ToString();
            if(P.StartsWith(TEXT("hand_"))){ArmedWeight=1.f;break;}
            if(P.StartsWith(TEXT("upperarm_")) || P.StartsWith(TEXT("clavicle_")))ArmedWeight=FMath::Max(ArmedWeight,.72f);
        }
        if(BoneName.StartsWith(TEXT("sword")))ArmedWeight=1.f;
        TArray<FVector> Positions,Scales;TArray<FQuat> Rotations;
        for(int32 Frame=0;Frame<=42;++Frame)
        {
            const float T=Frame/60.f;
            // Preserve a readable anticipation, travel and recovery instead of globally tripling playback speed.
            const float SourceTime=T<.08f?FMath::Lerp(0.f,.12f,T/.08f)
                :T<.42f?FMath::Lerp(.12f,.65f,(T-.08f)/.34f)
                :T<.55f?FMath::Lerp(.65f,.80f,(T-.42f)/.13f)
                :FMath::Lerp(.80f,Source->GetPlayLength(),(T-.55f)/.15f);
            FTransform Pose=Sample(0,SourceTime),Armed=Sample(1,T);
            if(ArmedWeight>0.f){FTransform Blend;Blend.Blend(Pose,Armed,ArmedWeight);Pose=Blend;}
            // Complete the recovery onto the armed idle; the montage blends to live locomotion at the end.
            const float Recovery=FMath::Clamp((T-.55f)/.15f,0.f,1.f);
            if(Recovery>0.f){FTransform Blend;Blend.Blend(Pose,Armed,Recovery*Recovery*(3.f-2.f*Recovery));Pose=Blend;}
            if(Name==TEXT("root"))Pose=Sample(1,0.f);
            Positions.Add(Pose.GetTranslation());Rotations.Add(Pose.GetRotation());Scales.Add(Pose.GetScale3D());
        }
        OK &= Controller.AddBoneCurve(Name);OK &= Controller.SetBoneTrackKeys(Name,Positions,Rotations,Scales);
    }
    // The unarmed source contains a high airborne pelvis arc. Fit the lowest foot to a low
    // 12cm travel arc, measured in component space, without stretching the leg chains.
    const int32 Pelvis=Ref.FindBoneIndex(TEXT("pelvis")),Left=Ref.FindBoneIndex(TEXT("foot_l")),Right=Ref.FindBoneIndex(TEXT("foot_r"));
    if(Pelvis!=INDEX_NONE && Left!=INDEX_NONE && Right!=INDEX_NONE)
    {
        TArray<TArray<FTransform>> Baked;Baked.SetNum(Ref.GetRawBoneNum());
        TArray<FTransform> IdleComponent;IdleComponent.SetNum(Ref.GetRawBoneNum());
        for(int32 Bone=0;Bone<Ref.GetRawBoneNum();++Bone)
        {
            const FName Name=Ref.GetBoneName(Bone);Destination->GetDataModel()->GetBoneTrackTransforms(Name,Baked[Bone]);
            TArray<FTransform> Keys;if(Idle->GetDataModel()->IsValidBoneTrackName(Name))Idle->GetDataModel()->GetBoneTrackTransforms(Name,Keys);
            IdleComponent[Bone]=Keys.IsEmpty()?Ref.GetRefBonePose()[Bone]:Keys[0];
            const int32 Parent=Ref.GetParentIndex(Bone);if(Parent!=INDEX_NONE)IdleComponent[Bone]*=IdleComponent[Parent];
        }
        const float Ground=FMath::Min(IdleComponent[Left].GetTranslation().Z,IdleComponent[Right].GetTranslation().Z);
        TArray<FVector> Positions,Scales;TArray<FQuat> Rotations;
        for(int32 Frame=0;Frame<=42;++Frame)
        {
            TArray<FTransform> Component;Component.SetNum(Ref.GetRawBoneNum());
            for(int32 Bone=0;Bone<Ref.GetRawBoneNum();++Bone)
            {
                Component[Bone]=Baked[Bone][Frame];const int32 Parent=Ref.GetParentIndex(Bone);
                if(Parent!=INDEX_NONE)Component[Bone]*=Component[Parent];
            }
            const float T=Frame/60.f,Arc=12.f*FMath::Sin(PI*FMath::Clamp((T-.06f)/.49f,0.f,1.f));
            FTransform Pose=Baked[Pelvis][Frame];FVector P=Pose.GetTranslation();
            P.Z+=Ground+Arc-FMath::Min(Component[Left].GetTranslation().Z,Component[Right].GetTranslation().Z);
            Positions.Add(P);Rotations.Add(Pose.GetRotation());Scales.Add(Pose.GetScale3D());
        }
        OK &= Controller.SetBoneTrackKeys(TEXT("pelvis"),Positions,Rotations,Scales);
    }
    Controller.NotifyPopulated();Controller.CloseBracket();Destination->Notifies.Reset();
    Destination->bEnableRootMotion=false;Destination->bForceRootLock=true;
    Destination->PostEditChange();Destination->MarkPackageDirty();
    Progress->FloatCurve.Reset();
    for(int32 I=0;I<=32;++I)
    {
        const float T=I/32.f;const auto Key=Progress->FloatCurve.AddKey(T,T*T*(3.f-2.f*T));
        Progress->FloatCurve.SetKeyInterpMode(Key,RCIM_Linear);
    }
    Progress->MarkPackageDirty();return OK;
}

bool UUmbraSurvivalTestLibrary::ConfigureSurvivalMontage(UAnimMontage* Montage)
{
    if(!Montage || Montage->SlotAnimTracks.Num()!=1)return false;
    Montage->SlotAnimTracks[0].SlotName=TEXT("DefaultSlot");
    Montage->CompositeSections.Reset();Montage->AddAnimCompositeSection(TEXT("Evade"),0.f);
    Montage->CompositeSections[0].NextSectionName=NAME_None;
    Montage->BlendIn.SetBlendTime(.035f);Montage->BlendOut.SetBlendTime(.07f);
    Montage->bEnableAutoBlendOut=true;Montage->PostEditChange();Montage->MarkPackageDirty();return true;
}

void UUmbraSurvivalTestLibrary::ConfigureSurvivalCurve(UCurveFloat* Curve)
{
    if(!Curve)return;Curve->FloatCurve.Reset();
    for(int32 I=0;I<=16;++I)
    {
        const float T=I/16.f;const auto K=Curve->FloatCurve.AddKey(T,1.f-FMath::Square(1.f-T));
        Curve->FloatCurve.SetKeyInterpMode(K,RCIM_Linear);
    }
    Curve->MarkPackageDirty();
}
bool UUmbraSurvivalTestLibrary::BuildSurvivalFlask(UStaticMesh* Mesh,UMaterialInterface* Body,UMaterialInterface* Metal,UMaterialInterface* Cork)
{
    if(!Mesh || !Body || !Metal || !Cork)return false;
    FMeshDescription D;FStaticMeshAttributes A(D);A.Register();
    auto P=A.GetVertexPositions();auto N=A.GetVertexInstanceNormals();auto T=A.GetVertexInstanceTangents();
    auto B=A.GetVertexInstanceBinormalSigns();auto UV=A.GetVertexInstanceUVs();UV.SetNumChannels(1);auto C=A.GetVertexInstanceColors();
    Mesh->GetStaticMaterials()={FStaticMaterial(Body,TEXT("Ruby")),FStaticMaterial(Metal,TEXT("Metal")),FStaticMaterial(Cork,TEXT("Cork"))};
    TArray<FPolygonGroupID> Groups;
    for(const auto& M:Mesh->GetStaticMaterials()){auto G=D.CreatePolygonGroup();A.GetPolygonGroupMaterialSlotNames()[G]=M.MaterialSlotName;Groups.Add(G);}
    // Radius/height profiles in cm. A flattened round flask has a readable neck and metal collar.
    auto Lathe=[&](TArray<FVector2D> Profile,int32 Material)
    {
        constexpr int32 Segments=48;
        for(int32 Row=0;Row<Profile.Num()-1;++Row)for(int32 S=0;S<Segments;++S)
        {
            TArray<FVertexInstanceID> Corners;
            for(const FIntPoint Q:{FIntPoint(Row,S),FIntPoint(Row,S+1),FIntPoint(Row+1,S+1),FIntPoint(Row+1,S)})
            {
                const float Angle=2.f*PI*Q.Y/Segments;const auto R=Profile[Q.X];
                const auto Prev=Profile[FMath::Max(0,Q.X-1)],Next=Profile[FMath::Min(Profile.Num()-1,Q.X+1)];
                const FVector Normal=FVector(FMath::Cos(Angle)*(Next.Y-Prev.Y),FMath::Sin(Angle)*(Next.Y-Prev.Y)/.68f,Prev.X-Next.X).GetSafeNormal();
                const auto V=D.CreateVertex();P[V]=FVector3f(R.X*FMath::Cos(Angle),R.X*FMath::Sin(Angle)*.68f,R.Y);
                const auto I=D.CreateVertexInstance(V);N[I]=FVector3f(Normal);T[I]=FVector3f(-FMath::Sin(Angle),FMath::Cos(Angle),0);
                B[I]=1;UV.Set(I,0,FVector2f(float(Q.Y)/Segments,float(Q.X)/(Profile.Num()-1)));C[I]=FVector4f(1,1,1,1);Corners.Add(I);
            }
            D.CreatePolygon(Groups[Material],Corners);
        }
    };
    Lathe({{.01,-18},{5,-17},{9,-14},{12,-9},{14,-3},{14.2,3},{13,9},{10,14},{5,17},{3.8,20},{3.8,24},{.01,24}},0);
    Lathe({{.01,-18.4},{5,-18.4},{7,-16.8},{7.2,-15.5},{6.2,-15.7}},1);
    Lathe({{3.9,19},{5.1,19},{5.1,21.5},{4,22}},1);
    Lathe({{.01,23},{3.7,23},{3.9,27},{3.5,28},{.01,28}},2);
    UStaticMesh::FBuildMeshDescriptionsParams Params;Params.bBuildSimpleCollision=false;Params.bFastBuild=false;
    if(!Mesh->BuildFromMeshDescriptions({&D},Params))return false;
    Mesh->MarkPackageDirty();return true;
}
