#include "Loot/UmbraGoldPickup.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Player/UmbraPlayerState.h"
#include "UmbraPlayerController.h"
#include "Items/UmbraItemDefinition.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Engine/World.h"
#include "Net/UnrealNetwork.h"
#include "GameFramework/GameStateBase.h"
#include "Audio/UmbraAudioSubsystem.h"

AUmbraGoldPickup::AUmbraGoldPickup()
{
	bReplicates = true;
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.1f;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("CoinMesh"));
	Mesh->SetupAttachment(GetRootComponent());
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCanEverAffectNavigation(false);
}

void AUmbraGoldPickup::BeginPlay()
{
	Super::BeginPlay();
	if (auto* Definition = CurrencyDefinition.LoadSynchronous())
	{
		Mesh->SetStaticMesh(Definition->WorldDropMesh.LoadSynchronous());
		Mesh->SetRelativeScale3D(Definition->WorldDropScale);
		Mesh->SetRelativeLocation(Definition->WorldDropOffset);
		Mesh->SetRelativeRotation(Definition->WorldDropRotation);
		if (HasAuthority() && Amount > 0 && Definition->ItemCategory == EUmbraItemCategory::Currency
			&& FUmbraItemInstance::Create(this, Definition, FGuid::NewGuid(), CurrencyInstance))
			CurrencyInstance.Quantity = Amount;
	}
	RestOffset = Mesh->GetRelativeLocation();
	RestRotation = Mesh->GetRelativeRotation();
	if (HasAuthority()) SpawnServerTime = GetWorld()->GetTimeSeconds();
	if (const auto* GS = GetWorld()->GetGameState()) Age = FMath::Max(0.f, GS->GetServerWorldTimeSeconds() - SpawnServerTime);
	// A newly relevant, already settled pile must not replay its landing cue.
	bLandingPlayed = Age >= FMath::Clamp(DropDuration, 0.1f, 2.f) * 0.75f;
	SetActorTickInterval(GetNetMode() == NM_DedicatedServer ? 0.1f : 0.f);
	SetActorTickEnabled(true);
}

void AUmbraGoldPickup::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	// Tick interval changes between animation and idle; use the world clock rather
	// than accumulated tick deltas so collection always waits the configured time.
	const auto* GS = GetWorld()->GetGameState();
	const double Now = !HasAuthority() && GS ? GS->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
	Age = FMath::Max(0.f, static_cast<float>(Now - SpawnServerTime));
	const float Duration = FMath::IsFinite(DropDuration) ? FMath::Clamp(DropDuration, 0.1f, 2.f) : 0.55f;
	if (GetNetMode() != NM_DedicatedServer)
	{
		const float T = FMath::Clamp(Age / Duration, 0.f, 1.f);
		const float Height = FMath::IsFinite(DropHeight) ? FMath::Clamp(DropHeight, 0.f, 300.f) : 90.f;
		const float Phase = T < 0.75f ? T / 0.75f : (T - 0.75f) / 0.25f;
		const float Lift = 4.f * Phase * (1.f - Phase) * Height * (T < 0.75f ? 1.f : 0.12f);
		Mesh->SetRelativeLocation(RestOffset + FVector(0, 0, Lift));
		Mesh->SetRelativeRotation(RestRotation + FRotator(0, 90.f * (1.f - T), 0));
		if (!bLandingPlayed && T >= 0.75f)
		{
			bLandingPlayed = true;
			if (auto* Audio = GetWorld()->GetSubsystem<UUmbraAudioSubsystem>())
				Audio->Play(this, EUmbraAudioEvent::GoldLand, FUmbraAudioContext(), GetActorLocation());
		}
		if (T >= 1.f)
		{
			SetActorTickInterval(0.1f);
			if (!HasAuthority()) SetActorTickEnabled(false);
		}
	}
	if (!HasAuthority() || bCollecting || Age < FMath::Max(0.6f, Duration) || Amount <= 0) return;
	AUmbraPlayerState* RemoteRecipient = nullptr;
	int32 PlayerCount = 0;
	const float Delay = FMath::IsFinite(AutoCollectDelay) ? FMath::Max(0.6f, AutoCollectDelay) : 5.f;
	for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		auto* PC = It->Get();
		if (PC) ++PlayerCount;
		APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		auto* PS = PC ? PC->GetPlayerState<AUmbraPlayerState>() : nullptr;
		if (!Pawn || !PS || !PS->GetAttributeSet() || PS->GetAttributeSet()->GetHealth() <= 0.f) continue;
		if (PS == AutoCollectRecipient.Get() || !AutoCollectRecipient.IsValid()) RemoteRecipient = PS;
		const float Radius = FMath::IsFinite(PickupRadius) ? FMath::Clamp(PickupRadius, 25.f, 500.f) : 180.f;
		if (FVector::DistSquared(Pawn->GetActorLocation(), GetActorLocation()) > FMath::Square(Radius)) continue;
		FCollisionQueryParams Query(SCENE_QUERY_STAT(UmbraGoldPickup), false, this);
		Query.AddIgnoredActor(Pawn);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, GetActorLocation(), Pawn->GetActorLocation(), ECC_Visibility, Query)) continue;
		if (TryCollect(PS)) return;
	}
	// Remote collection intentionally ignores distance/occlusion. Unattributed drops only
	// fall back in single-player; never hand an unattributed multiplayer reward to a random player.
	if (Age >= Delay && RemoteRecipient && (AutoCollectRecipient.IsValid() || PlayerCount == 1))
		TryCollect(RemoteRecipient);
}

bool AUmbraGoldPickup::TryCollect(AUmbraPlayerState* PS)
{
	if (!HasAuthority() || bCollecting || !IsValid(PS) || !CurrencyInstance.IsValid()) return false;
	bCollecting = true;
	if (PS->AcceptLootInstance(CurrencyInstance) != EUmbraInventoryResult::Success)
	{
		bCollecting = false;
		return false;
	}
	if (auto* PC = Cast<AUmbraPlayerController>(PS->GetOwner())) PC->ClientGoldPickup();
	Destroy();
	return true;
}

void AUmbraGoldPickup::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AUmbraGoldPickup, Amount);
	DOREPLIFETIME(AUmbraGoldPickup, SpawnServerTime);
}

