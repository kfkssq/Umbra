#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Misc/PackageName.h"
#include "UObject/SavePackage.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/OverlaySlot.h"
#include "UObject/UnrealType.h"
#include "Components/TextBlock.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystem/Damage/UmbraDamage.h"

namespace
{
bool SaveDefenseUI(UWidgetBlueprint* BP)
{
    BP->ForEachSourceWidget([BP](UWidget* Widget)
    {
        if (!BP->WidgetVariableNameToGuidMap.Contains(Widget->GetFName())) BP->OnVariableAdded(Widget->GetFName());
    });
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    if (BP->Status == BS_Error) return false;
    FSavePackageArgs Args; Args.TopLevelFlags = RF_Public | RF_Standalone; Args.SaveFlags = SAVE_NoError;
    return UPackage::SavePackage(BP->GetOutermost(), BP, *FPackageName::LongPackageNameToFilename(BP->GetOutermost()->GetName(), FPackageName::GetAssetPackageExtension()), Args);
}
}
bool UUmbraSkillEditorLibrary::ApplyDefenseTestHit(AActor* Source, AActor* Target, bool bMagical)
{
    FUmbraDamageRequest Hit(EUmbraDamageSource::BasicAttack);
    Hit.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
    Hit.Config.Typed.bCanCritical = false;
    Hit.Config.DefenseHit.Type = EUmbraDefenseHit::Physical;
    auto& Channel = Hit.Config.Typed.Channels.AddDefaulted_GetRef();
    Channel.Type = EUmbraWeaponDamageType::Slashing;
    Channel.BaseDamage = 1.f;
    if (bMagical)
    {
        auto& Element = Hit.Config.Typed.Channels.AddDefaulted_GetRef();
        Element.Type = EUmbraWeaponDamageType::Fire; Element.BaseDamage = 1.f;
    }
    return UmbraDamage::Apply(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Source), UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target), Hit);
}
bool UUmbraSkillEditorLibrary::ConfigureEnemyDefenseUI()
{
    return ConfigureStaticProgressUI();
}
