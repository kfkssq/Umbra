#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Items/UmbraUpgradeRules.h"
#include "Items/UmbraItemTooltipData.h"
#include "Engine/World.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraUpgradeRulesTest,"Umbra.Forge.Values",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraUpgradeRulesTest::RunTest(const FString&)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);auto* Owner=World->SpawnActor<AUmbraPlayerState>();
    auto* ASC=Owner->GetUmbraAbilitySystemComponent();ASC->InitializeComponent();ASC->InitAbilityActorInfo(Owner,Owner);Owner->InitializeAttributes();
    auto* Equipment=Owner->GetEquipmentComponent();Owner->FindComponentByClass<UUmbraDerivedStatsComponent>()->bUseWeaponDerivedPower=true;Equipment->bEnableEquipment=true;Owner->InitializeAttributes();
    auto* Def=NewObject<UUmbraItemDefinition>(Owner);Def->DefinitionId=TEXT("Forge.Test");Def->AllowedSlots={EUmbraEquipmentSlot::Chest};Def->Armor=50;Def->MagicResistance=20;
    Def->AttributeBonuses.Add({EUmbraEquipmentAffixStat::MaxResource,10});
    FUmbraItemInstance Item;TestTrue(TEXT("Create"),FUmbraItemInstance::Create(Owner,Def,FGuid::NewGuid(),Item));
    FUmbraRolledAffix Health;Health.AffixId=TEXT("Life");Health.Attribute=EUmbraEquipmentAffixStat::MaxHealth;Health.Value=100;Health.CandidateValues={100};Health.SelectedTier=0;
    FUmbraRolledAffix Fire;Fire.AffixId=TEXT("Fire");Fire.Kind=EUmbraAffixKind::Damage;Fire.DamageBonus.Types={EUmbraWeaponDamageType::Fire};Fire.Value=.06f;Fire.DamageBonus.Magnitude=FScalableFloat(Fire.Value);Fire.CandidateValues={.06f};Fire.SelectedTier=0;
    FUmbraRolledAffix Reduction=Health;Reduction.AffixId=TEXT("Cooldown");Reduction.Attribute=EUmbraEquipmentAffixStat::CooldownReduction;Reduction.Value=.1f;Reduction.CandidateValues={.1f};
    Item.RolledAffixes={Health,Fire,Reduction};const auto Raw=Item.RolledAffixes;
    const float BaseLife=ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute());
    for(int32 R=0;R<6;++R)for(int32 Level:{0,1,10,25})
    {
        Item.Rarity=EUmbraItemRarity(R);Item.UpgradeLevel=Level;const float Factor=1+.04f*Level;
        TestTrue(TEXT("Valid original payload"),Item.IsValid());
        TestEqual(TEXT("Defense uses original value"),Item.GetIntrinsicArmor(),50*Factor);
        const auto Rolls=Item.GetEffectiveAffixes();
        TestEqual(TEXT("Life scales"),Rolls[0].Value,100*Factor);
        TestTrue(TEXT("Fraction scales proportionally"),FMath::IsNearlyEqual(Rolls[1].Value,.06f*Factor));
        TestEqual(TEXT("Reduction unchanged"),Rolls[2].Value,.1f);
        TestEqual(TEXT("Original roll retained"),Item.RolledAffixes[0].Value,100.f);
        TestEqual(TEXT("Equip"),Equipment->EquipInstance(EUmbraEquipmentSlot::Chest,Item),EUmbraEquipResult::Success);
        TestEqual(TEXT("GAS life matches"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()),BaseLife+100*Factor);
        TestEqual(TEXT("GAS armor matches"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetArmorAttribute()),50*Factor);
        const auto Tip=UUmbraItemTooltipDataBuilder::FromEquipment(Equipment->GetSnapshot(),EUmbraEquipmentSlot::Chest,Item.InstanceId,Def,Equipment);
        TestTrue(TEXT("Tooltip valid"),Tip.bValid);
        const auto* Line=Tip.Stats.FindByPredicate([](const auto& S){return S.AffixId==TEXT("Life");});
        TestTrue(TEXT("Tooltip effective value"),Line && FMath::IsNearlyEqual(Line->RawValue,double(100*Factor)));
        TestTrue(TEXT("Unequip"),Equipment->Unequip(EUmbraEquipmentSlot::Chest));
        TestEqual(TEXT("No accumulating effects"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()),BaseLife);
        FUmbraItemInstanceRecord Record;FUmbraItemInstance Restored;
        TestTrue(TEXT("Record capture"),FUmbraItemInstanceRecord::Capture(Item,Record));TestTrue(TEXT("Record restore"),Record.Restore(Def,Restored));
        TestTrue(TEXT("Full payload retained"),FUmbraItemInstance::StaticStruct()->CompareScriptStruct(&Item,&Restored,0));
    }
    Item.UpgradeLevel=26;TestFalse(TEXT("Above cap invalid"),Item.IsValid());Item.UpgradeLevel=-1;TestFalse(TEXT("Negative invalid"),Item.IsValid());
    FUmbraDamageBonus X;X.Bucket=EUmbraDamageBucket::Multiplicative;
    TestTrue(TEXT("X scales increment, not identity"),FMath::IsNearlyEqual(UUmbraUpgradeRules::ScaleDamage(X,1.1f,2.f),1.2f));
    World->DestroyWorld(false);return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraUpgradeAtomicTest,"Umbra.Forge.AtomicUpgrade",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraUpgradeAtomicTest::RunTest(const FString&)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);auto* Owner=World->SpawnActor<AActor>();
    auto* Bag=NewObject<UUmbraInventoryComponent>(Owner);Bag->RegisterComponent();
    auto* Def=NewObject<UUmbraItemDefinition>(Owner);Def->AllowedSlots={EUmbraEquipmentSlot::Hands};Def->Armor=12;
    FUmbraItemInstance Item;FUmbraItemInstance::Create(Owner,Def,FGuid::NewGuid(),Item);Bag->AddInstance(Item);
    const auto Before=Bag->GetSnapshot();
    TestEqual(TEXT("Unaffordable rejected"),UUmbraUpgradeRules::Commit(Bag,Item.InstanceId,Before.Revision),EUmbraUpgradeResult::InsufficientMaterials);
    TestEqual(TEXT("No partial write"),Bag->GetSnapshot().Revision,Before.Revision);
    auto* Gold=LoadObject<UUmbraItemDefinition>(nullptr,TEXT("/Game/Items/Currency/DA_Gold.DA_Gold"));
    TestNotNull(TEXT("Live gold"),Gold);
    const auto Grant=[&](UUmbraItemDefinition* D,int32 Quantity)
    {
        FUmbraItemInstance I;I.Definition=D;I.InstanceId=FGuid::NewGuid();I.SchemaVersion=1;I.DefinitionId=D->DefinitionId;I.Quantity=Quantity;I.GenerationRulesVersion=1;I.Rarity=D->Rarity;
        TestEqual(TEXT("Grant fixture"),Bag->AddInstance(I),EUmbraInventoryResult::Success);return I;
    };
    if(!Gold){World->DestroyWorld(false);return false;}
    Grant(Gold,100000);
    for(const auto& Path:GetDefault<UUmbraUpgradeRules>()->Materials)
    {auto* D=Path.LoadSynchronous();if(!TestNotNull(TEXT("Live stone"),D)){World->DestroyWorld(false);return false;}Grant(D,12);}
    for(int32 Level=1;Level<=25;++Level)
    {
        const auto Q=UUmbraUpgradeRules::Quote(Bag->GetSnapshot(),Item.InstanceId);
        TestEqual(TEXT("Quote ready"),Q.Result,EUmbraUpgradeResult::Ready);
        TestEqual(TEXT("Target level"),Q.TargetLevel,Level);
        TestEqual(TEXT("Atomic upgrade"),UUmbraUpgradeRules::Commit(Bag,Item.InstanceId,Q.Revision),EUmbraUpgradeResult::Success);
        TestEqual(TEXT("Replay rejected"),UUmbraUpgradeRules::Commit(Bag,Item.InstanceId,Q.Revision),EUmbraUpgradeResult::Stale);
        const auto S=Bag->GetSnapshot();const auto* E=S.Items.FindByPredicate([&](const auto& V){return V.InstanceId==Item.InstanceId;});
        TestTrue(TEXT("GUID and level"),E && E->GetInstance().UpgradeLevel==Level);
        int64 GoldLeft=0,StoneLeft=0;
        for(const auto& V:S.Items){if(V.Definition==Gold)GoldLeft+=V.Instance.Quantity;if(V.Definition==Q.Material)StoneLeft+=V.Instance.Quantity;}
        TestEqual(TEXT("Exact gold paid"),GoldLeft,Q.GoldOwned-Q.GoldRequired);TestEqual(TEXT("Exact stones paid"),StoneLeft,Q.MaterialOwned-Q.MaterialRequired);
    }
    TestEqual(TEXT("Cap no charge"),UUmbraUpgradeRules::Commit(Bag,Item.InstanceId,Bag->GetSnapshot().Revision),EUmbraUpgradeResult::MaximumLevel);
    TestEqual(TEXT("Old payload cannot overwrite upgraded identity"),Bag->AddInstance(Item),EUmbraInventoryResult::InvalidIdentity);
    World->DestroyWorld(false);return true;
}
#endif
