#include "UmbraSkillEditorLibrary.h"
#include "Player/UmbraPlayerState.h"
#include "GameFramework/Pawn.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Engine/World.h"

bool UUmbraSkillEditorLibrary::ConfigurePeriodicEnchantmentTest(AActor* Player, int32 SlotIndex)
{
	auto* Pawn = Cast<APawn>(Player);
	auto* Owner = Pawn ? Pawn->GetPlayerState<AUmbraPlayerState>() : nullptr;
	if (!Owner || !Player->HasAuthority() || Player->GetWorld()->WorldType != EWorldType::PIE
		|| !Owner->InitialSkillSlots.IsValidIndex(SlotIndex)) return false;
	const auto& Slot = Owner->InitialSkillSlots[SlotIndex]; EUmbraEquipmentSlot EquipmentSlot;
	if (!Slot.Definition || !Slot.ResolveEquipmentSlot(EquipmentSlot) || EquipmentSlot != EUmbraEquipmentSlot::MainHand) return false;
	auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>();
	auto* Derived = Owner->FindComponentByClass<UUmbraDerivedStatsComponent>();
	if (!Equipment || !Derived) return false;
	Derived->bUseWeaponDerivedPower = true; Equipment->bEnableEquipment = true; Owner->InitializeAttributes();
	auto* ItemDefinition = NewObject<UUmbraItemDefinition>(Owner); ItemDefinition->AllowedSlots = {EquipmentSlot};
	ItemDefinition->Weapon = NewObject<UUmbraWeaponProfile>(ItemDefinition);
	auto& FirePoints = ItemDefinition->Weapon->Damage.Channels.AddDefaulted_GetRef(); FirePoints.Type = EUmbraWeaponDamageType::Fire; FirePoints.BaseDamage = 100.f;
	FUmbraItemInstance Item; Item.Definition = ItemDefinition; Item.InstanceId = FGuid::NewGuid();
	auto& Affix = Item.RolledAffixes.AddDefaulted_GetRef(); Affix.AffixId = TEXT("PIEFireResistance");
	Affix.Kind = EUmbraAffixKind::Attribute; Affix.Attribute = EUmbraEquipmentAffixStat::FireResistance;
	Affix.Value = 10.f; Affix.SelectedTier = 0; Affix.CandidateValues = {10.f};
	if (!Item.UpgradeLegacy()) return false;
	Equipment->SchoolRules = NewObject<UUmbraSchoolRules>(Owner);
	auto& Reference = Equipment->SchoolRules->References.AddDefaulted_GetRef(); Reference.bResistance = true; Reference.SelectedTier = 0; Reference.ReferenceValue = 10.f;
	FUmbraEquippedItem Replaced;
	if (Equipment->EquipInstance(EquipmentSlot, Item, &Replaced) != EUmbraEquipResult::Success) return false;
	auto* Definition = Slot.Definition.Get(); Definition->bUseLevelDamage = true;
	Definition->BaseHitDamage.Minimum = Definition->BaseHitDamage.Maximum = FScalableFloat(1.f);
	Definition->BaseHitDamage.PowerCoefficient = FScalableFloat(0.f);
	FUmbraSkillDamageFormula Fire; Fire.Minimum = Fire.Maximum = FScalableFloat(40.f); Fire.PowerCoefficient = FScalableFloat(.6f);
	Fire.Delivery = EUmbraEnchantmentDelivery::Periodic; Fire.Duration = FScalableFloat(2.5f); Fire.Interval = FScalableFloat(1.f);
	Fire.PeriodicAudio.Form = EUmbraDamageAudioForm::Burn;
	Definition->EnchantmentDamage.Add(EUmbraWeaponDamageType::Fire, Fire); Definition->Damage.Typed.bCanCritical = false;
	Owner->GetUmbraAbilitySystemComponent()->SetNumericAttributeBase(UUmbraAttributeSet::GetCriticalChanceAttribute(), 0.f);
	return Equipment->ReadSchool(EquipmentSlot).bHasSchool && Derived->GetSnapshot().AbilityPower == 100.f;
}

// Transient fixture: select the actual slot's school without altering any skill tuning.
bool UUmbraSkillEditorLibrary::ConfigureSchoolBuffTest(AActor* Player,int32 SkillIndex,bool bFire)
{
    return ConfigureElementSchoolTest(Player,SkillIndex,bFire ? 0 : -1);
}
bool UUmbraSkillEditorLibrary::ConfigureElementSchoolTest(AActor* Player,int32 SkillIndex,int32 ElementIndex)
{
    if(ElementIndex < -1 || ElementIndex > 5)return false;
    auto* Pawn=Cast<APawn>(Player);auto* PS=Pawn?Pawn->GetPlayerState<AUmbraPlayerState>():nullptr;
    if(!PS || !Player->HasAuthority() || Player->GetWorld()->WorldType!=EWorldType::PIE || !PS->InitialSkillSlots.IsValidIndex(SkillIndex))return false;
    EUmbraEquipmentSlot Slot;if(!PS->InitialSkillSlots[SkillIndex].ResolveEquipmentSlot(Slot))return false;
    auto* Equipment=PS->GetEquipmentComponent();if(!Equipment)return false;
    Equipment->Unequip(Slot);
    if(ElementIndex<0)return !Equipment->ReadSchool(Slot).bHasSchool;
    auto* D=NewObject<UUmbraItemDefinition>(PS);D->AllowedSlots={Slot};
    FUmbraItemInstance Item;Item.Definition=D;Item.InstanceId=FGuid::NewGuid();
    auto& A=Item.RolledAffixes.AddDefaulted_GetRef();A.AffixId=TEXT("PIESchoolFire");A.Kind=EUmbraAffixKind::Attribute;const EUmbraEquipmentAffixStat Attributes[]={EUmbraEquipmentAffixStat::FireResistance,EUmbraEquipmentAffixStat::LightningResistance,EUmbraEquipmentAffixStat::ColdResistance,EUmbraEquipmentAffixStat::RadiantResistance,EUmbraEquipmentAffixStat::PoisonResistance,EUmbraEquipmentAffixStat::ShadowResistance};A.Attribute=Attributes[ElementIndex];A.Value=.1f;A.SelectedTier=0;A.CandidateValues={.1f};
    if(!Item.UpgradeLegacy())return false;
    Equipment->SchoolRules=NewObject<UUmbraSchoolRules>(PS);
    auto& Ref=Equipment->SchoolRules->References.AddDefaulted_GetRef();Ref.Element=EUmbraWeaponDamageType(int32(EUmbraWeaponDamageType::Fire)+ElementIndex);Ref.bResistance=true;Ref.SelectedTier=0;Ref.ReferenceValue=.1f;
    FUmbraEquippedItem Replaced;
    return Equipment->EquipInstance(Slot,Item,&Replaced)==EUmbraEquipResult::Success && Equipment->ReadSchool(Slot).bHasSchool && Equipment->ReadSchool(Slot).Element==Ref.Element;
}
