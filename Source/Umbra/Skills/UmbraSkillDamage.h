#pragma once
#include "CoreMinimal.h"
#include "ScalableFloat.h"
#include "GameplayTagContainer.h"
#include "AbilitySystem/Damage/UmbraTypedDamage.h"
#include "Audio/UmbraDamageAudioDescriptor.h"
#include "Characters/UmbraDefenseTypes.h"
#include "Characters/UmbraEnemyReactionTypes.h"
#include "Skills/UmbraSkillBranches.h"
#include "AbilitySystem/Damage/UmbraDamageBonusComponent.h"
#include "UmbraSkillDamage.generated.h"

class UUmbraSweepDefinition;
class UAbilitySystemComponent;
class UNiagaraSystem;
struct FUmbraSchoolResult;

UENUM(BlueprintType)
enum class EUmbraEnchantmentDelivery : uint8 { Direct, Periodic };

/** Per target and hit. Periodic enchantment quantities describe the entire new DOT, not each tick. */
USTRUCT(BlueprintType)
struct FUmbraSkillDamageFormula
{
	GENERATED_BODY()
	/** Negative defaults intentionally require authored tuning before opt-in. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FScalableFloat Minimum = FScalableFloat(-1.f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FScalableFloat Maximum = FScalableFloat(-1.f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FScalableFloat PowerCoefficient = FScalableFloat(0.f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UNiagaraSystem> HitEffect;
	/** Used by enchantments only; the physical skill body remains direct. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EUmbraEnchantmentDelivery Delivery = EUmbraEnchantmentDelivery::Direct;
	/** Authored delivery sound for periodic settlement; independent of the skill body's impact. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FUmbraDamageAudioDescriptor PeriodicAudio;
	/** Seconds; zero means unauthored and rejects a periodic cast. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, meta = (EditCondition = "Delivery == EUmbraEnchantmentDelivery::Periodic")) FScalableFloat Duration = FScalableFloat(0.f);
	UPROPERTY(EditAnywhere, BlueprintReadOnly, meta = (EditCondition = "Delivery == EUmbraEnchantmentDelivery::Periodic")) FScalableFloat Interval = FScalableFloat(0.f);
};

USTRUCT()
struct FUmbraResolvedSkillDamage
{
	GENERATED_BODY()
	UPROPERTY() float Minimum = 0.f;
	UPROPERTY() float Maximum = 0.f;
	UPROPERTY() float Coefficient = 0.f;
	/** Converted AD retained by a direct elemental component. */
	UPROPERTY() float AdditionalAD = 0.f;
};

/** Value snapshot owned by each cast and copied into delayed hit actors. No equipment re-read. */
USTRUCT(BlueprintType)
struct FUmbraSkillDamageSnapshot
{
	GENERATED_BODY()
    // Authority-only cast payload, copied by value into delayed skill actors.
    // Not an asset default or replicated visual property.
    bool bReactionOffenseCaptured = false;
    float ReactionAP = 0.f;
    int32 ReactionAttackerLevel = 1;
    FGameplayTagContainer ReactionSourceTags;
    TArray<UmbraDamageBonuses::FCapturedBonus> ReactionBonuses;
    UPROPERTY(BlueprintReadOnly) FUmbraSkillBranchSnapshot Branches;
    void ScaleSource(float Multiplier);
    UPROPERTY() bool bControlCaptured=false;
    UPROPERTY() FGuid ControlCastId;
    UPROPERTY() FUmbraHitReactionConfig Reaction;
    UPROPERTY() TMap<EUmbraReactionPhase,FUmbraHitReactionConfig> ReactionPhases;
	UPROPERTY() bool bDefenseCaptured = false;
	UPROPERTY() FUmbraDefenseHitConfig DefenseHit;
	UPROPERTY(BlueprintReadOnly) bool bAudioCaptured = false;
	UPROPERTY(BlueprintReadOnly) FUmbraDamageAudioDescriptor Audio;
	UPROPERTY() TMap<EUmbraDamageAudioPhase, FUmbraDamageAudioDescriptor> AudioPhases;
	UPROPERTY(BlueprintReadOnly) bool bEnabled = false;
	UPROPERTY(BlueprintReadOnly) bool bHasEnchantment = false;
	UPROPERTY(BlueprintReadOnly) EUmbraWeaponDamageType PhysicalType = EUmbraWeaponDamageType::Slashing;
	UPROPERTY(BlueprintReadOnly) EUmbraWeaponDamageType Element = EUmbraWeaponDamageType::Fire;
	UPROPERTY(BlueprintReadOnly) float Level = 1.f;
	UPROPERTY() FUmbraResolvedSkillDamage Physical;
	UPROPERTY() FUmbraResolvedSkillDamage Enchantment;
	UPROPERTY() TObjectPtr<UNiagaraSystem> EnchantmentHitEffect;
	UPROPERTY(BlueprintReadOnly) EUmbraEnchantmentDelivery EnchantmentDelivery = EUmbraEnchantmentDelivery::Direct;
	UPROPERTY() float StatusDamageBase = 0.f;
	UPROPERTY() float PeriodicDuration = 0.f;
	UPROPERTY() float PeriodicInterval = 0.f;
	UPROPERTY() FUmbraDamageAudioDescriptor PeriodicAudio;
	bool Sample(FUmbraTypedDamageConfig& Out, FRandomStream* Random = nullptr) const;
	bool SamplePeriodic(float AP, float& Total, FRandomStream* Random = nullptr) const;
};

namespace UmbraSkillDamage
{
    /** Equipment school wins; StoneRecovery defaults to Fire without an equipment school. */
    FUmbraSchoolResult ResolveSchool(const UUmbraSweepDefinition* Definition, const FUmbraSchoolResult& EquipmentSchool);
    FUmbraAttackDamageChannel ResolveLava(const UUmbraSweepDefinition* Definition, float Level, float Seconds);
	bool Capture(const UUmbraSweepDefinition* Definition, UAbilitySystemComponent* Source,
		FGameplayTag Input, float Level, FUmbraSkillDamageSnapshot& Out);
}
