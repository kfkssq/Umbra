#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "GameplayTagContainer.h"
#include "AbilitySystem/Damage/UmbraPhysicalDamage.h"
#include "Equipment/UmbraEquipmentSlot.h"
#include "Skills/UmbraSkillDamage.h"
#include "Audio/UmbraEnchantmentAudio.h"
#include "UmbraSweepDefinition.generated.h"

class UAnimMontage;
class UParticleSystem;
class UNiagaraSystem;
class USoundBase;
class UGameplayEffect;
class UTexture2D;

class UAbilitySystemComponent;
class UUmbraSweepDefinition;

namespace UmbraSkills
{
    /** Shared authoritative cost used by GAS checks/payment and UI. */
    UMBRA_API float ReadResourceCost(const UUmbraSweepDefinition* Definition, const UAbilitySystemComponent* ASC);
    /** Prototype switch; authored cooldown values are preserved. */
    UMBRA_API bool AreCooldownsEnabled();
}

UENUM(BlueprintType)
enum class EUmbraSkillExecution : uint8
{
    Sector,
    SwordStorm,
    LeapSlam,
    Guard,
    StoneRecovery,
    Projectile,
    BattleFocus,
    LinearWave,
    HealingPotion,
    BlinkDash,
    RapidFire,
    PenetratingShot,
    ArrowRain
};

/** Complete flight prefab selected from the existing cast school. Missing classes use legacy art. */
USTRUCT(BlueprintType)
struct FUmbraProjectileSchoolVisual
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TSubclassOf<AActor> VisualClass;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FRotator Rotation = FRotator::ZeroRotator;
    /** Full width in cm at source scale 1; runtime fits uniformly to the existing collision strip. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="1", Units="cm")) float ReferenceWidth = 270.f;
};

/** Arrow cosmetics only; scales never change the authoritative swept collision. */
USTRUCT(BlueprintType)
struct FUmbraArrowVisual
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UNiagaraSystem> Flight;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UNiagaraSystem> Impact;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FRotator Rotation = FRotator::ZeroRotator;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector Scale = FVector::OneVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector ImpactScale = FVector::OneVector;
    /** Source-system user parameters, applied before activation; cosmetic only. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<FName, float> FlightFloatParameters;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<FName, float> ImpactFloatParameters;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<FName, FLinearColor> FlightColorParameters;
    /** Independent world-space path; length is capped in cm, lifetime in seconds. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UMaterialInterface> TrailMaterial;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UStaticMesh> TrailMesh;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor TrailColor = FLinearColor::White;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", Units="cm")) float TrailLength = 300.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0.01", Units="s")) float TrailSeconds = .18f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0.1", Units="cm")) float TrailWidth = 8.f;
    /** Use when the source effect already contains a visible arrow/crystal mesh. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bReplaceArrowMesh = false;
};

/** Per-school orbit cosmetics. No combat parameters; absent entries remain unenchanted. */
USTRUCT(BlueprintType)
struct FUmbraOrbitSchoolVisual
{
    GENERATED_BODY()
    /** Optional complete source-map prefab. Takes precedence over legacy Aura/Overlay/tuning. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TSubclassOf<AActor> SourceVisual;
    /** Source model axes relative to the unrotated orbit frame, independent of OrbitSwordRotation. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FRotator SourceRotation = FRotator(-90.f,0.f,0.f);
    /** Seconds reserved for the source trail's particles after stopping emission. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0.1", Units="s")) float SourceTrailCleanupDelay = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UNiagaraSystem> Trail;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UNiagaraSystem> Aura;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UMaterialInterface> Overlay;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UMaterialInterface> TrailMaterial;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor Color = FLinearColor::White;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float GlowIntensity = 2.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float AuraIntensity = 3.f;
};

/** Complete source art fitted to the held weapon, independent of orbit motion. */
USTRUCT(BlueprintType)
struct FUmbraFocusSchoolVisual
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TSubclassOf<AActor> SourceVisual;
    /** Whole-prefab placement in FocusSwordBone space; source component settings remain intact. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FTransform SourceTransform;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UNiagaraSystem> Trail;
};

/** Immutable authoring data. Two skill specs may execute the same ability class with different definitions. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraSweepDefinition : public UDataAsset
{
    GENERATED_BODY()
public:
    /** Explicit opt-in; only Greystone wave/orbit assets are authored with branches. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Branches") bool bEnableBranches = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Branches") FUmbraSkillBranchTuning BranchTuning;
    bool IsBowSkill() const { return Execution == EUmbraSkillExecution::RapidFire || Execution == EUmbraSkillExecution::PenetratingShot || Execution == EUmbraSkillExecution::ArrowRain; }
    bool IsCoreBowSkill() const { return Execution == EUmbraSkillExecution::RapidFire || Execution == EUmbraSkillExecution::PenetratingShot; }
    /** World-space peak deviation; authority sweeps the same bowed path rendered by the arrow. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow", meta=(ClampMin="0",ClampMax="40",Units="cm")) float ArrowArcHeight = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow", meta=(ClampMin="0",ClampMax="40",Units="cm")) float ArrowLateralSpread = 0.f;
    /** Per-arrow damage/cost; animation repetition and release cadence must be authored together. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow", meta=(ClampMin="1",ClampMax="8")) int32 ArrowCount = 3;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow", meta=(ClampMin="0.1",Units="s")) float ArrowInterval = .5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow", meta=(ClampMin="0.05",Units="s")) float RainDelay = .5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow") FRotator ArrowMeshRotation = FRotator::ZeroRotator;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Dash", meta=(ClampMin="30",ClampMax="1500",Units="cm")) float DashDistance=500.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Dash", meta=(ClampMin="0.08",ClampMax="1",Units="s")) float DashDuration=.32f;
    /** Normalized elapsed time -> normalized traveled distance; asset must rise from 0 to 1. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Dash") TObjectPtr<class UCurveFloat> DashProgressCurve;
    /** Per-school weapon sustain; explicit rows only, legacy fire audio remains the fallback. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Audio|Enchantment") TMap<EUmbraWeaponDamageType, FUmbraEnchantmentAudio> EnchantmentAudio;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Defense") FUmbraDefenseHitConfig DefenseHit;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Behavior|Hit Control") FUmbraHitReactionConfig HitReaction;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Behavior|Hit Control") TMap<EUmbraReactionPhase,FUmbraHitReactionConfig> HitReactionPhases;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio|Damage") FUmbraDamageAudioDescriptor DamageAudio;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio|Damage") TMap<EUmbraDamageAudioPhase, FUmbraDamageAudioDescriptor> DamageAudioPhases;
public:
    /** Seconds of status after a settled hit; 0 disables. No additional DOT damage. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Status", meta=(ClampMin="0", Units="s")) float BurningDuration = 0.f;
    /** Sector remains the default for previously authored sweep assets. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) EUmbraSkillExecution Execution = EUmbraSkillExecution::Sector;
    /** Opt-in only: existing skills retain immediate casting. Range uses LeapDistance, impact uses Radius. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting") bool bTargetedLeap = false;
    /** Isolated directional prototypes; existing definitions default to immediate casting. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting") bool bTargetedDirection = false;
    /** Preserve ground movement while casting; the attack state still blocks other attacks. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Animation") bool bCastWhileMoving = false;
    /** Opt-in authored Prepare/Draw/Release/Recover/Hold/Lower sections; seconds, before speed scaling. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline") bool bUseBowPhaseTimeline = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowPrepareSeconds = .22f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowDrawSeconds = .093333f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowReleaseSeconds = .038667f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowRecoverSeconds = .108f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowMinDrawSeconds = .12f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowMinReleaseSeconds = .06f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowMinRecoverSeconds = .02f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Bow Timeline", meta=(ClampMin="0.01")) float BowHoldSeconds = .25f;
    /** Multiplies GAS MoveSpeed only for the active mobile cast; 1 preserves normal speed. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Animation", meta=(EditCondition="bCastWhileMoving", ClampMin="0.1", ClampMax="1")) float MobileCastMoveSpeedMultiplier = 1.f;
    /** Sample the cursor on key press and cast without a preview or pointer confirmation. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting", meta=(EditCondition="bTargetedDirection")) bool bQuickCast = false;
    /** Slot key toggles this directional projectile as the primary attack instead of casting it. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting") bool bTogglePrimaryAttackMode = false;
    /** Local trajectory preview for a quick-cast directional projectile; never captures input. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting") bool bShowProjectilePrediction = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting", meta=(Units="cm")) float TargetLineLength = 800.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting", meta=(Units="cm")) float TargetLineHalfWidth = 100.f;
    /** Forward depth of the transverse impact band after first enemy contact; walls still occlude each victim. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting", meta=(Units="cm",ClampMin="0")) float WaveImpactDepth = 120.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting", meta=(Units="cm/s")) float TargetWaveSpeed = 1000.f;
    /** Ground-crack footprint: circle Radius union forward rectangle, all dimensions in world cm. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|Impact") bool bLeapGroundCrack = false;
    /** Radial RockSmash centered on the same calibrated sword contact. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|Impact") bool bLeapRockSmash = false;
    bool UsesLeapContactFootprint() const { return bLeapGroundCrack || bLeapRockSmash; }
    // RockSmash local cm; preview and server use these same dimensions, scaled by EffectScale.X.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash", meta=(ClampMin="1")) float RockPitRadius = 150.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash", meta=(ClampMin="1")) float RockCrackHalfWidth = 25.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash", meta=(ClampMin="1")) float RockRingInnerRadius = 300.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash", meta=(ClampMin="0.001", Units="s")) float RockCrackDelay = .1f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash", meta=(ClampMin="0.001", Units="s")) float RockCrackDuration = 1.f;
    /** VFX phase accents, independent of enemy hit audio. Delay/duration follow the RockSmash presentation contract. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash|Audio") TObjectPtr<USoundBase> RockCrackSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash|Audio") TObjectPtr<USoundBase> RockBurstSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash", meta=(ClampMin="0", Units="cm/s")) float RockLaunchHorizontal = 650.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|RockSmash", meta=(ClampMin="0", Units="cm/s")) float RockLaunchVertical = 600.f;
    /** Phase 0 pit, 1 growing fissures, 2 outer annulus. Target actor centres, not capsule overlap. */
    bool ContainsRockPhase(const FVector& Center, const FVector& Facing, const FVector& Target, int32 Phase, float Progress=1.f) const;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|Impact", meta=(Units="cm")) float LeapCrackLength = 900.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|Impact", meta=(Units="cm")) float LeapCrackHalfWidth = 128.f;
    /** Calibrated sword contact relative to capsule landing, X forward/Y right. Shared by preview and impact. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|Impact", meta=(Units="cm")) FVector LeapContactOffset = FVector(206.f,32.f,0.f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap|Impact") TObjectPtr<class UMaterialInterface> LeapImpactIndicatorMaterial;
    FVector GetLeapImpactOrigin(const FVector& Landing, const FVector& Facing) const;
    float GetImpactQueryRadius() const;
    bool UsesTargeting() const { return bTargetedLeap || bTargetedDirection; }
    // World-aligned decal bounds must include a rotated rectangle's far corners.
    bool UsesLineTargeting() const { return Execution == EUmbraSkillExecution::LinearWave || Execution == EUmbraSkillExecution::Projectile; }
    float DirectionExtent() const { return UsesLineTargeting() ? FMath::Sqrt(FMath::Square(TargetLineLength) + FMath::Square(TargetLineHalfWidth)) : Radius; }
    /** Distance-dependent trajectory for targeted leaps. Legacy prototype curves remain unchanged when false. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting") bool bDistanceScaledLeap = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting", meta=(Units="cm")) float TargetLeapMinHeight = 240.f;
    FVector GetTargetLeapOffset(float Time, float Distance) const;
    class UCurveVector* MakeTargetLeapCurve(UObject* Outer, float Distance) const;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting", meta=(Units="cm")) float TargetMaxHeightDifference = 150.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting") TObjectPtr<class UMaterialInterface> TargetIndicatorMaterial;
    /** Shared by trajectory preview sweeps and the actual root-motion move. Z is height in cm, time is 0..1. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Targeting") TObjectPtr<class UCurveVector> TargetLeapCurve;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") bool bSkyRecovery = false;
    /** Select a ground destination after ascent; no distance or relative elevation limit. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") bool bRecoveryAimAfterAscent = false;
    /** Montage seconds: finish pointing before disappearing. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") float RecoveryVanishTime = 1.55f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") float RecoveryHiddenDuration = .7f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky", meta=(Units="cm")) float RecoverySkyHeight = 2500.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") float RecoveryFallDuration = .85f;
    /** Optional second roar segment, played only on actual impact; ResolveVoice supplies the descent segment. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") TObjectPtr<USoundBase> RecoveryLandingVoice;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava") bool bRecoveryLava = false;
    /** Local presentation component: audio follows its actual activation/finish, not a second timer. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio") FName RecoveryLavaAudioComponentName = TEXT("PS_Impact_ExplosionHeavy_LavaPuddle");
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio") TObjectPtr<USoundBase> RecoveryLavaLoopSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio") TObjectPtr<USoundBase> RecoveryEruptionSound;
    /** Multipliers applied in addition to SkillSoundVolume. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio",meta=(ClampMin="0")) float RecoveryLavaLoopVolume = .65f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio",meta=(ClampMin="0")) float RecoveryEruptionVolume = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio",meta=(ClampMin="0",Units="s")) float RecoveryLavaFadeOut = .35f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="cm")) float RecoveryPullRadius = 750.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="cm")) float RecoveryPullStopRadius = 150.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="cm/s")) float RecoveryPullSpeed = 250.f;
    /** Initial gravity acceleration; strengthens up to 2x near center, capped by RecoveryPullSpeed. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava") float RecoveryPullAcceleration = 450.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="s")) float RecoveryPullDuration = 1.f;
    /** Sky recovery ends attraction at the same authored ascent boundary as Strike and launch audio. */
    float GetRecoveryPullDuration() const { return bSkyRecovery ? RecoveryVanishTime/FMath::Max(.01f,PlayRate) : RecoveryPullDuration; }
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Pull|Presentation") TObjectPtr<class UMaterialInterface> RecoveryPullGroundMaterial;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Pull|Presentation",meta=(ClampMin="0.01",Units="s")) float RecoveryPullGroundFade=.2f;
    /** Starts relative to the pull field end; independent of the later vanish presentation. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio") TObjectPtr<USoundBase> RecoveryLaunchSound;
    /** Game seconds: interruption fade for descent/cancellation; natural playback fades over its entire second half. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio",meta=(ClampMin="0.01",ClampMax="2",Units="s")) float RecoveryLaunchFadeOutDuration = .45f;
    /** Seconds before pull completion to start the flyby; permits overlap with the wind field. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava|Audio",meta=(ClampMin="0",Units="s")) float RecoveryLaunchAudioLeadTime = 0.f;
    /** Independent approaching layer; its brightest continuation is triggered by actual landing. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky|Audio") TObjectPtr<USoundBase> RecoveryDescentWhoosh;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky|Audio") TObjectPtr<USoundBase> RecoveryDescentArrivalSound;
    // Serialized name retained for existing assets; landing now staggers instead of knocking down.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="s",DisplayName="Landing Stagger Duration")) float RecoveryKnockdownDuration = 1.6f;
    /** Ground area radius uses Radius, shared with targeting. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="s")) float RecoveryLavaDuration = 4.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="s")) float RecoveryBurnInterval = .5f;
    /** Fire damage per second, converted to tick damage through the existing typed GAS path. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava") float RecoveryBurnBaseDPS = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava") float RecoveryBurnAPCoefficient = .2f;
    /** Must match BP_Barbar_Skill_LavaImpactHeavy's delayed second Niagara activation. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="s")) float RecoveryEruptionDelay = 1.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava",meta=(Units="cm/s")) float RecoveryLaunchVertical = 850.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") TObjectPtr<UNiagaraSystem> RecoveryAscendNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") FVector RecoveryAscendScale = FVector(.4f,.4f,.8f);
    /** Optional BP_Teleport presentation: XYZ are Dissolve, vertex noise and color opacity. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") TObjectPtr<class UCurveVector> RecoveryTeleportCurves;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") TArray<TObjectPtr<class UMaterialInterface>> RecoveryTeleportMaterials;
    /** Montage seconds: keep the equipped skin until the ascent VFX covers the transition. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") float RecoveryMaterialStartTime = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") FLinearColor RecoveryTeleportColor = FLinearColor(15,0,0,1);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Sky") float RecoveryAscendStartTime = .8f;
    // Revision opt-in: non-fire casts keep physical animation and impact audio, without fire cosmetics.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="School") bool bSchoolGatedFire = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") bool bUseSchoolBuffGrowth = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") FScalableFloat GuardHealthFraction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") FScalableFloat GuardArmorHealthFraction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") FScalableFloat GuardElementResistance;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus") FScalableFloat FocusCriticalGrowth;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus") FScalableFloat FocusAttackSpeedGrowth;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus") FScalableFloat FocusEnchantmentAP;
    /** Per enchanted basic hit, resolved at buff activation. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus") FScalableFloat FocusEnchantmentBase;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FName SkillId;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FText DisplayName;
    /** Player-facing mechanics description; UI does not calculate combat damage. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation", meta=(MultiLine=true)) FText Description;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UTexture2D> Icon;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FGameplayTag CooldownTag;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimMontage> Montage;
    /** Authored montage seconds, divided by PlayRate for both presentation and the server strike. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(Units="s")) float StrikeTime = 0.4f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0.1", ClampMax="3")) float PlayRate = 1.f;
    /** Source montage seconds used for the preparation motion; zero disables separate windup. Projectile skills only. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Timing|Windup", meta=(ClampMin="0", Units="s")) float WindupEndTime = 0.f;
    /** Real seconds spent playing 0..WindupEndTime. Remaining animation uses PlayRate. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Timing|Windup", meta=(ClampMin="0", ClampMax="3", Units="s")) float WindupDuration = 0.f;
    UFUNCTION(BlueprintPure, Category="Timing") float GetReleaseDelay() const;
    float GetInitialPlayRate() const;
    /** Opt-in projectile timing; GAS AttackSpeed is sampled once at activation. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Timing|Attack Speed") bool bScaleCastWithAttackSpeed = false;
    /** X: minimum first-entry preparation seconds. Y/Z retained for asset compatibility, unused by cadence. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Timing|Attack Speed", meta=(Units="s")) FVector CastPhaseMinimumSeconds = FVector(.16f, .06f, .12f);
    UFUNCTION(BlueprintPure, Category="Timing") FVector GetCastPhaseDurations(float AttackSpeed) const;
    bool IsMobilePrimarySkill() const { return IsCoreBowSkill() || (Execution == EUmbraSkillExecution::Projectile && bScaleCastWithAttackSpeed && bTogglePrimaryAttackMode && bCastWhileMoving); }
    /** Target actor centers, in centimeters; geometry is a horizontal sector with a vertical tolerance. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(Units="cm")) float Radius = 250.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(Units="deg")) float ArcDegrees = 120.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(Units="cm")) float HeightTolerance = 120.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float ResourceCost = 15.f;
    /** Fixed seconds for this prototype. AbilityHaste and AttackSpeed do not modify these timings. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(Units="s")) float CooldownSeconds = 4.f;
    /** Opt-in only: per-hit base/AD plus optional school/AP, evaluated at the granted ability level. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Damage|Level") bool bUseLevelDamage = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Damage|Level") FUmbraSkillDamageFormula BaseHitDamage;
    /** For finite multi-hit skills the authored curve describes a complete release. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Damage|Level", meta=(EditCondition="!bOrbitSword", EditConditionHides)) bool bBaseDamageIsCastTotal = false;
    /** Optional conversion; existing dedicated elemental formulas may leave this zero. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Damage|Level", meta=(ClampMin="0",ClampMax="1")) float EnchantmentConversionShare = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Damage|Level") FScalableFloat EnchantmentExtraAP;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava") bool bUseLavaTotalGrowth = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava") FScalableFloat LavaTotalBase;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery|Lava") FScalableFloat LavaTotalAPCoefficient;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") bool bUseGuardGrowth = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") FScalableFloat GuardBase;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") FScalableFloat GuardAPCoefficient;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") float GuardMaxHealthCoefficient = .08f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Damage|Level") TMap<EUmbraWeaponDamageType, FUmbraSkillDamageFormula> EnchantmentDamage;
    /** Whole burning/poison duration base, separate from direct damage. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Damage|Level") FScalableFloat StatusDamageBase;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FUmbraPhysicalDamageConfig Damage;
    /** Required only by the legacy damage model. Typed damage uses the existing native execution. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TSubclassOf<UGameplayEffect> DamageEffect;
    /** Cosmetic impact Blueprint, spawned once at the projected weapon contact point. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation") TSubclassOf<AActor> StrikeVisualClass;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation") FName StrikeGroundSocket;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation", meta=(Units="s")) float StrikeVisualLifetime = 8.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UParticleSystem> StrikeEffect;
    /** Choose one renderer per phase. Legacy Cascade assets remain supported. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Niagara") TObjectPtr<UNiagaraSystem> StrikeNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector EffectOffset = FVector(0, 0, 0);
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FRotator EffectRotation = FRotator::ZeroRotator;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FVector EffectScale = FVector::OneVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<USoundBase> StrikeSound;

    /** Storm pulses start at StrikeTime / PlayRate. Each pulse may hit each target once. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm", meta=(ClampMin="1", ClampMax="20")) int32 PulseCount = 6;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm", meta=(Units="s")) float PulseInterval = 0.5f;
    /** When enabled, damage follows the first montage segment cycle instead of PulseInterval. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm") bool bSyncStormToAnimation = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm", meta=(ClampMin="1", ClampMax="8")) int32 StormPulsesPerCycle = 1;
    float GetStormPulseInterval() const;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") bool bOrbitSword = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") TObjectPtr<UStaticMesh> OrbitSwordMesh;
    /** Complete source-map visual prefab; runtime does not overwrite its materials or Niagara parameters. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Source Visual") TSubclassOf<AActor> OrbitFireVisual;
    /** Source fire trail with orbit sampling bindings only; bypasses legacy color/material/lifetime tuning. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Source Visual") TObjectPtr<UNiagaraSystem> OrbitFireTrail;
    /** Allows all source smoke/fire particles to expire after emission stops (seconds). */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Source Visual", meta=(ClampMin="0.1", Units="s")) float OrbitFireTrailCleanupDelay = 3.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Source Visual") FRotator OrbitFireRotation = FRotator(-90.f,0.f,0.f);

    /** Seconds from sword spawn, independent of the summoning ability lifetime. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit", meta=(ClampMin="0.1", Units="s")) float OrbitDuration = 10.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") TObjectPtr<UParticleSystem> OrbitTrail;
    /** Niagara takes precedence over the legacy Cascade trail. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Schools") TMap<EUmbraWeaponDamageType, FUmbraOrbitSchoolVisual> OrbitSchoolVisuals;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") TObjectPtr<UNiagaraSystem> OrbitTrailNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") TObjectPtr<UNiagaraSystem> OrbitSwordNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") TObjectPtr<UMaterialInterface> OrbitSwordOverlay;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") TObjectPtr<UMaterialInterface> OrbitTrailMaterial;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") FLinearColor OrbitEnchantColor = FLinearColor(8.f,.04f,.015f,1.f);
    /** Overlay Color = this tint multiplied by GlowIntensity; original metal slots stay intact. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Tuning") FLinearColor OrbitSwordGlowColor = FLinearColor(1.f,.005f,.002f,1.f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Tuning", meta=(ClampMin="0")) float OrbitSwordGlowIntensity = 5.f;
    /** Multiplies the authored min/max flame sprite dimensions, without stretching the blade coverage. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Tuning", meta=(ClampMin="0.01")) float OrbitFlameSizeScale = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Tuning") FLinearColor OrbitTrailColor = FLinearColor(8.f,.04f,.015f,1.f);
    /** Absolute ribbon width in cm, independent of sword sockets and weapon scale. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Tuning", meta=(ClampMin="1", Units="cm")) float OrbitTrailWidth = 116.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit|Tuning", meta=(ClampMin="0.01", Units="s")) float OrbitTrailLifetime = .15f;
    /** Minimum cleanup delay; Niagara also waits OrbitTrailLifetime + 0.1 seconds after recall. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit", meta=(ClampMin="0.2", Units="s")) float OrbitTrailCleanupDelay = .3f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit", meta=(ClampMin="40", Units="cm")) float OrbitRadius = 180.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit", meta=(Units="cm")) float OrbitHeight = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit", meta=(ClampMin="0.2", Units="s")) float OrbitPeriod = 1.05f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit", meta=(ClampMin="5", Units="cm")) float OrbitHitRadius = 55.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") FVector OrbitSwordScale = FVector::OneVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm|Orbit") FRotator OrbitSwordRotation;
    /** Storm repeats until input release/interruption; PulseCount is ignored while channeling. Cost is still activation-only. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Storm") bool bChannelWhileHeld = false;
    /** Always-on neutral orbit, plus a separate school-colored shell. Both follow the shield pool lifetime. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") TObjectPtr<UNiagaraSystem> GuardOrbitNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") TObjectPtr<UNiagaraSystem> GuardShellNiagara;
    /** Original Cascade shell per cast school; takes priority over GuardShellNiagara. Uses GuardShellOffset/Scale without tint overrides. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") TMap<EUmbraWeaponDamageType, TObjectPtr<UParticleSystem>> GuardSchoolEffects;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") FVector GuardOrbitOffset = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") FVector GuardOrbitScale = FVector::OneVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") FVector GuardShellOffset = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") FVector GuardShellScale = FVector::OneVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard|Visual") FName GuardShellColorParameter = TEXT("User.Color");
    /** Guard duration starts when the skill commits, independent of montage play rate. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard", meta=(Units="s")) float GuardDuration = 5.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard", meta=(ClampMin="0.01", ClampMax="1")) float GuardShieldFraction = .3f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") float GuardArmor = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Guard") float GuardPhysicalResistance = 50.f;
    /** Leap starts at StrikeTime / PlayRate; impact requires a real CharacterMovement landing. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap", meta=(Units="cm")) float LeapDistance = 450.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap", meta=(Units="cm")) float LeapHeight = 160.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Leap", meta=(Units="s")) float LeapDuration = 0.65f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Recovery", meta=(ClampMin="0", ClampMax="1")) float HealMaxHealthFraction = 0.3f;
    /** Seconds after the cast resolves. Refreshes rather than stacks; removed on death. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus", meta=(Units="s")) float FocusDuration = 6.f;
    /** Additive probability: 0.2 means twenty percentage points; GAS clamps the resulting chance. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus", meta=(ClampMin="0", ClampMax="1")) float FocusCriticalChance = .2f;
    /** Cosmetic assets only; lifetime follows the applied focus GameplayEffect. */
    /** Additive audio layers, configured by DA_BattleFocus independently of cast sounds. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Audio") TObjectPtr<USoundBase> FocusLoopSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Audio") TObjectPtr<USoundBase> FocusHitSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Audio", meta=(ClampMin="0")) float FocusLoopVolume = .3f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Audio", meta=(ClampMin="0")) float FocusHitVolume = .42f;
    /** Neutral cosmetics are separate assets; no fire mesh, trail or audio is reused. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Neutral") TObjectPtr<UNiagaraSystem> FocusNeutralStartNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Neutral") TObjectPtr<UNiagaraSystem> FocusNeutralLoopNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Neutral") FVector FocusNeutralLoopOffset = FVector(0.f,0.f,-90.f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Neutral") FVector FocusNeutralLoopScale = FVector::OneVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") TObjectPtr<UNiagaraSystem> FocusStartNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Source Visual") TMap<EUmbraWeaponDamageType, FUmbraFocusSchoolVisual> FocusSchoolVisuals;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") TObjectPtr<UNiagaraSystem> FocusLoopNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") TObjectPtr<UStaticMesh> FocusSwordMesh;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") TObjectPtr<UMaterialInterface> FocusSwordMaterial;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") FName FocusSwordBone = TEXT("sword_bottom");
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") TArray<FName> FocusAuraBones = {TEXT("shoulder_l"), TEXT("shoulder_r"), TEXT("spine_03")};
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") FLinearColor FocusColor = FLinearColor(5.f,.025f,.01f,1.f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual", meta=(Units="cm")) float FocusFlameLength = 18.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual", meta=(ClampMin="0.01")) float FocusFlameSize = 1.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Visual") FVector FocusStartScale = FVector(.35f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Trail") TObjectPtr<UNiagaraSystem> FocusTrailNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Trail") TObjectPtr<UMaterialInterface> FocusTrailMaterial;
    /** Blade endpoints baked from the extracted mesh, in FocusSwordBone local space (cm). */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Trail", meta=(Units="cm")) FVector FocusTrailRoot = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Trail", meta=(Units="cm")) FVector FocusTrailTip = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Trail", meta=(Units="s", ClampMin="0.02", ClampMax="0.5")) float FocusTrailLifetime = .14f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Focus|Trail") FLinearColor FocusTrailColor = FLinearColor(1.f,.015f,.005f,1.f);
    /** Attached at capsule origin, with its own transform. Lifetime is owned by the ability. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation") TObjectPtr<UParticleSystem> ActiveEffect;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Niagara") TObjectPtr<UNiagaraSystem> ActiveNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation") FVector ActiveEffectOffset = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation") FVector ActiveEffectScale = FVector::OneVector;
    /** Optional mesh socket; empty retains the existing capsule attachment for melee skills. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation") FName CastSocket;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation") TObjectPtr<USoundBase> CastSound;
    /** Optional voice layers; never use weapon sounds as dialogue. Resolved voice follows gameplay resolution. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> CastVoice;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> ResolveVoice;
    /** One-shots for independent gameplay lifetimes. DA values override null C++ defaults. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> SustainPulseSound;
    /** Orbit actor loop, independent of the summon ability; DA overrides the silent default. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> OrbitLoopSound;
    /** Linear gain multiplied by SkillSoundVolume; one pass is triggered per OrbitPeriod (seconds). */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio", meta=(ClampMin="0", ClampMax="2")) float OrbitPassVolume = .3f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio", meta=(ClampMin="0", ClampMax="2")) float OrbitLoopVolume = .15f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> EndSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> ShieldHitSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> ShieldBreakSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> VanishSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> FallSound;
    /** Authored looping sound, stopped on every ability exit. Leave empty when no suitable loop exists. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<USoundBase> ActiveSound;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<class USoundAttenuation> SkillAttenuation;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio") TObjectPtr<class USoundConcurrency> SkillSoundConcurrency;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio", meta=(ClampMin="0", ClampMax="2")) float SkillSoundVolume = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Audio", meta=(ClampMin="0", ClampMax="2")) float SkillVoiceVolume = 0.65f;
    /** Projectile tuning is in UE centimeters/seconds, independent of animation playback rate. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileInitialSpeed = 1300.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileMaxSpeed = 2500.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileAcceleration = 4000.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileAccelerationDelay = .32f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileLifetime = 1.12f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileRadius = 10.f;
    /** Zero keeps spherical projectiles. Positive values use a forward-facing wide wave collision box (cm). */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileHalfWidth = 0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") TObjectPtr<class UStaticMesh> ProjectileMesh;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") TObjectPtr<class UMaterialInterface> ProjectileMaterial;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") FVector ProjectileMeshScale = FVector::OneVector;
    /** Degrees/second toward a launch-selected attackable target; 0 disables steering. */
    /** Cosmetic-only Blueprint; native projectile owns movement, collision and lifetime. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile|Visual") TSubclassOf<AActor> ProjectileVisualClass;
    /** Overrides flight art only. No school and absent/null rows retain the original presentation. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile|Visual") TMap<EUmbraWeaponDamageType, FUmbraProjectileSchoolVisual> ProjectileSchoolVisuals;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile|Visual") FRotator ProjectileVisualRotation = FRotator::ZeroRotator;
    /** Authored full lateral width at scale 1, after rotation (cm). Scales to the targeting strip. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile|Visual", meta=(ClampMin="1", Units="cm")) float ProjectileVisualReferenceWidth = 270.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") float ProjectileTurnRate = 35.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") TObjectPtr<UParticleSystem> ProjectileEffect;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") TObjectPtr<UParticleSystem> ImpactEffect;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Niagara") TObjectPtr<UNiagaraSystem> ProjectileNiagara;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Presentation|Niagara") TObjectPtr<UNiagaraSystem> ImpactNiagara;
    /** No school or a missing school row uses this base art, then legacy Cascade fallback. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Arrow|Visual") FUmbraArrowVisual ArrowBaseVisual;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Arrow|Visual") TMap<EUmbraWeaponDamageType, FUmbraArrowVisual> ArrowSchoolVisuals;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") TObjectPtr<USoundBase> ImpactSound;
    /** Attached loop owned by the projectile; stopped on impact or destruction. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Projectile") TObjectPtr<USoundBase> ProjectileSound;

    bool Validate(FString& Reason) const;
    bool ContainsTarget(const FVector& Origin, const FVector& Forward, const FVector& Target) const;
};

USTRUCT(BlueprintType)
struct FUmbraSkillSlot
{
    GENERATED_BODY()

    /** Slot identity follows input, not the assigned skill definition. Relics never resolve here. */
    UMBRA_API bool ResolveEquipmentSlot(EUmbraEquipmentSlot& OutSlot) const;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UUmbraSweepDefinition> Definition;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(Categories="Input")) FGameplayTag InputTag;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FText KeyLabel;
};
