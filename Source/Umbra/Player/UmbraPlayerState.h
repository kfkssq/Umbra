// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystem/UmbraDebugInitialAttributes.h"
#include "AbilitySystemInterface.h"
#include "GameFramework/PlayerState.h"
#include "Equipment/UmbraEquipmentSlot.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "UmbraPlayerState.generated.h"

class UUmbraProgressionComponent;
class UUmbraAbilitySystemComponent;
class UUmbraAttributeSet;
class UUmbraGameplayAbility;
class UUmbraBasicAttackAbility;
class UGameplayEffect;
class UUmbraDerivedStatsComponent;
class UUmbraEquipmentComponent;
class UUmbraInventoryComponent;

/** Result of an atomic inventory <-> equipment transfer. Never leaves an item duplicated or dropped. */
UENUM(BlueprintType)
enum class EUmbraTransferResult : uint8
{
	Success,
	NotReady,
	AuthorityRequired,
	InvalidSlot,
	InvalidIdentity,
	InvalidItem,
	LevelTooLow,
	NotFound,
	SlotOccupied,
	InventoryFull,
	DuplicateInstance,
	EffectRejected,
	AppliedInvalid,
	TransferFailed,
	SlotSelectionRequired,
	Pending,
	StaleRequest,
	EquippingUnavailable
};

/** Persistent replicated owner of a player's ability system and attributes. */
UCLASS(Blueprintable, Config = Game)
class UMBRA_API AUmbraPlayerState : public APlayerState, public IAbilitySystemInterface
{
	GENERATED_BODY()

public:
	AUmbraPlayerState();
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Survival") TObjectPtr<class UUmbraSurvivalComponent> SurvivalComponent;
	/** Authored identity, independent of equipped weapons and current abilities. */
	/** Authored hero identity; empty keeps the session player-name fallback. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Identity") FText CharacterDisplayName;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Identity") FText CharacterClassName;
	/** Optional class artwork; null preserves existing widget-authored portraits. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Identity") TObjectPtr<class UTexture2D> CharacterPortrait;
	/** Static portrait crop: normalized left, top, right, bottom. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Identity") FVector4 CharacterPortraitUV = FVector4(0,0,1,1);
	/** Optional character-specific rigs; unset preserves the existing character's UI configuration. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Identity") TSubclassOf<AActor> PortraitCaptureClass;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Identity") TSubclassOf<AActor> FullBodyPreviewClass;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Character Identity") TObjectPtr<class UMaterialInterface> DynamicPortraitMaterial;
	UFUNCTION(BlueprintPure, Category="Progression") UUmbraProgressionComponent* GetProgressionComponent() const { return ProgressionComponent; }

	virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;
	void GrantInitialAbilities();
	void InitializeAttributes();
	/** Once per authoritative PlayerState, independent of ASC and menu lifetime. */
	void InitializeInventory();
	/** Trusted world-loot transfer; shares the existing equipment/inventory transaction guard. */
	EUmbraInventoryResult AcceptLootInstance(const FUmbraItemInstance& Instance);
	/** Config defaults -> PlayerState Blueprint override. Each entry creates one distinct instance. */
	UPROPERTY(EditDefaultsOnly, Config, BlueprintReadOnly, Category = "Inventory")
	TArray<TSoftObjectPtr<UUmbraItemDefinition>> InitialInventoryItems;
	/** Per-slot input binding is separate from the immutable skill definition. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Skills")
	TArray<FUmbraSkillSlot> InitialSkillSlots;

	/** Player-owned ASC. Use it to bind attribute change delegates or apply Gameplay Effects. */
	UFUNCTION(BlueprintPure, Category = "Ability System")
	UUmbraAbilitySystemComponent* GetUmbraAbilitySystemComponent() const { return AbilitySystemComponent; }
	/** Read-only shared attribute set for Blueprint UI/inspection. Mutate through Gameplay Effects. */
	UFUNCTION(BlueprintPure, Category = "Ability System|Attributes")
	UUmbraAttributeSet* GetAttributeSet() const { return AttributeSet; }
	/** The configured primary attack CDO supplies the same 1x period used by combat. */
	const UUmbraBasicAttackAbility* GetPrimaryAttackAbilityDefaults() const;

	/** Equip by identity; displaced equipment returns to the incoming item's inventory cell. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Inventory|Transfer")
	EUmbraTransferResult EquipFromInventory(EUmbraEquipmentSlot Slot, FGuid InstanceId);

	/** Unequip an item and return it to the inventory. Requires an empty cell; rolls back on failure. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category = "Inventory|Transfer")
	EUmbraTransferResult UnequipToInventory(EUmbraEquipmentSlot Slot, FGuid ExpectedInstanceId, FUmbraInventoryItem& OutReturnedItem);
	EUmbraTransferResult UnequipToInventorySlot(EUmbraEquipmentSlot Slot, FGuid ExpectedInstanceId, int32 TargetSlot, FUmbraInventoryItem& OutReturnedItem);
	EUmbraInventoryResult MoveInventoryItem(FGuid InstanceId, int32 TargetSlot);
	EUmbraTransferResult MoveEquippedRelic(FGuid InstanceId, EUmbraEquipmentSlot Target);

	UFUNCTION(BlueprintPure, Category = "Inventory")
	UUmbraInventoryComponent* GetInventoryComponent() const { return InventoryComponent; }
	UFUNCTION(BlueprintPure, Category = "Equipment")
	UUmbraEquipmentComponent* GetEquipmentComponent() const { return EquipmentComponent; }

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Progression", meta=(AllowPrivateAccess="true")) TObjectPtr<UUmbraProgressionComponent> ProgressionComponent;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Inventory", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UUmbraInventoryComponent> InventoryComponent;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Equipment", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UUmbraEquipmentComponent> EquipmentComponent;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Derived Stats", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UUmbraDerivedStatsComponent> DerivedStatsComponent;
	/** Instant GE containing initial stats; omit Health/Resource (filled afterwards). */
	UPROPERTY(EditDefaultsOnly, Category = "Ability System")
	TSubclassOf<UGameplayEffect> InitialAttributesEffect;

	/** Development tuning override applied after InitialAttributesEffect, once on authority. */
	UPROPERTY(EditAnywhere, Category = "Ability System|Debug Attributes")
	bool bUseDebugInitialAttributes = false;

	UPROPERTY(EditAnywhere, Category = "Ability System|Debug Attributes", meta = (EditCondition = "bUseDebugInitialAttributes"))
	FUmbraDebugInitialAttributes DebugInitialAttributes;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Ability System", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UUmbraAbilitySystemComponent> AbilitySystemComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Ability System", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UUmbraAttributeSet> AttributeSet;

	/** Abilities granted once by Authority for this PlayerState. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Ability System", meta = (AllowPrivateAccess = "true"))
	TArray<TSubclassOf<UUmbraGameplayAbility>> InitialAbilities;

	bool bInitialAbilitiesGranted = false;
	bool bTransferInProgress = false;
	bool bInitialInventoryGranted = false;
};

