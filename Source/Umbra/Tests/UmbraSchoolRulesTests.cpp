#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Equipment/UmbraSchoolRules.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSchoolRulesTest, "Umbra.Equipment.SchoolSelection",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSchoolRulesTest::RunTest(const FString& Parameters)
{
	auto* Rules = NewObject<UUmbraSchoolRules>();
	for (const auto Element : {EUmbraWeaponDamageType::Fire, EUmbraWeaponDamageType::Cold})
	{
		auto& Row = Rules->References.AddDefaulted_GetRef();
		Row.Element = Element; Row.SelectedTier = 0;
		Row.ReferenceValue = Element == EUmbraWeaponDamageType::Fire ? .3f : .2f;
	}
	FUmbraItemInstance Item;
	FUmbraRolledAffix Fire; Fire.Kind = EUmbraAffixKind::Damage; Fire.SelectedTier = 0;
	Fire.DamageBonus.Types = {EUmbraWeaponDamageType::Fire}; Fire.Value = .3f;
	FUmbraRolledAffix Cold = Fire; Cold.DamageBonus.Types = {EUmbraWeaponDamageType::Cold}; Cold.Value = .2f;
	Item.RolledAffixes = {Cold, Fire};
	auto Result = Rules->Resolve(Item);
	TestTrue(TEXT("Nonweapon item can select school"), Result.bHasSchool);
	TestEqual(TEXT("Normalized tie uses fixed order"), Result.Element, EUmbraWeaponDamageType::Fire);
	Item.RolledAffixes = {Fire, Cold, Cold};
	TestEqual(TEXT("Same element takes max, not sum"), Rules->Resolve(Item).Element, EUmbraWeaponDamageType::Fire);
	Item.RolledAffixes[0].DamageBonus.bRequiresCritical = true;
	TestEqual(TEXT("Conditional A is ineligible"), Rules->Resolve(Item).Element, EUmbraWeaponDamageType::Cold);
	FUmbraRolledAffix Resist; Resist.Kind = EUmbraAffixKind::Attribute; Resist.SelectedTier = 0;
	Resist.Attribute = EUmbraEquipmentAffixStat::FireResistance; Resist.Value = 500.f;
	auto& Row = Rules->References.AddDefaulted_GetRef(); Row.SelectedTier = 0; Row.bResistance = true; Row.ReferenceValue = 10.f;
	Item.RolledAffixes.Add(Resist);
	TestEqual(TEXT("Damage candidate beats larger resistance score"), Rules->Resolve(Item).Element, EUmbraWeaponDamageType::Cold);
	Item.RolledAffixes = {Resist};
	TestEqual(TEXT("Resistance fallback"), Rules->Resolve(Item).Element, EUmbraWeaponDamageType::Fire);
	Item.RolledAffixes = {Fire}; Item.RolledAffixes[0].SelectedTier = 4;
	TestFalse(TEXT("Missing reference does not invent school"), Rules->Resolve(Item).bHasSchool);
	TestEqual(TEXT("Missing reference is diagnosable"), Rules->Resolve(Item).UnresolvedCandidates, 1);
	Item.RolledAffixes.Reset(); Item.Definition = NewObject<UUmbraItemDefinition>();
	Item.Definition->DamageBonuses.Add(Fire.DamageBonus);
	TestFalse(TEXT("Fixed bonuses excluded"), Rules->Resolve(Item).bHasSchool);
	Item.Definition->Weapon = NewObject<UUmbraWeaponProfile>();
	FUmbraWeaponDamageChannel FirePoints; FirePoints.Type = EUmbraWeaponDamageType::Fire;
	FirePoints.bUseDamageRange = true; FirePoints.MinBaseDamage = 48.f; FirePoints.MaxBaseDamage = 60.f;
	FUmbraWeaponDamageChannel ColdPoints = FirePoints; ColdPoints.Type = EUmbraWeaponDamageType::Cold;
	ColdPoints.MinBaseDamage = 40.f; ColdPoints.MaxBaseDamage = 70.f;
	Item.Definition->Weapon->Damage.Channels = {FirePoints, ColdPoints};
	Item.RolledAffixes = {Fire};
	TestEqual(TEXT("Weapon mean55 beats54 and ignores affixes"), Rules->Resolve(Item).Element, EUmbraWeaponDamageType::Cold);
	ColdPoints.MinBaseDamage = 48.f; ColdPoints.MaxBaseDamage = 60.f;
	Item.Definition->Weapon->Damage.Channels = {ColdPoints, FirePoints};
	TestEqual(TEXT("Weapon tie is independent of channel order"), Rules->Resolve(Item).Element, EUmbraWeaponDamageType::Fire);
	FirePoints.Type = EUmbraWeaponDamageType::Slashing;
	Item.Definition->Weapon->Damage.Channels = {FirePoints};
	TestFalse(TEXT("Pure physical weapon never falls back to fire affix"), Rules->Resolve(Item).bHasSchool);
	return true;
}
#endif
