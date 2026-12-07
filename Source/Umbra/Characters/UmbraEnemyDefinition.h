#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "UmbraEnemyDefinition.generated.h"
class USkeletalMesh;
class UStaticMesh;
class UAnimInstance;
class UAnimMontage;
class UGameplayAbility;
class UUmbraEnemyAIProfile;
class UUmbraEnemyRecoveryProfile;

/** Spawn defaults applied through GAS before the first combat tick. */
USTRUCT(BlueprintType)
struct FUmbraEnemyAttributes
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="1")) float MaxHealth=300.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float AttackPower=12.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float AbilityPower=0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float Armor=0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float MagicResistance=0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0",Units="cm/s")) float MoveSpeed=350.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float HealthRegen=0.f;
};

USTRUCT(BlueprintType)
struct FUmbraEnemyAttackOption
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TSubclassOf<UGameplayAbility> Ability;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",Units="cm")) float MinimumRange=0.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="1",Units="cm")) float MaximumRange=240.f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0",Units="s")) float Cooldown=1.2f;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,meta=(ClampMin="0")) float Weight=1.f;
};

/** One validated modular assembly. Avoid random independent pieces that expose missing body surfaces. */
USTRUCT(BlueprintType)
struct FUmbraEnemyAppearance
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,BlueprintReadOnly) FName Id;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TObjectPtr<USkeletalMesh> PoseMesh;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TArray<TObjectPtr<USkeletalMesh>> Parts;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TObjectPtr<UStaticMesh> Weapon;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) FName WeaponBone=TEXT("ik_hand_r");
    UPROPERTY(EditAnywhere,BlueprintReadOnly) FTransform WeaponTransform;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TArray<TObjectPtr<class UMaterialInterface>> PartMaterialOverrides;
};
UCLASS(BlueprintType)
class UMBRA_API UUmbraEnemyDefinition : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere,BlueprintReadOnly) FText DisplayName;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TObjectPtr<UUmbraEnemyAIProfile> AI;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TObjectPtr<UUmbraEnemyRecoveryProfile> Recovery;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TSubclassOf<UAnimInstance> AnimationClass;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TObjectPtr<UAnimMontage> HitMontage;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TObjectPtr<UAnimMontage> DeathMontage;
    /** Native spawn-time GE inputs, not development-only debug overrides. */
    UPROPERTY(EditAnywhere,BlueprintReadOnly) FUmbraEnemyAttributes Attributes;
    /** Enemy-only extra life layers; definition overrides the defense component defaults. */
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Toughness",meta=(ClampMin="0",ClampMax="16")) int32 ToughnessLayers=1;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,Category="Toughness",meta=(ClampMin="0.01",ClampMax="100")) float ToughnessLifePerLayer=1.f;
    UPROPERTY() int32 PhysicalPoise=4;
    UPROPERTY() int32 MagicalTolerance=4;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TArray<FUmbraEnemyAttackOption> Attacks;
    UPROPERTY(EditAnywhere,BlueprintReadOnly) TArray<FUmbraEnemyAppearance> Appearances;
};
