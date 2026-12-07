#pragma once
#include "CoreMinimal.h"
#include "UmbraSkillBranches.generated.h"

class UUmbraSweepDefinition;
class UAbilitySystemComponent;

/** Node kinds 1..3 are rankable bonuses; 4/5 are mutually exclusive mutations. */
USTRUCT(BlueprintType)
struct FUmbraSkillBranchState
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) FName SkillId;
    UPROPERTY(BlueprintReadOnly) int32 First = 0;
    UPROPERTY(BlueprintReadOnly) int32 Second = 0;
    UPROPERTY(BlueprintReadOnly) int32 Third = 0;
    UPROPERTY(BlueprintReadOnly) int32 Mutation = 0;
    int32 Rank(int32 Node) const { return Node==1?First:Node==2?Second:Node==3?Third:Node>=4&&Node<=5&&Mutation==Node?1:0; }
    int32 Spent() const { return First+Second+Third+(Mutation!=0?1:0); }
};

/** Authored on the skill DA. Fractions are additive per rank; distance units remain cm. */
USTRUCT(BlueprintType)
struct FUmbraSkillBranchTuning
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float WaveSpeedPerRank = .10f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float WaveRangePerRank = .08f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float WaveWidthPerRank = .06f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float SpreadDegrees = 12.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float SpreadDamage = .65f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float PierceSecondDamage = .80f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float PierceThirdDamage = .60f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float OrbitSpeedPerRank = .10f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float OrbitSecondsPerRank = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float OrbitDamagePerRank = .05f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float GiantVisualScale = 1.5f;
    /** Collision increase is deliberately independent of the visual scale. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float GiantHitRadiusScale = 1.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BowRapidSpeed = 1.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BowBounceRange = 450.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BowBounceDamage = .6f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BowSplitAngle = 35.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BowSplitDamage = .5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BowGiantScale = 1.7f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float BowGiantRadiusScale = 1.5f;
    bool IsValid() const;
};

/** Resolved once for each cast; also used read-only by targeting and description. */
USTRUCT(BlueprintType)
struct FUmbraSkillBranchSnapshot
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly) int32 Mutation = 0;
    UPROPERTY(BlueprintReadOnly) float Speed = 1.f;
    UPROPERTY(BlueprintReadOnly) float Range = 1.f;
    UPROPERTY(BlueprintReadOnly) float Width = 1.f;
    UPROPERTY(BlueprintReadOnly) float Damage = 1.f;
    UPROPERTY(BlueprintReadOnly) float SpreadDegrees = 0.f;
    UPROPERTY(BlueprintReadOnly) float PierceSecondDamage = 1.f;
    UPROPERTY(BlueprintReadOnly) float PierceThirdDamage = 1.f;
    UPROPERTY(BlueprintReadOnly) float ExtraSeconds = 0.f;
    UPROPERTY(BlueprintReadOnly) float VisualScale = 1.f;
    UPROPERTY(BlueprintReadOnly) float HitRadiusScale = 1.f;
    UPROPERTY(BlueprintReadOnly) float BowCadence = 1.f;
    UPROPERTY(BlueprintReadOnly) float BounceRange = 0.f;
    UPROPERTY(BlueprintReadOnly) float SecondaryArrowDamage = 1.f;
};

/** Authority-only shared contact ledger: all siblings hold it until their cast ends. */
struct FUmbraSkillHitGroup
{
    TSet<TWeakObjectPtr<AActor>> Contacts;
    TMap<TWeakObjectPtr<AActor>, float> LastHit;
};

namespace UmbraSkillBranches
{
    UMBRA_API bool Supports(const UUmbraSweepDefinition* Definition);
    UMBRA_API bool IsWave(const UUmbraSweepDefinition* Definition);
    UMBRA_API bool IsBow(const UUmbraSweepDefinition* Definition);
    UMBRA_API bool SupportsNode(const UUmbraSweepDefinition* Definition, int32 Node);
    UMBRA_API FUmbraSkillBranchSnapshot Resolve(const UUmbraSweepDefinition* Definition, const FUmbraSkillBranchState& State);
    UMBRA_API FUmbraSkillBranchSnapshot Capture(const UUmbraSweepDefinition* Definition, const UAbilitySystemComponent* ASC);
    UMBRA_API FText NodeName(const UUmbraSweepDefinition* Definition, int32 Node);
    UMBRA_API FText Describe(const UUmbraSweepDefinition* Definition, int32 Node, int32 Rank);
    UMBRA_API bool ContainsWaveTarget(const UUmbraSweepDefinition* Definition, const FUmbraSkillBranchSnapshot& Snapshot,
        const FVector& Origin, const FVector& Forward, const FVector& Target);
}
