#pragma once

#include "CoreMinimal.h"
#include "AbilitySystem/Damage/UmbraPhysicalDamage.h"
#include "Skills/UmbraSkillDamage.h"
#include "AbilitySystem/Damage/UmbraDamageBonusComponent.h"

/** Classification is independent of the GameplayAbility that delivers the hit. */
enum class EUmbraDamageSource : uint8
{
	BasicAttack,
	Skill,
	/** Only for old callers whose false bPrimaryAttack did not identify a skill. */
	LegacyUnspecified,
	/** Secondary fixed-base elemental reaction; never another direct hit. */
	Reaction
};

/** Server submission data. Config selects legacy or typed rules; one request remains one hit. */
struct UMBRA_API FUmbraDamageRequest
{
	explicit FUmbraDamageRequest(EUmbraDamageSource InSource) : Source(InSource) {}

	EUmbraDamageSource Source;
    EUmbraReactionPhase ReactionPhase=EUmbraReactionPhase::DirectHit;
    bool bHasReactionOrigin=false;
    FVector ReactionOrigin=FVector::ZeroVector;
    FVector ReactionFacing=FVector::ZeroVector;
	EUmbraDamageAudioPhase AudioPhase = EUmbraDamageAudioPhase::DirectHit;
	/** Explicit physical delivery overrides equipment-derived basic attack feedback. */
	bool bOverrideDamageAudio = false;
    /** Area presentation owns the impact cue; victim hurt/death feedback remains enabled. */
    bool bSuppressImpactAudio = false;
	FUmbraDamageAudioDescriptor DamageAudioOverride;
	/** Cosmetic identity carried with this damage spec; never read for damage arithmetic. */
	const class UUmbraSweepDefinition* SkillDefinition = nullptr;
	TSubclassOf<UGameplayEffect> EffectClass;
	FUmbraPhysicalDamageConfig Config;
	FUmbraSkillDamageSnapshot SkillDamage;
	/** Existing lava DOT is deliberately independent of the cast's direct-hit formula. */
	bool bIndependentPeriodicDamage = false;
	/** Fixed-base enchantment tick: no new on-hit status, enchantment or source panel dependency. */
	bool bEnchantmentPeriodicDamage = false;
    /** Presentation classification for damage owned by a burning/poison status. */
    bool bStatusPeriodicDamage = false;
	/** Reflected hits cannot dodge/block, trigger lucky-hit or recurse into thorns. */
	bool bReflectedDamage = false;
	float Level = 1.f;
	/** Existing player-primary measurement marker; enemy basic attacks must not start counting. */
	bool bRecordPrimaryAttackDamage = false;
    /** Opt-in delayed deliveries freeze offensive state; target defenses remain live. */
    bool bOffenseCaptured = false;
    bool bCapturedFocus = false;
    FUmbraSkillDamageSnapshot CapturedFocusPayload;
    const class UUmbraSweepDefinition* CapturedFocusDefinition = nullptr;
    float CapturedAD = 0.f, CapturedAP = 0.f, CapturedCriticalChance = 0.f, CapturedCriticalMultiplier = 1.f;
    float CapturedLuckyChance = 0.f;
    int32 CapturedLevel = 1;
    FGameplayTagContainer CapturedSourceTags;
    TArray<UmbraDamageBonuses::FCapturedBonus> CapturedBonuses;
};

namespace UmbraDamage
{
    /** Synchronous settlement only; resolves the triggering cast without rereading equipment. */
    UMBRA_API bool BuildReaction(const FGameplayEffectSpec& Trigger, EUmbraWeaponDamageType Element, float Multiplier, FUmbraDamageRequest& Out);
    UMBRA_API bool CaptureOffense(UAbilitySystemComponent* Source, FUmbraDamageRequest& Request);
	/** True means a valid hit was processed (possibly evaded), not that damage landed.
	 * Callers retain hit deduplication. Each call creates and submits exactly one execution spec.
	 */
	UMBRA_API bool Apply(UAbilitySystemComponent* Source, UAbilitySystemComponent* Target,
		const FUmbraDamageRequest& Request);
}
