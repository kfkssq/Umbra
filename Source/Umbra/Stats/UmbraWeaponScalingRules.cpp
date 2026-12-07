#include "Stats/UmbraWeaponScalingRules.h"
#include "Curves/CurveFloat.h"
#include "Engine/CurveTable.h"

bool UUmbraWeaponScalingRules::Evaluate(const TArray<float>& Primaries,
	const TArray<EUmbraScalingGrade>& Grades, float& OutPhysical, float& OutMagical, int32 UpgradeLevel) const
{
	OutPhysical = OutMagical = 0.f;
	if (UpgradeLevel < 0 || MaximumScalingUpgrade < 0 || !FMath::IsFinite(UpgradeScalingPerLevel)
		|| UpgradeScalingPerLevel < 0.f) return false;
	// Upgrade now scales the instance base and affixes once; primary coefficients stay unchanged.
	const double UpgradeFactor = 1.;
	if (Primaries.Num() != 4 || Grades.Num() != 4 || !FMath::IsFinite(PhysicalK)
		|| PhysicalK <= 0.f || !FMath::IsFinite(MagicalK) || MagicalK <= 0.f) return false;
	double Sides[2] = {0., 0.};
	for (int32 Index = 0; Index < 4; ++Index)
	{
		if (!FMath::IsFinite(Primaries[Index]) || Primaries[Index] < 0.f
			|| uint8(Grades[Index]) > uint8(EUmbraScalingGrade::S)) return false;
		if (Grades[Index] == EUmbraScalingGrade::None) continue;
		const float* Coefficient = GradeCoefficients.Find(Grades[Index]);
		const auto* Curve = BenefitCurves.Find(EUmbraPrimaryAttribute(Index));
		if (!Coefficient || !FMath::IsFinite(*Coefficient) || *Coefficient < 0.f) return false;
		const FName* Row = BenefitRows.Find(EUmbraPrimaryAttribute(Index));
		const auto* TableCurve = BenefitTable && Row ? BenefitTable->FindCurve(*Row, TEXT("Weapon scaling")) : nullptr;
		if (!TableCurve && (!Curve || !IsValid(Curve->Get()))) return false;
		const float Benefit = TableCurve ? TableCurve->Eval(Primaries[Index]) : (*Curve)->GetFloatValue(Primaries[Index]);
		if (!FMath::IsFinite(Benefit) || Benefit < 0.f) return false;
		Sides[Index / 2] += double(*Coefficient) * Benefit;
	}
	const double Physical = 1. + Sides[0] * UpgradeFactor / PhysicalK;
	const double Magical = 1. + Sides[1] * UpgradeFactor / MagicalK;
	if (!FMath::IsFinite(Physical) || !FMath::IsFinite(Magical) || Physical > MAX_flt || Magical > MAX_flt) return false;
	OutPhysical = float(Physical); OutMagical = float(Magical);
	return true;
}

bool UUmbraWeaponScalingRules::EvaluateRequirementEfficiency(const TArray<float>& Primaries,
	const TArray<float>& Requirements, float& OutEfficiency)
{
	OutEfficiency = 0.f;
	if (Primaries.Num() != 4 || Requirements.Num() != 4) return false;
	float Efficiency = 1.f;
	for (int32 Index = 0; Index < 4; ++Index)
	{
		if (!FMath::IsFinite(Primaries[Index]) || Primaries[Index] < 0.f
			|| !FMath::IsFinite(Requirements[Index]) || Requirements[Index] < 0.f) return false;
		if (Requirements[Index] > 0.f && Primaries[Index] < Requirements[Index])
			Efficiency = FMath::Min(Efficiency, Primaries[Index] / Requirements[Index]);
	}
	OutEfficiency = Efficiency;
	return true;
}
