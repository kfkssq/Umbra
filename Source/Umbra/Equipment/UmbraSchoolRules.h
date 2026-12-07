#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Items/UmbraItemInstance.h"
#include "UmbraSchoolRules.generated.h"

USTRUCT(BlueprintType)
struct FUmbraSchoolReference
{
	GENERATED_BODY()
	/** Exact persisted tier identity and candidate index; no rarity inference. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName AffixTierId;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 SelectedTier = INDEX_NONE;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) EUmbraWeaponDamageType Element = EUmbraWeaponDamageType::Fire;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bResistance = false;
	/** A uses fractions, resistance uses points. Must be strictly positive. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float ReferenceValue = 0.f;
};

USTRUCT(BlueprintType)
struct FUmbraSchoolBudgetReference
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName BudgetGroup;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) FName AffixTierId;
	/** False: additive damage fraction. True: resistance points. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bResistance = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float ReferenceValue = 0.f;
};

USTRUCT(BlueprintType)
struct FUmbraSchoolResult
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadOnly) bool bHasSchool = false;
	UPROPERTY(BlueprintReadOnly) EUmbraWeaponDamageType Element = EUmbraWeaponDamageType::Fire;
	UPROPERTY(BlueprintReadOnly) double Score = 0.;
	/** Missing, ambiguous or invalid references are skipped, never silently assigned a score. */
	UPROPERTY(BlueprintReadOnly) int32 UnresolvedCandidates = 0;
	UPROPERTY(BlueprintReadOnly) bool bResistanceFallback = false;
	UPROPERTY(BlueprintReadOnly) bool bTied = false;
};

/** Read-only school selection; never applies an affix or requires weapon point damage. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraSchoolRules : public UDataAsset
{
	GENERATED_BODY()
public:
#if WITH_EDITOR
	virtual EDataValidationResult IsDataValid(class FDataValidationContext& Context) const override;
#endif
	/** Legacy rows are retained for explicit migration comparison, not fallback in budget mode. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bUseBudgetGroups = false;
	/** Initial balance: all eligible A/resistance rolls compete using their configured T5 denominator. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bCompareDamageAndResistance = false;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FUmbraSchoolBudgetReference> BudgetReferences;
	/** Explicit compatibility mapping for existing rolls without a persisted group. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<FName, FName> LegacyAffixBudgetGroups;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FUmbraSchoolReference> References;
	bool ValidateBudgets(FString& Error) const;
	FUmbraSchoolResult Resolve(const FUmbraItemInstance& Item) const;
};
