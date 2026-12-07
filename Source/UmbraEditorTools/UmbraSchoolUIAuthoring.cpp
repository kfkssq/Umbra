#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Equipment/UmbraSchoolRules.h"
#include "Items/UmbraItemGeneration.h"

bool UUmbraSkillEditorLibrary::AddItemSchoolRow(UBlueprint* Blueprint)
{
	auto* BP = Cast<UWidgetBlueprint>(Blueprint);
	if (!BP || !BP->WidgetTree) return false;
	auto* Type = Cast<UTextBlock>(BP->WidgetTree->FindWidget(TEXT("ItemTypeText")));
	auto* Parent = Type ? Cast<UVerticalBox>(Type->GetParent()) : nullptr;
	if (!Parent) return false;
	BP->Modify(); BP->WidgetTree->Modify(); Parent->Modify();
	auto* School = Cast<UTextBlock>(BP->WidgetTree->FindWidget(TEXT("SchoolText")));
	if (!School)
	{
		School = BP->WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("SchoolText"));
		Parent->AddChildToVerticalBox(School);
	}
	School->Modify(); School->SetFont(Type->GetFont());
	School->SetText(FText::FromString(TEXT("学派：火焰")));
	if (auto* OldSlot = Cast<UVerticalBoxSlot>(Type->Slot))
		if (auto* NewSlot = Cast<UVerticalBoxSlot>(School->Slot)) NewSlot->SetPadding(OldSlot->GetPadding());
	FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP); return true;
}

bool UUmbraSkillEditorLibrary::BuildPrototypeSchoolReferences(UUmbraSchoolRules* Rules, const TArray<UUmbraAffixDefinition*>& Affixes)
{
	if (!Rules) return false;
	TArray<FUmbraSchoolReference> Rows;
	for (const auto* Affix : Affixes)
	{
		if (!IsValid(Affix)) continue;
		for (const auto& Tier : Affix->Tiers)
		{
			auto Values = Tier.Values; Values.AffixId = Affix->AffixId;
			int32 Element = INDEX_NONE;
			const bool bResistance = Values.Kind == EUmbraAffixKind::Attribute;
			if (bResistance && Values.Attribute >= EUmbraEquipmentAffixStat::FireResistance && Values.Attribute <= EUmbraEquipmentAffixStat::ShadowResistance)
				Element = int32(Values.Attribute) - int32(EUmbraEquipmentAffixStat::FireResistance);
			else if (Values.Kind == EUmbraAffixKind::Damage)
			{
				const auto& B = Values.DamageBonus;
				if (B.Bucket == EUmbraDamageBucket::Additive && B.AttackSource == EUmbraBonusAttackSource::Any
					&& !B.bRequiresCritical && !B.bRequiresVulnerable && B.SourceRequirements.IsEmpty() && B.TargetRequirements.IsEmpty()
					&& B.Types.Num() == 1 && B.Types[0] >= EUmbraWeaponDamageType::Fire && B.Types[0] <= EUmbraWeaponDamageType::Shadow)
					Element = int32(B.Types[0]) - int32(EUmbraWeaponDamageType::Fire);
			}
			if (Element == INDEX_NONE) continue;
			TArray<float> Candidates;
			if (!Values.BuildCandidates(Candidates) || Candidates.IsEmpty()) return false;
			const float Reference = Candidates.Last();
			if (!FMath::IsFinite(Reference) || Reference <= 0.f) return false;
			for (int32 Index = 0; Index < Candidates.Num(); ++Index)
			{
				const auto Type = EUmbraWeaponDamageType(Element + int32(EUmbraWeaponDamageType::Fire));
				const auto* Existing = Rows.FindByPredicate([&](const auto& R) { return R.Element == Type && R.bResistance == bResistance && R.AffixTierId == Tier.TierId && R.SelectedTier == Index; });
				if (Existing) { if (Existing->ReferenceValue != Reference) return false; continue; }
				auto& Row = Rows.AddDefaulted_GetRef(); Row.Element = Type; Row.bResistance = bResistance;
				Row.AffixTierId = Tier.TierId; Row.SelectedTier = Index; Row.ReferenceValue = Reference;
			}
		}
	}
	if (Rows.IsEmpty()) return false;
	Rules->Modify(); Rules->References = MoveTemp(Rows); Rules->MarkPackageDirty(); return true;
}

#include "Player/UmbraPlayerState.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "UI/Items/UmbraItemTooltip.h"
#include "Engine/World.h"
#include "Skills/UmbraSkillProjectile.h"
#include "UObject/UnrealType.h"

FString UUmbraSkillEditorLibrary::ReadSchoolProjectileSnapshot(AActor* Projectile)
{
 if(!IsValid(Projectile)||!Projectile->IsA<AUmbraSkillProjectile>()||Projectile->GetWorld()->WorldType!=EWorldType::PIE)return {};
 const auto* Property=FindFProperty<FStructProperty>(Projectile->GetClass(),TEXT("CastDamage"));
 FString Text;
 if(Property)Property->Struct->ExportText(Text,Property->ContainerPtrToValuePtr<void>(Projectile),nullptr,nullptr,PPF_None,nullptr);
 return Text;
}

UUmbraItemTooltip* UUmbraSkillEditorLibrary::ShowEquippedSchoolTooltip(AActor* Player, int32 EquipmentSlot)
{
 auto* Pawn=Cast<APawn>(Player); auto* PS=Pawn?Pawn->GetPlayerState<AUmbraPlayerState>():nullptr;
 auto* PC=Pawn?Cast<APlayerController>(Pawn->GetController()):nullptr;
 if(!PS||!PC||Player->GetWorld()->WorldType!=EWorldType::PIE||EquipmentSlot<0||EquipmentSlot>10)return nullptr;
 auto* Equipment=PS->GetEquipmentComponent(); const auto Snapshot=Equipment->GetSnapshot();
 const auto Slot=EUmbraEquipmentSlot(EquipmentSlot);
 const auto* Entry=Snapshot.Items.FindByPredicate([&](const auto& E){return E.Slot==Slot;});
 if(!Entry)return nullptr;
 const auto Data=UUmbraItemTooltipDataBuilder::FromEquipment(Snapshot,Slot,Entry->InstanceId,Entry->Definition,Equipment);
 if(!Data.bValid)return nullptr;
 auto Class=LoadClass<UUmbraItemTooltip>(nullptr,TEXT("/Game/UI/Tooltip/WBP_ItemTooltip.WBP_ItemTooltip_C"));
 auto* Tip=Class?CreateWidget<UUmbraItemTooltip>(PC,Class):nullptr;
 if(Tip){Tip->SetTooltipData(Data);Tip->AddToViewport(200);}
 return Tip;
}

UUmbraItemTooltip* UUmbraSkillEditorLibrary::ShowSchoolUITest(AActor* Player, int32 ElementIndex)
{
 auto* Pawn = Cast<APawn>(Player);
 auto* PS = Pawn ? Pawn->GetPlayerState<AUmbraPlayerState>() : nullptr;
 auto* PC = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
 if (!PS || !PC || !Player->HasAuthority() || Player->GetWorld()->WorldType != EWorldType::PIE || ElementIndex < 0 || ElementIndex >= 6) return nullptr;
 auto* Equipment = PS->GetEquipmentComponent();
 auto* Source = LoadObject<UUmbraItemDefinition>(nullptr, TEXT("/Game/Items/Weapons/DA_Item_TestSword.DA_Item_TestSword"));
 if (!Equipment || !Equipment->SchoolRules || !Source || !Source->Weapon) return nullptr;
 auto* Definition = DuplicateObject<UUmbraItemDefinition>(Source, PS);
 Definition->GenerationProfile = nullptr;
 Definition->Weapon = DuplicateObject<UUmbraWeaponProfile>(Source->Weapon, Definition);
 FUmbraWeaponDamageChannel ElementDamage; ElementDamage.Type = EUmbraWeaponDamageType(int32(EUmbraWeaponDamageType::Fire) + ElementIndex);
 ElementDamage.BaseDamage = 50.f; Definition->Weapon->Damage.Channels = {ElementDamage};
 FUmbraItemInstance Item; Item.Definition = Definition; Item.InstanceId = FGuid::NewGuid();
 if (!Item.UpgradeLegacy()) return nullptr;
 Equipment->bEnableEquipment = true;
 FUmbraEquippedItem Replaced;
 if (Equipment->EquipInstance(EUmbraEquipmentSlot::MainHand, Item, &Replaced) != EUmbraEquipResult::Success) return nullptr;
 auto Data = UUmbraItemTooltipDataBuilder::FromEquipment(Equipment->GetSnapshot(), EUmbraEquipmentSlot::MainHand, Item.InstanceId, Definition, Equipment);
 if (!Data.bValid || !Data.School.bHasSchool) return nullptr;
 auto Class = LoadClass<UUmbraItemTooltip>(nullptr, TEXT("/Game/UI/Tooltip/WBP_ItemTooltip.WBP_ItemTooltip_C"));
 auto* Tooltip = Class ? CreateWidget<UUmbraItemTooltip>(PC, Class) : nullptr;
 if (!Tooltip) return nullptr;
 Tooltip->SetTooltipData(Data);
 int32 Width, Height; PC->GetViewportSize(Width, Height);
 Tooltip->PresentAt(FVector2D(Width - 40, 40), FVector2D(Width, Height));
 return Tooltip;
}
