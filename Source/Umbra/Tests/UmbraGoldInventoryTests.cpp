#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_TEST
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "Items/UmbraItemDefinition.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraGoldInventoryTest, "Umbra.Progression.GoldInventory",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraGoldInventoryTest::RunTest(const FString&)
{
	auto* World = UWorld::CreateWorld(EWorldType::Game, false);
	auto* Owner = World->SpawnActor<AActor>();
	auto* Bag = NewObject<UUmbraInventoryComponent>(Owner);
	Bag->InitialCapacity = 1; Bag->RegisterComponent();
	auto* Gold = NewObject<UUmbraItemDefinition>(Owner);
	Gold->DefinitionId = TEXT("Currency.Gold"); Gold->ItemCategory = EUmbraItemCategory::Currency;
	Gold->bEquippingEnabled = false; Gold->AllowedSlots.Reset();
	FUmbraItemInstance First, Second, Other;
	TestTrue(TEXT("Create currency instance"), FUmbraItemInstance::Create(Owner, Gold, FGuid::NewGuid(), First));
	First.Quantity = 7;
	TestTrue(TEXT("Currency stack valid"), First.IsValid());
	TestTrue(TEXT("First pickup"), Bag->AddInstance(First) == EUmbraInventoryResult::Success);
	FUmbraItemInstance::Create(Owner, Gold, FGuid::NewGuid(), Second); Second.Quantity = 8;
	TestTrue(TEXT("Full bag merges existing gold"), Bag->AddInstance(Second) == EUmbraInventoryResult::Success);
	TestEqual(TEXT("One slot contains exact sum"), Bag->GetSnapshot().Items[0].Instance.Quantity, 15);
	TestTrue(TEXT("Same drop cannot credit twice"), Bag->AddInstance(Second) == EUmbraInventoryResult::DuplicateInstance);
	FUmbraItemInstance::Create(Owner, Gold, FGuid::NewGuid(), Other); Other.Quantity = MAX_int32;
	TestTrue(TEXT("Overflow rejects atomically"), Bag->AddInstance(Other) == EUmbraInventoryResult::Full);
	TestEqual(TEXT("Failed transfer preserves bag"), Bag->GetSnapshot().Items[0].Instance.Quantity, 15);
	Other.Quantity = 0;
	TestTrue(TEXT("Zero count rejected"), Bag->AddInstance(Other) == EUmbraInventoryResult::InvalidItem);
	World->DestroyWorld(false);
	return true;
}
#endif
