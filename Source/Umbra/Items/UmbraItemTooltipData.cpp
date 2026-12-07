#include "Items/UmbraItemTooltipData.h"
#include "Items/UmbraUpgradeRules.h"
#include "Items/UmbraItemGeneration.h"
#include "Equipment/UmbraEquipmentEffect.h"
#include "UI/Combat/UmbraCombatStatData.h"
#include "UI/Equipment/UmbraEquipmentTypes.h"
#include "UI/Inventory/UmbraInventoryMenu.h"
#include "Umbra.h"

#define LOCTEXT_NAMESPACE "UmbraItemTooltip"

bool UUmbraTooltipSettings::IsValidThresholds() const
{
	return FMath::IsFinite(S) && FMath::IsFinite(A) && FMath::IsFinite(B) && FMath::IsFinite(C)
		&& S <= MAX_flt && float(S) > float(A) && float(A) > float(B) && float(B) > float(C) && float(C) > 0.f;
}

EUmbraScalingGrade UUmbraTooltipSettings::GradeFor(double Coefficient) const
{
	if (!IsValidThresholds() || !FMath::IsFinite(Coefficient) || Coefficient <= 0.) return EUmbraScalingGrade::None;
	// Authored coefficients are floats; compare against float-representable thresholds at boundaries.
	return float(Coefficient) >= float(S) ? EUmbraScalingGrade::S
		: float(Coefficient) >= float(A) ? EUmbraScalingGrade::A
		: float(Coefficient) >= float(B) ? EUmbraScalingGrade::B
		: float(Coefficient) >= float(C) ? EUmbraScalingGrade::C : EUmbraScalingGrade::D;
}

FText UmbraTooltipFormatting::DamageName(EUmbraWeaponDamageType Type)
{
	switch (Type)
	{
	case EUmbraWeaponDamageType::Slashing: return LOCTEXT("Slashing", "斩击");
	case EUmbraWeaponDamageType::Blunt: return LOCTEXT("Blunt", "钝击");
	case EUmbraWeaponDamageType::Piercing: return LOCTEXT("Piercing", "穿刺");
	case EUmbraWeaponDamageType::Fire: return LOCTEXT("Fire", "火焰");
	case EUmbraWeaponDamageType::Lightning: return LOCTEXT("Lightning", "闪电");
	case EUmbraWeaponDamageType::Cold: return LOCTEXT("Cold", "寒冷");
	case EUmbraWeaponDamageType::Radiant: return LOCTEXT("Radiant", "神圣");
	case EUmbraWeaponDamageType::Poison: return LOCTEXT("Poison", "毒素");
	case EUmbraWeaponDamageType::Shadow: return LOCTEXT("Shadow", "暗影");
	default: return FText::GetEmpty();
	}
}

FText UmbraTooltipFormatting::StatName(FName Id)
{
	if (Id == TEXT("HealthRegen")) return LOCTEXT("HealthRegen", "生命恢复");
	if (Id == TEXT("ResourceRegen")) return LOCTEXT("ResourceRegen", "资源恢复");
	if (Id == TEXT("AbilityHaste")) return LOCTEXT("AbilityHaste", "技能急速");
	if (Id == TEXT("Thorn")) return LOCTEXT("Thorn", "荆棘");
	if (Id == TEXT("DodgeChance")) return LOCTEXT("DodgeChance", "闪避率");
	if (Id == TEXT("BlockChance")) return LOCTEXT("BlockChance", "格挡率");
	if (Id == TEXT("BlockReduction")) return LOCTEXT("BlockReduction", "格挡减伤");
	if (Id == TEXT("ShieldStrength")) return LOCTEXT("ShieldStrength", "护盾强度");
	if (Id == TEXT("HealingBonus")) return LOCTEXT("HealingBonus", "治疗加成");
	if (Id == TEXT("ShieldGeneration")) return LOCTEXT("ShieldGeneration", "护盾生成加成");
	if (Id == TEXT("LuckyHitChance")) return LOCTEXT("LuckyHitChance", "幸运一击几率");
	if (Id == TEXT("Strength")) return LOCTEXT("Strength", "力量");
	if (Id == TEXT("Dexterity")) return LOCTEXT("Dexterity", "敏捷");
	if (Id == TEXT("Intelligence")) return LOCTEXT("Intelligence", "智力");
	if (Id == TEXT("Faith")) return LOCTEXT("Faith", "信仰");
	if (Id == TEXT("MaxHealth")) return LOCTEXT("MaxHealth", "最大生命");
	if (Id == TEXT("MaxResource")) return LOCTEXT("MaxResource", "最大资源");
	if (Id == TEXT("AttackSpeed")) return LOCTEXT("AttackSpeed", "攻击速度");
	if (Id == TEXT("BaseAttackRate")) return LOCTEXT("BaseAttackRate", "基础攻速（次/秒）");
	if (Id == TEXT("CriticalChance")) return LOCTEXT("CriticalChance", "暴击率");
	if (Id == TEXT("Armor")) return LOCTEXT("Armor", "护甲");
	if (Id == TEXT("MagicResistance")) return LOCTEXT("MagicResistance", "魔法抗性");
	if (Id == TEXT("AttackPowerBonus")) return LOCTEXT("AttackPowerBonus", "攻击力");
	if (Id == TEXT("AbilityPowerBonus")) return LOCTEXT("AbilityPowerBonus", "法强");
	if (Id == TEXT("MoveSpeedBonus")) return LOCTEXT("MoveSpeedBonus", "移动速度");
	if (Id == TEXT("CooldownReduction")) return LOCTEXT("CooldownReduction", "冷却缩减");
	if (Id == TEXT("ResourceCostReduction")) return LOCTEXT("ResourceCostReduction", "资源消耗降低");
	if (Id == TEXT("MoveSpeed")) return LOCTEXT("MoveSpeed", "移动速度");
	for (uint8 Index = 0; Index < 9; ++Index)
	{
		const FString Name = StaticEnum<EUmbraWeaponDamageType>()->GetNameStringByValue(Index) + TEXT("Resistance");
		if (Id == FName(*Name)) return FText::Format(LOCTEXT("TypeResistance", "{0}抗性"), DamageName(EUmbraWeaponDamageType(Index)));
	}
	return FText::FromName(Id);
}

FText UmbraTooltipFormatting::StatValue(const FUmbraTooltipStatLine& Line)
{
	const FText Number = UmbraCombatStats::FormatNumber(Line.RawValue, Line.Unit == EUmbraTooltipUnit::Percent, 0, 2);
	const FText Signed = Line.RawValue >= 0. ? FText::Format(LOCTEXT("Plus", "+{0}"), Number) : Number;
	const FText Unit = Line.Unit == EUmbraTooltipUnit::CentimetersPerSecond ? LOCTEXT("SpeedUnit", " cm/s")
		: Line.Unit == EUmbraTooltipUnit::Rating ? LOCTEXT("RatingUnit", " 评分") : FText::GetEmpty();
	return FText::Format(LOCTEXT("StatValue", "{0}{1}"), Signed, Unit);
}

FText UmbraTooltipFormatting::DamageAffixName(const FUmbraDamageBonus& Bonus)
{
	TArray<FString> Conditions;
	if (Bonus.AttackSource == EUmbraBonusAttackSource::BasicAttack) Conditions.Add(LOCTEXT("BasicOnly", "仅普通攻击").ToString());
	if (Bonus.AttackSource == EUmbraBonusAttackSource::Skill) Conditions.Add(LOCTEXT("SkillOnly", "仅技能").ToString());
	if (Bonus.bRequiresCritical) Conditions.Add(LOCTEXT("CriticalOnly", "仅暴击时").ToString());
	if (Bonus.bRequiresVulnerable) Conditions.Add(LOCTEXT("VulnerableOnly", "仅目标易伤时").ToString());
	if (!Bonus.SourceRequirements.IsEmpty())
		Conditions.Add(FText::Format(LOCTEXT("SourceTags", "来源标签条件（高级）：{0}"), FText::FromString(Bonus.SourceRequirements.ToString())).ToString());
	if (!Bonus.TargetRequirements.IsEmpty())
		Conditions.Add(FText::Format(LOCTEXT("TargetTags", "目标标签条件（高级）：{0}"), FText::FromString(Bonus.TargetRequirements.ToString())).ToString());
	TArray<FString> Types;
	for (const auto Type : Bonus.Types) Types.Add(DamageName(Type).ToString());
	const FText TypeText = Types.IsEmpty() ? LOCTEXT("AllDamage", "所有类型伤害")
		: FText::Format(LOCTEXT("Types", "{0}伤害"), FText::FromString(FString::Join(Types, TEXT(" / "))));
	return Conditions.IsEmpty() ? TypeText : FText::Format(LOCTEXT("ConditionalName", "{0}（{1}）"), TypeText,
		FText::FromString(FString::Join(Conditions, TEXT("；"))));
}

FText UmbraTooltipFormatting::Format(const FUmbraTooltipStatLine& Line)
{
	if (!Line.bDamageBonus)
		return FText::Format(LOCTEXT("StatLine", "{0} {1}"), StatValue(Line), StatName(Line.StatId));
	if (Line.DamageBonus.Bucket == EUmbraDamageBucket::Multiplicative)
		return FText::Format(LOCTEXT("SpecialDamageIncrease", "造成的{0}提高{1}"), DamageAffixName(Line.DamageBonus),
			UmbraCombatStats::FormatNumber(Line.RawValue - 1., true, 0, 2));
	return FText::Format(LOCTEXT("OrdinaryDamageIncrease", "{0} {1}"), StatValue(Line), DamageAffixName(Line.DamageBonus));
}

namespace
{
	FUmbraItemTooltipData Failure(EUmbraTooltipResult Result)
	{
		FUmbraItemTooltipData Out;
		Out.Result = Result;
		return Out;
	}
	bool TooltipNonnegative(float Value) { return FMath::IsFinite(Value) && Value >= 0.f; }
	bool TooltipValidSlot(EUmbraEquipmentSlot Slot) { return IsUmbraEquipmentSlotActive(Slot); }
	void AddRolledLine(FUmbraItemTooltipData& Out, const FUmbraAffixIdentity& Identity,
		const TArray<float>& Candidates, int32 Selected, float Value, bool bPreview)
	{
		const bool bSpecial = Identity.Kind == EUmbraAffixKind::Damage && Identity.DamageBonus.Bucket == EUmbraDamageBucket::Multiplicative;
		auto& Line = (bSpecial ? Out.SpecialEffectStats : Out.Stats).AddDefaulted_GetRef();
		Line.AffixId = Identity.AffixId;
		Line.Source = EUmbraTooltipStatSource::RolledAffix;
		Line.bRolled = !bPreview;
		Line.bConfigurationPreview = bPreview;
		Line.CandidateValues = Candidates;
		Line.SelectedTier = Selected;
		Line.RawValue = Value;
		Line.bDamageBonus = Identity.Kind == EUmbraAffixKind::Damage;
		if (Line.bDamageBonus)
		{
			Line.StatId = TEXT("DamageBonus");
			Line.DamageBonus = Identity.DamageBonus;
			Line.DamageBonus.Magnitude = FScalableFloat(Value);
			Line.Unit = bSpecial ? EUmbraTooltipUnit::Factor : EUmbraTooltipUnit::Percent;
		}
		else if (Identity.Kind == EUmbraAffixKind::Primary)
			Line.StatId = FName(*StaticEnum<EUmbraPrimaryAttribute>()->GetNameStringByValue(int64(Identity.Primary)));
		else
		{
			const auto Stat = Identity.Attribute;
			Line.StatId = FName(*StaticEnum<EUmbraEquipmentAffixStat>()->GetNameStringByValue(int64(Stat)));
			Line.Unit = Stat == EUmbraEquipmentAffixStat::AttackSpeed || Stat == EUmbraEquipmentAffixStat::CriticalChance || Stat == EUmbraEquipmentAffixStat::DodgeChance || Stat == EUmbraEquipmentAffixStat::BlockChance || Stat == EUmbraEquipmentAffixStat::BlockReduction || Stat == EUmbraEquipmentAffixStat::ShieldStrength || Stat == EUmbraEquipmentAffixStat::HealingBonus || Stat == EUmbraEquipmentAffixStat::ShieldGeneration || Stat == EUmbraEquipmentAffixStat::LuckyHitChance || Stat == EUmbraEquipmentAffixStat::AttackPowerBonus || Stat == EUmbraEquipmentAffixStat::AbilityPowerBonus || Stat == EUmbraEquipmentAffixStat::MoveSpeedBonus || Stat == EUmbraEquipmentAffixStat::CooldownReduction || Stat == EUmbraEquipmentAffixStat::ResourceCostReduction ? EUmbraTooltipUnit::Percent
				: Stat == EUmbraEquipmentAffixStat::MoveSpeed ? EUmbraTooltipUnit::CentimetersPerSecond
				: (Stat >= EUmbraEquipmentAffixStat::SlashingResistance && Stat <= EUmbraEquipmentAffixStat::ShadowResistance) || Stat == EUmbraEquipmentAffixStat::AbilityHaste ? EUmbraTooltipUnit::Rating : EUmbraTooltipUnit::Points;
		}
		if (Identity.SchoolBudgetGroup.ToString().StartsWith(TEXT("BalanceV1.Resistance"))) Line.Unit = EUmbraTooltipUnit::Percent;
		Line.Text = bPreview ? FText::GetEmpty() : UmbraTooltipFormatting::Format(Line);
	}
	bool ReadInstance(FUmbraItemTooltipData& Out, const FUmbraItemInstance& Instance)
	{
		if (!Instance.IsValid()) return false;
		Out.ItemLevel = Instance.GetItemLevel();
		// Currency tooltips appraise the displayed stack; trade pricing remains per unit.
		Out.GoldValue = Instance.Definition->DefinitionId == TEXT("Currency.Gold") ? Instance.Quantity : Instance.GetGoldValue();
		Out.RequiredLevel = Out.ItemLevel;
		for (auto& Line : Out.Stats)
		{
			if (Line.Source == EUmbraTooltipStatSource::Intrinsic && Line.StatId == TEXT("Armor"))
			{ Line.RawValue = Instance.GetIntrinsicArmor(); Line.Text = UmbraTooltipFormatting::Format(Line); }
			if (Line.Source == EUmbraTooltipStatSource::Intrinsic && Line.StatId == TEXT("MagicResistance"))
			{ Line.RawValue = Instance.GetIntrinsicMagicResistance(); Line.Text = UmbraTooltipFormatting::Format(Line); }
		}
		// Fixed affixes share the same effective values as the equipment GE.
        for (auto* Lines : {&Out.Stats, &Out.SpecialEffectStats})
            for (auto& Line : *Lines)
                if (Line.Source == EUmbraTooltipStatSource::FixedAffix)
                {
                    if (Line.bDamageBonus) Line.RawValue = UUmbraUpgradeRules::ScaleDamage(Line.DamageBonus, Line.RawValue, Instance.GetUpgradeMultiplier());
                    else
                    {
                        const int64 Stat = StaticEnum<EUmbraEquipmentAffixStat>()->GetValueByNameString(Line.StatId.ToString());
                        if (Stat == INDEX_NONE || UUmbraUpgradeRules::Scales(EUmbraEquipmentAffixStat(Stat))) Line.RawValue *= Instance.GetUpgradeMultiplier();
                    }
                    if (Line.bDamageBonus) Line.DamageBonus.Magnitude = FScalableFloat(Line.RawValue);
                    Line.Text = UmbraTooltipFormatting::Format(Line);
                }
        const float WeaponFactor = Instance.GetWeaponLevelFactor();
		Out.TotalBaseDamage *= WeaponFactor;
		Out.TotalMinBaseDamage *= WeaponFactor; Out.TotalMaxBaseDamage *= WeaponFactor;
		for (auto& Channel : Out.DamageChannels)
		{ Channel.MinBaseDamage *= WeaponFactor; Channel.MaxBaseDamage *= WeaponFactor; Channel.BaseDamage *= WeaponFactor; }
		Out.DisplayName = Instance.GetDisplayName();
		Out.Rarity = Instance.GetRarity();
		Out.RarityColor = Instance.GetRarityColor();
		if (Instance.GenerationRulesVersion > 0 && Instance.Definition->GenerationProfile)
			for (const auto& Row : Instance.Definition->GenerationProfile->Rarities)
				if (Row.Rarity == Out.Rarity)
				{
					Out.TooltipTitleBackgroundTexture = Row.TooltipTitleBackgroundTexture;
					Out.bTintRarityBackgrounds = Row.bTintBackgrounds;
					Out.TooltipIconBackgroundTexture = Row.TooltipIconBackgroundTexture;
					break;
				}
		Out.Stats.RemoveAll([](const auto& Line) { return Line.bConfigurationPreview; });
		Out.SpecialEffectStats.RemoveAll([](const auto& Line) { return Line.bConfigurationPreview; });
		for (const auto& Roll : Instance.GetEffectiveAffixes())
		{
			auto DisplayRoll = Roll;
			if (Instance.Definition->GenerationProfile && Instance.Definition->GenerationProfile->Balance
				&& Roll.Kind == EUmbraAffixKind::Attribute && Roll.Attribute >= EUmbraEquipmentAffixStat::SlashingResistance
				&& Roll.Attribute <= EUmbraEquipmentAffixStat::ShadowResistance && !Roll.SchoolBudgetGroup.ToString().StartsWith(TEXT("BalanceV1.Resistance")))
			{
				DisplayRoll.SchoolBudgetGroup = TEXT("BalanceV1.Resistance.Display"); DisplayRoll.Value *= .01f;
				for (auto& Candidate : DisplayRoll.CandidateValues) Candidate *= .01f;
			}
			AddRolledLine(Out, DisplayRoll, DisplayRoll.CandidateValues, DisplayRoll.SelectedTier, DisplayRoll.Value, false);
			if (!(Roll.Kind == EUmbraAffixKind::Damage && Roll.DamageBonus.Bucket == EUmbraDamageBucket::Multiplicative)) Out.Stats.Last().AffixTierId = Roll.AffixTierId;
		}
		return true;
	}
	void AddStat(FUmbraItemTooltipData& Out, FName Id, double Value, EUmbraTooltipStatSource Source, EUmbraTooltipUnit Unit)
	{
		if (Value == 0.) return;
		auto& Line = Out.Stats.AddDefaulted_GetRef();
		Line.StatId = Id;
		Line.RawValue = Value;
		Line.Source = Source;
		Line.Unit = Unit;
		Line.Text = UmbraTooltipFormatting::Format(Line);
	}
	bool ReadWeapon(const UUmbraWeaponProfile* Weapon, FUmbraItemTooltipData& Out)
	{
		if (!Weapon) return true;
		if (!IsValid(Weapon)) return false;
		if (!FMath::IsFinite(Weapon->BaseAttackRate) || Weapon->BaseAttackRate < .25f || Weapon->BaseAttackRate > 3.f) return false;
		const FUmbraScalingGradeOverride Overrides[] = {Weapon->StrengthGrade, Weapon->DexterityGrade, Weapon->IntelligenceGrade, Weapon->FaithGrade};
		Out.Scaling.SetNum(4);
		TSet<EUmbraWeaponDamageType> Types;
		for (const auto& Channel : Weapon->Damage.Channels)
		{
			float Min = 0.f, Max = 0.f;
			if (uint8(Channel.Type) > 8 || Types.Contains(Channel.Type) || !Channel.ResolveRange(Min, Max)) return false;
			const double Mean = (double(Min) + Max) * 0.5;
			Types.Add(Channel.Type);
			TSet<EUmbraPrimaryAttribute> Primaries;
			for (const auto& Term : Channel.Scaling)
			{
				if (uint8(Term.Attribute) > 3 || Primaries.Contains(Term.Attribute) || !TooltipNonnegative(Term.Coefficient)) return false;
				Primaries.Add(Term.Attribute);
				auto& Scaling = Out.Scaling[uint8(Term.Attribute)];
				Scaling.ReferenceCoefficient += Mean * Term.Coefficient;
				Scaling.bHasCurve |= Term.PointCurve != nullptr;
			}
			if (Max == 0.f) continue;
			auto& Damage = Out.DamageChannels.AddDefaulted_GetRef();
			Damage.Type = Channel.Type;
			Damage.Name = UmbraTooltipFormatting::DamageName(Channel.Type);
			Damage.BaseDamage = Mean;
			Damage.MinBaseDamage = Min;
			Damage.MaxBaseDamage = Max;
			Out.TotalBaseDamage += Mean;
			Out.TotalMinBaseDamage += Min;
			Out.TotalMaxBaseDamage += Max;
		}
		if (Out.TotalMaxBaseDamage > MAX_flt) return false;
		Out.DamageChannels.Sort([](const auto& L, const auto& R) { return uint8(L.Type) < uint8(R.Type); });
		for (int32 Index = 0; Index < 4; ++Index)
		{
			if (uint8(Overrides[Index].Grade) > uint8(EUmbraScalingGrade::S)) return false;
			auto& Scaling = Out.Scaling[Index];
			Scaling.Attribute = EUmbraPrimaryAttribute(Index);
			Scaling.ReferenceCoefficient = Out.TotalBaseDamage > 0. ? Scaling.ReferenceCoefficient / Out.TotalBaseDamage : 0.;
			Scaling.bManual = Overrides[Index].bOverride;
			Scaling.Grade = Scaling.bManual ? Overrides[Index].Grade : GetDefault<UUmbraTooltipSettings>()->GradeFor(Scaling.ReferenceCoefficient);
		}
		return true;
	}
	bool SetContext(FUmbraItemTooltipData& Out, const UUmbraEquipmentComponent* Equipment)
	{
		// Materials have no equip requirements, including when an equipment context is bound.
		if (Out.ItemDefinition && (Out.ItemDefinition->ItemCategory == EUmbraItemCategory::Material || Out.ItemDefinition->ItemCategory == EUmbraItemCategory::Currency)
			&& Out.ItemDefinition->AllowedSlots.IsEmpty()) return !Out.bHasTargetSlot;
		if (!Equipment) return true;
		if (!IsValid(Equipment) || !Equipment->IsRegistered()) return false;
		// Client components receive snapshots but never initialize the authority-only GAS
		// requirement evaluator. Keep detail status unknown instead of hiding the item;
		// FromEquipment below still takes the worn aggregate status from the server.
		if (Equipment->GetOwner() && !Equipment->GetOwner()->HasAuthority())
		{
			Out.Requirements.bLevelKnown = Equipment->GetSnapshot().bValid;
			Out.Requirements.CurrentLevel = Equipment->CharacterLevel;
			Out.Requirements.bLevelMet = Equipment->CharacterLevel >= Out.ItemLevel;
			return Out.Requirements.bLevelKnown;
		}
		if (!Equipment->QueryRequirements(Out.ItemDefinition, Out.bHasTargetSlot, Out.TargetSlot, Out.Requirements, Out.ItemLevel)) return false;
		Out.bPrimaryStatusKnown = true;
		Out.bRequirementsMet = Out.Requirements.bPrimariesMet;
		Out.RequirementState = !Out.Requirements.bLevelMet ? EUmbraTooltipRequirementState::LevelTooLow
			: !Out.bRequirementsMet ? EUmbraTooltipRequirementState::PrimaryPenalty : EUmbraTooltipRequirementState::Met;
		Out.bHasEquipmentPenalty = !Out.bRequirementsMet && (Out.bEquipped || Out.Requirements.bLevelMet);
		if (Out.bHasEquipmentPenalty)
			Out.PenaltyText = FText::Format(LOCTEXT("Penalty", "主属性不足：武器基础伤害×{0}，武器缩放×{1}，固有护甲/魔抗×{2}；固定词缀不受惩罚。"),
				UmbraCombatStats::FormatNumber(Out.Requirements.WeaponBaseMultiplier, false, 0, 3),
				UmbraCombatStats::FormatNumber(Out.Requirements.WeaponScalingMultiplier, false, 0, 3),
				UmbraCombatStats::FormatNumber(Out.Requirements.DefenseMultiplier, false, 0, 3));
		return true;
	}
}

FUmbraItemTooltipData UUmbraItemTooltipDataBuilder::FromDefinition(UUmbraItemDefinition* Definition)
{
	if (!IsValid(Definition) || Definition->ItemLevel < 1
		|| uint8(Definition->Rarity) > uint8(EUmbraItemRarity::Unique)
		|| !TooltipNonnegative(Definition->Armor) || !TooltipNonnegative(Definition->MagicResistance) || !TooltipNonnegative(Definition->Weight)
		|| !UUmbraEquipmentEffect::ValidateBonuses(Definition)) return Failure(EUmbraTooltipResult::InvalidDefinition);
	for (float Value : Definition->Requirements.ToArray()) if (!TooltipNonnegative(Value)) return Failure(EUmbraTooltipResult::InvalidDefinition);
	for (float Value : Definition->PrimaryBonuses.ToArray()) if (!TooltipNonnegative(Value)) return Failure(EUmbraTooltipResult::InvalidDefinition);
	for (auto Slot : Definition->GetAllowedEquipmentSlots())
		if (!TooltipValidSlot(Slot) || (Definition->Weapon && Slot != EUmbraEquipmentSlot::MainHand
			&& !(Slot == EUmbraEquipmentSlot::OffHand && Definition->Weapon->Damage.bUseMultiplicativeScaling)))
			return Failure(EUmbraTooltipResult::InvalidDefinition);
	if (!GetDefault<UUmbraTooltipSettings>()->IsValidThresholds()) return Failure(EUmbraTooltipResult::InvalidConfiguration);
	FUmbraItemTooltipData Out;
	Out.ItemDefinition = Definition;
	const auto Display = FUmbraEquipmentItemDisplay::FromDefinition(Definition, FGuid());
	Out.DisplayName = Display.DisplayName;
	Out.Icon = Definition->Icon;
	Out.ItemCategory = Definition->ItemCategory;
	Out.WeaponType = Definition->WeaponType;
	Out.ItemType = UmbraItemClassification::Describe(*Definition, Out.ClassificationWarnings);
	FUmbraItemInstance ValuePreview;
	ValuePreview.Definition = Definition;
	Out.GoldValue = ValuePreview.GetGoldValue();
	for (const FText& Warning : Out.ClassificationWarnings)
		UE_LOG(LogUmbra, Warning, TEXT("Item classification %s: %s"), *Definition->GetPathName(), *Warning.ToString());
	Out.Rarity = Definition->Rarity;
	Out.ItemLevel = Definition->ItemLevel;
	Out.RarityColor = Definition->RarityColor;
	Out.bTintRarityBackgrounds = Definition->bTintRarityBackgrounds;
	Out.TooltipTitleBackgroundTexture = Definition->TooltipTitleBackgroundTexture;
	Out.TooltipIconBackgroundTexture = Definition->TooltipIconBackgroundTexture;
	Out.RequiredLevel = Definition->ItemLevel;
	Out.RequiredPrimaries = Definition->Requirements;
	Out.bEquippingEnabled = Definition->bEquippingEnabled;
	Out.EquippingUnavailableReason = Definition->EquippingUnavailableReason;
	Out.Weight = Definition->Weight;
	Out.FlavorText = Definition->FlavorText;
	if (!ReadWeapon(Definition->Weapon, Out)) return Failure(EUmbraTooltipResult::InvalidDefinition);
	AddStat(Out, TEXT("Armor"), Definition->Armor, EUmbraTooltipStatSource::Intrinsic, EUmbraTooltipUnit::Points);
	AddStat(Out, TEXT("MagicResistance"), Definition->MagicResistance, EUmbraTooltipStatSource::Intrinsic, EUmbraTooltipUnit::Points);
	if (Definition->Weapon) AddStat(Out, TEXT("BaseAttackRate"), Definition->Weapon->BaseAttackRate, EUmbraTooltipStatSource::Intrinsic, EUmbraTooltipUnit::Points);
	const auto Primaries = Definition->PrimaryBonuses.ToArray();
	for (int32 Index = 0; Index < 4; ++Index)
		AddStat(Out, FName(*StaticEnum<EUmbraPrimaryAttribute>()->GetNameStringByValue(Index)), Primaries[Index], EUmbraTooltipStatSource::FixedAffix, EUmbraTooltipUnit::Points);
	for (const auto& Affix : Definition->AttributeBonuses)
	{
		const auto Unit = Affix.Stat == EUmbraEquipmentAffixStat::AttackSpeed || Affix.Stat == EUmbraEquipmentAffixStat::CriticalChance || Affix.Stat == EUmbraEquipmentAffixStat::DodgeChance || Affix.Stat == EUmbraEquipmentAffixStat::BlockChance || Affix.Stat == EUmbraEquipmentAffixStat::BlockReduction || Affix.Stat == EUmbraEquipmentAffixStat::ShieldStrength || Affix.Stat == EUmbraEquipmentAffixStat::HealingBonus || Affix.Stat == EUmbraEquipmentAffixStat::ShieldGeneration || Affix.Stat == EUmbraEquipmentAffixStat::LuckyHitChance || Affix.Stat == EUmbraEquipmentAffixStat::AttackPowerBonus || Affix.Stat == EUmbraEquipmentAffixStat::AbilityPowerBonus || Affix.Stat == EUmbraEquipmentAffixStat::MoveSpeedBonus || Affix.Stat == EUmbraEquipmentAffixStat::CooldownReduction || Affix.Stat == EUmbraEquipmentAffixStat::ResourceCostReduction ? EUmbraTooltipUnit::Percent
			: Affix.Stat == EUmbraEquipmentAffixStat::MoveSpeed ? EUmbraTooltipUnit::CentimetersPerSecond
			: (Affix.Stat >= EUmbraEquipmentAffixStat::SlashingResistance && Affix.Stat <= EUmbraEquipmentAffixStat::ShadowResistance) || Affix.Stat == EUmbraEquipmentAffixStat::AbilityHaste ? EUmbraTooltipUnit::Rating : EUmbraTooltipUnit::Points;
		AddStat(Out, FName(*StaticEnum<EUmbraEquipmentAffixStat>()->GetNameStringByValue(int64(Affix.Stat))), Affix.Magnitude, EUmbraTooltipStatSource::FixedAffix, Unit);
	}
	for (const auto& Bonus : Definition->DamageBonuses)
	{
		auto& Line = (Bonus.Bucket == EUmbraDamageBucket::Multiplicative ? Out.SpecialEffectStats : Out.Stats).AddDefaulted_GetRef();
		Line.StatId = TEXT("DamageBonus");
		Line.bDamageBonus = true;
		Line.DamageBonus = Bonus;
		Line.Source = EUmbraTooltipStatSource::FixedAffix;
		Line.RawValue = Bonus.Magnitude.GetValueAtLevel(1.f);
		Line.Unit = Bonus.Bucket == EUmbraDamageBucket::Additive ? EUmbraTooltipUnit::Percent : EUmbraTooltipUnit::Factor;
		Line.Text = UmbraTooltipFormatting::Format(Line);
	}
	TSet<FName> AffixIds;
	for (const auto& Config : Definition->AffixRollConfigs)
	{
		TArray<float> Candidates;
		if (AffixIds.Contains(Config.AffixId) || !Config.BuildCandidates(Candidates)) return Failure(EUmbraTooltipResult::InvalidDefinition);
		AffixIds.Add(Config.AffixId);
		AddRolledLine(Out, Config, Candidates, INDEX_NONE, 0.f, true);
	}
	Out.bValid = true;
	Out.Result = EUmbraTooltipResult::Success;
	UmbraTooltipFormatting::BuildDisplayText(Out);
	return Out;
}

FUmbraItemTooltipData UUmbraItemTooltipDataBuilder::FromInventory(const FUmbraInventorySnapshot& Snapshot, int32 SlotIndex,
	FGuid ExpectedId, UUmbraItemDefinition* ExpectedDefinition, const UUmbraEquipmentComponent* Equipment,
	bool bHasTargetSlot, EUmbraEquipmentSlot TargetSlot)
{
	if (UUmbraInventoryMenu::ValidateSnapshot(Snapshot) != EUmbraInventoryViewState::Ready) return Failure(EUmbraTooltipResult::InvalidSnapshot);
	if (SlotIndex < 0 || SlotIndex >= Snapshot.Capacity) return Failure(EUmbraTooltipResult::InvalidSlot);
	const auto* Entry = Snapshot.Items.FindByPredicate([SlotIndex](const auto& Item) { return Item.SlotIndex == SlotIndex; });
	if (!ExpectedId.IsValid() || !Entry || Entry->InstanceId != ExpectedId || Entry->Definition != ExpectedDefinition) return Failure(EUmbraTooltipResult::IdentityMismatch);
	auto Out = FromDefinition(Entry->Definition);
	if (!Out.bValid) return Out;
	if (!ReadInstance(Out, Entry->GetInstance())) return Failure(EUmbraTooltipResult::InvalidSnapshot);
	if (bHasTargetSlot && (!TooltipValidSlot(TargetSlot) || !Entry->Definition->CanEquipInSlot(TargetSlot))) return Failure(EUmbraTooltipResult::InvalidSlot);
	Out.Source = EUmbraTooltipSource::Inventory;
	if (Equipment && Equipment->SchoolRules && (Entry->Definition->ItemCategory==EUmbraItemCategory::Accessory || Entry->Definition->AllowedSlots.ContainsByPredicate([](EUmbraEquipmentSlot Slot)
		{ return IsUmbraEquipmentSlotActive(Slot) && !IsUmbraRelicSlot(Slot); })))
		Out.School = Equipment->SchoolRules->Resolve(Entry->GetInstance());
	Out.InstanceId = Entry->InstanceId;
	Out.InventorySlot = SlotIndex;
	Out.bHasTargetSlot = bHasTargetSlot;
	Out.TargetSlot = TargetSlot;
	if (Equipment)
	{
		// Reject a stale inventory identity that has already moved into equipment.
		for (const auto& Worn : Equipment->GetSnapshot().Items)
			if (Worn.InstanceId == ExpectedId) return Failure(EUmbraTooltipResult::IdentityMismatch);
	}
	if (!SetContext(Out, Equipment)) return Failure(EUmbraTooltipResult::ContextUnavailable);
	UmbraTooltipFormatting::BuildDisplayText(Out);
	return Out;
}

FUmbraItemTooltipData UUmbraItemTooltipDataBuilder::FromEquipment(const FUmbraEquipmentSnapshot& Snapshot, EUmbraEquipmentSlot Slot,
	FGuid ExpectedId, UUmbraItemDefinition* ExpectedDefinition, const UUmbraEquipmentComponent* Equipment)
{
	if (!Snapshot.bValid || Snapshot.Revision < 0 || !TooltipNonnegative(Snapshot.EquipLoad)
		|| !TooltipNonnegative(Snapshot.MaxEquipLoad) || uint8(Snapshot.LoadState) > uint8(EUmbraLoadState::Overweight)) return Failure(EUmbraTooltipResult::InvalidSnapshot);
	TSet<FGuid> Ids;
	TSet<EUmbraEquipmentSlot> Slots;
	for (const auto& Entry : Snapshot.Items)
	{
		if (!IsValid(Entry.Definition) || !Entry.InstanceId.IsValid() || !TooltipValidSlot(Entry.Slot)
			|| !Entry.Definition->CanEquipInSlot(Entry.Slot) || Ids.Contains(Entry.InstanceId) || Slots.Contains(Entry.Slot)) return Failure(EUmbraTooltipResult::InvalidSnapshot);
		Ids.Add(Entry.InstanceId);
		Slots.Add(Entry.Slot);
	}
	if (!TooltipValidSlot(Slot)) return Failure(EUmbraTooltipResult::InvalidSlot);
	const auto* Entry = Snapshot.Items.FindByPredicate([Slot](const auto& Item) { return Item.Slot == Slot; });
	if (!ExpectedId.IsValid() || !Entry || Entry->InstanceId != ExpectedId || Entry->Definition != ExpectedDefinition) return Failure(EUmbraTooltipResult::IdentityMismatch);
	if (Equipment)
	{
		const auto Live = Equipment->GetSnapshot();
		const auto* LiveEntry = Live.Items.FindByPredicate([Slot](const auto& Item) { return Item.Slot == Slot; });
		if (!Live.bValid || Live.Revision != Snapshot.Revision || !LiveEntry || LiveEntry->InstanceId != ExpectedId
			|| LiveEntry->Definition != ExpectedDefinition || LiveEntry->bRequirementsMet != Entry->bRequirementsMet) return Failure(EUmbraTooltipResult::IdentityMismatch);
	}
	auto Out = FromDefinition(Entry->Definition);
	if (!Out.bValid) return Out;
	if (!ReadInstance(Out, Entry->GetInstance())) return Failure(EUmbraTooltipResult::InvalidSnapshot);
	Out.Source = EUmbraTooltipSource::Equipment;
	if (Equipment && Equipment->SchoolRules && (!IsUmbraRelicSlot(Slot) || Entry->Definition->ItemCategory==EUmbraItemCategory::Accessory))
		Out.School = Equipment->SchoolRules->Resolve(Entry->GetInstance());
	Out.InstanceId = Entry->InstanceId;
	Out.bEquipped = true;
	Out.bHasTargetSlot = true;
	Out.TargetSlot = Slot;
	if (!SetContext(Out, Equipment)) return Failure(EUmbraTooltipResult::ContextUnavailable);
	// Snapshot is authoritative for worn aggregate status. Unavailable details remain explicitly unknown.
	Out.bPrimaryStatusKnown = true;
	Out.bRequirementsMet = Entry->bRequirementsMet;
	Out.bHasEquipmentPenalty = !Entry->bRequirementsMet;
	if (!Out.Requirements.bKnown && Out.bHasEquipmentPenalty) Out.PenaltyText = LOCTEXT("UnknownPenalty", "主属性不足，存在装备惩罚；当前上下文无法读取惩罚倍率。");
	UmbraTooltipFormatting::BuildDisplayText(Out);
	return Out;
}

#undef LOCTEXT_NAMESPACE
