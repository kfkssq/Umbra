#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Stats/UmbraWeaponScalingRules.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Player/UmbraPlayerState.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Curves/CurveFloat.h"
#include "NiagaraSystem.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraDamageDesignAcceptanceTest, "Umbra.Damage.DesignAcceptance",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraDamageDesignAcceptanceTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	const auto MakeOwner = [&]()
	{
		auto* Owner = World->SpawnActor<AUmbraPlayerState>(); auto* ASC = Owner->GetUmbraAbilitySystemComponent();
		ASC->InitializeComponent(); ASC->InitAbilityActorInfo(Owner, Owner); Owner->InitializeAttributes(); return Owner;
	};
	auto* Owner = MakeOwner(); auto* Source = Owner->GetUmbraAbilitySystemComponent();
	auto* Target = MakeOwner()->GetUmbraAbilitySystemComponent();
	auto* Derived = Owner->FindComponentByClass<UUmbraDerivedStatsComponent>();
	auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>();
	Derived->bUseWeaponDerivedPower = true; Equipment->bEnableEquipment = true; Owner->InitializeAttributes();
	auto* Rules = NewObject<UUmbraWeaponScalingRules>(Owner); Rules->PhysicalK = Rules->MagicalK = 1.f;
	Rules->GradeCoefficients.Add(EUmbraScalingGrade::A, 1.f); Rules->GradeCoefficients.Add(EUmbraScalingGrade::S, 2.f);
	auto* Curve = NewObject<UCurveFloat>(Rules); Curve->FloatCurve.AddKey(0.f, 1.f); Curve->FloatCurve.AddKey(100.f, 1.f);
	Rules->BenefitCurves.Add(EUmbraPrimaryAttribute::Strength, Curve); Rules->BenefitCurves.Add(EUmbraPrimaryAttribute::Intelligence, Curve);
	auto* Weapon = NewObject<UUmbraItemDefinition>(Owner); Weapon->AllowedSlots = {EUmbraEquipmentSlot::MainHand};
	Weapon->Weapon = NewObject<UUmbraWeaponProfile>(Weapon); auto& Profile = Weapon->Weapon->Damage;
	Profile.bUseMultiplicativeScaling = true; Profile.ScalingRules = Rules;
	Profile.CombatGrades = {EUmbraScalingGrade::A, EUmbraScalingGrade::None, EUmbraScalingGrade::S, EUmbraScalingGrade::None};
	FUmbraWeaponDamageChannel Blunt, Radiant; Blunt.Type = EUmbraWeaponDamageType::Blunt; Blunt.BaseDamage = 190.f;
	Radiant.Type = EUmbraWeaponDamageType::Radiant; Radiant.BaseDamage = 30.f; Profile.Channels = {Blunt, Radiant};
	TestEqual(TEXT("Equip original190/30 weapon"), Equipment->Equip(EUmbraEquipmentSlot::MainHand, Weapon, FGuid::NewGuid()), EUmbraEquipResult::Success);
	TestEqual(TEXT("Final GAS AD380"), Source->GetNumericAttribute(UUmbraAttributeSet::GetAttackPowerAttribute()), 380.f);
	TestEqual(TEXT("Final GAS AP90"), Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute()), 90.f);
	TestEqual(TEXT("HUD source snapshot agrees with GAS"), Derived->GetSnapshot().AttackPower, 380.f);
	auto* Definition = NewObject<UUmbraSweepDefinition>(); Definition->bUseLevelDamage = true;
	Definition->BaseHitDamage.Minimum = Definition->BaseHitDamage.Maximum = FScalableFloat(90.f);
	Definition->BaseHitDamage.PowerCoefficient = FScalableFloat(.8f);
	FUmbraSkillDamageFormula Fire; Fire.Minimum = Fire.Maximum = FScalableFloat(35.f); Fire.PowerCoefficient = FScalableFloat(.6f);
	Definition->EnchantmentDamage.Add(EUmbraWeaponDamageType::Fire, Fire);
	FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.SkillDefinition = Definition; Hit.Config.Typed.bCanCritical = false;
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 1000.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 0.f);
	const auto Capture = [&]() { return UmbraSkillDamage::Capture(Definition, Source, UmbraGameplayTags::Input_Skill_Three, 1.f, Hit.SkillDamage); };
	int32 Changes = 0;
	const auto Handle = Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).AddLambda([&](const FOnAttributeChangeData&) { ++Changes; });
	const auto Check = [&](float Expected, const TCHAR* Label)
	{
		Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f); Changes = 0;
		TestTrue(Label, UmbraDamage::Apply(Source, Target, Hit));
		const float Actual = 1000.f - Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
		TestTrue(Label, FMath::IsNearlyEqual(Actual, Expected, .0002f)); TestEqual(TEXT("One health event per hit"), Changes, 1);
		AddInfo(FString::Printf(TEXT("%s: actual %.6f expected %.6f"), Label, Actual, Expected));
	};
	TestTrue(TEXT("Empty head slot can cast"), Capture()); Check(394.f, TEXT("No enchantment394 slash"));
	Equipment->SchoolRules = NewObject<UUmbraSchoolRules>(Owner);
	auto& ResistanceReference = Equipment->SchoolRules->References.AddDefaulted_GetRef();
	ResistanceReference.bResistance = true; ResistanceReference.SelectedTier = 0; ResistanceReference.ReferenceValue = 10.f;
	auto* Head = NewObject<UUmbraItemDefinition>(Owner); Head->AllowedSlots = {EUmbraEquipmentSlot::Head};
	FUmbraItemInstance Item; Item.Definition = Head; Item.InstanceId = FGuid::NewGuid();
	FUmbraRolledAffix Affix; Affix.AffixId = TEXT("AcceptanceFireResistance"); Affix.Kind = EUmbraAffixKind::Attribute;
	Affix.Attribute = EUmbraEquipmentAffixStat::FireResistance; Affix.SelectedTier = 0; Affix.Value = 10.f; Affix.CandidateValues = {10.f};
	Item.RolledAffixes = {Affix}; TestTrue(TEXT("Resistance instance valid"), Item.UpgradeLegacy());
	TestEqual(TEXT("Equip school item without weapon points"), Equipment->EquipInstance(EUmbraEquipmentSlot::Head, Item), EUmbraEquipResult::Success);
	TestTrue(TEXT("School enables independent fire formula"), Capture()); Check(483.f, TEXT("394 slash plus89 fire"));
	FUmbraTypedDamageConfig Channels; TestTrue(TEXT("Sample selected output types"), Hit.SkillDamage.Sample(Channels));
	TestEqual(TEXT("Only skill and enchantment channels"), Channels.Channels.Num(), 2);
	TestEqual(TEXT("Weapon blunt not inherited"), Channels.Channels[0].Type, EUmbraWeaponDamageType::Slashing);
	TestEqual(TEXT("Weapon radiant not inherited"), Channels.Channels[1].Type, EUmbraWeaponDamageType::Fire);
	auto& DamageReference = Equipment->SchoolRules->References.AddDefaulted_GetRef(); DamageReference.SelectedTier = 0; DamageReference.ReferenceValue = .3f;
	Affix.Kind = EUmbraAffixKind::Damage; Affix.AffixId = TEXT("AcceptanceFireBonus"); Affix.DamageBonus.Types = {EUmbraWeaponDamageType::Fire};
	Affix.Value = .3f; Affix.CandidateValues = {.3f}; Item.RolledAffixes = {Affix}; Item.InstanceId = FGuid::NewGuid();
	FUmbraEquippedItem Replaced;
	TestEqual(TEXT("Equip school-selecting fire30 percent"), Equipment->EquipInstance(EUmbraEquipmentSlot::Head, Item, &Replaced), EUmbraEquipResult::Success);
	TestTrue(TEXT("Damage affix also selects fire"), Capture()); Check(509.7f, TEXT("394 +115.7, selector bonus applied once"));
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 100.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetFireResistanceAttribute(), 100.f / 3.f);
	const auto Both = Hit.SkillDamage;
	Hit.SkillDamage.bHasEnchantment = false; Check(197.f, TEXT("Slash after50 percent defense"));
	Hit.SkillDamage = Both; Hit.SkillDamage.Physical = {}; Check(86.775f, TEXT("Fire after25 percent defense"));
	Hit.SkillDamage = Both; Check(283.775f, TEXT("Combined acceptance283.775"));
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetFireResistanceAttribute(), 0.f);
	Equipment->Unequip(EUmbraEquipmentSlot::Head);
	Check(483.f, TEXT("Old cast keeps school, removed bonus no longer applies"));
	Blunt.BaseDamage = 240.f; Profile.Channels = {Blunt, Radiant}; Source->SetNumericAttributeBase(UUmbraAttributeSet::GetStrengthAttribute(), 11.f);
	Check(563.f, TEXT("AD plus100 adds80 only"));
	Blunt.BaseDamage = 190.f; Radiant.BaseDamage = 0.f; Profile.Channels = {Blunt, Radiant}; Source->SetNumericAttributeBase(UUmbraAttributeSet::GetStrengthAttribute(), 12.f);
	Check(429.f, TEXT("AP0 preserves fire35"));
	TestTrue(TEXT("New cast after removal reads empty slot"), Capture()); Check(394.f, TEXT("Remove enchantment preserves slash394"));
	Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(Handle);

	// The same definition is placed in every input slot; school must follow equipment, not skill identity.
	Equipment->Unequip(EUmbraEquipmentSlot::MainHand); Equipment->SchoolRules->References.Reset();
	const TArray<EUmbraEquipmentSlot> Slots = {EUmbraEquipmentSlot::MainHand, EUmbraEquipmentSlot::OffHand, EUmbraEquipmentSlot::Head, EUmbraEquipmentSlot::Chest, EUmbraEquipmentSlot::Hands, EUmbraEquipmentSlot::Legs};
	const TArray<FGameplayTag> Inputs = {UmbraGameplayTags::Input_Skill_One, UmbraGameplayTags::Input_Skill_Two, UmbraGameplayTags::Input_Skill_Three, UmbraGameplayTags::Input_Skill_Four, UmbraGameplayTags::Input_Skill_Five, UmbraGameplayTags::Input_Skill_Six};
	const TArray<EUmbraEquipmentAffixStat> Resistances = {EUmbraEquipmentAffixStat::FireResistance, EUmbraEquipmentAffixStat::LightningResistance, EUmbraEquipmentAffixStat::ColdResistance, EUmbraEquipmentAffixStat::RadiantResistance, EUmbraEquipmentAffixStat::PoisonResistance, EUmbraEquipmentAffixStat::ShadowResistance};
	for (int32 Index = 0; Index < 6; ++Index)
	{
		const auto Element = EUmbraWeaponDamageType(int32(EUmbraWeaponDamageType::Fire) + Index);
		auto& Reference = Equipment->SchoolRules->References.AddDefaulted_GetRef(); Reference.Element = Element; Reference.bResistance = true; Reference.SelectedTier = 0; Reference.ReferenceValue = 10.f;
		auto* Gear = NewObject<UUmbraItemDefinition>(Owner); Gear->AllowedSlots = {Slots[Index]};
		FUmbraItemInstance GearInstance; GearInstance.Definition = Gear; GearInstance.InstanceId = FGuid::NewGuid();
		FUmbraRolledAffix Resist; Resist.AffixId = TEXT("SlotResistance"); Resist.Kind = EUmbraAffixKind::Attribute; Resist.Attribute = Resistances[Index]; Resist.Value = 10.f; Resist.SelectedTier = 0; Resist.CandidateValues = {10.f};
		GearInstance.RolledAffixes = {Resist}; TestTrue(TEXT("Slot instance valid"), GearInstance.UpgradeLegacy());
		TestEqual(TEXT("Equip unique slot school"), Equipment->EquipInstance(Slots[Index], GearInstance), EUmbraEquipResult::Success);
		Fire.HitEffect = NewObject<UNiagaraSystem>(Definition); Definition->EnchantmentDamage.Add(Element, Fire);
	}
	for (const auto Execution : {EUmbraSkillExecution::Projectile, EUmbraSkillExecution::SwordStorm, EUmbraSkillExecution::LeapSlam, EUmbraSkillExecution::StoneRecovery})
	{
		Definition->Execution = Execution;
		for (int32 Index = 0; Index < 6; ++Index)
		{
			FUmbraSkillDamageSnapshot Snapshot;
			TestTrue(TEXT("Four damage skills can read each of six slots"), UmbraSkillDamage::Capture(Definition, Source, Inputs[Index], 1.f, Snapshot));
			const auto Element = EUmbraWeaponDamageType(int32(EUmbraWeaponDamageType::Fire) + Index);
			TestTrue(TEXT("School present"), Snapshot.bHasEnchantment); TestEqual(TEXT("School follows input slot"), Snapshot.Element, Element);
			TestTrue(TEXT("Visual pointer follows same school"), Snapshot.EnchantmentHitEffect == Definition->EnchantmentDamage[Element].HitEffect);
		}
	}
	AddInfo(TEXT("Four skill executions x six equipment slots: 24 school and effect-snapshot selections passed."));
	World->DestroyWorld(false); return true;
}
#endif
