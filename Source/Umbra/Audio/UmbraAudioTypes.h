#pragma once

#include "CoreMinimal.h"
#include "Items/UmbraItemDefinition.h"
#include "Engine/EngineTypes.h"
#include "Audio/UmbraDamageAudioDescriptor.h"
#include "UmbraAudioTypes.generated.h"

struct FUmbraItemInstance;

UENUM(BlueprintType)
enum class EUmbraAudioEvent : uint8
{
	UIHover, UIClick, PageChanged, MenuOpen, MenuClose, EquipmentSelected, InventorySelected,
	TooltipShown, OperationFailed, EquipSuccess, UnequipSuccess, EquipFailed, InventoryTransfer,
	LootSpawn, LootLand,
	/** Persistent spatial loop owned by the world item; not a one-shot rarity announcement. */
	LootRarity, PickupSuccess, PickupFailed,
	AttackSwing, Hit, Critical, Hurt, Kill, Death, SkillCast, SkillHit, Block, Dodge,
	AttackVoice, Footstep, Clothing, Ambience,
	/** Attacker voice after a confirmed critical damage result; keep existing enum values stable. */
	CriticalVoice, DamageImpact, GoldPickup, LevelUp, GoldLand, CharacterSwitch,
    /** One center cue per committed reaction, independent of victim count. */
    PoisonFireExplosion
};

UENUM(BlueprintType)
enum class EUmbraAudioCategory : uint8 { UI, Combat, Character, Equipment, Loot, Ambience };

USTRUCT(BlueprintType)
struct UMBRA_API FUmbraAudioContext
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EUmbraDamageAudioForm DamageForm = EUmbraDamageAudioForm::None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EUmbraDamageAudioStyle DamageStyle = EUmbraDamageAudioStyle::Any;
	UPROPERTY(BlueprintReadWrite) EUmbraDamageAudioPhase DamagePhase = EUmbraDamageAudioPhase::DirectHit;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EUmbraWeaponType Weapon = EUmbraWeaponType::Unknown;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bHasRarity = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) EUmbraItemRarity Rarity = EUmbraItemRarity::Common;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TEnumAsByte<EPhysicalSurface> Surface = SurfaceType_Default;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName CharacterType;
	/** Damage source identity, independent of victim character or equipped weapon. None is the fallback. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FName SkillId;
	/** Authoritative cosmetic pitch, carried with the settled damage event. */
	UPROPERTY(BlueprintReadWrite) float PitchMultiplier = 1.f;
	static FUmbraAudioContext FromItem(const UUmbraItemDefinition* Item);
	static FUmbraAudioContext FromInstance(const FUmbraItemInstance& Instance);
};

/** Per-attacker feedback; simultaneous area hits count as one pitch step. */
struct FUmbraCriticalPitchState
{
	double LastTime = -100.;
	float Pitch = 1.f;
	double LastCueTime = -100.;
	bool ConsumeCue(double Time)
	{
		// Do not slide the window on suppressed targets, or reset it on normal AOE victims.
		if (Time >= LastCueTime && Time - LastCueTime <= 0.01) return false;
		LastCueTime = Time;
		return true;
	}
	float Advance(bool bCritical, double Time, float Window, float Step, float Cap)
	{
		if (!bCritical) { LastTime = -100.; Pitch = 1.f; return Pitch; }
		if (Time - LastTime > Window || Time < LastTime) Pitch = 1.f;
		else if (Time - LastTime > 0.01) Pitch = FMath::Min(Pitch + Step, Cap);
		LastTime = Time;
		return Pitch;
	}
};
