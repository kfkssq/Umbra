#include "Audio/UmbraAudioLibrary.h"
#include "Items/UmbraItemInstance.h"

FUmbraAudioContext FUmbraAudioContext::FromInstance(const FUmbraItemInstance& Instance)
{
	auto Context = FromItem(Instance.Definition);
	if (Instance.IsValid()) Context.Rarity = Instance.GetRarity();
	return Context;
}

FUmbraAudioContext FUmbraAudioContext::FromItem(const UUmbraItemDefinition* Item)
{
	FUmbraAudioContext Context;
	if (IsValid(Item))
	{
		Context.Weapon = Item->WeaponType;
		Context.bHasRarity = true;
		Context.Rarity = Item->Rarity;
	}
	return Context;
}

int32 FUmbraAudioEntry::MatchScore(EUmbraAudioEvent InEvent, const FUmbraAudioContext& Context) const
{
	if (Event != InEvent) return INDEX_NONE;
	if (InEvent == EUmbraAudioEvent::DamageImpact)
	{
		if (Match.DamageForm == EUmbraDamageAudioForm::None || Match.DamageForm != Context.DamageForm) return INDEX_NONE;
		if (Match.DamageStyle != EUmbraDamageAudioStyle::Any && Match.DamageStyle != Context.DamageStyle) return INDEX_NONE;
		if (Match.Surface != SurfaceType_Default && Match.Surface != Context.Surface) return INDEX_NONE;
		// Surface specificity outranks style. Legacy skill/weapon/character selectors never participate.
		return (Match.Surface != SurfaceType_Default ? 2 : 0) + (Match.DamageStyle != EUmbraDamageAudioStyle::Any ? 1 : 0);
	}
	int32 Score = 0;
	if (!Match.SkillId.IsNone())
	{
		if (Match.SkillId != Context.SkillId) return INDEX_NONE;
		Score += 8; // An explicit skill sound takes precedence over generic surface/weapon rows.
	}
	if (Match.Weapon != EUmbraWeaponType::Unknown)
	{
		if (Match.Weapon != Context.Weapon) return INDEX_NONE;
		++Score;
	}
	if (Match.bHasRarity)
	{
		if (!Context.bHasRarity || Match.Rarity != Context.Rarity) return INDEX_NONE;
		++Score;
	}
	if (Match.Surface != SurfaceType_Default)
	{
		if (Match.Surface != Context.Surface) return INDEX_NONE;
		++Score;
	}
	if (!Match.CharacterType.IsNone())
	{
		if (Match.CharacterType != Context.CharacterType) return INDEX_NONE;
		++Score;
	}
	return Score;
}

const FUmbraAudioEntry* UUmbraAudioLibrary::Find(EUmbraAudioEvent Event, const FUmbraAudioContext& Context) const
{
	const FUmbraAudioEntry* Best = nullptr;
	int32 BestScore = INDEX_NONE;
	for (const FUmbraAudioEntry& Entry : Events)
	{
		const int32 Score = Entry.MatchScore(Event, Context);
		if (Score > BestScore) { Best = &Entry; BestScore = Score; }
	}
	return Best;
}

#if WITH_EDITOR
#include "Misc/DataValidation.h"
EDataValidationResult UUmbraAudioLibrary::IsDataValid(FDataValidationContext& Context) const
{
	auto Result = Super::IsDataValid(Context);
	TSet<uint32> Keys;
	for (const auto& Entry : Events)
	{
		if (Entry.Event != EUmbraAudioEvent::DamageImpact) continue;
		const auto& M = Entry.Match;
		const uint32 Key = uint32(M.DamageForm) | (uint32(M.DamageStyle) << 8) | (uint32(M.Surface.GetValue()) << 16);
		if (M.DamageForm == EUmbraDamageAudioForm::None || Keys.Contains(Key) || !M.SkillId.IsNone()
			|| !M.CharacterType.IsNone() || M.Weapon != EUmbraWeaponType::Unknown || M.bHasRarity)
		{
			Context.AddError(FText::FromString(TEXT("DamageImpact requires a unique Form/Style/Surface key and no legacy selectors.")));
			Result = EDataValidationResult::Invalid;
		}
		Keys.Add(Key);
	}
	return Result == EDataValidationResult::Invalid ? Result : EDataValidationResult::Valid;
}
#endif
