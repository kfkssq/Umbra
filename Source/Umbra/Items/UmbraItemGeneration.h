#pragma once
#include "CoreMinimal.h"
#include "Items/UmbraItemInstance.h"
#include "UmbraItemGeneration.generated.h"

USTRUCT(BlueprintType)
struct FUmbraGenerationBand
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 MinimumLevel = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bChallenge = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<float> TierWeights;
	/** Common, Magic, Rare, Legendary; conditional on an equipment drop. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<float> RarityWeights;
};

/** Shared discrete balance, separate from character/skill growth curves. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraGenerationBalance : public UDataAsset
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FUmbraGenerationBand> Bands;
	/** XYZ = Damage, Defense, Utility category weights. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<EUmbraEquipmentSlot, FVector> SlotCategoryWeights;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<int32> RarityAffixCounts = {0,1,2,4};
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<float> BossRarityWeights = {0.f,0.f,75.f,25.f};
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float FlatScaleBase = .30f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float FlatScalePerLevel = .035f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float WeaponBaseDamage = 55.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float WeaponDamagePerLevel = 6.75f;
};

USTRUCT(BlueprintType)
struct FUmbraAffixTier
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName TierId;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 MinimumLevel = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FUmbraAffixRollConfig Values;
	/** Native unit precision for interval rolls; zero retains legacy candidate selection. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float RollStep = 0.f;
};

/** Identity/target and damage conditions in each tier must agree. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraAffixDefinition : public UDataAsset
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName AffixId;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Family;
	/** 0 Damage, 1 Defense, 2 Utility. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0", ClampMax="2")) int32 BalanceCategory = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float FamilyWeight = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bScaleFlatByItemLevel = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName ExclusiveGroup;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<EUmbraItemCategory> Categories;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<EUmbraItemRarity> Rarities;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<EUmbraWeaponType> WeaponTypes;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<EUmbraEquipmentSlot> Slots;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FGameplayTagContainer RequiredEquipmentTags;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FGameplayTagContainer BlockedEquipmentTags;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FGameplayTagContainer RequiredSourceTags;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 MaximumLevel = 100;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FUmbraAffixTier> Tiers;
};

USTRUCT(BlueprintType)
struct FUmbraAffixPoolEntry
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UUmbraAffixDefinition> Affix;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Weight = 1.f;
};

UCLASS(BlueprintType)
class UMBRA_API UUmbraAffixPool : public UDataAsset
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FUmbraAffixPoolEntry> Entries;
};

USTRUCT(BlueprintType)
struct FUmbraGenerationRarity
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EUmbraItemRarity Rarity = EUmbraItemRarity::Common;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float Weight = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 AffixCount = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FLinearColor Color = FLinearColor::White;
	/** Enable for neutral artwork; precolored artwork should leave this disabled. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bTintBackgrounds = false;
	/** Instance rarity owns presentation; never inherit art from a differently ranked template. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UTexture2D> SlotBackgroundTexture;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UTexture2D> RarityFrameTexture;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UTexture2D> TooltipTitleBackgroundTexture;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UTexture2D> TooltipIconBackgroundTexture;
};

UCLASS(BlueprintType)
class UMBRA_API UUmbraItemGenerationProfile : public UDataAsset
{
	GENERATED_BODY()
public:
	/** Opt-in six weighted intervals and category -> family -> concrete affix selection. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UUmbraGenerationBalance> Balance;
	/** Source rarity selects quality independently of Balance's level/tier budgets.
	 * Rarities owns explicit enum-keyed weights/counts; legacy four-quality arrays are ignored. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bUseSourceRarityRules = false;
	/** Explicit allowed qualities for project-authored definitions with SourceRarity=-1.
	 * Empty rejects such definitions; never infer imported rarity from art or names. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<EUmbraItemRarity> UnclassifiedRarities;
	/** Opt-in production rule: weights index 0..3 select 1..4 affixes; rarity follows count.
	 * Source rarity restrictions can admit Legendary/Unique using their configured counts and weights. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bRarityFromAffixCount = false;
	/** Materials use Definition.Rarity (authored from grade), ignoring rarity weights/source gates; no slots or affixes. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bMaterialRarityOnly = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<float> AffixCountWeights = {50.f, 30.f, 15.f, 5.f};
	/** Probability [0,1] of Legendary rather than Epic for imported source rarity 2. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, meta = (ClampMin = "0", ClampMax = "1")) float SourceTwoLegendaryChance = 0.25f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 RulesVersion = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 MinimumLevel = 1;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 MaximumLevel = 100;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 LevelOffset = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UUmbraAffixPool> Pool;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FUmbraGenerationRarity> Rarities;
};

USTRUCT(BlueprintType)
struct FUmbraGenerationContext
{
	GENERATED_BODY()
	/** Zero is missing, never implicitly replaced with the player's level. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 SourceLevel = 0;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FGameplayTagContainer SourceTags;
};

namespace UmbraItemGeneration
{
	UMBRA_API bool Validate(const UUmbraItemDefinition* Definition, FString& Error);
	/** Same seed/rules/context yield the same payload except caller-owned GUID. No world side effects. */
	UMBRA_API bool Generate(const AActor* Authority, UUmbraItemDefinition* Definition,
		const FUmbraGenerationContext& Context, int32 Seed, FGuid Id, FUmbraItemInstance& Out, FString& Error);
}
