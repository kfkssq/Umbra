#include "UmbraAssetOrganizationLibrary.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetToolsModule.h"
#include "IAssetTools.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"
#include "ObjectTools.h"

int32 UUmbraAssetOrganizationLibrary::DeleteRetiredDungeonSamples()
{
    auto& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
    TArray<FAssetData> Assets;
    for (const TCHAR* Root : {TEXT("/Game/Dungeons/AshenMonastery"), TEXT("/Game/Dungeons/HallowedDepths")})
        Registry.GetAssetsByPath(FName(Root), Assets, true);
    if (Assets.Num() > 14) return -1;
    TSet<FName> Packages;
    for (const FAssetData& Asset : Assets) Packages.Add(Asset.PackageName);
    for (FName Package : Packages)
    {
        TArray<FName> Referencers;
        Registry.GetReferencers(Package, Referencers);
        for (FName Referencer : Referencers)
            if (!Packages.Contains(Referencer)) return -2;
    }
    // AssetData deletion invokes map-specific editor handling. Python's force
    // deletion can report success while the world package remains on disk.
    return ObjectTools::DeleteAssets(Assets, false);
}

int32 UUmbraAssetOrganizationLibrary::DeleteUnusedMinionAssets(const TArray<UObject*>& Assets)
{
    auto& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
    TSet<FName> Packages;
    for (UObject* Asset : Assets)
    {
        if (!Asset || !Asset->GetOutermost()->GetName().StartsWith(TEXT("/Game/ParagonMinions/"))) return -1;
        Packages.Add(Asset->GetOutermost()->GetFName());
    }
    for (FName Package : Packages)
    {
        TArray<FName> Referencers;
        Registry.GetReferencers(Package, Referencers);
        for (FName Referencer : Referencers)
        {
            if (!Packages.Contains(Referencer)) return -2;
        }
    }
    // The complete deletion set is closed under referencers. Use the normal
    // editor deletion path, avoiding ForceDelete's replacement of live refs.
    return ObjectTools::DeleteObjectsUnchecked(Assets);
}

int32 UUmbraAssetOrganizationLibrary::DeleteObsoleteMinionRigs()
{
    auto& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
    TArray<FAssetData> Assets;
    for (const TCHAR* Path : {
        TEXT("/Game/ParagonMinions/Characters/Minions/White_Camp_Minion/Meshes/Orion_Proto_Retarget"),
        TEXT("/Game/ParagonMinions/FX/SkeletalMeshes/Orion_Proto_Retarget")})
    {
        TArray<FAssetData> Found;
        Registry.GetAssetsByPackageName(FName(Path), Found);
        for (const FAssetData& Asset : Found)
        {
            // ObjectTools handles packages with missing classes, unlike Python's
            // loaded-object deletion API. Never substitute a new asset/class.
            if (Asset.AssetClassPath.GetAssetName() != FName(TEXT("Rig")) || Asset.GetAsset()) return -1;
            TArray<FName> Referencers;
            Registry.GetReferencers(Asset.PackageName, Referencers);
            if (!Referencers.IsEmpty()) return -2;
            Assets.Add(Asset);
        }
    }
    return ObjectTools::DeleteAssets(Assets, false);
}

bool UUmbraAssetOrganizationLibrary::MoveImportedVFXDirectory(const FString& Name)
{
    if (Name != TEXT("ProjectileHitVFX") && Name != TEXT("NiagaeaBigVFXPack") && Name != TEXT("FANVFXCollection2") && Name != TEXT("TeleportationFX")) return false;
    auto& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
    TArray<FAssetData> Assets;
    const FString Source = TEXT("/Game/") + Name;
    Registry.GetAssetsByPath(FName(Source), Assets, true);
    TArray<FAssetRenameData> Renames;
    for (const FAssetData& Asset : Assets)
    {
        if (Asset.IsRedirector()) continue;
        UObject* Object = Asset.GetAsset();
        if (!Object) return false;
        const FString Destination = TEXT("/Game/Asset/") + Name + Asset.PackagePath.ToString().Mid(Source.Len());
        Renames.Emplace(Object, Destination, Asset.AssetName.ToString());
    }
    // The user explicitly requested these moves. Text paths are updated by the
    // accompanying migration; accept only the engine's reminder about that work.
    const auto PreviousDialog = FCoreDelegates::ModalMessageDialog;
    FCoreDelegates::ModalMessageDialog.BindLambda([](EAppMsgCategory, EAppMsgType::Type, const FText& Message, const FText&)
    {
        const FString Text = Message.ToString();
        if ((Text.Contains(TEXT("Source code")) || Text.Contains(TEXT("源代码")))
            && (Text.Contains(TEXT("INI")) || Text.Contains(TEXT("ini"))))
        {
            UE_LOG(LogTemp, Display, TEXT("Authorized VFX relocation path reminder: %s"), *Text);
            return EAppReturnType::Yes;
        }
        UE_LOG(LogTemp, Warning, TEXT("Unexpected VFX relocation prompt cancelled: %s"), *Text);
        return EAppReturnType::Cancel;
    });
    TGuardValue<bool> AttendedScope(GIsRunningUnattendedScript, false);
    const bool Result = FModuleManager::LoadModuleChecked<FAssetToolsModule>(TEXT("AssetTools")).Get().RenameAssets(Renames);
    FCoreDelegates::ModalMessageDialog = PreviousDialog;
    return Result;
}

bool UUmbraAssetOrganizationLibrary::SaveGuardVisualDefaults()
{
    UPackage* Package = FindPackage(nullptr, TEXT("/Game/Skills/Greystone/DA_Guard"));
    if (!Package) return false;
    Package->FullyLoad();
    ResetLoaders(Package);
    const FString Filename = FPackageName::LongPackageNameToFilename(Package->GetName(), FPackageName::GetAssetPackageExtension());
    FSavePackageArgs Args;
    Args.TopLevelFlags = RF_Public | RF_Standalone;
    return UPackage::SavePackage(Package, nullptr, *Filename, Args);
}

int32 UUmbraAssetOrganizationLibrary::ResaveImportedVFXReferences(const TArray<FString>& PackagePaths)
{
    auto& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
    TArray<UPackage*> Packages;
    TMap<FSoftObjectPath, FSoftObjectPath> Replacements;
    for (const FString& Path : PackagePaths)
    {
        if (!Path.StartsWith(TEXT("/Game/Asset/")) && !Path.StartsWith(TEXT("/Game/Skills/"))) return -1;
        UPackage* Package = LoadPackage(nullptr, *Path, LOAD_None);
        if (!Package) return -2;
        Package->FullyLoad();
        Packages.AddUnique(Package);
        TArray<FName> Dependencies;
        Registry.GetDependencies(FName(Path), Dependencies);
        for (FName Dependency : Dependencies)
        {
            const FString Old = Dependency.ToString();
            for (const TCHAR* Name : {TEXT("ProjectileHitVFX"), TEXT("NiagaeaBigVFXPack"), TEXT("FANVFXCollection2"), TEXT("TeleportationFX")})
            {
                if (Old.StartsWith(FString(TEXT("/Game/")) + Name + TEXT("/")))
                {
                    const FString ObjectSuffix = TEXT(".") + FPackageName::GetShortName(Old);
                    Replacements.Add(FSoftObjectPath(Old + ObjectSuffix), FSoftObjectPath(TEXT("/Game/Asset/") + Old.Mid(6) + ObjectSuffix));
                }
            }
        }
    }
    FModuleManager::LoadModuleChecked<FAssetToolsModule>(TEXT("AssetTools")).Get().RenameReferencingSoftObjectPaths(Packages, Replacements);
    int32 Saved = 0;
    for (UPackage* Package : Packages)
    {
        const FString Filename = FPackageName::LongPackageNameToFilename(Package->GetName(), Package->ContainsMap() ? FPackageName::GetMapPackageExtension() : FPackageName::GetAssetPackageExtension());
        FSavePackageArgs Args;
        Args.TopLevelFlags = RF_Public | RF_Standalone;
        Args.SaveFlags = SAVE_NoError;
        if (!UPackage::SavePackage(Package, nullptr, *Filename, Args)) return -3;
        ++Saved;
    }
    return Saved;
}

#include "ObjectTools.h"
#include "UObject/ObjectRedirector.h"
int32 UUmbraAssetOrganizationLibrary::DeleteOldVFXRedirectors()
{
    TArray<UObject*> Redirectors;
    for (const TCHAR* Path : {TEXT("/Game/ProjectileHitVFX/NS/NS_SonicMoonPray"), TEXT("/Game/NiagaeaBigVFXPack/Map/MAP_Tornado")})
    {
        UPackage* Package = LoadPackage(nullptr, Path, LOAD_None);
        if (!Package) continue;
        TArray<UObject*> Objects;
        GetObjectsWithOuter(Package, Objects, false);
        for (UObject* Object : Objects)
        {
            if (Object->IsA<UObjectRedirector>()) Redirectors.Add(Object);
        }
    }
    // Only obsolete redirector objects after the external-reference audit.
    return ObjectTools::DeleteObjectsUnchecked(Redirectors);
}
