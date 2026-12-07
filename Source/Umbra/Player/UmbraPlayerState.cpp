// Copyright Epic Games, Inc. All Rights Reserved.

#include "Player/UmbraPlayerState.h"
#include "Player/UmbraSurvivalComponent.h"
#include "Skills/UmbraSurvivalAbility.h"
#include "Player/UmbraProgressionComponent.h"
#include "Umbra.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "Items/UmbraItemGeneration.h"

#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/UmbraGameplayAbility.h"
#include "AbilitySystem/Abilities/UmbraBasicAttackAbility.h"
#include "Skills/UmbraSweepAbility.h"

AUmbraPlayerState::AUmbraPlayerState()
{
    SurvivalComponent=CreateDefaultSubobject<UUmbraSurvivalComponent>(TEXT("SurvivalComponent"));
	ProgressionComponent = CreateDefaultSubobject<UUmbraProgressionComponent>(TEXT("ProgressionComponent"));
	AbilitySystemComponent = CreateDefaultSubobject<UUmbraAbilitySystemComponent>(TEXT("AbilitySystemComponent"));
	AttributeSet = CreateDefaultSubobject<UUmbraAttributeSet>(TEXT("AttributeSet"));
	DerivedStatsComponent = CreateDefaultSubobject<UUmbraDerivedStatsComponent>(TEXT("DerivedStatsComponent"));
	EquipmentComponent = CreateDefaultSubobject<UUmbraEquipmentComponent>(TEXT("EquipmentComponent"));
	InventoryComponent = CreateDefaultSubobject<UUmbraInventoryComponent>(TEXT("InventoryComponent"));

	SetNetUpdateFrequency(100.0f);
}

UAbilitySystemComponent* AUmbraPlayerState::GetAbilitySystemComponent() const
{
	return AbilitySystemComponent;
}

void AUmbraPlayerState::BeginPlay()
{
	Super::BeginPlay();
	InitializeInventory();
}

EUmbraInventoryResult AUmbraPlayerState::AcceptLootInstance(const FUmbraItemInstance& Instance)
{
	if (!HasAuthority()) return EUmbraInventoryResult::AuthorityRequired;
	if (bTransferInProgress || !IsValid(InventoryComponent) || !IsValid(EquipmentComponent)
		|| !EquipmentComponent->IsReadyForCombat()) return EUmbraInventoryResult::NotReady;
	TGuardValue<bool> Guard(bTransferInProgress, true);
	for (const auto& Entry : EquipmentComponent->GetSnapshot().Items)
		if (Entry.InstanceId == Instance.InstanceId) return EUmbraInventoryResult::DuplicateInstance;
	return InventoryComponent->AddInstance(Instance);
}

void AUmbraPlayerState::InitializeInventory()
{
	if (!HasAuthority() || bInitialInventoryGranted || !InventoryComponent
		|| !InventoryComponent->GetSnapshot().bReady || InventoryComponent->IsPublishing()) return;
	// Mark before broadcasting AddItem events; repeated initialization cannot grant another copy.
	bInitialInventoryGranted = true;
	for (const auto& Reference : InitialInventoryItems)
	{
		auto* Definition = Reference.LoadSynchronous();
		if (!Definition)
		{
			UE_LOG(LogUmbra, Warning, TEXT("Initial inventory item could not load: %s"), *Reference.ToString());
			continue;
		}
		EUmbraInventoryResult Result;
		if (Definition->GenerationProfile)
		{
			FUmbraGenerationContext Context;
			Context.SourceLevel = FMath::Max(1, Definition->ItemLevel);
			FUmbraItemInstance Instance;
			FString Error;
			if (!UmbraItemGeneration::Generate(this, Definition, Context, FMath::Rand(), FGuid::NewGuid(), Instance, Error))
			{
				UE_LOG(LogUmbra, Warning, TEXT("Initial generated item failed for %s: %s"), *Reference.ToString(), *Error);
				continue;
			}
			Result = InventoryComponent->AddInstance(Instance);
		}
		else Result = InventoryComponent->AddItem(Definition, FGuid::NewGuid());
		if (Result != EUmbraInventoryResult::Success)
			UE_LOG(LogUmbra, Warning, TEXT("Initial inventory grant failed for %s: %s"), *Reference.ToString(), *UEnum::GetValueAsString(Result));
	}
}

const UUmbraBasicAttackAbility* AUmbraPlayerState::GetPrimaryAttackAbilityDefaults() const
{
	for (const TSubclassOf<UUmbraGameplayAbility>& AbilityClass : InitialAbilities)
	{
		if (AbilityClass && AbilityClass->IsChildOf(UUmbraBasicAttackAbility::StaticClass()))
		{
			return Cast<UUmbraBasicAttackAbility>(AbilityClass.GetDefaultObject());
		}
	}
	return nullptr;
}

void AUmbraPlayerState::GrantInitialAbilities()
{
	if (!HasAuthority() || bInitialAbilitiesGranted || !AbilitySystemComponent)
	{
		return;
	}

	for (const TSubclassOf<UUmbraGameplayAbility>& AbilityClass : InitialAbilities)
	{
		if (AbilityClass)
		{
			AbilitySystemComponent->GiveAbility(FGameplayAbilitySpec(AbilityClass, 1));
		}
	}

	TSet<FGameplayTag> GrantedInputs;
	TSet<FName> GrantedSkills;
	for (const FUmbraSkillSlot& Slot : InitialSkillSlots)
	{
		FString Reason;
		if (!Slot.Definition || !Slot.Definition->Validate(Reason) || !Slot.InputTag.IsValid()
			|| GrantedInputs.Contains(Slot.InputTag) || GrantedSkills.Contains(Slot.Definition->SkillId))
		{
			UE_LOG(LogUmbra, Warning, TEXT("Skill slot rejected: %s %s"), *GetNameSafe(Slot.Definition), *Reason);
			continue;
		}
		// Prototype: every equipped skill starts usable; points purchase subsequent ranks only.
        const bool Survival=Slot.Definition->Execution==EUmbraSkillExecution::HealingPotion || Slot.Definition->Execution==EUmbraSkillExecution::BlinkDash;
		FGameplayAbilitySpec Spec(Survival?UUmbraSurvivalAbility::StaticClass():UUmbraSweepAbility::StaticClass(), 1, INDEX_NONE, Slot.Definition);
		Spec.GetDynamicSpecSourceTags().AddTag(Slot.InputTag);
		AbilitySystemComponent->GiveAbility(Spec);
		GrantedInputs.Add(Slot.InputTag);
		GrantedSkills.Add(Slot.Definition->SkillId);
	}
	bInitialAbilitiesGranted = true;
}

void AUmbraPlayerState::InitializeAttributes()
{
	AbilitySystemComponent->InitializeAttributes(InitialAttributesEffect, bUseDebugInitialAttributes ? &DebugInitialAttributes : nullptr);
	ProgressionComponent->InitializeGrowth();
	DerivedStatsComponent->Initialize(AbilitySystemComponent);
	EquipmentComponent->Initialize(AbilitySystemComponent);
}

namespace
{
	EUmbraTransferResult MapEquipResult(EUmbraEquipResult Result)
	{
		switch (Result)
		{
		case EUmbraEquipResult::Success: return EUmbraTransferResult::Success;
		case EUmbraEquipResult::AppliedInvalid: return EUmbraTransferResult::AppliedInvalid;
		case EUmbraEquipResult::NotReady: return EUmbraTransferResult::NotReady;
		case EUmbraEquipResult::InvalidItem: return EUmbraTransferResult::InvalidItem;
		case EUmbraEquipResult::EquippingUnavailable: return EUmbraTransferResult::EquippingUnavailable;
		case EUmbraEquipResult::WrongSlot: return EUmbraTransferResult::InvalidSlot;
		case EUmbraEquipResult::LevelTooLow: return EUmbraTransferResult::LevelTooLow;
		case EUmbraEquipResult::DuplicateInstance: return EUmbraTransferResult::DuplicateInstance;
		case EUmbraEquipResult::EffectRejected: return EUmbraTransferResult::EffectRejected;
		}
		return EUmbraTransferResult::TransferFailed;
	}

	EUmbraTransferResult MapUnequipResult(EUmbraUnequipResult Result)
	{
		switch (Result)
		{
		case EUmbraUnequipResult::Success: return EUmbraTransferResult::Success;
		case EUmbraUnequipResult::AppliedInvalid: return EUmbraTransferResult::AppliedInvalid;
		case EUmbraUnequipResult::NotReady: return EUmbraTransferResult::NotReady;
		case EUmbraUnequipResult::AuthorityRequired: return EUmbraTransferResult::AuthorityRequired;
		case EUmbraUnequipResult::InvalidSlot: return EUmbraTransferResult::InvalidSlot;
		case EUmbraUnequipResult::EmptySlot: return EUmbraTransferResult::NotFound;
		case EUmbraUnequipResult::StaleInstance: return EUmbraTransferResult::NotFound;
		case EUmbraUnequipResult::Locked: return EUmbraTransferResult::NotFound;
		case EUmbraUnequipResult::Failed: return EUmbraTransferResult::TransferFailed;
		}
		return EUmbraTransferResult::TransferFailed;
	}
}

EUmbraTransferResult AUmbraPlayerState::EquipFromInventory(EUmbraEquipmentSlot Slot, FGuid InstanceId)
{
	if (!HasAuthority()) return EUmbraTransferResult::AuthorityRequired;
	if (!InventoryComponent || !EquipmentComponent) return EUmbraTransferResult::NotReady;
	if (bTransferInProgress || InventoryComponent->IsPublishing()) return EUmbraTransferResult::NotReady;
	TGuardValue<bool> TransferGuard(bTransferInProgress, true);
	if (!IsUmbraEquipmentSlotActive(Slot)) return EUmbraTransferResult::InvalidSlot;
	if (!InstanceId.IsValid()) return EUmbraTransferResult::InvalidIdentity;

	const FUmbraInventorySnapshot InvSnap = InventoryComponent->GetSnapshot();
	if (!InvSnap.bReady || !EquipmentComponent->IsReadyForCombat()) return EUmbraTransferResult::NotReady;

	const FUmbraInventoryItem* Item = InvSnap.Items.FindByPredicate(
		[InstanceId](const FUmbraInventoryItem& Entry) { return Entry.InstanceId == InstanceId; });
	if (!Item) return EUmbraTransferResult::NotFound;
	if (!IsValid(Item->Definition)) return EUmbraTransferResult::InvalidItem;

	const auto EquipSnap = EquipmentComponent->GetSnapshot();
	const auto* Previous = EquipSnap.Items.FindByPredicate([Slot](const auto& Entry) { return Entry.Slot == Slot; });
	if (Previous && InvSnap.Items.ContainsByPredicate([Previous](const auto& Entry) { return Entry.InstanceId == Previous->InstanceId; }))
		return EUmbraTransferResult::DuplicateInstance;
	FUmbraEquippedItem Replaced;
	EUmbraTransferResult Mapped;
	{
		// Reserve storage during GAS callbacks; replacement uses the original cell even in a full bag.
		TGuardValue<bool> StorageGuard(InventoryComponent->bPublishing, true);
		Mapped = MapEquipResult(EquipmentComponent->EquipInstance(Slot, Item->GetInstance(), &Replaced));
		if (Mapped != EUmbraTransferResult::Success && Mapped != EUmbraTransferResult::AppliedInvalid) return Mapped;
		if (Replaced.InstanceId.IsValid())
		{
			auto& Cell = *InventoryComponent->Snapshot.Items.FindByPredicate([InstanceId](const auto& Entry) { return Entry.InstanceId == InstanceId; });
			Cell.SetInstance(Replaced.GetInstance());
			InventoryComponent->KnownInstances.Add(Replaced.InstanceId, Replaced.GetInstance());
		}
		else InventoryComponent->Snapshot.Items.RemoveAll([InstanceId](const auto& Entry) { return Entry.InstanceId == InstanceId; });
	}
	InventoryComponent->Publish();
	return Mapped;
}

EUmbraTransferResult AUmbraPlayerState::UnequipToInventory(EUmbraEquipmentSlot Slot, FGuid ExpectedInstanceId, FUmbraInventoryItem& OutReturnedItem)
{
	return UnequipToInventorySlot(Slot, ExpectedInstanceId, INDEX_NONE, OutReturnedItem);
}

EUmbraInventoryResult AUmbraPlayerState::MoveInventoryItem(FGuid InstanceId, int32 TargetSlot)
{
	if (!HasAuthority()) return EUmbraInventoryResult::AuthorityRequired;
	if (!InventoryComponent || bTransferInProgress) return EUmbraInventoryResult::NotReady;
	TGuardValue<bool> Guard(bTransferInProgress, true);
	return InventoryComponent->MoveItem(InstanceId, TargetSlot);
}

EUmbraTransferResult AUmbraPlayerState::UnequipToInventorySlot(EUmbraEquipmentSlot Slot, FGuid ExpectedInstanceId, int32 TargetSlot, FUmbraInventoryItem& OutReturnedItem)
{
	OutReturnedItem = FUmbraInventoryItem();
	if (!HasAuthority()) return EUmbraTransferResult::AuthorityRequired;
	if (!InventoryComponent || !EquipmentComponent) return EUmbraTransferResult::NotReady;
	if (bTransferInProgress || InventoryComponent->IsPublishing()) return EUmbraTransferResult::NotReady;
	TGuardValue<bool> TransferGuard(bTransferInProgress, true);
	if (!IsUmbraEquipmentSlotActive(Slot)) return EUmbraTransferResult::InvalidSlot;
	if (!ExpectedInstanceId.IsValid()) return EUmbraTransferResult::InvalidIdentity;

	const FUmbraInventorySnapshot InvSnap = InventoryComponent->GetSnapshot();
	if (!InvSnap.bReady || !EquipmentComponent->IsReadyForCombat()) return EUmbraTransferResult::NotReady;
	if (InvSnap.Items.Num() >= InvSnap.Capacity) return EUmbraTransferResult::InventoryFull;
	if (TargetSlot < INDEX_NONE || TargetSlot >= InvSnap.Capacity) return EUmbraTransferResult::InvalidSlot;
	if (TargetSlot != INDEX_NONE && InvSnap.Items.ContainsByPredicate([TargetSlot](const auto& Item) { return Item.SlotIndex == TargetSlot; }))
		return EUmbraTransferResult::SlotOccupied;

	const FUmbraEquipmentSnapshot EquipSnap = EquipmentComponent->GetSnapshot();
	const FUmbraEquippedItem* Entry = EquipSnap.Items.FindByPredicate(
		[Slot](const FUmbraEquippedItem& Equipped) { return Equipped.Slot == Slot; });
	if (!Entry || !Entry->InstanceId.IsValid() || Entry->InstanceId != ExpectedInstanceId) return EUmbraTransferResult::NotFound;
	if (InvSnap.Items.ContainsByPredicate([Entry](const FUmbraInventoryItem& Existing) { return Existing.InstanceId == Entry->InstanceId; }))
	{
		return EUmbraTransferResult::DuplicateInstance;
	}

	FUmbraEquippedItem RemovedEquip;
	const EUmbraUnequipResult UnequipResult = EquipmentComponent->TryUnequipInstance(Slot, ExpectedInstanceId, RemovedEquip);
	const EUmbraTransferResult Mapped = MapUnequipResult(UnequipResult);
	if (Mapped != EUmbraTransferResult::Success && Mapped != EUmbraTransferResult::AppliedInvalid) return Mapped;

	if (InventoryComponent->AddInstance(RemovedEquip.GetInstance(), TargetSlot) != EUmbraInventoryResult::Success)
	{
		if (EquipmentComponent->EquipInstance(Slot, RemovedEquip.GetInstance()) != EUmbraEquipResult::Success)
		{
			UE_LOG(LogUmbra, Error, TEXT("UnequipToInventory rollback failed; instance %s may be lost."), *RemovedEquip.InstanceId.ToString());
		}
		return EUmbraTransferResult::TransferFailed;
	}

	// Keep the snapshot alive until its entry is copied; a pointer into a temporary snapshot dangles.
	const auto ReturnedSnapshot = InventoryComponent->GetSnapshot();
	const FUmbraInventoryItem* Stored = ReturnedSnapshot.Items.FindByPredicate(
		[&RemovedEquip](const FUmbraInventoryItem& Existing) { return Existing.InstanceId == RemovedEquip.InstanceId; });
	if (Stored) OutReturnedItem = *Stored;
	else OutReturnedItem.SetInstance(RemovedEquip.GetInstance());
	return Mapped;
}

EUmbraTransferResult AUmbraPlayerState::MoveEquippedRelic(FGuid InstanceId, EUmbraEquipmentSlot Target)
{
	if (!HasAuthority()) return EUmbraTransferResult::AuthorityRequired;
	if (!EquipmentComponent || !InventoryComponent || bTransferInProgress || InventoryComponent->IsPublishing()) return EUmbraTransferResult::NotReady;
	TGuardValue<bool> Guard(bTransferInProgress, true);
	return MapEquipResult(EquipmentComponent->MoveRelic(InstanceId, Target));
}
