#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Skills/UmbraSkillDamage.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Player/UmbraPlayerState.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Engine/World.h"
#include "Engine/CurveTable.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSkillDamageTest, "Umbra.Skills.LevelDamageSnapshot",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSkillDamageTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	const auto MakeOwner = [&]()
	{
		auto* Owner = World->SpawnActor<AUmbraPlayerState>(); auto* ASC = Owner->GetUmbraAbilitySystemComponent();
		ASC->InitializeComponent(); ASC->InitAbilityActorInfo(Owner, Owner); Owner->InitializeAttributes(); return Owner;
	};
	auto* Owner = MakeOwner(); auto* Source = Owner->GetUmbraAbilitySystemComponent();
	auto* Target = MakeOwner()->GetUmbraAbilitySystemComponent();
	auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>();
	Owner->FindComponentByClass<UUmbraDerivedStatsComponent>()->bUseWeaponDerivedPower = true;
	Equipment->bEnableEquipment = true; Owner->InitializeAttributes();
	auto* Weapon = NewObject<UUmbraItemDefinition>(Owner); Weapon->AllowedSlots = {EUmbraEquipmentSlot::MainHand};
	Weapon->Weapon = NewObject<UUmbraWeaponProfile>(Weapon);
	FUmbraWeaponDamageChannel Blunt; Blunt.Type = EUmbraWeaponDamageType::Blunt; Blunt.BaseDamage = 380.f;
	FUmbraWeaponDamageChannel Radiant; Radiant.Type = EUmbraWeaponDamageType::Radiant; Radiant.BaseDamage = 90.f;
	Weapon->Weapon->Damage.Channels = {Blunt, Radiant};
	TestEqual(TEXT("Weapon panel fixture"), Equipment->Equip(EUmbraEquipmentSlot::MainHand, Weapon, FGuid::NewGuid()), EUmbraEquipResult::Success);
	auto* Head = NewObject<UUmbraItemDefinition>(Owner); Head->AllowedSlots = {EUmbraEquipmentSlot::Head};
	FUmbraItemInstance Item; Item.Definition = Head; Item.InstanceId = FGuid::NewGuid();
	FUmbraRolledAffix Resistance; Resistance.AffixId = TEXT("TestFireResistance"); Resistance.Kind = EUmbraAffixKind::Attribute;
	Resistance.Attribute = EUmbraEquipmentAffixStat::FireResistance; Resistance.Value = 10.f; Resistance.SelectedTier = 0; Resistance.CandidateValues = {10.f};
	Item.RolledAffixes = {Resistance}; TestTrue(TEXT("Valid instance"), Item.UpgradeLegacy());
	Equipment->SchoolRules = NewObject<UUmbraSchoolRules>(Owner);
	auto& Reference = Equipment->SchoolRules->References.AddDefaulted_GetRef();
	Reference.bResistance = true; Reference.SelectedTier = 0; Reference.ReferenceValue = 10.f;
	TestEqual(TEXT("Nonweapon head equips"), Equipment->EquipInstance(EUmbraEquipmentSlot::Head, Item), EUmbraEquipResult::Success);
	auto* Definition = NewObject<UUmbraSweepDefinition>(); Definition->bUseLevelDamage = true;
	Definition->BaseHitDamage.Minimum = FScalableFloat(90.f); Definition->BaseHitDamage.Maximum = FScalableFloat(90.f);
	Definition->BaseHitDamage.PowerCoefficient = FScalableFloat(.8f);
	FUmbraSkillDamageFormula Fire; Fire.Minimum = FScalableFloat(35.f); Fire.Maximum = FScalableFloat(35.f); Fire.PowerCoefficient = FScalableFloat(.6f);
	Definition->EnchantmentDamage.Add(EUmbraWeaponDamageType::Fire, Fire);
	FUmbraSkillDamageSnapshot Snapshot;
	TestTrue(TEXT("Capture head slot school"), UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 1.f, Snapshot));
	TestTrue(TEXT("Fire selected from head"), Snapshot.bHasEnchantment);
	Definition->EnchantmentDamage[EUmbraWeaponDamageType::Fire].Delivery = EUmbraEnchantmentDelivery::Periodic;
	FUmbraSkillDamageSnapshot PeriodicSnapshot;
	TestFalse(TEXT("Periodic cast requires authored timing"), UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 1.f, PeriodicSnapshot));
	Definition->EnchantmentDamage[EUmbraWeaponDamageType::Fire].Duration = FScalableFloat(2.5f);
	Definition->EnchantmentDamage[EUmbraWeaponDamageType::Fire].Interval = FScalableFloat(1.f);
	TestTrue(TEXT("Periodic school captures timing"), UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 1.f, PeriodicSnapshot));
	FUmbraTypedDamageConfig PeriodicBody;
	TestTrue(TEXT("Periodic cast samples physical body"), PeriodicSnapshot.Sample(PeriodicBody));
	TestEqual(TEXT("Periodic enchantment is absent from direct hit"), PeriodicBody.Channels.Num(), 1);
	Definition->EnchantmentDamage[EUmbraWeaponDamageType::Fire].Duration = FScalableFloat(9.f);
	TestEqual(TEXT("In-flight timing is frozen"), PeriodicSnapshot.PeriodicDuration, 2.5f);
	Definition->EnchantmentDamage[EUmbraWeaponDamageType::Fire] = Fire;
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 2000.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 0.f);
	FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.SkillDefinition = Definition; Hit.SkillDamage = Snapshot;
	Hit.Config.Typed.bCanCritical = false;
	const auto Damage = [&]()
	{
		Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 2000.f);
		TestTrue(TEXT("Hit accepted"), UmbraDamage::Apply(Source, Target, Hit));
		return 2000.f - Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
	};
	TestEqual(TEXT("Actual mixed health loss"), Damage(), 483.f);
	Hit.Config.Typed.bCanCritical = true;
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetCriticalChanceAttribute(), 1.f);
	int32 Changes = 0;
	const auto HealthHandle = Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute())
		.AddLambda([&](const FOnAttributeChangeData&) { ++Changes; });
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 2000.f); Changes = 0;
	TestTrue(TEXT("Critical mixed hit"), UmbraDamage::Apply(Source, Target, Hit));
	TestEqual(TEXT("Both components share base critical multiplier"), 2000.f - Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()), 724.5f);
	TestEqual(TEXT("Mixed hit settles once"), Changes, 1);
	Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(HealthHandle);
	Hit.Config.Typed.bCanCritical = false;
	Equipment->Unequip(EUmbraEquipmentSlot::Head);
	TestEqual(TEXT("In-flight cast keeps enchantment"), Damage(), 483.f);
	TestTrue(TEXT("New cast re-reads empty slot"), UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 1.f, Hit.SkillDamage));
	TestFalse(TEXT("New cast has no enchantment"), Hit.SkillDamage.bHasEnchantment);
	TestEqual(TEXT("Base survives empty slot"), Damage(), 394.f);
	Hit.SkillDamage = Snapshot;
	Radiant.BaseDamage = 0.f; Weapon->Weapon->Damage.Channels = {Blunt, Radiant};
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetStrengthAttribute(), 11.f);
	TestEqual(TEXT("AP zero preserves fire base"), Damage(), 429.f);
	Blunt.BaseDamage = 480.f; Radiant.BaseDamage = 90.f; Weapon->Weapon->Damage.Channels = {Blunt, Radiant};
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetStrengthAttribute(), 12.f);
	TestEqual(TEXT("AD plus100 adds80 only"), Damage(), 563.f);
	Snapshot.Physical.Minimum = 80.f; Snapshot.Physical.Maximum = 100.f;
	Snapshot.Enchantment.Minimum = 30.f; Snapshot.Enchantment.Maximum = 40.f;
	FRandomStream Actual(123), Expected(123); FUmbraTypedDamageConfig Config;
	for (int32 HitIndex = 0; HitIndex < 3; ++HitIndex)
	{
		TestTrue(TEXT("Independent per-hit sample"), Snapshot.Sample(Config, &Actual));
		TestEqual(TEXT("Physical own draw"), Config.Channels[0].BaseDamage, FMath::Lerp(80.f,100.f,Expected.FRand()));
		TestEqual(TEXT("Enchantment separate draw"), Config.Channels[1].BaseDamage, FMath::Lerp(30.f,40.f,Expected.FRand()));
	}
	for (const auto Execution : {EUmbraSkillExecution::Projectile, EUmbraSkillExecution::SwordStorm, EUmbraSkillExecution::LeapSlam, EUmbraSkillExecution::StoneRecovery})
	{
		Definition->Execution = Execution;
		TestTrue(TEXT("Damage execution supports capture"), UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 1.f, Snapshot));
		TestEqual(TEXT("Only recovery defaults to an enchantment"), Snapshot.bHasEnchantment, Execution == EUmbraSkillExecution::StoneRecovery);
		TestEqual(TEXT("Approved base type"), Snapshot.PhysicalType, Execution == EUmbraSkillExecution::LeapSlam || Execution == EUmbraSkillExecution::StoneRecovery ? EUmbraWeaponDamageType::Blunt : EUmbraWeaponDamageType::Slashing);
	}
	TestEqual(TEXT("Recovery defaults to fire"), Snapshot.Element, EUmbraWeaponDamageType::Fire);
	FUmbraSchoolResult ColdSchool; ColdSchool.bHasSchool = true; ColdSchool.Element = EUmbraWeaponDamageType::Cold;
	TestEqual(TEXT("Equipment overrides recovery initial school"), UmbraSkillDamage::ResolveSchool(Definition, ColdSchool).Element, EUmbraWeaponDamageType::Cold);
	TestEqual(TEXT("Captured default survives school changes"), Snapshot.Element, EUmbraWeaponDamageType::Fire);
	Definition->Execution = EUmbraSkillExecution::Guard;
	TestFalse(TEXT("Guard opt-in rejected"), UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 1.f, Snapshot));
	Definition->Execution = EUmbraSkillExecution::Projectile;
	auto* Table = NewObject<UCurveTable>();
	auto& Curve = Table->AddRichCurve(TEXT("Base")); Curve.AddKey(1.f, 90.f); Curve.AddKey(2.f, 120.f);
	Definition->BaseHitDamage.Minimum = FScalableFloat(1.f);
	Definition->BaseHitDamage.Minimum.Curve.CurveTable = Table;
	Definition->BaseHitDamage.Minimum.Curve.RowName = TEXT("Base");
	Definition->BaseHitDamage.Maximum = Definition->BaseHitDamage.Minimum;
	TestTrue(TEXT("Level2 curve resolves"), UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 2.f, Snapshot));
	TestEqual(TEXT("Uses ability level, not item level"), Snapshot.Physical.Minimum, 120.f);
	Definition->BaseHitDamage.Minimum = FScalableFloat(999.f);
	TestEqual(TEXT("Resolved cast does not reread mutable definition"), Snapshot.Physical.Minimum, 120.f);
	World->DestroyWorld(false); return true;
}
#endif
