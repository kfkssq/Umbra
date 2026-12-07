#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Loot/UmbraWorldItem.h"
#include "Loot/UmbraWorldItemVisualComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Player/UmbraPlayerState.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "UmbraPlayerController.h"
#include "Tests/UmbraLootTestTypes.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "GameFramework/CharacterMovementComponent.h"



IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraLootVisualCompatibilityTest, "Umbra.Loot.VisualMeshCompatibility",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraLootVisualCompatibilityTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	auto* Owner = World->SpawnActor<AActor>();
	auto* Visual = NewObject<UUmbraWorldItemVisualComponent>(Owner);
	auto* Static = NewObject<UStaticMeshComponent>(Owner);
	auto* Skeletal = NewObject<USkeletalMeshComponent>(Owner);
	Static->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
	Skeletal->SetSkeletalMesh(LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Asset/Equipments/Head/head_01.head_01")));
	TestNotNull(TEXT("Skeletal source"), Skeletal->GetSkeletalMeshAsset());
	const FTransform Rest(FRotator(0, 30, 0), FVector(1, 2, 3), FVector(0.5));
	const FGuid Id = FGuid::NewGuid();
	Visual->InitializeVisual(Static, Id, Rest, FLinearColor::White, -1, true);
	Visual->SetHighlighted(true);
	TestTrue(TEXT("Static outline preserved"), Static->bRenderCustomDepth);
	Visual->InitializeVisual(Skeletal, Id, Rest, FLinearColor::White, -1, true);
	Visual->SetHighlighted(true);
	TestFalse(TEXT("Old static outline cleared"), Static->bRenderCustomDepth);
	TestTrue(TEXT("Skeletal outline"), Skeletal->bRenderCustomDepth);
	TestEqual(TEXT("Shared stencil"), Skeletal->CustomDepthStencilValue, 2);
	TestTrue(TEXT("Reference transform"), Skeletal->GetRelativeTransform().Equals(Rest));
	Visual->ClearVisual();
	TestFalse(TEXT("Skeletal cleanup"), Skeletal->bRenderCustomDepth);
	TestFalse(TEXT("No idle animation tick"), Visual->IsComponentTickEnabled());
	World->DestroyWorld(false);
	return true;
}
#endif
