#include "Characters/UmbraEnemyCharacter.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "Loot/UmbraGoldPickup.h"
#include "Engine/World.h"
#include "Engine/CurveTable.h"

void AUmbraEnemyCharacter::GrantDeathRewards()
{
	if (!HasAuthority()) return;
	auto* PS = Cast<AUmbraPlayerState>(RewardSource.Get());
	if (!PS)
		if (auto* Pawn = Cast<APawn>(RewardSource.Get())) PS = Pawn->GetPlayerState<AUmbraPlayerState>();
	const auto* Curve = EnemyGrowth ? EnemyGrowth->FindCurve(TEXT("Experience"), TEXT("Enemy reward")) : nullptr;
	const int32 Reward = Curve ? FMath::Max(0, FMath::RoundToInt(Curve->Eval(FMath::Clamp(LootItemLevel, 1, 30)) * ExperienceMultiplier)) : ExperienceReward;
	if (PS) PS->GetProgressionComponent()->GrantExperience(Reward);
	RewardSource.Reset();
	const int32 Minimum = FMath::Clamp(GoldMin, 0, 1000000);
	const int32 Maximum = FMath::Clamp(GoldMax, Minimum, 1000000);
	const int32 Amount = FMath::RandRange(Minimum, Maximum);
	if (Amount <= 0) return;
	FCollisionQueryParams Query(SCENE_QUERY_STAT(UmbraGoldGround), false, this);
	FHitResult Ground;
	// Keep the small coin visible beside the corpse, instead of beneath its death pose.
	const float Angle = FMath::FRandRange(0.f, 2.f * PI);
	const FVector Origin = GetActorLocation() + FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0.f) * 110.f;
	if (!GetWorld()->LineTraceSingleByObjectType(Ground, Origin, Origin - FVector(0,0,1000), FCollisionObjectQueryParams(ECC_WorldStatic), Query)) return;
	// Align the pile's base to the supporting plane so its lower coins do not sink into slopes.
	const FQuat SurfaceRotation = FRotationMatrix::MakeFromZ(Ground.ImpactNormal).ToQuat();
	const FTransform Transform(SurfaceRotation * FQuat(FVector::UpVector, FMath::FRandRange(0.f,2.f*PI)), Ground.ImpactPoint + Ground.ImpactNormal * 0.5f);
	auto* Coin = GetWorld()->SpawnActorDeferred<AUmbraGoldPickup>(GoldPickupClass ? GoldPickupClass.Get() : AUmbraGoldPickup::StaticClass(), Transform, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (Coin) { Coin->Amount = Amount; Coin->AutoCollectRecipient = PS; Coin->FinishSpawning(Transform); }
}

