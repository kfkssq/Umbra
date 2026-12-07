#include "UmbraSkillEditorLibrary.h"
#include "Player/UmbraPlayerState.h"
#include "GameFramework/Pawn.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "NiagaraSystem.h"
#include "NiagaraDataInterface.h"
#include "Engine/World.h"

FString UUmbraSkillEditorLibrary::InspectSurvivalNiagara(UNiagaraSystem* System)
{
    if(!System)return TEXT("missing");
    FString Result;TArray<FNiagaraVariable> Parameters;System->GetExposedParameters().GetParameters(Parameters);
    for(const auto& P:Parameters)Result+=P.GetName().ToString()+TEXT(":")+P.GetType().GetName()+TEXT("\n");
    return Result;
}
FString UUmbraSkillEditorLibrary::VerifySurvivalAccessoryOrder(AActor* Player)
{
    auto* Pawn=Cast<APawn>(Player);auto* PS=Pawn?Pawn->GetPlayerState<AUmbraPlayerState>():nullptr;
    if(!PS || !Player->HasAuthority() || Player->GetWorld()->WorldType!=EWorldType::PIE)return TEXT("PIE authority required");
    auto* E=PS->GetEquipmentComponent();
    const auto InitialItems=E->GetSnapshot().Items;
    for(const auto& Item:InitialItems)if(IsUmbraRelicSlot(Item.Slot))E->Unequip(Item.Slot);
    E->SchoolRules=NewObject<UUmbraSchoolRules>(PS);
    for(auto Type:{EUmbraWeaponDamageType::Fire,EUmbraWeaponDamageType::Cold})
    {auto& R=E->SchoolRules->References.AddDefaulted_GetRef();R.Element=Type;R.bResistance=true;R.SelectedTier=0;R.ReferenceValue=.1f;}
    const auto Make=[PS](bool Fire,bool Neutral=false)
    {
        FUmbraItemInstance Item;auto* D=NewObject<UUmbraItemDefinition>(PS);D->ItemCategory=EUmbraItemCategory::Accessory;
        Item.Definition=D;Item.InstanceId=FGuid::NewGuid();
        if(!Neutral){auto& A=Item.RolledAffixes.AddDefaulted_GetRef();A.AffixId=TEXT("SurvivalFixture");A.Kind=EUmbraAffixKind::Attribute;
        A.Attribute=Fire?EUmbraEquipmentAffixStat::FireResistance:EUmbraEquipmentAffixStat::ColdResistance;A.Value=.1f;A.SelectedTier=0;A.CandidateValues={.1f};}
        Item.UpgradeLegacy();return Item;
    };
    auto Cold=Make(false),Fire=Make(true),Neutral=Make(false,true);
    const auto Equip=[E](EUmbraEquipmentSlot S,const FUmbraItemInstance& I){FUmbraEquippedItem Old;return E->EquipInstance(S,I,&Old)==EUmbraEquipResult::Success;};
    const auto Is=[E](EUmbraWeaponDamageType T){auto R=E->ReadFirstAccessorySchool();return R.bHasSchool&&R.Element==T;};
    if(!Equip(EUmbraEquipmentSlot::Ring2,Cold)||!Equip(EUmbraEquipmentSlot::Amulet,Fire)||!Is(EUmbraWeaponDamageType::Cold))return TEXT("equip order");
    if(E->MoveRelic(Cold.InstanceId,EUmbraEquipmentSlot::Amulet)!=EUmbraEquipResult::Success || !Is(EUmbraWeaponDamageType::Cold))return TEXT("slot swap changed order");
    if(!E->Unequip(EUmbraEquipmentSlot::Amulet)||!Is(EUmbraWeaponDamageType::Fire))return TEXT("unequip did not advance");
    if(!Equip(EUmbraEquipmentSlot::Amulet2,Cold)||!Is(EUmbraWeaponDamageType::Fire))return TEXT("reequip did not append");
    E->Unequip(EUmbraEquipmentSlot::Ring2);E->Unequip(EUmbraEquipmentSlot::Amulet2);
    if(!Equip(EUmbraEquipmentSlot::Ring1,Neutral)||!Equip(EUmbraEquipmentSlot::Ring2,Fire)||E->ReadFirstAccessorySchool().bHasSchool)return TEXT("skipped neutral first accessory");
    E->Unequip(EUmbraEquipmentSlot::Ring1);
    if(!Is(EUmbraWeaponDamageType::Fire))return TEXT("final fire fixture");
    return TEXT("passed: equip order, occupied-slot swap, removal, re-equip, neutral-first gate");
}
