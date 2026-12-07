#include "UmbraAssetOrganizationLibrary.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetToolsModule.h"
#include "IAssetTools.h"
#include "ObjectTools.h"
#include "Misc/CoreDelegates.h"
#include "Misc/PackageName.h"
#include "UObject/ObjectRedirector.h"
#include "UObject/Package.h"

bool UUmbraAssetOrganizationLibrary::RelocateHallowedMannyDependencies(const TArray<FString>& PackagePaths)
{
    const FString Source = TEXT("/Game/Asset/HallowedDepths/Demo/Characters/Mannequins/");
    const FString Target = TEXT("/Game/Asset/TeleportationFX/RecoveredManny/");
    if (PackagePaths.Num() > 105) return false;
    TArray<FAssetRenameData> Renames;
    for (const FString& Package : PackagePaths)
    {
        if (!Package.StartsWith(Source)) return false;
        const FString Destination = Target + Package.Mid(Source.Len());
        if (FPackageName::DoesPackageExist(Destination)) return false;
        UObject* Asset = LoadObject<UObject>(nullptr, *(Package + TEXT(".") + FPackageName::GetShortName(Package)));
        if (!Asset) return false;
        Renames.Emplace(Asset, FPackageName::GetLongPackagePath(Destination), FPackageName::GetShortName(Destination));
    }
    const auto PreviousDialog = FCoreDelegates::ModalMessageDialog;
    FCoreDelegates::ModalMessageDialog.BindLambda([](EAppMsgCategory, EAppMsgType::Type, const FText& Message, const FText&)
    {
        const FString Text = Message.ToString();
        if ((Text.Contains(TEXT("Source code")) || Text.Contains(TEXT("源代码")))
            && (Text.Contains(TEXT("INI")) || Text.Contains(TEXT("ini")))) return EAppReturnType::Yes;
        UE_LOG(LogTemp, Warning, TEXT("Unexpected resource maintenance prompt cancelled: %s"), *Text);
        return EAppReturnType::Cancel;
    });
    TGuardValue<bool> AttendedScope(GIsRunningUnattendedScript, false);
    auto& Tools = FModuleManager::LoadModuleChecked<FAssetToolsModule>(TEXT("AssetTools")).Get();
    const bool Result = Renames.IsEmpty() || Tools.RenameAssets(Renames);
    if (Result)
    {
        auto& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
        TArray<FAssetData> OldAssets;
        Registry.GetAssetsByPath(FName(TEXT("/Game/Asset/HallowedDepths")), OldAssets, true);
        TArray<UObjectRedirector*> Redirectors;
        for (const FAssetData& Data : OldAssets)
            if (Data.IsRedirector())
                if (auto* Redirector = Cast<UObjectRedirector>(Data.GetAsset())) Redirectors.Add(Redirector);
        if (!Redirectors.IsEmpty()) Tools.FixupReferencers(Redirectors, false, ERedirectFixupMode::DeleteFixedUpRedirectors);
    }
    FCoreDelegates::ModalMessageDialog = PreviousDialog;
    return Result;
}

int32 UUmbraAssetOrganizationLibrary::DeleteRetiredHallowedAndGideonPackages(const TArray<FString>& PackagePaths)
{
    if (PackagePaths.IsEmpty()) return 0;
    auto& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
    TSet<FName> Packages;
    for (const FString& Path : PackagePaths)
    {
        if (!Path.StartsWith(TEXT("/Game/Asset/HallowedDepths/")) && !Path.StartsWith(TEXT("/Game/ParagonGideon/"))) return -1;
        Packages.Add(FName(Path));
    }
    TArray<FAssetData> Assets;
    for (FName Package : Packages)
    {
        TArray<FName> Referencers;
        Registry.GetReferencers(Package, Referencers);
        for (FName Referencer : Referencers)
            if (!Packages.Contains(Referencer)) return -2;
        TArray<FAssetData> Found;
        Registry.GetAssetsByPackageName(Package, Found);
        if (Found.IsEmpty()) return -3;
        Assets.Append(Found);
    }
    TArray<UObject*> Objects;
    TArray<FAssetData> MissingClassAssets;
    for (const FAssetData& Data : Assets)
    {
        if (UObject* Object = Data.GetAsset())
        {
            // A resolved redirector must never cause its retained destination to be deleted.
            if (!Packages.Contains(Object->GetOutermost()->GetFName())) return -4;
            Objects.AddUnique(Object);
        }
        else MissingClassAssets.Add(Data);
    }
    // Registry closure was checked for the entire reviewed set above. Skip the
    // per-object UI check, which treats references within that same set as blockers.
    // This does not replace live references as ForceDelete would.
    const int32 Deleted = ObjectTools::DeleteObjectsUnchecked(Objects);
    return Deleted + (MissingClassAssets.IsEmpty() ? 0 : ObjectTools::DeleteAssets(MissingClassAssets, false));
}
