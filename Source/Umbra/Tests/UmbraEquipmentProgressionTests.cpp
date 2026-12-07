#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Items/UmbraItemGeneration.h"
#include "Items/UmbraItemTooltipData.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraEquipmentProgressionTest, "Umbra.Equipment.LevelTemplates",
 EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraEquipmentProgressionTest::RunTest(const FString&)
{
 auto* Balance=NewObject<UUmbraGenerationBalance>();
 auto* Profile=NewObject<UUmbraItemGenerationProfile>(); Profile->Balance=Balance;
 auto* Item=NewObject<UUmbraItemDefinition>(); Item->GenerationProfile=Profile;
 Item->Armor=45; Item->MagicResistance=45; Item->bScaleIntrinsicMagicResistance=true;
 Item->Weight=18.9f; Item->Weapon=NewObject<UUmbraWeaponProfile>();
 FUmbraWeaponDamageChannel C; C.BaseDamage=100; Item->Weapon->Damage.Channels={C};
 FUmbraItemInstance Instance; Instance.Definition=Item; Instance.SchemaVersion=1;
 for(int32 Level : {1,10,20,30})
 {
  Instance.ItemLevel=Level;
  const float Budget=FMath::RoundToFloat(55.f+6.75f*Level);
  const float Defense=FMath::RoundToFloat(45.f*(.30f+.035f*Level));
  TestEqual(TEXT("Both intrinsic defenses grow"),Instance.GetIntrinsicArmor(),Defense);
  TestEqual(TEXT("MR uses same level budget"),Instance.GetIntrinsicMagicResistance(),Defense);
  for(float Rate : {.75f,1.f,1.6f})
  {
   Item->Weapon->BaseAttackRate=Rate;
   const float Hit=100.f*Instance.GetWeaponLevelFactor();
   TestTrue(TEXT("Equal same-level base DPS across templates"),FMath::IsNearlyEqual(Hit*Rate,Budget,.001f));
  }
  TestEqual(TEXT("Level never changes weight"),Item->Weight,18.9f);
 }
 Item->bScaleIntrinsicMagicResistance=false;
 TestEqual(TEXT("Legacy MR opt-out"),Instance.GetIntrinsicMagicResistance(),45.f);
 Item->Weapon->BaseAttackRate=0;
 TestEqual(TEXT("Invalid rate never divides by zero"),Instance.GetWeaponLevelFactor(),0.f);

 auto* Source=LoadObject<UUmbraItemDefinition>(nullptr,TEXT("/Game/Balance/V1/DA_Item_RandomV2_ER_EquipParamWeapon_2010000_MainHand.DA_Item_RandomV2_ER_EquipParamWeapon_2010000_MainHand"));
 if(!TestNotNull(TEXT("Migrated real sword"),Source))return false;
 TestEqual(TEXT("Source weight imported"),Source->SourceWeight,3.f);
 TestTrue(TEXT("Same item fits both hands"),Source->CanEquipInSlot(EUmbraEquipmentSlot::MainHand)&&Source->CanEquipInSlot(EUmbraEquipmentSlot::OffHand));
 auto* World=UWorld::CreateWorld(EWorldType::Game,false);
 auto* Player=World->SpawnActor<AUmbraPlayerState>(); auto* ASC=Player->GetUmbraAbilitySystemComponent();
 ASC->InitializeComponent(); ASC->InitAbilityActorInfo(Player,Player); Player->InitializeAttributes();
 auto* Derived=Player->FindComponentByClass<UUmbraDerivedStatsComponent>();
 auto* Equipment=Player->FindComponentByClass<UUmbraEquipmentComponent>();
 Derived->bUseWeaponDerivedPower=true;Equipment->bEnableEquipment=true;Equipment->OffhandWeaponContribution=.5f;Equipment->CharacterLevel=30;
 Player->InitializeAttributes();
 float Reference=0;
 for(float Rate : {.75f,1.f,1.6f})
 {
  auto* Fixture=DuplicateObject<UUmbraItemDefinition>(Source,Player);
  Fixture->Weapon=DuplicateObject<UUmbraWeaponProfile>(Source->Weapon,Fixture);
  Fixture->Requirements={};Fixture->Weapon->BaseAttackRate=Rate;
  FUmbraGenerationContext Context;Context.SourceLevel=10;FUmbraItemInstance Generated;FString Error;
  if(!TestTrue(TEXT("Production generation"),UmbraItemGeneration::Generate(Player,Fixture,Context,123,FGuid::NewGuid(),Generated,Error))) {AddError(Error);continue;}
  Generated.RolledAffixes.Reset(); // Isolate base power from random stat grants in this fixture.
  FUmbraEquippedItem Replaced;
  TestEqual(TEXT("Equip generated main"),Equipment->EquipInstance(EUmbraEquipmentSlot::MainHand,Generated,&Replaced),EUmbraEquipResult::Success);
  const auto Main=Derived->GetSnapshot();
  if(Reference==0)Reference=Main.AttackPower;
  TestTrue(TEXT("Skills see equal normalized power"),FMath::IsNearlyEqual(Main.AttackPower,Reference,.001f));
  TestEqual(TEXT("Cadence reaches replicated snapshot"),Main.BaseAttackRate,Rate);
  auto Other=Generated;Other.InstanceId=FGuid::NewGuid();
  TestEqual(TEXT("Equip same definition offhand"),Equipment->EquipInstance(EUmbraEquipmentSlot::OffHand,Other,&Replaced),EUmbraEquipResult::Success);
  TestTrue(TEXT("Offhand normalized before adding"),FMath::IsNearlyEqual(Derived->GetSnapshot().AttackPower,Reference*1.5f,.001f));
  Equipment->Unequip(EUmbraEquipmentSlot::OffHand);
  FUmbraItemInstanceRecord Record;FUmbraItemInstance Restored;
  TestTrue(TEXT("Instance survives capture/restore"),FUmbraItemInstanceRecord::Capture(Generated,Record)&&Record.Restore(Fixture,Restored));
  TestEqual(TEXT("Restored level preserved"),Restored.ItemLevel,10);
 }
 auto* DirectOwner=World->SpawnActor<AUmbraPlayerState>();
 auto* DirectASC=DirectOwner->GetUmbraAbilitySystemComponent();
 DirectASC->InitializeComponent();DirectASC->InitAbilityActorInfo(DirectOwner,DirectOwner);
 auto* Direct=DirectOwner->FindComponentByClass<UUmbraDerivedStatsComponent>();
 Direct->bUseWeaponDerivedPower=true;DirectOwner->InitializeAttributes();
 auto* Invalid=NewObject<UUmbraWeaponProfile>(DirectOwner);Invalid->BaseAttackRate=0.f;
 TestFalse(TEXT("Direct profile rejects invalid cadence"),Direct->SetWeaponProfile(Invalid));
 TestTrue(TEXT("Rejected direct profile preserves valid unarmed snapshot"),Direct->GetSnapshot().bValid&&Direct->GetSnapshot().bUnarmed);
 World->DestroyWorld(false);
 return !HasAnyErrors();
}
#endif
