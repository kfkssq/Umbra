#pragma once
#include "CoreMinimal.h"
#include "AttributeSet.h"
#include "AbilitySystemComponent.h"
#include "UmbraAttributeSet.generated.h"

#define UMBRA_ATTRIBUTE_ACCESSORS(ClassName, PropertyName) \
	GAMEPLAYATTRIBUTE_PROPERTY_GETTER(ClassName, PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_GETTER(PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_SETTER(PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_INITTER(PropertyName)

/** Shared player/enemy attributes. Change through GEs.
	* Regen: points/sec; MoveSpeed: cm/sec; AttackSpeed: direct multiplier (1 = base speed); crit chance: fraction.
	* Crit multiplier: total damage (2 = double); haste: numeric rating (50).
	* Primary points optionally feed WeaponDerivedPower; legacy mode has no derived benefits.
	* GAS BaseValue is an aggregation input, not a character progression stat.
	*/
UCLASS()
class UMBRA_API UUmbraAttributeSet : public UAttributeSet
{
	GENERATED_BODY()
public:
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_PhysicalResilience, Category="Attributes|Defense") FGameplayAttributeData PhysicalResilience;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, PhysicalResilience)
	UFUNCTION() void OnRep_PhysicalResilience(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_MaxPhysicalResilience, Category="Attributes|Defense") FGameplayAttributeData MaxPhysicalResilience;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MaxPhysicalResilience)
	UFUNCTION() void OnRep_MaxPhysicalResilience(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_MagicalTolerance, Category="Attributes|Defense") FGameplayAttributeData MagicalTolerance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MagicalTolerance)
	UFUNCTION() void OnRep_MagicalTolerance(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_MaxMagicalTolerance, Category="Attributes|Defense") FGameplayAttributeData MaxMagicalTolerance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MaxMagicalTolerance)
	UFUNCTION() void OnRep_MaxMagicalTolerance(const FGameplayAttributeData& OldValue);

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_AttackPowerBonus, Category="Attributes|Balance")
	FGameplayAttributeData AttackPowerBonus;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, AttackPowerBonus)
	UFUNCTION() void OnRep_AttackPowerBonus(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_AbilityPowerBonus, Category="Attributes|Balance")
	FGameplayAttributeData AbilityPowerBonus;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, AbilityPowerBonus)
	UFUNCTION() void OnRep_AbilityPowerBonus(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_MoveSpeedBonus, Category="Attributes|Balance")
	FGameplayAttributeData MoveSpeedBonus;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MoveSpeedBonus)
	UFUNCTION() void OnRep_MoveSpeedBonus(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_CooldownReduction, Category="Attributes|Balance")
	FGameplayAttributeData CooldownReduction;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, CooldownReduction)
	UFUNCTION() void OnRep_CooldownReduction(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_ResourceCostReduction, Category="Attributes|Balance")
	FGameplayAttributeData ResourceCostReduction;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, ResourceCostReduction)
	UFUNCTION() void OnRep_ResourceCostReduction(const FGameplayAttributeData& OldValue);
    /** Remaining post-mitigation damage absorption; Guard refreshes rather than stacks. */
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Shield, Category="Attributes")
    FGameplayAttributeData Shield;
    UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Shield)
    UFUNCTION() void OnRep_Shield(const FGameplayAttributeData& OldValue);


	/** Secondary inputs: chances/bonuses are fractions; Thorn is damage points. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Thorn, Category="Attributes|Secondary")
	FGameplayAttributeData Thorn;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Thorn)
	UFUNCTION() void OnRep_Thorn(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_DodgeChance, Category="Attributes|Secondary")
	FGameplayAttributeData DodgeChance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, DodgeChance)
	UFUNCTION() void OnRep_DodgeChance(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_BlockChance, Category="Attributes|Secondary")
	FGameplayAttributeData BlockChance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, BlockChance)
	UFUNCTION() void OnRep_BlockChance(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_BlockReduction, Category="Attributes|Secondary")
	FGameplayAttributeData BlockReduction;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, BlockReduction)
	UFUNCTION() void OnRep_BlockReduction(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_ShieldStrength, Category="Attributes|Secondary")
	FGameplayAttributeData ShieldStrength;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, ShieldStrength)
	UFUNCTION() void OnRep_ShieldStrength(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_HealingBonus, Category="Attributes|Secondary")
	FGameplayAttributeData HealingBonus;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, HealingBonus)
	UFUNCTION() void OnRep_HealingBonus(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_ShieldGeneration, Category="Attributes|Secondary")
	FGameplayAttributeData ShieldGeneration;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, ShieldGeneration)
	UFUNCTION() void OnRep_ShieldGeneration(const FGameplayAttributeData& OldValue);
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_LuckyHitChance, Category="Attributes|Secondary")
	FGameplayAttributeData LuckyHitChance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, LuckyHitChance)
	UFUNCTION() void OnRep_LuckyHitChance(const FGameplayAttributeData& OldValue);

	static constexpr float MinAttackSpeedMultiplier = 0.2f;
	static constexpr float MaxAttackSpeedMultiplier = 10.f;

	UUmbraAttributeSet();
	virtual void PreAttributeBaseChange(const FGameplayAttribute& Attribute, float& NewValue) const override;
	virtual void PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue) override;
	virtual void PostAttributeChange(const FGameplayAttribute& Attribute, float OldValue, float NewValue) override;
	virtual void PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Health, Category = "Attributes", meta = (ClampMin = "0.0", DisplayName = "Health (Debug Base)"))
	FGameplayAttributeData Health;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Health)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_MaxHealth, Category = "Attributes", meta = (ClampMin = "1.0", DisplayName = "Max Health (Debug Base)"))
	FGameplayAttributeData MaxHealth;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MaxHealth)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_HealthRegen, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData HealthRegen;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, HealthRegen)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Resource, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData Resource;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Resource)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_MaxResource, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData MaxResource;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MaxResource)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_ResourceRegen, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData ResourceRegen;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, ResourceRegen)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Strength, Category = "Attributes", meta = (ClampMin = "0.0", DisplayName = "力量"))
	FGameplayAttributeData Strength;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Strength)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Dexterity, Category = "Attributes", meta = (ClampMin = "0.0", DisplayName = "敏捷"))
	FGameplayAttributeData Dexterity;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Dexterity)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Intelligence, Category = "Attributes", meta = (ClampMin = "0.0", DisplayName = "智力"))
	FGameplayAttributeData Intelligence;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Intelligence)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Faith, Category = "Attributes", meta = (ClampMin = "0.0", DisplayName = "信仰"))
	FGameplayAttributeData Faith;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Faith)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_AttackPower, Category = "Attributes", meta = (ClampMin = "0.0", DisplayName = "攻击力"))
	FGameplayAttributeData AttackPower;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, AttackPower)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_AbilityPower, Category = "Attributes", meta = (ClampMin = "0.0", DisplayName = "法术强度"))
	FGameplayAttributeData AbilityPower;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, AbilityPower)

	/** Direct attack speed multiplier; 1 is the authored base attack interval. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_AttackSpeed, Category = "Attributes", meta = (ClampMin = "0.2", ClampMax = "10.0", DisplayName = "攻速"))
	FGameplayAttributeData AttackSpeed;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, AttackSpeed)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_CriticalChance, Category = "Attributes", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	FGameplayAttributeData CriticalChance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, CriticalChance)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_CriticalDamageMultiplier, Category = "Attributes", meta = (ClampMin = "1.0"))
	FGameplayAttributeData CriticalDamageMultiplier;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, CriticalDamageMultiplier)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_Armor, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData Armor;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Armor)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_MagicResistance, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData MagicResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MagicResistance)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_AbilityHaste, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData AbilityHaste;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, AbilityHaste)

	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_MoveSpeed, Category = "Attributes", meta = (ClampMin = "0.0"))
	FGameplayAttributeData MoveSpeed;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MoveSpeed)

	UPROPERTY(BlueprintReadOnly, Transient, Category = "Attributes")
	FGameplayAttributeData IncomingDamage;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, IncomingDamage)

public:
    /** Enemy-only post-mitigation absorption. Layer size is captured at spawn/reset. */
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_Toughness, Category="Attributes|Defense") FGameplayAttributeData Toughness;
    UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, Toughness)
    UFUNCTION() void OnRep_Toughness(const FGameplayAttributeData& OldValue);
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_MaxToughness, Category="Attributes|Defense") FGameplayAttributeData MaxToughness;
    UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, MaxToughness)
    UFUNCTION() void OnRep_MaxToughness(const FGameplayAttributeData& OldValue);
    UPROPERTY(BlueprintReadOnly, ReplicatedUsing=OnRep_ToughnessLayerSize, Category="Attributes|Defense") FGameplayAttributeData ToughnessLayerSize;
    UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, ToughnessLayerSize)
    UFUNCTION() void OnRep_ToughnessLayerSize(const FGameplayAttributeData& OldValue);
    // Serialized legacy attributes remain readable but no longer drive combat.
	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_SlashingResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData SlashingResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, SlashingResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_BluntResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData BluntResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, BluntResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_PiercingResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData PiercingResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, PiercingResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_FireResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData FireResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, FireResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_LightningResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData LightningResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, LightningResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_ColdResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData ColdResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, ColdResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_RadiantResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData RadiantResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, RadiantResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_PoisonResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData PoisonResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, PoisonResistance)

	/** Nonnegative rating; typed execution converts it to capped damage reduction. */
	UPROPERTY(BlueprintReadOnly, ReplicatedUsing = OnRep_ShadowResistance, Category = "Attributes|Type Resistance")
	FGameplayAttributeData ShadowResistance;
	UMBRA_ATTRIBUTE_ACCESSORS(UUmbraAttributeSet, ShadowResistance)

protected:
	UFUNCTION() void OnRep_SlashingResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_BluntResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_PiercingResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_FireResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_LightningResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_ColdResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_RadiantResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_PoisonResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION() void OnRep_ShadowResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_Health(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_MaxHealth(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_HealthRegen(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_Resource(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_MaxResource(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_ResourceRegen(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_Strength(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_Dexterity(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_Intelligence(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_Faith(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_AttackPower(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_AbilityPower(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_AttackSpeed(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_CriticalChance(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_CriticalDamageMultiplier(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_Armor(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_MagicResistance(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_AbilityHaste(const FGameplayAttributeData& OldValue);
	UFUNCTION()
	void OnRep_MoveSpeed(const FGameplayAttributeData& OldValue);
private:
	void ClampAttribute(const FGameplayAttribute& Attribute, float& Value) const;
};

