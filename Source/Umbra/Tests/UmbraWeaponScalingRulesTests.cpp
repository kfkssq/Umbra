#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Stats/UmbraWeaponScalingRules.h"
#include "Curves/CurveFloat.h"
#include "Skills/UmbraSweepDefinition.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraWeaponScalingRulesTest, "Umbra.Attributes.MultiplicativeWeaponRules",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraWeaponScalingRulesTest::RunTest(const FString& Parameters)
{
	auto* Rules = NewObject<UUmbraWeaponScalingRules>();
	const TArray<float> Points = {10.f, 20.f, 30.f, 40.f};
	const TArray<EUmbraScalingGrade> Grades = {EUmbraScalingGrade::A, EUmbraScalingGrade::None,
		EUmbraScalingGrade::None, EUmbraScalingGrade::S};
	float Physical = 0.f, Magical = 0.f, H = 0.f;
	TestFalse(TEXT("Undesigned tuning rejected"), Rules->Evaluate(Points, Grades, Physical, Magical));
	Rules->PhysicalK = 10.f; Rules->MagicalK = 40.f;
	Rules->GradeCoefficients.Add(EUmbraScalingGrade::A, 1.f);
	Rules->GradeCoefficients.Add(EUmbraScalingGrade::S, 2.f);
	auto* Curve = NewObject<UCurveFloat>(Rules);
	Curve->FloatCurve.AddKey(0.f, 0.f); Curve->FloatCurve.AddKey(100.f, 100.f);
	Rules->BenefitCurves.Add(EUmbraPrimaryAttribute::Strength, Curve);
	Rules->BenefitCurves.Add(EUmbraPrimaryAttribute::Faith, Curve);
	TestTrue(TEXT("Explicit test tuning evaluates"), Rules->Evaluate(Points, Grades, Physical, Magical));
	TestEqual(TEXT("Physical multiplier"), Physical, 2.f);
	TestEqual(TEXT("Magical multiplier"), Magical, 3.f);
	TestEqual(TEXT("190 blunt projection"), 190.f * Physical, 380.f);
	TestEqual(TEXT("30 radiant projection"), 30.f * Magical, 90.f);
	TestTrue(TEXT("Requirements evaluate"), Rules->EvaluateRequirementEfficiency(Points, {20.f, 80.f, 0.f, 40.f}, H));
	TestEqual(TEXT("Worst ratio wins, ratios do not multiply"), H, .25f);
	TestTrue(TEXT("No requirements"), Rules->EvaluateRequirementEfficiency(Points, {0.f, 0.f, 0.f, 0.f}, H));
	TestEqual(TEXT("No requirements H"), H, 1.f);
	Rules->BenefitCurves.Remove(EUmbraPrimaryAttribute::Faith);
	TestFalse(TEXT("Missing active curve rejected"), Rules->Evaluate(Points, Grades, Physical, Magical));
	TestEqual(TEXT("Failed evaluation clears output"), Physical, 0.f);
	FUmbraSkillSlot Slot;
	EUmbraEquipmentSlot EquipmentSlot = EUmbraEquipmentSlot::Ring1;
	Slot.InputTag = UmbraGameplayTags::Input_Skill_Two;
	TestTrue(TEXT("Empty skill definition still resolves slot"), Slot.ResolveEquipmentSlot(EquipmentSlot));
	TestEqual(TEXT("Second slot is off hand"), EquipmentSlot, EUmbraEquipmentSlot::OffHand);
	Slot.InputTag = UmbraGameplayTags::Input_Skill_Seven;
	TestFalse(TEXT("Extra prototype slot has no equipment mapping"), Slot.ResolveEquipmentSlot(EquipmentSlot));
	Rules->BenefitCurves.Add(EUmbraPrimaryAttribute::Faith, Curve);
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	auto* Owner = World->SpawnActor<AUmbraPlayerState>();
	auto* ASC = Owner->GetUmbraAbilitySystemComponent();
	ASC->InitializeComponent(); ASC->InitAbilityActorInfo(Owner, Owner); Owner->InitializeAttributes();
	ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetStrengthAttribute(), 10.f);
	ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetFaithAttribute(), 40.f);
	auto* Derived = Owner->FindComponentByClass<UUmbraDerivedStatsComponent>();
	auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>();
	Derived->bUseWeaponDerivedPower = true; Equipment->bEnableEquipment = true;
	Equipment->OffhandWeaponContribution = .5f; // Test tuning only.
	Owner->InitializeAttributes();
	auto* Main = NewObject<UUmbraItemDefinition>(Owner);
	Main->AllowedSlots = {EUmbraEquipmentSlot::MainHand};
	Main->Weapon = NewObject<UUmbraWeaponProfile>(Main);
	auto& Profile = Main->Weapon->Damage;
	Profile.bUseMultiplicativeScaling = true; Profile.ScalingRules = Rules; Profile.CombatGrades = Grades;
	FUmbraWeaponDamageChannel Blunt; Blunt.Type = EUmbraWeaponDamageType::Blunt; Blunt.BaseDamage = 190.f;
	FUmbraWeaponDamageChannel Radiant; Radiant.Type = EUmbraWeaponDamageType::Radiant; Radiant.BaseDamage = 30.f;
	Profile.Channels = {Blunt, Radiant};
	TestEqual(TEXT("Equip new main"), Equipment->Equip(EUmbraEquipmentSlot::MainHand, Main, FGuid::NewGuid()), EUmbraEquipResult::Success);
	TestEqual(TEXT("Published AD"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetAttackPowerAttribute()), 380.f);
	TestEqual(TEXT("Published AP"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute()), 90.f);
	auto* TargetOwner = World->SpawnActor<AUmbraPlayerState>();
	auto* Target = TargetOwner->GetUmbraAbilitySystemComponent();
	Target->InitializeComponent(); Target->InitAbilityActorInfo(TargetOwner, TargetOwner); TargetOwner->InitializeAttributes();
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 1000.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 0.f);
	FUmbraDamageRequest Hit(EUmbraDamageSource::Skill);
	Hit.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
	Hit.Config.Typed.bCanCritical = false;
	FUmbraAttackDamageChannel Slash; Slash.Type = EUmbraWeaponDamageType::Slashing;
	Slash.BaseDamage = 90.f; Slash.AttackPowerCoefficient = .8f;
	FUmbraAttackDamageChannel Fire; Fire.Type = EUmbraWeaponDamageType::Fire;
	Fire.BaseDamage = 35.f; Fire.AbilityPowerCoefficient = .6f;
	Hit.Config.Typed.Channels = {Slash};
	TestTrue(TEXT("Explicit physical skill submits"), UmbraDamage::Apply(ASC, Target, Hit));
	TestEqual(TEXT("394 actual health loss, no weapon types added"), Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()), 606.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f);
	Hit.Config.Typed.Channels = {Slash, Fire};
	TestTrue(TEXT("Explicit mixed skill submits"), UmbraDamage::Apply(ASC, Target, Hit));
	TestEqual(TEXT("483 actual health loss, scaling not repeated"), Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()), 517.f);
	auto* Off = NewObject<UUmbraItemDefinition>(Owner);
	Off->AllowedSlots = {EUmbraEquipmentSlot::OffHand}; Off->Weapon = Main->Weapon;
	Off->Requirements.Strength = 20.f;
	TestEqual(TEXT("Equip new offhand"), Equipment->Equip(EUmbraEquipmentSlot::OffHand, Off, FGuid::NewGuid()), EUmbraEquipResult::Success);
	TestEqual(TEXT("Offhand uses contribution and H once"), Derived->GetSnapshot().AttackPower, 475.f);
	TestEqual(TEXT("Offhand magical contribution"), Derived->GetSnapshot().AbilityPower, 112.5f);
	TestEqual(TEXT("Per-hand provenance retained"), Derived->GetSnapshot().OffhandChannels.Num(), 2);
	TestEqual(TEXT("Merged types remain unique"), Derived->GetSnapshot().Channels.Num(), 2);
	auto* Shield = NewObject<UUmbraItemDefinition>(Owner); Shield->AllowedSlots = {EUmbraEquipmentSlot::OffHand};
	TestEqual(TEXT("Replace with no-damage shield"), Equipment->Equip(EUmbraEquipmentSlot::OffHand, Shield, FGuid::NewGuid()), EUmbraEquipResult::Success);
	TestEqual(TEXT("Shield clears old offhand contribution"), Derived->GetSnapshot().AttackPower, 380.f);
	Rules->UpgradeScalingPerLevel = .04f;
	FUmbraItemInstance Upgraded;
	TestTrue(TEXT("Create independent weapon instance"), FUmbraItemInstance::Create(Owner, Main, FGuid::NewGuid(), Upgraded));
	Upgraded.UpgradeLevel = 25;
	FUmbraEquippedItem Replaced;
	TestEqual(TEXT("Equip reinforced instance"), Equipment->EquipInstance(EUmbraEquipmentSlot::MainHand, Upgraded, &Replaced), EUmbraEquipResult::Success);
	TestEqual(TEXT("Upgrade doubles whole equipment base AD"), Derived->GetSnapshot().AttackPower, 760.f);
	TestEqual(TEXT("Upgrade doubles whole equipment base AP"), Derived->GetSnapshot().AbilityPower, 180.f);
	TestEqual(TEXT("Upgrade reaches GAS AD"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetAttackPowerAttribute()), 760.f);
	TestEqual(TEXT("Upgrade reaches GAS AP"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute()), 180.f);
	TestTrue(TEXT("Above cap clamps"), Rules->Evaluate(Points, Grades, Physical, Magical, 99));
	TestEqual(TEXT("Upgrade cap physical"), Physical, 2.f);
	TestFalse(TEXT("Negative upgrade rejected"), Rules->Evaluate(Points, Grades, Physical, Magical, -1));
	FUmbraEquippedItem RemovedUpgrade;
	TestEqual(TEXT("Restore +0 independent shared profile"), Equipment->EquipInstance(EUmbraEquipmentSlot::MainHand, Replaced.GetInstance(), &RemovedUpgrade), EUmbraEquipResult::Success);
	TestEqual(TEXT("No shared profile upgrade leak"), Derived->GetSnapshot().AttackPower, 380.f);
	TestTrue(TEXT("Unequip main"), Equipment->Unequip(EUmbraEquipmentSlot::MainHand));
	TestEqual(TEXT("Configurable unarmed fallback retained"), Derived->GetSnapshot().AttackPower, 10.f);
	World->DestroyWorld(false);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraWeaponSoftCapsTest, "Umbra.Attributes.WeaponSoftCaps",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraWeaponSoftCapsTest::RunTest(const FString& Parameters)
{
	auto* Rules = LoadObject<UUmbraWeaponScalingRules>(nullptr, TEXT("/Game/Balance/V1/DA_WeaponScaling.DA_WeaponScaling"));
	if (!TestNotNull(TEXT("Saved production rules"), Rules)) return false;
	const TArray<EUmbraScalingGrade> Grades = {EUmbraScalingGrade::A, EUmbraScalingGrade::None, EUmbraScalingGrade::A, EUmbraScalingGrade::None};
	const TArray<float> Points = {1,18,20,50,60,80,99,150};
	const TArray<float> Physical = {0,25,27.84336f,66.06549f,75,90,95.42857f,95.42857f};
	const TArray<float> Magical = {0,35.78947f,40,80,85,95,100,100};
	for (int32 I=0; I<Points.Num(); ++I)
	{
		for (int32 Upgrade : {0,10,25,99})
		{
			float P=0, M=0;
			TestTrue(TEXT("Saved curves evaluate"), Rules->Evaluate({Points[I],Points[I],Points[I],Points[I]}, Grades, P, M, Upgrade));
			const float Coefficient = 1.5f; // Upgrades no longer alter character scaling coefficients.
			TestTrue(*FString::Printf(TEXT("Physical breakpoint %.0f +%d"),Points[I],Upgrade), FMath::IsNearlyEqual(P,1.f+Coefficient*Physical[I]/100.f,.0001f));
			TestTrue(TEXT("Elemental breakpoint and cap"), FMath::IsNearlyEqual(M,1.f+Coefficient*Magical[I]/100.f,.0001f));
		}
	}
	return true;
}
#endif
