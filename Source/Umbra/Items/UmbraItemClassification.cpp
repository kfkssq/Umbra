#include "Items/UmbraItemClassification.h"
#include "Items/UmbraItemDefinition.h"

#define LOCTEXT_NAMESPACE "UmbraItemClassification"

FText UmbraItemClassification::CategoryName(EUmbraItemCategory Category)
{
	switch (Category)
	{
	case EUmbraItemCategory::Weapon: return LOCTEXT("Weapon", "武器");
	case EUmbraItemCategory::Armor: return LOCTEXT("Armor", "装备");
	case EUmbraItemCategory::Accessory: return LOCTEXT("Accessory", "饰品");
	case EUmbraItemCategory::Consumable:
	case EUmbraItemCategory::Currency:
	case EUmbraItemCategory::Misc: return LOCTEXT("Misc", "其他");
	case EUmbraItemCategory::Material: return LOCTEXT("Material", "材料");
	default: return LOCTEXT("Unknown", "物品");
	}
}

EUmbraItemCategory UmbraItemClassification::DisplayCategory(const UUmbraItemDefinition& Item)
{
    if (Item.ItemCategory == EUmbraItemCategory::Currency || Item.ItemCategory == EUmbraItemCategory::Consumable || Item.ItemCategory == EUmbraItemCategory::Misc) return EUmbraItemCategory::Misc;
    if (Item.ItemCategory == EUmbraItemCategory::Material) return EUmbraItemCategory::Material;
    if (Item.ItemCategory == EUmbraItemCategory::Accessory) return EUmbraItemCategory::Accessory;
    if (Item.ItemCategory == EUmbraItemCategory::Weapon || (Item.ItemCategory == EUmbraItemCategory::Unknown && Item.Weapon)) return EUmbraItemCategory::Weapon;
    if (Item.AllowedSlots.Contains(EUmbraEquipmentSlot::MainHand) || Item.AllowedSlots.Contains(EUmbraEquipmentSlot::OffHand)) return EUmbraItemCategory::Weapon;
    if (Item.AllowedSlots.ContainsByPredicate([](EUmbraEquipmentSlot S) { return IsUmbraRelicSlot(S); })) return EUmbraItemCategory::Accessory;
    if (!Item.AllowedSlots.IsEmpty()) return EUmbraItemCategory::Armor;
    return Item.ItemCategory == EUmbraItemCategory::Armor ? EUmbraItemCategory::Armor : EUmbraItemCategory::Misc;
}

FText UmbraItemClassification::WeaponTypeName(EUmbraWeaponType Type)
{
	switch (Type)
	{
	case EUmbraWeaponType::OneHandedSword: return LOCTEXT("OneHandedSword", "单手剑");
	case EUmbraWeaponType::TwoHandedSword: return LOCTEXT("TwoHandedSword", "重剑");
	case EUmbraWeaponType::Dagger: return LOCTEXT("Dagger", "匕首");
	case EUmbraWeaponType::Rapier: return LOCTEXT("Rapier", "刺剑");
	case EUmbraWeaponType::OneHandedAxe: return LOCTEXT("OneHandedAxe", "单手斧");
	case EUmbraWeaponType::TwoHandedAxe: return LOCTEXT("TwoHandedAxe", "重斧");
	case EUmbraWeaponType::OneHandedMace: return LOCTEXT("OneHandedMace", "单手锤");
	case EUmbraWeaponType::TwoHandedMace: return LOCTEXT("TwoHandedMace", "重锤");
	case EUmbraWeaponType::Spear: return LOCTEXT("Spear", "长枪");
	case EUmbraWeaponType::Halberd: return LOCTEXT("Halberd", "长戟");
	case EUmbraWeaponType::Staff: return LOCTEXT("Staff", "法杖");
	case EUmbraWeaponType::Wand: return LOCTEXT("Wand", "魔杖");
	case EUmbraWeaponType::Bow: return LOCTEXT("Bow", "弓");
	case EUmbraWeaponType::Crossbow: return LOCTEXT("Crossbow", "弩");
	case EUmbraWeaponType::Katana: return LOCTEXT("Katana", "刀");
	case EUmbraWeaponType::Twinblade: return LOCTEXT("Twinblade", "双头剑");
	case EUmbraWeaponType::HeavyThrustingSword: return LOCTEXT("HeavyThrustingSword", "重刺剑");
	case EUmbraWeaponType::Flail: return LOCTEXT("Flail", "连枷");
	case EUmbraWeaponType::Scythe: return LOCTEXT("Scythe", "镰刀");
	case EUmbraWeaponType::Fist: return LOCTEXT("Fist", "拳套");
	case EUmbraWeaponType::Claw: return LOCTEXT("Claw", "爪");
	case EUmbraWeaponType::Whip: return LOCTEXT("Whip", "软鞭");
	case EUmbraWeaponType::ColossalWeapon: return LOCTEXT("ColossalWeapon", "特大武器");
	case EUmbraWeaponType::Ballista: return LOCTEXT("Ballista", "弩炮");
	case EUmbraWeaponType::SacredSeal: return LOCTEXT("SacredSeal", "圣印记");
	case EUmbraWeaponType::SmallShield: return LOCTEXT("SmallShield", "小盾");
	case EUmbraWeaponType::MediumShield: return LOCTEXT("MediumShield", "中盾");
	case EUmbraWeaponType::Greatshield: return LOCTEXT("Greatshield", "大盾");
	case EUmbraWeaponType::Torch: return LOCTEXT("Torch", "火把");
	case EUmbraWeaponType::HandToHand: return LOCTEXT("HandToHand", "格斗术");
	case EUmbraWeaponType::PerfumeBottle: return LOCTEXT("PerfumeBottle", "调香瓶");
	case EUmbraWeaponType::ThrustingShield: return LOCTEXT("ThrustingShield", "突刺盾");
	case EUmbraWeaponType::ThrowingBlade: return LOCTEXT("ThrowingBlade", "投掷剑");
	case EUmbraWeaponType::BackhandBlade: return LOCTEXT("BackhandBlade", "反手剑");
	case EUmbraWeaponType::LightGreatsword: return LOCTEXT("LightGreatsword", "轻大剑");
	case EUmbraWeaponType::GreatKatana: return LOCTEXT("GreatKatana", "大刀");
	case EUmbraWeaponType::BeastClaw: return LOCTEXT("BeastClaw", "兽爪");
	default: return LOCTEXT("GenericWeapon", "武器");
	}
}

FText UmbraItemClassification::Describe(const UUmbraItemDefinition& Item, TArray<FText>& Warnings)
{
	Warnings.Reset();
	const bool bValidCategory = uint8(Item.ItemCategory) <= uint8(EUmbraItemCategory::Currency);
	const bool bValidType = uint8(Item.WeaponType) <= uint8(EUmbraWeaponType::BeastClaw);
	const bool bUnknown = !bValidCategory || Item.ItemCategory == EUmbraItemCategory::Unknown;
	const bool bProfile = IsValid(Item.Weapon);
	const bool bSpecific = bValidType && Item.WeaponType != EUmbraWeaponType::Unknown;
	const bool bWeaponCategory = Item.ItemCategory == EUmbraItemCategory::Weapon;
	if (!bValidCategory || !bValidType) Warnings.Add(LOCTEXT("InvalidEnum", "分类枚举值无效；使用可靠的通用类型显示。"));
	if (bWeaponCategory && !bProfile && Item.bEquippingEnabled) Warnings.Add(LOCTEXT("MissingProfile", "ItemCategory为Weapon，但缺少WeaponProfile；分类不会生成武器伤害。"));
	if (bSpecific && ((!bUnknown && !bWeaponCategory) || (bUnknown && !bProfile)))
		Warnings.Add(LOCTEXT("WrongWeaponType", "非武器分类配置了具体WeaponType；忽略具体武器标题，请核对资产分类。"));
	if (bProfile && !bUnknown && !bWeaponCategory)
		Warnings.Add(LOCTEXT("ConflictingProfile", "非武器分类配置了WeaponProfile；分类仅展示，不改变现有装备或伤害规则。"));
	const auto Group = DisplayCategory(Item);
	if (Group == EUmbraItemCategory::Armor)
	{
		if (Item.EquipmentTemplate == TEXT("Light")) return LOCTEXT("LightArmor", "装备 · 轻甲");
		if (Item.EquipmentTemplate == TEXT("Medium")) return LOCTEXT("MediumArmor", "装备 · 中甲");
		if (Item.EquipmentTemplate == TEXT("Heavy")) return LOCTEXT("HeavyArmor", "装备 · 重甲");
	}
	if (bSpecific && Group == EUmbraItemCategory::Weapon)
		return FText::Format(LOCTEXT("WeaponCategoryType", "{0} · {1}"), CategoryName(Group), WeaponTypeName(Item.WeaponType));
	return CategoryName(Group);
}

#undef LOCTEXT_NAMESPACE
