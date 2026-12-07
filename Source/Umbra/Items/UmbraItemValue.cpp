#include "Items/UmbraItemValue.h"
#include "Items/UmbraItemInstance.h"

int64 UUmbraItemValueRules::Evaluate(const FUmbraItemInstance& Item) const
{
    if (!IsValid(Item.Definition)) return 0;
    if (Item.Definition->DefinitionId == TEXT("Currency.Gold")) return 1;
    const auto Positive = [](double V) { return FMath::IsFinite(V) ? FMath::Max(0., V) : 0.; };
    const auto AttributeReference = [&](EUmbraEquipmentAffixStat Stat)
    {
        const bool bFraction = Stat == EUmbraEquipmentAffixStat::AttackSpeed || Stat == EUmbraEquipmentAffixStat::CriticalChance
            || Stat == EUmbraEquipmentAffixStat::DodgeChance || Stat == EUmbraEquipmentAffixStat::BlockChance
            || Stat == EUmbraEquipmentAffixStat::BlockReduction || Stat == EUmbraEquipmentAffixStat::ShieldStrength
            || Stat == EUmbraEquipmentAffixStat::HealingBonus || Stat == EUmbraEquipmentAffixStat::ShieldGeneration
            || Stat == EUmbraEquipmentAffixStat::LuckyHitChance;
        return FMath::Max(.001, Positive(bFraction ? FractionReference : PointsReference));
    };
    const double Primary = FMath::Max(.001, Positive(PrimaryReference));
    const double Fraction = FMath::Max(.001, Positive(FractionReference));
    double Strength = 0.;
    // Read actual persisted magnitudes; stronger tiers remain worth more even at the same roll percentile.
    for (const auto& Roll : Item.RolledAffixes)
        if (Roll.Kind == EUmbraAffixKind::Primary) Strength += Positive(Roll.Value) / Primary;
        else if (Roll.Kind == EUmbraAffixKind::Attribute) Strength += Positive(Roll.Value) / AttributeReference(Roll.Attribute);
        else if (Roll.Kind == EUmbraAffixKind::Damage)
            Strength += Positive(Roll.Value - (Roll.DamageBonus.Bucket == EUmbraDamageBucket::Multiplicative ? 1. : 0.)) / Fraction;
    for (float V : Item.Definition->PrimaryBonuses.ToArray()) Strength += Positive(V) / Primary;
    for (const auto& A : Item.Definition->AttributeBonuses) Strength += Positive(A.Magnitude) / AttributeReference(A.Stat);
    for (const auto& B : Item.Definition->DamageBonuses)
        Strength += Positive(B.Magnitude.GetValueAtLevel(1.f) - (B.Bucket == EUmbraDamageBucket::Multiplicative ? 1. : 0.)) / Fraction;
    const int32 Rarity = int32(Item.GetRarity());
    const double Quality = RarityMultipliers.IsValidIndex(Rarity) ? Positive(RarityMultipliers[Rarity]) : 1.;
    const double Value = (Positive(BaseValue) + Positive(ValuePerLevel) * FMath::Max(0, Item.GetItemLevel() - 1))
        * Quality * (1. + Positive(AffixStrengthWeight) * Strength)
        * (1. + Positive(UpgradeWeight) * FMath::Max(0, Item.UpgradeLevel));
    return FMath::RoundToInt64(FMath::Clamp(Value, 1., double(MAX_int32)));
}
