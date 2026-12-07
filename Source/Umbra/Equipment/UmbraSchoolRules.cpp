#include "Equipment/UmbraSchoolRules.h"
#include "Misc/DataValidation.h"

#if WITH_EDITOR
EDataValidationResult UUmbraSchoolRules::IsDataValid(FDataValidationContext& Context) const
{
	FString Error;
	if (bUseBudgetGroups && !ValidateBudgets(Error))
	{ Context.AddError(FText::FromString(Error)); return EDataValidationResult::Invalid; }
	return EDataValidationResult::Valid;
}
#endif

bool UUmbraSchoolRules::ValidateBudgets(FString& Error) const
{
	Error.Reset();
	TSet<FString> Keys;
	TMap<FName, bool> Units;
	for (const auto& Row : BudgetReferences)
	{
		const FString Key = Row.BudgetGroup.ToString() + TEXT("/") + Row.AffixTierId.ToString();
		if (Row.BudgetGroup.IsNone() || Row.AffixTierId.IsNone() || Keys.Contains(Key)
			|| !FMath::IsFinite(Row.ReferenceValue) || Row.ReferenceValue <= 0.f
			|| (Units.Contains(Row.BudgetGroup) && Units[Row.BudgetGroup] != Row.bResistance))
		{ Error = TEXT("Missing group/tier, duplicate budget key, inconsistent units or invalid denominator: ") + Key; return false; }
		Keys.Add(Key); Units.Add(Row.BudgetGroup, Row.bResistance);
	}
	for (const auto& Alias : LegacyAffixBudgetGroups)
		if (Alias.Key.IsNone() || !Units.Contains(Alias.Value))
		{ Error = TEXT("Legacy affix mapping references missing budget group"); return false; }
	return true;
}

FUmbraSchoolResult UUmbraSchoolRules::Resolve(const FUmbraItemInstance& Item) const
{
	FUmbraSchoolResult Result;
	// Weapon school comes from authored elemental points, before scaling/requirements or hit rolls.
	if (Item.Definition && (Item.Definition->Weapon || Item.Definition->ItemCategory == EUmbraItemCategory::Weapon))
	{
		if (!Item.Definition->Weapon) return Result;
		for (int32 Type = int32(EUmbraWeaponDamageType::Fire); Type <= int32(EUmbraWeaponDamageType::Shadow); ++Type)
			for (const auto& Channel : Item.Definition->Weapon->Damage.Channels)
			{
				float Minimum, Maximum;
				if (int32(Channel.Type) != Type || !Channel.ResolveRange(Minimum, Maximum)) continue;
				const double Points = (double(Minimum) + Maximum) * .5;
				if (Points > Result.Score)
				{ Result.bHasSchool = true; Result.Element = Channel.Type; Result.Score = Points; }
			}
		return Result; // Pure physical weapons never fall back to affixes.
	}
	double Scores[2][6] = {};
	bool HasDamageCandidate = false;
	for (const auto& Roll : Item.GetEffectiveAffixes())
	{
		int32 Element = INDEX_NONE;
		const bool Resistance = Roll.Kind == EUmbraAffixKind::Attribute;
		if (Resistance)
		{
			if (Roll.Attribute >= EUmbraEquipmentAffixStat::FireResistance && Roll.Attribute <= EUmbraEquipmentAffixStat::ShadowResistance)
				Element = int32(Roll.Attribute) - int32(EUmbraEquipmentAffixStat::FireResistance);
		}
		else if (Roll.Kind == EUmbraAffixKind::Damage)
		{
			const auto& Bonus = Roll.DamageBonus;
			if (Bonus.Bucket == EUmbraDamageBucket::Additive && Bonus.AttackSource == EUmbraBonusAttackSource::Any
				&& !Bonus.bRequiresCritical && !Bonus.bRequiresVulnerable && Bonus.SourceRequirements.IsEmpty()
				&& Bonus.TargetRequirements.IsEmpty() && Bonus.Types.Num() == 1
				&& Bonus.Types[0] >= EUmbraWeaponDamageType::Fire && Bonus.Types[0] <= EUmbraWeaponDamageType::Shadow)
				Element = int32(Bonus.Types[0]) - int32(EUmbraWeaponDamageType::Fire);
		}
		if (Element == INDEX_NONE || !FMath::IsFinite(Roll.Value) || Roll.Value <= 0.f) continue;
		// An unresolved eligible damage affix must not incorrectly select the resistance school.
		HasDamageCandidate |= !Resistance;
		float Denominator = 0.f;
		int32 Matches = 0;
		if (bUseBudgetGroups)
		{
			FName Group = Roll.SchoolBudgetGroup;
			if (Group.IsNone())
				if (const auto* LegacyGroup = LegacyAffixBudgetGroups.Find(Roll.AffixId)) Group = *LegacyGroup;
			for (const auto& Row : BudgetReferences)
				if (!Group.IsNone() && Row.BudgetGroup == Group && Row.AffixTierId == Roll.AffixTierId)
				{ ++Matches; Denominator = Row.bResistance == Resistance ? Row.ReferenceValue : 0.f; }
		}
		else for (const auto& Row : References)
			if (Row.AffixTierId == Roll.AffixTierId && Row.SelectedTier == Roll.SelectedTier
				&& int32(Row.Element) == Element + int32(EUmbraWeaponDamageType::Fire) && Row.bResistance == Resistance)
			{ Denominator = Row.ReferenceValue; ++Matches; }
		if (Roll.SelectedTier < 0 || Matches != 1 || !FMath::IsFinite(Denominator) || Denominator <= 0.f)
		{ ++Result.UnresolvedCandidates; continue; }
		const double Score = double(Roll.Value) / Denominator;
		Scores[Resistance ? 1 : 0][Element] = FMath::Max(Scores[Resistance ? 1 : 0][Element], Score);
	}
	// Enum order is the approved tie order: fire, lightning, cold, radiant, poison, shadow.
	if (bCompareDamageAndResistance)
	{
		for (int32 Element = 0; Element < 6; ++Element)
		{
			const double Score = FMath::Max(Scores[0][Element], Scores[1][Element]);
			if (Score > Result.Score)
			{
				Result.bHasSchool = true; Result.Score = Score;
				Result.Element = EUmbraWeaponDamageType(Element + int32(EUmbraWeaponDamageType::Fire));
				Result.bResistanceFallback = Scores[1][Element] > Scores[0][Element];
			}
		}
		int32 Ties = 0;
		for (int32 Element = 0; Element < 6; ++Element)
			if (Result.Score > 0 && FMath::Max(Scores[0][Element], Scores[1][Element]) == Result.Score) ++Ties;
		Result.bTied = Ties > 1;
		return Result;
	}
	Result.bResistanceFallback = !HasDamageCandidate;
	for (int32 Element = 0; Element < 6; ++Element)
		if (Scores[HasDamageCandidate ? 0 : 1][Element] > Result.Score)
		{
			Result.bHasSchool = true; Result.Score = Scores[HasDamageCandidate ? 0 : 1][Element];
			Result.Element = EUmbraWeaponDamageType(Element + int32(EUmbraWeaponDamageType::Fire));
		}
	int32 EqualBest = 0;
	for (int32 Element = 0; Element < 6; ++Element)
		if (Result.Score > 0 && Scores[HasDamageCandidate ? 0 : 1][Element] == Result.Score) ++EqualBest;
	Result.bTied = EqualBest > 1;
	Result.bResistanceFallback &= Result.bHasSchool;
	return Result;
}
