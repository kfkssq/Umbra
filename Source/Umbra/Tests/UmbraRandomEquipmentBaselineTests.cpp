#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Items/UmbraItemInstance.h"
#include "Items/UmbraItemTooltipData.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Equipment/UmbraEquipmentEffect.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Loot/UmbraWorldItem.h"
#include "Engine/World.h"
#include <limits>

namespace UmbraRandomBaseline
{
struct FFixture
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	AUmbraPlayerState* Owner = World->SpawnActor<AUmbraPlayerState>();
	UUmbraAbilitySystemComponent* ASC = Owner->GetUmbraAbilitySystemComponent();
	UUmbraInventoryComponent* Inventory = Owner->GetInventoryComponent();
	UUmbraEquipmentComponent* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>();
	FFixture()
	{
		ASC->InitializeComponent();
		ASC->InitAbilityActorInfo(Owner, Owner);
		Owner->FindComponentByClass<UUmbraDerivedStatsComponent>()->bUseWeaponDerivedPower = true;
		Equipment->bEnableEquipment = true;
		Owner->InitializeAttributes();
	}
	~FFixture() { World->DestroyWorld(false); }
};

FUmbraAffixRollConfig Config(FName Id, EUmbraAffixKind Kind, float Min, float Max)
{
	FUmbraAffixRollConfig Result;
	Result.AffixId = Id; Result.Kind = Kind;
	Result.MinValue = Min; Result.MaxValue = Max;
	return Result;
}

UUmbraItemDefinition* MakeRing(UObject* Outer)
{
	auto* Item = NewObject<UUmbraItemDefinition>(Outer);
	Item->AllowedSlots = {EUmbraEquipmentSlot::Ring1, EUmbraEquipmentSlot::Ring2};
	Item->Armor = 100.f;
	Item->Requirements.Strength = 1000.f;
	Item->AffixRollConfigs.Add(Config(TEXT("Strength"), EUmbraAffixKind::Primary, 10, 20));
	auto Armor = Config(TEXT("Armor"), EUmbraAffixKind::Attribute, 20, 40);
	Armor.Attribute = EUmbraEquipmentAffixStat::Armor;
	Item->AffixRollConfigs.Add(Armor);
	auto Health = Config(TEXT("Health"), EUmbraAffixKind::Attribute, 50, 100);
	Health.Attribute = EUmbraEquipmentAffixStat::MaxHealth;
	Item->AffixRollConfigs.Add(Health);
	auto A = Config(TEXT("Additive"), EUmbraAffixKind::Damage, .1f, .3f);
	A.DamageBonus.Types = {EUmbraWeaponDamageType::Slashing};
	Item->AffixRollConfigs.Add(A);
	auto X = Config(TEXT("Multiplicative"), EUmbraAffixKind::Damage, 1.2f, 1.5f);
	X.DamageBonus.Bucket = EUmbraDamageBucket::Multiplicative;
	X.DamageBonus.AttackSource = EUmbraBonusAttackSource::BasicAttack;
	Item->AffixRollConfigs.Add(X);
	return Item;
}

bool Same(const FUmbraItemInstance& A, const FUmbraItemInstance& B)
{
	// Reflection compares every serialized field, including conditions and candidate arrays.
	return FUmbraItemInstance::StaticStruct()->CompareScriptStruct(&A, &B, 0);
}

FUmbraItemInstance Stored(UUmbraInventoryComponent* Inventory, FGuid Id)
{
	const auto Snapshot = Inventory->GetSnapshot();
	for (const auto& Item : Snapshot.Items) if (Item.InstanceId == Id) return Item.GetInstance();
	return {};
}

FUmbraItemInstance Worn(UUmbraEquipmentComponent* Equipment, FGuid Id)
{
	const auto Snapshot = Equipment->GetSnapshot();
	for (const auto& Item : Snapshot.Items) if (Item.InstanceId == Id) return Item.GetInstance();
	return {};
}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraRandomCreationBaseline, "Umbra.Items.RandomBaseline.Creation",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraRandomCreationBaseline::RunTest(const FString& Parameters)
{
	using namespace UmbraRandomBaseline;
	FFixture F;
	auto C = Config(TEXT("Candidate"), EUmbraAffixKind::Primary, 10, 20);
	TArray<float> Values;
	TestTrue(TEXT("Six uniform candidates"), C.BuildCandidates(Values));
	TestTrue(TEXT("Uniform endpoints and native units"), Values == TArray<float>({10,12,14,16,18,20}));
	C.TierCount = 5;
	TestTrue(TEXT("Five candidates accepted"), C.BuildCandidates(Values) && Values.Num() == 5);
	C.ExplicitValues = {11, 17, 19};
	TestTrue(TEXT("Explicit candidates override count"), C.BuildCandidates(Values) && Values == C.ExplicitValues);
	C.ExplicitValues = {11, 11};
	TestFalse(TEXT("Duplicate explicit values rejected"), C.BuildCandidates(Values));
	C.ExplicitValues = {20, 10};
	TestFalse(TEXT("Descending explicit values rejected"), C.BuildCandidates(Values));
	C.ExplicitValues = {9, 20};
	TestFalse(TEXT("Out of range explicit values rejected"), C.BuildCandidates(Values));
	C.ExplicitValues.Reset(); C.MinValue = 0; C.MaxValue = 1; C.bIntegerValues = true;
	TestFalse(TEXT("Rounding collisions rejected"), C.BuildCandidates(Values));
	C.MinValue = C.MaxValue = 7;
	TestTrue(TEXT("Constant range yields one candidate"), C.BuildCandidates(Values) && Values == TArray<float>({7}));
	C.MaxValue = std::numeric_limits<float>::quiet_NaN();
	TestFalse(TEXT("Nonfinite rejected"), C.BuildCandidates(Values));
	C.MaxValue = 6;
	TestFalse(TEXT("Inverted range rejected"), C.BuildCandidates(Values));
	C.MinValue = -1;
	TestFalse(TEXT("Negative value rejected"), C.BuildCandidates(Values));
	C.MinValue = 0; C.TierCount = 4;
	TestFalse(TEXT("Unsupported count rejected"), C.BuildCandidates(Values));

	auto* Item = MakeRing(F.Owner);
	FUmbraItemInstance Instance;
	const FGuid Id = FGuid::NewGuid();
	if (!TestTrue(TEXT("Authority creates complete instance"), FUmbraItemInstance::Create(F.Owner, Item, Id, Instance))) return false;
	TestTrue(TEXT("Created payload valid"), Instance.IsValid());
	TestEqual(TEXT("Caller identity preserved"), Instance.InstanceId, Id);
	TestEqual(TEXT("All authored affixes rolled"), Instance.RolledAffixes.Num(), Item->AffixRollConfigs.Num());
	for (const auto& Roll : Instance.RolledAffixes)
	{
		TestTrue(TEXT("Value is selected candidate"), Roll.CandidateValues.IsValidIndex(Roll.SelectedTier)
			&& Roll.Value == Roll.CandidateValues[Roll.SelectedTier]);
		if (Roll.Kind == EUmbraAffixKind::Damage)
			TestEqual(TEXT("Damage magnitude is rolled value"), Roll.DamageBonus.Magnitude.GetValueAtLevel(1), Roll.Value);
	}
	FUmbraItemInstance Out = Instance;
	TestFalse(TEXT("Null authority rejected"), FUmbraItemInstance::Create(nullptr, Item, Id, Out));
	TestFalse(TEXT("Failure clears output"), Out.IsValid());
	auto* Client = F.World->SpawnActor<AActor>();
	Client->SetRole(ROLE_SimulatedProxy);
	TestFalse(TEXT("Non-authority actor rejected"), FUmbraItemInstance::Create(Client, Item, Id, Out));
	TestFalse(TEXT("Missing GUID rejected"), FUmbraItemInstance::Create(F.Owner, Item, FGuid(), Out));
	TestFalse(TEXT("Missing definition rejected"), FUmbraItemInstance::Create(F.Owner, nullptr, Id, Out));
	const auto DuplicateConfig = Item->AffixRollConfigs[0];
	Item->AffixRollConfigs.Add(DuplicateConfig);
	AddExpectedError(TEXT("invalid or duplicate affix"), EAutomationExpectedErrorFlags::Contains, 1);
	TestFalse(TEXT("Duplicate ID creation rejected atomically"), FUmbraItemInstance::Create(F.Owner, Item, Id, Out));
	TestTrue(TEXT("No partial payload published"), !Out.InstanceId.IsValid() && Out.RolledAffixes.IsEmpty());
	Item->AffixRollConfigs.Pop();
	auto Bad = Instance;
	Bad.RolledAffixes[0].Value += .125f;
	TestFalse(TEXT("Value inconsistent with candidate rejected"), Bad.IsValid());
	Bad = Instance; Bad.RolledAffixes[0].SelectedTier = INDEX_NONE;
	TestFalse(TEXT("Invalid selected index rejected"), Bad.IsValid());
	return true;
}


#endif
