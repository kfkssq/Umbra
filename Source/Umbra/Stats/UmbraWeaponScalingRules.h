#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "Items/UmbraWeaponProfile.h"
#include "UmbraWeaponScalingRules.generated.h"

class UCurveFloat;

/** New multiplicative model. Missing tuning is an error, never a fallback to legacy points. */
UCLASS(BlueprintType)
class UMBRA_API UUmbraWeaponScalingRules : public UDataAsset
{

	GENERATED_BODY()
public:
	/** None is intrinsically zero; each used non-None grade must be explicitly configured. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<EUmbraScalingGrade, float> GradeCoefficients;
	/** X: primary points, Y: nonnegative benefit units. Only used grades require a curve. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<EUmbraPrimaryAttribute, TObjectPtr<UCurveFloat>> BenefitCurves;
	/** Table rows override CurveFloat only when explicitly assigned for this primary. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<class UCurveTable> BenefitTable;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) TMap<EUmbraPrimaryAttribute, FName> BenefitRows;
	/** Zero means not designed yet, not a gameplay default. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float PhysicalK = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float MagicalK = 0.f;
	/** Legacy serialized tuning, no longer applied. Instance upgrade scales base values once. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float UpgradeScalingPerLevel = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadOnly) int32 MaximumScalingUpgrade = 25;

	bool Evaluate(const TArray<float>& Primaries, const TArray<EUmbraScalingGrade>& Grades,
		float& OutPhysical, float& OutMagical, int32 UpgradeLevel = 0) const;
	/** Order: Strength, Dexterity, Intelligence, Faith. Zero requirements do not penalize. */
	static bool EvaluateRequirementEfficiency(const TArray<float>& Primaries,
		const TArray<float>& Requirements, float& OutEfficiency);
};
