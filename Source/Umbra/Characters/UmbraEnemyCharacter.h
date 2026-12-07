// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "AbilitySystemInterface.h"
#include "CoreMinimal.h"
#include "GameplayTagContainer.h"
#include "AbilitySystem/UmbraDebugInitialAttributes.h"
#include "GameFramework/Character.h"
#include "Interfaces/UmbraAttackable.h"
#include "UmbraEnemyCharacter.generated.h"

class UAnimMontage;
class UUmbraLootTable;
class AUmbraWorldItem;
class UUmbraEnemyHealthBarComponent;
class UGameplayAbility;
class UGameplayEffect;
class UUmbraAbilitySystemComponent;
class UUmbraAttributeSet;
class UUmbraDerivedStatsComponent;
class UUmbraEquipmentComponent;
struct FOnAttributeChangeData;
struct FGameplayEffectSpec;

/** Reusable GAS-enabled base character for enemy Blueprints. */
UCLASS()
class UMBRA_API AUmbraEnemyCharacter : public ACharacter, public IUmbraAttackable, public IAbilitySystemInterface
{
	GENERATED_BODY()

public:
	/** Presentation identity authored by the enemy Blueprint; independent of loot item level. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="UI|Identity") FText EnemyDisplayName = NSLOCTEXT("Umbra", "EnemyDefaultName", "Enemy");
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="UI|Identity", meta=(ClampMin="1")) int32 EnemyDisplayLevel = 1;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="UI|Identity") TObjectPtr<class UTexture2D> EnemyPortrait;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Audio") TObjectPtr<class UUmbraAudioComponent> AudioEvents;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") TObjectPtr<class UUmbraEnemyControlComponent> CrowdControl;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") TObjectPtr<class UUmbraEnemyDefenseComponent> Defenses;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Combat") TObjectPtr<class UUmbraEnemyStatusComponent> Statuses;
	AUmbraEnemyCharacter();
	virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;
	/** Enemy-owned ASC. Use it to bind attribute change delegates or apply Gameplay Effects. */
	UFUNCTION(BlueprintPure, Category = "Ability System")
	UUmbraAbilitySystemComponent* GetUmbraAbilitySystemComponent() const { return AbilitySystemComponent; }
	/** Read-only shared attribute set for Blueprint UI/inspection. Mutate through Gameplay Effects. */
	UFUNCTION(BlueprintPure, Category = "Ability System|Attributes")
	UUmbraAttributeSet* GetAttributeSet() const { return AttributeSet; }
	UAnimMontage* GetHitReactMontage() const { return HitReactMontage; }
	UAnimMontage* GetDeathMontage() const { return DeathMontage; }
	bool IsDead() const { return bIsDead; }
	int32 GetCombatLevel() const { return FMath::Max(1, LootItemLevel); }
	bool IsAIBehaviorEnabled() const { return bAIBehaviorEnabled; }
	AActor* GetCombatTarget() const { return CombatTarget.Get(); }
	void SetRewardSource(AActor* Source) { RewardSource = Source; }
	void SetCombatTarget(AActor* NewTarget) { CombatTarget = NewTarget; }
	bool TryActivateBasicAttack();
    /** Post-mitigation health damage only; default enemies have no additional reaction rule. */
    virtual void ReceiveSettledDamage(const FGameplayEffectSpec& Spec, float Damage) {}
	virtual bool CanBeAttacked_Implementation() const override;
	virtual void SetAttackHighlighted_Implementation(bool bHighlighted) override;

protected:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards", meta=(ClampMin="0")) int32 ExperienceReward = 25;
	/** Optional level table; Experience row overrides the legacy fixed reward. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards") TObjectPtr<class UCurveTable> EnemyGrowth;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards", meta=(ClampMin="0")) float ExperienceMultiplier = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards", meta=(ClampMin="0")) int32 GoldMin = 3;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards", meta=(ClampMin="0")) int32 GoldMax = 8;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards") TSubclassOf<class AUmbraGoldPickup> GoldPickupClass;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards|Potion") TSubclassOf<class AUmbraPotionPickup> PotionPickupClass;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Rewards|Potion", meta=(ClampMin="0",ClampMax="1")) float PotionDropChance=.15f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Loot") bool bEnableLoot = true;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Loot") TObjectPtr<UUmbraLootTable> LootTable;
	/** Source level for opt-in generated gear; independent of equip requirements. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Loot", meta=(ClampMin="1")) int32 LootItemLevel = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Loot") FGameplayTagContainer LootSourceTags;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Loot") TSubclassOf<AUmbraWorldItem> WorldItemClass;
	/** Centimeters; runtime clamped to 0..1000. Only reachable navigation points are accepted. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Loot", meta = (ClampMin = "0", ClampMax = "1000")) float LootScatterRadius = 140.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Loot", meta = (ClampMin = "0", ClampMax = "100")) float LootGroundOffset = 20.f;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Derived Stats")
	TObjectPtr<UUmbraDerivedStatsComponent> DerivedStatsComponent;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Equipment")
	TObjectPtr<UUmbraEquipmentComponent> EquipmentComponent;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "UI")
	TObjectPtr<UUmbraEnemyHealthBarComponent> HealthBarComponent;

	/** Spawn-time setting. Disable for a passive test target; GAS, hit reactions and death remain active. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "AI", meta = (DisplayName = "Enable AI Behavior"))
	bool bAIBehaviorEnabled = true;

	/** Enemy-specific Instant GE; Health/Resource are filled after initialization. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Ability System")
	TSubclassOf<UGameplayEffect> InitialAttributesEffect;

	/** Development tuning override applied after InitialAttributesEffect, once on authority. */
	UPROPERTY(EditAnywhere, Category = "Ability System|Debug Attributes")
	bool bUseDebugInitialAttributes = false;

	UPROPERTY(EditAnywhere, Category = "Ability System|Debug Attributes", meta = (EditCondition = "bUseDebugInitialAttributes"))
	FUmbraDebugInitialAttributes DebugInitialAttributes;

	virtual void BeginPlay() override;
    virtual void Landed(const FHitResult& Hit) override;
    bool bRecoveryDeathFalling = false;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	UFUNCTION(BlueprintImplementableEvent, Category = "Combat|Death")
	void OnDeathStarted();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Ability System")
	TObjectPtr<UUmbraAbilitySystemComponent> AbilitySystemComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Ability System")
	TObjectPtr<UUmbraAttributeSet> AttributeSet;

	/** Legacy spawn fallback in cm/s; initial GE/debug MoveSpeed overrides it. Runtime speed is owned by GAS. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Movement", meta = (ClampMin = "0.0"))
	float EnemyMoveSpeed = 300.0f;

	/** Montage played when the enemy ASC receives Event.Combat.HitReact. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation|Hit React")
	TObjectPtr<UAnimMontage> HitReactMontage;

	/** Montage played once when Health reaches zero. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation|Death")
	TObjectPtr<UAnimMontage> DeathMontage;

	/** Enemy attack ability, normally a Blueprint child of UUmbraEnemyBasicAttackAbility. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Combat|Attack")
	TSubclassOf<UGameplayAbility> BasicAttackAbilityClass;

	/** Destroy after death; zero keeps the corpse indefinitely. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Combat|Death", meta = (ClampMin = "0.0"))
	float CorpseLifetime = 5.0f;

	/** Freeze shortly before the death montage ends so the corpse cannot return to idle. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Combat|Death", meta = (ClampMin = "0.0"))
	float DeathPoseFreezeLeadTime = 0.25f;

	/** BP selects the additive red Fresnel overlay; null disables enemy highlight. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Presentation|Highlight")
	TObjectPtr<class UMaterialInterface> AttackHighlightMaterial;
	/** Retained for legacy debug assets; normal highlighting no longer writes CustomDepth. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Presentation|Highlight", meta = (ClampMin = "0", ClampMax = "255", UIMin = "0", UIMax = "255"))
	int32 AttackHighlightStencilValue = 1;

private:
	void HandleHealthChanged(const FOnAttributeChangeData& ChangeData);
	void Die();
	void SpawnDeathLoot();
	void GrantDeathRewards();
	TWeakObjectPtr<AActor> RewardSource;
	void ApplyDeathState();
	void FreezeDeathPose();

	UPROPERTY(ReplicatedUsing = OnRep_IsDead)
	bool bIsDead = false;

	UFUNCTION()
	void OnRep_IsDead();

	bool bDeathStateApplied = false;
	TWeakObjectPtr<AActor> CombatTarget;
	FTimerHandle DeathPoseTimerHandle;
};

