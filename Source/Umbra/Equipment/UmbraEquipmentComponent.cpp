#include "Equipment/UmbraEquipmentComponent.h"
#include "Items/UmbraUpgradeRules.h"
#include "Equipment/UmbraEquipmentEffect.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Stats/UmbraWeaponScalingRules.h"
#include "Net/UnrealNetwork.h"
#include "Umbra.h"

namespace
{
	bool IsEquipmentNonnegative(float Value) { return FMath::IsFinite(Value) && Value >= 0.f; }
	bool Ratio(float Value) { return IsEquipmentNonnegative(Value) && Value <= 1.f; }
	bool ValidSlot(EUmbraEquipmentSlot Slot) { return IsUmbraEquipmentSlotActive(Slot); }
}

UUmbraEquipmentComponent::UUmbraEquipmentComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
	SetIsReplicatedByDefault(true);
}

FUmbraSchoolResult UUmbraEquipmentComponent::ReadFirstAccessorySchool() const
{
    if(!SchoolRules || !Snapshot.bValid)return {};
    for(const auto& Entry:Snapshot.Items)
        if(IsUmbraRelicSlot(Entry.Slot) && Entry.Definition && Entry.Definition->ItemCategory==EUmbraItemCategory::Accessory)
            return SchoolRules->Resolve(Entry.GetInstance());
    return {};
}

FUmbraSchoolResult UUmbraEquipmentComponent::ReadSchool(EUmbraEquipmentSlot Slot) const
{
	if (!SchoolRules || !Snapshot.bValid || IsUmbraRelicSlot(Slot) || !IsUmbraEquipmentSlotActive(Slot)) return {};
	for (const auto& Entry : Snapshot.Items)
		if (Entry.Slot == Slot) return SchoolRules->Resolve(Entry.GetInstance());
	return {};
}

void UUmbraEquipmentComponent::Initialize(UUmbraAbilitySystemComponent* ASC)
{
	if (!bEnableEquipment || !ASC || ASC->GetOwnerActor() != GetOwner()
		|| !ASC->IsOwnerActorAuthoritative() || !ASC->IsActorInfoReady()) return;
	if (BoundASC.Get() == ASC) { Refresh(); return; }
	auto* Power = GetOwner()->FindComponentByClass<UUmbraDerivedStatsComponent>();
	if (!Power || !Power->IsDerivedPowerActive() || Power->IsPublishing() || Power->EquipmentOwner.IsValid()
		|| CharacterLevel < 1 || !Ratio(UnmetWeaponBaseMultiplier) || !Ratio(UnmetWeaponScalingMultiplier)
		|| !Ratio(UnmetDefenseMultiplier) || !IsEquipmentNonnegative(BaseCapacity) || !IsEquipmentNonnegative(CapacityPerStrength)
		|| !Ratio(LightThreshold) || !Ratio(MediumThreshold) || LightThreshold > MediumThreshold)
	{
		UE_LOG(LogUmbra, Error, TEXT("Equipment requires active derived stats and valid startup settings."));
		return;
	}
	BoundASC = ASC;
	Derived = Power;
	Power->EquipmentOwner = this;
	RemovedHandle = ASC->OnAnyGameplayEffectRemovedDelegate().AddUObject(this, &ThisClass::OnEffectRemoved);
	Refresh();
	// Re-registration restores complete instances, never the definition-only creation path.
	for (int32 Index = SuspendedItems.Num() - 1; Index >= 0; --Index)
	{
		const auto Saved = SuspendedItems[Index];
		const auto Result = EquipInstance(Saved.Slot, Saved.GetInstance());
		if (Result == EUmbraEquipResult::Success || Result == EUmbraEquipResult::AppliedInvalid) SuspendedItems.RemoveAt(Index);
		else UE_LOG(LogUmbra, Error, TEXT("Equipment restore failed for %s; complete instance retained."), *Saved.InstanceId.ToString());
	}
}

void UUmbraEquipmentComponent::OnRegister()
{
	Super::OnRegister();
	if (!GetOwner() || !GetOwner()->HasAuthority() || SuspendedItems.IsEmpty()) return;
	auto* ASC = GetOwner()->FindComponentByClass<UUmbraAbilitySystemComponent>();
	auto* Power = GetOwner()->FindComponentByClass<UUmbraDerivedStatsComponent>();
	if (Power) Power->Initialize(ASC);
	Initialize(ASC);
}

bool UUmbraEquipmentComponent::CanMutate() const
{
	return BoundASC.IsValid() && BoundASC->IsOwnerActorAuthoritative() && BoundASC->IsActorInfoReady()
		&& Derived.IsValid() && Derived->IsDerivedPowerActive() && !Derived->IsPublishing() && !bUpdating;
}

bool UUmbraEquipmentComponent::IsReadyForCombat() const
{
	return !bUpdating && BoundASC.IsValid() && Snapshot.bValid;
}

bool UUmbraEquipmentComponent::ValidateItem(const UUmbraItemDefinition* Item) const
{
	if (!IsValid(Item) || Item->ItemLevel < 1 || Item->GetAllowedEquipmentSlots().IsEmpty()
		|| !IsEquipmentNonnegative(Item->Armor) || !IsEquipmentNonnegative(Item->MagicResistance) || !IsEquipmentNonnegative(Item->Weight)) return false;
	for (const auto Slot : Item->GetAllowedEquipmentSlots())
		if (!ValidSlot(Slot) || (Item->Weapon && Slot != EUmbraEquipmentSlot::MainHand
			&& !(Slot == EUmbraEquipmentSlot::OffHand && Item->Weapon->Damage.bUseMultiplicativeScaling
				&& IsEquipmentNonnegative(OffhandWeaponContribution)))) return false;
	for (const float Value : Item->Requirements.ToArray()) if (!IsEquipmentNonnegative(Value)) return false;
	for (const float Value : Item->PrimaryBonuses.ToArray()) if (!IsEquipmentNonnegative(Value)) return false;
	if (!UUmbraEquipmentEffect::ValidateBonuses(Item)) return false;
	if (Item->Weapon)
	{
		if (!FMath::IsFinite(Item->Weapon->BaseAttackRate) || Item->Weapon->BaseAttackRate < .25f || Item->Weapon->BaseAttackRate > 3.f) return false;
		FUmbraDerivedStatsSnapshot Check;
		if (!Derived->Calculate(Item->Weapon->Damage, Check)) return false;
	}
	return true;
}

EUmbraEquipResult UUmbraEquipmentComponent::Equip(EUmbraEquipmentSlot Slot, UUmbraItemDefinition* Item, FGuid InstanceId)
{
	// Legacy definition-only grants remain valid for fixed gear; random gear must be created first.
	if (IsValid(Item) && (!Item->AffixRollConfigs.IsEmpty() || Item->GenerationProfile)) return EUmbraEquipResult::InvalidItem;
	FUmbraItemInstance Instance;
	Instance.Definition = Item;
	Instance.InstanceId = InstanceId;
	if (!Instance.UpgradeLegacy()) return EUmbraEquipResult::InvalidItem;
	// Preserve the legacy fixed-item replacement API. Random instances require the complete API.
	const auto* Existing = Snapshot.Items.FindByPredicate([Slot](const auto& Entry) { return Entry.Slot == Slot; });
	if (Existing && !Existing->RolledAffixes.IsEmpty()) return EUmbraEquipResult::InvalidItem;
	FUmbraEquippedItem Replaced;
	return EquipInstance(Slot, Instance, &Replaced);
}

EUmbraEquipResult UUmbraEquipmentComponent::EquipInstance(EUmbraEquipmentSlot Slot, const FUmbraItemInstance& Instance, FUmbraEquippedItem* ReplacedItem)
{
	if (ReplacedItem) *ReplacedItem = FUmbraEquippedItem();
	auto* Item = Instance.Definition.Get();
	const auto InstanceId = Instance.InstanceId;
	if (!CanMutate()) return EUmbraEquipResult::NotReady;
	if (!Instance.IsValid()) return EUmbraEquipResult::InvalidItem;
	if (!Item->bEquippingEnabled) return EUmbraEquipResult::EquippingUnavailable;
	if (!InstanceId.IsValid() || !ValidateItem(Item)) return EUmbraEquipResult::InvalidItem;
	if (!ValidSlot(Slot) || !Item->CanEquipInSlot(Slot)) return EUmbraEquipResult::WrongSlot;
	if (CharacterLevel < Instance.GetItemLevel()) return EUmbraEquipResult::LevelTooLow;
	for (const auto& Existing : Snapshot.Items)
		if (Existing.InstanceId == InstanceId) return EUmbraEquipResult::DuplicateInstance;
	const auto* Previous = Snapshot.Items.FindByPredicate([Slot](const auto& Entry) { return Entry.Slot == Slot; });
	// Do not silently discard a complete instance through a replacement with no return destination.
	if (Previous && !ReplacedItem) return EUmbraEquipResult::InvalidItem;
	const FUmbraEquippedItem PreviousItem = Previous ? *Previous : FUmbraEquippedItem();

	// Keep the old handle until the incoming GE is accepted. No partial replacement on rejection.
	bUpdating = true;
	Derived->bEquipmentUpdating = true;
	auto Context = BoundASC->MakeEffectContext();
	Context.AddSourceObject(Item);
	const auto Spec = BoundASC->MakeOutgoingSpec(UUmbraEquipmentEffect::StaticClass(), 1.f, Context);
	const auto Tags = UUmbraEquipmentEffect::MagnitudeTags();
	const auto Bonuses = Item->PrimaryBonuses.ToArray();
	for (const auto Tag : Tags) Spec.Data->SetSetByCallerMagnitude(Tag, 0.f);
	for (int32 Index = 0; Index < 4; ++Index) Spec.Data->SetSetByCallerMagnitude(Tags[Index], Bonuses[Index] * Instance.GetUpgradeMultiplier());
	// Intrinsic defense is filled only after excluding the new handle for requirements.
	for (const auto& Affix : Item->AttributeBonuses)
		Spec.Data->SetSetByCallerMagnitude(Tags[UUmbraEquipmentEffect::AffixIndex(Affix.Stat)], Affix.Magnitude * (UUmbraUpgradeRules::Scales(Affix.Stat) ? Instance.GetUpgradeMultiplier() : 1.f));
	if (!UUmbraEquipmentEffect::ApplyRolledAffixes(*Spec.Data.Get(), Instance.GetEffectiveAffixes(), Instance.GetUpgradeMultiplier()))
	{
		Derived->bEquipmentUpdating = false;
		bUpdating = false;
		return EUmbraEquipResult::InvalidItem;
	}
	const auto NewHandle = BoundASC->ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
	if (!BoundASC->GetActiveGameplayEffect(NewHandle))
	{
		Derived->bEquipmentUpdating = false;
		bUpdating = false;
		Refresh();
		return EUmbraEquipResult::EffectRejected;
	}
	const auto OldHandle = Handles.FindRef(Slot);
	Handles.Add(Slot, NewHandle);
	Snapshot.Items.RemoveAll([Slot](const FUmbraEquippedItem& Entry) { return Entry.Slot == Slot; });
	FUmbraEquippedItem& Entry = Snapshot.Items.AddDefaulted_GetRef();
	Entry.Slot = Slot;
	Entry.SetInstance(Instance);
	if (OldHandle.IsValid()) BoundASC->RemoveActiveGameplayEffect(OldHandle);
	if (ReplacedItem) *ReplacedItem = PreviousItem;
	Derived->bEquipmentUpdating = false;
	bUpdating = false;
	Refresh();
	return Snapshot.bValid ? EUmbraEquipResult::Success : EUmbraEquipResult::AppliedInvalid;
}

EUmbraUnequipResult UUmbraEquipmentComponent::TryUnequipInstance(EUmbraEquipmentSlot Slot, FGuid ExpectedInstanceId, FUmbraEquippedItem& RemovedItem)
{
	RemovedItem = FUmbraEquippedItem();
	if (!GetOwner() || !GetOwner()->HasAuthority()) return EUmbraUnequipResult::AuthorityRequired;
	if (!CanMutate()) return EUmbraUnequipResult::NotReady;
	if (!ValidSlot(Slot)) return EUmbraUnequipResult::InvalidSlot;
	const auto* Entry = Snapshot.Items.FindByPredicate([Slot](const FUmbraEquippedItem& Item) { return Item.Slot == Slot; });
	if (!Entry) return EUmbraUnequipResult::EmptySlot;
	if (!ExpectedInstanceId.IsValid() || Entry->InstanceId != ExpectedInstanceId) return EUmbraUnequipResult::StaleInstance;
	const FUmbraEquippedItem Previous = *Entry;
	if (!Unequip(Slot)) return EUmbraUnequipResult::Failed;
	RemovedItem = Previous;
	return Snapshot.bValid ? EUmbraUnequipResult::Success : EUmbraUnequipResult::AppliedInvalid;
}

bool UUmbraEquipmentComponent::Unequip(EUmbraEquipmentSlot Slot)
{
	if (!CanMutate() || !Handles.Contains(Slot)) return false;
	bUpdating = true;
	Derived->bEquipmentUpdating = true;
	const auto Handle = Handles.FindAndRemoveChecked(Slot);
	Snapshot.Items.RemoveAll([Slot](const FUmbraEquippedItem& Entry) { return Entry.Slot == Slot; });
	BoundASC->RemoveActiveGameplayEffect(Handle);
	Derived->bEquipmentUpdating = false;
	bUpdating = false;
	Refresh();
	return true;
}

void UUmbraEquipmentComponent::Refresh()
{
	if (bUpdating) { bDirty = true; return; }
	if (!CanMutate()) return;
	TGuardValue<bool> Guard(bUpdating, true);
	const auto Attributes = UUmbraEquipmentEffect::Attributes();
	const auto Tags = UUmbraEquipmentEffect::MagnitudeTags();
	int32 Pass = 0;
	do
	{
		bDirty = false;
		Derived->bEquipmentUpdating = true;
		Snapshot.bValid = true;
		double Weight = 0.;
		UUmbraWeaponProfile* Weapon = nullptr;
		float BaseMultiplier = 1.f, ScalingMultiplier = 1.f;
		int32 UpgradeLevel = 0;
		Derived->OffhandWeapon = nullptr;
		Derived->OffhandFactor = 0.f;
		Derived->OffhandUpgradeLevel = 0;
		for (auto& Entry : Snapshot.Items)
		{
			const auto Handle = Handles.FindRef(Entry.Slot);
			const auto* Effect = BoundASC->GetActiveGameplayEffect(Handle);
			if (!Effect || !ValidateItem(Entry.Definition)) { Snapshot.bValid = false; continue; }
			const auto* Item = Entry.Definition.Get();
			FUmbraEquipmentRequirementsPreview Requirements;
			Entry.bRequirementsMet = ReadRequirements(Item, Handle, Requirements, Entry.GetInstance().GetItemLevel()) && Requirements.bPrimariesMet;
			const float DefenseMultiplier = Entry.bRequirementsMet ? 1.f : UnmetDefenseMultiplier;
			TMap<FGameplayTag, float> Defense;
			Defense.Add(Tags[4], Entry.GetInstance().GetIntrinsicArmor() * DefenseMultiplier);
			Defense.Add(Tags[5], Entry.GetInstance().GetIntrinsicMagicResistance() * DefenseMultiplier);
			// Requirement penalties affect intrinsic defenses, never fixed affixes.
			for (const auto& Affix : Item->AttributeBonuses)
			{
				if (Affix.Stat == EUmbraEquipmentAffixStat::Armor) Defense[Tags[4]] += Affix.Magnitude * Entry.GetInstance().GetUpgradeMultiplier();
				if (Affix.Stat == EUmbraEquipmentAffixStat::MagicResistance) Defense[Tags[5]] += Affix.Magnitude * Entry.GetInstance().GetUpgradeMultiplier();
			}
			// Avoid dirtying GAS for an unchanged requirement result.
			for (const auto& Roll : Entry.GetInstance().GetEffectiveAffixes())
			{
				if (Roll.Kind != EUmbraAffixKind::Attribute) continue;
				if (Roll.Attribute == EUmbraEquipmentAffixStat::Armor) Defense[Tags[4]] += Roll.Value;
				if (Roll.Attribute == EUmbraEquipmentAffixStat::MagicResistance) Defense[Tags[5]] += Roll.Value;
			}
			if (Effect->Spec.GetSetByCallerMagnitude(Tags[4], false) != Defense[Tags[4]]
				|| Effect->Spec.GetSetByCallerMagnitude(Tags[5], false) != Defense[Tags[5]])
				BoundASC->UpdateActiveGameplayEffectSetByCallerMagnitudes(Handle, Defense);
			Weight += Item->Weight;
			if (Entry.Slot == EUmbraEquipmentSlot::MainHand && Item->Weapon)
			{
				Weapon = Item->Weapon;
				UpgradeLevel = Entry.GetInstance().UpgradeLevel;
				BaseMultiplier = Entry.bRequirementsMet ? 1.f : UnmetWeaponBaseMultiplier;
				ScalingMultiplier = Entry.bRequirementsMet ? 1.f : UnmetWeaponScalingMultiplier;
				if (Weapon->Damage.bUseMultiplicativeScaling)
				{
					Snapshot.bValid &= UUmbraWeaponScalingRules::EvaluateRequirementEfficiency(
						Requirements.CurrentPrimaries, Item->Requirements.ToArray(), BaseMultiplier);
					ScalingMultiplier = BaseMultiplier;
				}
				// GAS power is normalized before merging hands; slow offhands cannot exploit a fast main hand.
				BaseMultiplier *= Entry.GetInstance().GetWeaponLevelFactor() * Weapon->BaseAttackRate;
				ScalingMultiplier *= Entry.GetInstance().GetWeaponLevelFactor() * Weapon->BaseAttackRate;
			}
			if (Entry.Slot == EUmbraEquipmentSlot::OffHand && Item->Weapon)
			{
				float Efficiency = 0.f;
				Snapshot.bValid &= UUmbraWeaponScalingRules::EvaluateRequirementEfficiency(
					Requirements.CurrentPrimaries, Item->Requirements.ToArray(), Efficiency);
				Derived->OffhandWeapon = Item->Weapon;
				Derived->OffhandUpgradeLevel = Entry.GetInstance().UpgradeLevel;
				Derived->OffhandFactor = Efficiency * OffhandWeaponContribution * Entry.GetInstance().GetWeaponLevelFactor() * Item->Weapon->BaseAttackRate;
			}
		}
		const double Capacity = double(BaseCapacity) + double(CapacityPerStrength) * BoundASC->GetNumericAttribute(Attributes[0]);
		Snapshot.bValid &= FMath::IsFinite(Capacity) && Capacity >= 0. && Capacity <= MAX_flt && Weight <= MAX_flt;
		if (Snapshot.bValid)
		{
			Snapshot.EquipLoad = float(Weight);
			Snapshot.MaxEquipLoad = float(Capacity);
			Snapshot.LoadState = Weight > Capacity ? EUmbraLoadState::Overweight
				: Weight <= Capacity * LightThreshold ? EUmbraLoadState::Light
				: Weight <= Capacity * MediumThreshold ? EUmbraLoadState::Medium : EUmbraLoadState::Heavy;
			Snapshot.bValid = Derived->SetEquipmentWeapon(Weapon, BaseMultiplier, ScalingMultiplier, UpgradeLevel);
		}
		Derived->bEquipmentUpdating = false;
		if (Snapshot.bValid) Derived->Refresh();
		Snapshot.bValid &= Derived->GetSnapshot().bValid;
		Snapshot.Revision = Snapshot.Revision == MAX_int32 ? 1 : Snapshot.Revision + 1;
		// Mutations are rejected inside this notification; primary changes request another pass.
		OnEquipmentChanged.Broadcast(Snapshot);
		++Pass;
	} while (bDirty && Pass < 8);
	if (bDirty) Snapshot.bValid = false;
	if (!Snapshot.bValid) UE_LOG(LogUmbra, Error, TEXT("Equipment snapshot invalid; combat blocked until inputs recover."));
	if (bDirty) OnEquipmentChanged.Broadcast(Snapshot);
}

void UUmbraEquipmentComponent::OnEffectRemoved(const FActiveGameplayEffect& Effect)
{
	for (const auto& Pair : Handles)
		if (Pair.Value == Effect.Handle) { Refresh(); return; }
}

bool UUmbraEquipmentComponent::ReadRequirements(const UUmbraItemDefinition* Item,
	FActiveGameplayEffectHandle Excluded, FUmbraEquipmentRequirementsPreview& Out, int32 InstanceLevel) const
{
	Out = FUmbraEquipmentRequirementsPreview();
	if (!IsValid(Item) || !BoundASC.IsValid() || !BoundASC->IsActorInfoReady()) return false;
	FGameplayTagContainer OwnedTags;
	BoundASC->GetOwnedGameplayTags(OwnedTags);
	TArray<FActiveGameplayEffectHandle> Ignore;
	if (Excluded.IsValid()) Ignore.Add(Excluded);
	const auto Attributes = UUmbraEquipmentEffect::Attributes();
	const auto Required = Item->Requirements.ToArray();
	Out.CurrentLevel = CharacterLevel;
	Out.bLevelKnown = true;
	Out.bLevelMet = CharacterLevel >= InstanceLevel;
	Out.bPrimariesMet = true;
	for (int32 Index = 0; Index < 4; ++Index)
	{
		const float Value = BoundASC->GetFilteredAttributeValue(Attributes[Index], FGameplayTagRequirements(), OwnedTags, Ignore);
		if (!FMath::IsFinite(Value)) { Out = FUmbraEquipmentRequirementsPreview(); return false; }
		// Filtered aggregators bypass the AttributeSet's nonnegative clamp.
		Out.CurrentPrimaries.Add(FMath::Max(0.f, Value));
		Out.PrimaryMet.Add(Out.CurrentPrimaries.Last() >= Required[Index]);
		Out.bPrimariesMet &= Out.PrimaryMet.Last();
	}
	Out.bKnown = true;
	Out.WeaponBaseMultiplier = Out.bPrimariesMet ? 1.f : UnmetWeaponBaseMultiplier;
	Out.WeaponScalingMultiplier = Out.bPrimariesMet ? 1.f : UnmetWeaponScalingMultiplier;
	if (Item->Weapon && Item->Weapon->Damage.bUseMultiplicativeScaling)
	{
		if (!UUmbraWeaponScalingRules::EvaluateRequirementEfficiency(Out.CurrentPrimaries, Required, Out.WeaponBaseMultiplier)) return false;
		Out.WeaponScalingMultiplier = Out.WeaponBaseMultiplier;
	}
	Out.DefenseMultiplier = Out.bPrimariesMet ? 1.f : UnmetDefenseMultiplier;
	return true;
}

bool UUmbraEquipmentComponent::QueryRequirements(const UUmbraItemDefinition* Item, bool bHasTargetSlot,
	EUmbraEquipmentSlot TargetSlot, FUmbraEquipmentRequirementsPreview& Out, int32 InstanceLevel) const
{
	Out = FUmbraEquipmentRequirementsPreview();
	if ((InstanceLevel != INDEX_NONE && InstanceLevel < 1) || !IsReadyForCombat() || !ValidateItem(Item)
		|| (bHasTargetSlot && (!ValidSlot(TargetSlot) || !Item->CanEquipInSlot(TargetSlot)))) return false;
	return ReadRequirements(Item, bHasTargetSlot ? Handles.FindRef(TargetSlot) : FActiveGameplayEffectHandle(), Out,
		InstanceLevel == INDEX_NONE ? Item->ItemLevel : InstanceLevel);
}

void UUmbraEquipmentComponent::Shutdown()
{
	bUpdating = true;
	if (Derived.IsValid()) Derived->bEquipmentUpdating = true;
	if (auto* ASC = BoundASC.Get())
	{
		ASC->OnAnyGameplayEffectRemovedDelegate().Remove(RemovedHandle);
		for (const auto& Pair : Handles) ASC->RemoveActiveGameplayEffect(Pair.Value);
	}
	Handles.Reset();
	Snapshot = FUmbraEquipmentSnapshot();
	if (Derived.IsValid()) { Derived->OffhandWeapon = nullptr; Derived->OffhandFactor = 0.f; }
	if (Derived.IsValid() && Derived->EquipmentOwner.Get() == this)
	{
		Derived->SetEquipmentWeapon(nullptr, 1.f, 1.f);
		Derived->EquipmentOwner.Reset();
		Derived->bEquipmentUpdating = false;
		Derived->Refresh();
	}
	Derived.Reset();
	BoundASC.Reset();
	bUpdating = false;
	// Views must discard stale equipment even if the component is removed without a pawn change.
	OnEquipmentChanged.Broadcast(Snapshot);
}
void UUmbraEquipmentComponent::EndPlay(const EEndPlayReason::Type Reason) { Shutdown(); Super::EndPlay(Reason); }
void UUmbraEquipmentComponent::OnUnregister()
{
	if (GetOwner() && GetOwner()->HasAuthority()) SuspendedItems.Append(Snapshot.Items);
	Shutdown();
	Super::OnUnregister();
}
void UUmbraEquipmentComponent::OnRep_Snapshot() { OnEquipmentChanged.Broadcast(Snapshot); }
void UUmbraEquipmentComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME_CONDITION(UUmbraEquipmentComponent, Snapshot, COND_OwnerOnly);
	DOREPLIFETIME_CONDITION(UUmbraEquipmentComponent, CharacterLevel, COND_OwnerOnly);
}

EUmbraEquipResult UUmbraEquipmentComponent::MoveRelic(FGuid InstanceId, EUmbraEquipmentSlot Target)
{
	if (!CanMutate()) return EUmbraEquipResult::NotReady;
	auto* Source = Snapshot.Items.FindByPredicate([InstanceId](const auto& Entry) { return Entry.InstanceId == InstanceId; });
	if (!InstanceId.IsValid() || !Source) return EUmbraEquipResult::InvalidItem;
	if (!IsUmbraRelicSlot(Source->Slot) || !IsUmbraRelicSlot(Target)) return EUmbraEquipResult::WrongSlot;
	const auto Origin = Source->Slot;
	if (Origin == Target) return EUmbraEquipResult::Success;
	auto* Destination = Snapshot.Items.FindByPredicate([Target](const auto& Entry) { return Entry.Slot == Target; });
	if (!Source->Definition->CanEquipInSlot(Target) || (Destination && !Destination->Definition->CanEquipInSlot(Origin))) return EUmbraEquipResult::WrongSlot;
	const auto SourceHandle = Handles.FindRef(Origin);
	const auto TargetHandle = Handles.FindRef(Target);
	Source->Slot = Target;
	if (Destination) Destination->Slot = Origin;
	Handles.Remove(Origin);
	Handles.Add(Target, SourceHandle);
	if (Destination) Handles.Add(Origin, TargetHandle);
	Refresh();
	return Snapshot.bValid ? EUmbraEquipResult::Success : EUmbraEquipResult::AppliedInvalid;
}
