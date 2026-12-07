#include "UmbraAssetOrganizationLibrary.h"
#include "UObject/Package.h"
#include "UObject/UnrealType.h"
#include "UObject/UObjectHash.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/Skeleton.h"
#include "Animation/AnimSequence.h"
#include "Animation/PoseAsset.h"

TArray<FString> UUmbraAssetOrganizationLibrary::InspectDependencyReferences(
    const FString& PackagePath, const TArray<FString>& MissingPaths)
{
    TArray<FString> Results;
    if (!PackagePath.StartsWith(TEXT("/Game/")) || MissingPaths.IsEmpty()) return Results;
    UPackage* Package = LoadPackage(nullptr, *PackagePath, LOAD_None);
    if (!Package) return {TEXT("LOAD_FAILED")};
    Package->FullyLoad();
    TArray<UObject*> Objects;
    GetObjectsWithOuter(Package, Objects, true);
    for (UObject* Object : Objects)
    {
        if (MissingPaths.Contains(TEXT("*")))
        {
            const TArray<FTransform>* RetargetPose = nullptr;
            if (const UAnimSequence* Sequence = Cast<UAnimSequence>(Object); Sequence && Sequence->GetSkeleton())
                RetargetPose = &Sequence->GetRetargetTransforms();
            if (const UPoseAsset* Pose = Cast<UPoseAsset>(Object); Pose && Pose->GetSkeleton())
                RetargetPose = &Pose->GetRetargetTransforms();
            if (RetargetPose)
            {
                FString Transforms;
                for (const FTransform& Transform : *RetargetPose) Transforms += Transform.ToString() + TEXT(";");
                Results.Add(Object->GetPathName() + TEXT(" | EffectiveRetargetPose | ") + Transforms);
            }
            const USkeletalMesh* Mesh = Cast<USkeletalMesh>(Object);
            const USkeleton* Skeleton = Cast<USkeleton>(Object);
            if (Mesh || Skeleton)
            {
                FString Bones;
                const auto& Ref = Mesh ? Mesh->GetRefSkeleton() : Skeleton->GetReferenceSkeleton();
                for (int32 Index = 0; Index < Ref.GetNum(); ++Index)
                    Bones += Ref.GetBoneName(Index).ToString() + TEXT(":")
                        + (Ref.GetParentIndex(Index) == INDEX_NONE ? TEXT("None") : *Ref.GetBoneName(Ref.GetParentIndex(Index)).ToString()) + TEXT(":")
                        + Ref.GetRefBonePose()[Index].ToString() + TEXT(";");
                Results.Add(Object->GetPathName() + TEXT(" | ReferenceSkeleton | ") + Bones);
            }
        }
        for (TFieldIterator<FProperty> It(Object->GetClass()); It; ++It)
        {
            const FProperty* Property = *It;
            for (int32 Index = 0; Index < Property->ArrayDim; ++Index)
            {
                FString Value;
                Property->ExportText_InContainer(Index, Value, Object, nullptr, Object, PPF_None);
                for (const FString& Missing : MissingPaths)
                {
                    if (Missing == TEXT("*") || Value.Contains(Missing))
                    {
                        Results.Add(Object->GetPathName() + TEXT(" | ") + Property->GetName()
                            + TEXT(" | ") + Value);
                        break;
                    }
                }
            }
        }
    }
    return Results;
}

int32 UUmbraAssetOrganizationLibrary::PruneInvalidTextureStreamingEntries(
    UObject* Asset, const TArray<FString>& MissingPaths)
{
    UMaterialInterface* Material = Cast<UMaterialInterface>(Asset);
    if (!Material || MissingPaths.IsEmpty()) return -1;
    auto Entries = Material->GetTextureStreamingData();
    const int32 Removed = Entries.RemoveAll([&](const FMaterialTextureInfo& Entry)
    {
        const FString Path = Entry.TextureReference.GetLongPackageName();
        return Entry.TextureName.IsNone() && MissingPaths.Contains(Path)
            && Path.StartsWith(TEXT("/Game/")) && !FPackageName::DoesPackageExist(Path);
    });
    if (Removed > 0)
    {
        Material->Modify();
        Material->SetTextureStreamingData(Entries);
    }
    return Removed;
}

bool UUmbraAssetOrganizationLibrary::BindRecoveredMannyPreviewSkeleton(UObject* MeshAsset, UObject* SkeletonAsset)
{
    USkeletalMesh* Mesh = Cast<USkeletalMesh>(MeshAsset);
    USkeleton* Skeleton = Cast<USkeleton>(SkeletonAsset);
    const FString Root = TEXT("/Game/Asset/TeleportationFX/Demo/Characters/Mannequins/Meshes/");
    if (!Mesh || !Skeleton || Mesh->GetOutermost()->GetName() != Root + TEXT("SKM_Manny")
        || Skeleton->GetOutermost()->GetName() != Root + TEXT("SK_Mannequin")
        || FPackageName::DoesPackageExist(Mesh->GetOutermost()->GetName())) return false;
    const auto& Source = Mesh->GetRefSkeleton();
    const auto& Target = Skeleton->GetReferenceSkeleton();
    for (int32 Index = 0; Index < Source.GetNum(); ++Index)
    {
        const int32 Other = Target.FindBoneIndex(Source.GetBoneName(Index));
        if (Other == INDEX_NONE || !Source.GetRefBonePose()[Index].Equals(Target.GetRefBonePose()[Other], .0001)) return false;
        const int32 Parent = Source.GetParentIndex(Index);
        const int32 OtherParent = Target.GetParentIndex(Other);
        if ((Parent == INDEX_NONE) != (OtherParent == INDEX_NONE)) return false;
        if (Parent != INDEX_NONE && Source.GetBoneName(Parent) != Target.GetBoneName(OtherParent)) return false;
    }
    Mesh->Modify();
    Mesh->SetSkeleton(Skeleton);
    return true;
}

bool UUmbraAssetOrganizationLibrary::ClearDependencyRetargetSource(UObject* Asset, const TArray<FString>& ExpectedSourcePackages)
{
    if (!Asset || !Asset->GetOutermost()->GetName().StartsWith(TEXT("/Game/"))) return false;
    if (UAnimSequence* Sequence = Cast<UAnimSequence>(Asset))
    {
        const FString Source = Sequence->GetRetargetSourceAsset().ToSoftObjectPath().GetLongPackageName();
        if (!Source.IsEmpty() && !ExpectedSourcePackages.Contains(Source)) return false;
        Sequence->Modify();
        Sequence->ClearRetargetSourceAsset();
        Sequence->UpdateRetargetSourceAssetData();
        return Sequence->GetRetargetSourceAsset().IsNull();
    }
    if (UPoseAsset* Pose = Cast<UPoseAsset>(Asset))
    {
        const FString Source = Pose->GetRetargetSourceAsset().ToSoftObjectPath().GetLongPackageName();
        if (!Source.IsEmpty() && !ExpectedSourcePackages.Contains(Source)) return false;
        Pose->Modify();
        // PostEditChangeProperty would reconvert additive poses. This maintenance
        // operation keeps their baked data and restores the verified empty cache.
        Pose->ClearRetargetSourceAsset();
        Pose->UpdateRetargetSourceAssetData();
        return Pose->GetRetargetSourceAsset().IsNull();
    }
    return false;
}
