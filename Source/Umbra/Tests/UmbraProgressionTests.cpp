#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_TEST
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraProgressionTest, "Umbra.Progression.RewardsAndCaps",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraProgressionTest::RunTest(const FString&)
{
	auto* World = UWorld::CreateWorld(EWorldType::Game, false);
	auto* PS = World->SpawnActor<AUmbraPlayerState>();
	auto* P = PS->GetProgressionComponent();
	TestFalse(TEXT("Reject negative experience"), P->GrantExperience(-1));
	TestTrue(TEXT("Exact threshold accepted"), P->GrantExperience(100));
	TestEqual(TEXT("Level two"), P->Level, 2);
	TestEqual(TEXT("Exact remainder"), P->Experience, 0);
	P->GrantExperience(400);
	TestEqual(TEXT("Multiple levels"), P->Level, 4);
	TestEqual(TEXT("Carry remainder"), P->Experience, 50);
	TestEqual(TEXT("Equipment uses progression level"), PS->GetEquipmentComponent()->CharacterLevel, 4);
	P->MaxLevel = 5;
	P->GrantExperience(MAX_int32);
	TestEqual(TEXT("Cap"), P->Level, 5);
	TestEqual(TEXT("No banked cap experience"), P->Experience, 0);
	TestFalse(TEXT("Cap rejects more experience"), P->GrantExperience(1));
	World->DestroyWorld(false);
	return true;
}
#endif
