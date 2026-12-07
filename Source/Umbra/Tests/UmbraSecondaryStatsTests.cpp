#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Equipment/UmbraEquipmentEffect.h"
#include "Items/UmbraItemGeneration.h"
#include "Items/UmbraItemTooltipData.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSweepAbility.h"
#include "HAL/IConsoleManager.h"
#include "UI/Combat/UmbraCombatStatData.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSecondaryStatsTest, "Umbra.Attributes.SecondaryGameplay", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSecondaryStatsTest::RunTest(const FString& Parameters)
{
 auto* World = UWorld::CreateWorld(EWorldType::Game, false);
 GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
 World->InitializeActorsForPlay(FURL()); World->BeginPlay();
 const auto Make = [&]() {
  auto* PS=World->SpawnActor<AUmbraPlayerState>(); auto* ASC=PS->GetUmbraAbilitySystemComponent();
  if (!ASC->HasBeenInitialized()) ASC->InitializeComponent();
  ASC->InitAbilityActorInfo(PS,PS); PS->InitializeAttributes();
  ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),1000.f);
  ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),1000.f);
  ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthRegenAttribute(),0.f);
  ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetResourceRegenAttribute(),0.f);
  ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),0.f);
  ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(),0.f);
  return ASC;
 };
 auto* Source=Make(); auto* Target=Make(); int32 Lucky=0;
 const auto Tag=FGameplayTag::RequestGameplayTag(TEXT("Event.Combat.LuckyHit"));
 Source->GenericGameplayEventCallbacks.FindOrAdd(Tag).AddLambda([&](const FGameplayEventData*){++Lucky;});
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetLuckyHitChanceAttribute(),1.f);
 FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;
 Hit.Config.Typed.bCanCritical=false; Hit.Config.Typed.bUseDamageBuckets=true;
 auto* Rules=NewObject<UUmbraDamageRules>(); Rules->DefenseK=100.f; Hit.Config.Typed.Rules=Rules;
 for (const auto Type : {EUmbraWeaponDamageType::Slashing,EUmbraWeaponDamageType::Fire}) {
  auto& C=Hit.Config.Typed.Channels.AddDefaulted_GetRef(); C.Type=Type; C.BaseDamage=100.f;
 }
 const auto Reset=[&](){Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),1000.f);Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),0.f);Lucky=0;};
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),1.f);
 TestTrue(TEXT("Dodge processes hit"),UmbraDamage::Apply(Source,Target,Hit));
 TestEqual(TEXT("Dodge prevents every mixed component"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),1000.f);
 TestEqual(TEXT("Dodge never triggers lucky"),Lucky,0);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0.f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),1.f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockReductionAttribute(),.5f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetThornAttribute(),20.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),100.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetThornAttribute(),100.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),1.f);
 TestTrue(TEXT("Mixed block accepted"),UmbraDamage::Apply(Source,Target,Hit));
 TestEqual(TEXT("Block halves both components once"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),900.f);
 TestEqual(TEXT("One lucky event for mixed hit"),Lucky,1);
 TestEqual(TEXT("Thorn20 reduced by armor100, no dodge or reflection recursion"),Source->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),990.f);
 Reset();Target->SetNumericAttributeBase(UUmbraAttributeSet::GetThornAttribute(),0.f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockReductionAttribute(),1.f);
 UmbraDamage::Apply(Source,Target,Hit);TestEqual(TEXT("Full block no lucky"),Lucky,0);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),0.f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldStrengthAttribute(),1.f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),50.f);
 UmbraDamage::Apply(Source,Target,Hit);
 TestEqual(TEXT("Shield50 strength100% absorbs100 from200"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),900.f);
 TestEqual(TEXT("Shield exhausted"),Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()),0.f);
 Reset();Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),200.f);
 UmbraDamage::Apply(Source,Target,Hit);
 TestEqual(TEXT("Shield-only loss permits lucky"),Lucky,1);
 TestEqual(TEXT("Strength consumes half shield"),Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()),100.f);
 Reset();Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),1.f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),1.f);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetThornAttribute(),20.f);
 Hit.bIndependentPeriodicDamage=true;UmbraDamage::Apply(Source,Target,Hit);
 TestEqual(TEXT("DOT ignores dodge and block"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),800.f);
 TestEqual(TEXT("DOT never triggers lucky"),Lucky,0);
 TestEqual(TEXT("DOT never reflects"),Source->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),990.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityHasteAttribute(),100.f);
 TestEqual(TEXT("Haste100 halves cooldown"),Source->GetHastedCooldown(8.f),4.f);
 auto* CooldownDefinition=NewObject<UUmbraSweepDefinition>();CooldownDefinition->CooldownSeconds=8.f;
 CooldownDefinition->CooldownTag=FGameplayTag::RequestGameplayTag(TEXT("Cooldown.Skill.One"),false);
 if(!CooldownDefinition->CooldownTag.IsValid())
 {
  auto* Existing=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Greystone/DA_Guard"));
  if(Existing)CooldownDefinition->CooldownTag=Existing->CooldownTag;
 }
 TestTrue(TEXT("Cooldown fixture tag available"),CooldownDefinition->CooldownTag.IsValid());
 const auto AbilityHandle=Source->GiveAbility(FGameplayAbilitySpec(UUmbraSweepAbility::StaticClass(),1,INDEX_NONE,CooldownDefinition));
 auto* Ignore=IConsoleManager::Get().FindConsoleVariable(TEXT("umbra.Skills.IgnoreCooldowns"));const int32 OldIgnore=Ignore->GetInt();Ignore->Set(0,ECVF_SetByCode);
 GetDefault<UUmbraSweepAbility>()->ApplyCooldown(AbilityHandle,Source->AbilityActorInfo.Get(),FGameplayAbilityActivationInfo());
 const auto Query=FGameplayEffectQuery::MakeQuery_MatchAnyOwningTags(FGameplayTagContainer(CooldownDefinition->CooldownTag));
 const auto Durations=Source->GetActiveEffectsTimeRemainingAndDuration(Query);
 TestTrue(TEXT("Actual skill ApplyCooldown writes4 seconds to GAS"),Durations.Num()==1 && FMath::IsNearlyEqual(Durations[0].Value,4.f));
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityHasteAttribute(),0.f);
 const auto Frozen=Source->GetActiveEffectsTimeRemainingAndDuration(Query);
 TestTrue(TEXT("Haste change preserves existing cooldown"),Frozen.Num()==1 && FMath::IsNearlyEqual(Frozen[0].Value,4.f));
 Source->RemoveActiveEffects(Query);Ignore->Set(OldIgnore,ECVF_SetByCode);

 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetHealingBonusAttribute(),.5f);
 TestEqual(TEXT("Active healing bonus"),Source->ScaleActiveHealing(100.f),150.f);
 auto* Guard=NewObject<UUmbraSweepDefinition>(); Guard->GuardShieldFraction=.1f; Guard->GuardDuration=10.f;
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldGenerationAttribute(),.5f);Source->GrantGuardShield(Guard);
 TestEqual(TEXT("Actual guard generation"),Source->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()),150.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),100.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetResourceAttribute(),0.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthRegenAttribute(),10.f);
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetResourceRegenAttribute(),20.f);
 const auto Advance=[&](){for(int32 i=0;i<105;++i){++GFrameCounter;World->Tick(LEVELTICK_All,.01f);}};
 Advance();
 TestTrue(TEXT("Real timer restores10/sec without healing bonus"),FMath::IsNearlyEqual(Source->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),110.f,.25f));
 TestTrue(TEXT("Real timer restores20 resource/sec"),FMath::IsNearlyEqual(Source->GetNumericAttribute(UUmbraAttributeSet::GetResourceAttribute()),20.f,.5f));
 Source->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),0.f);
 const float Resource=Source->GetNumericAttribute(UUmbraAttributeSet::GetResourceAttribute());Advance();
 TestEqual(TEXT("No resurrection from regen"),Source->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),0.f);
 TestEqual(TEXT("Dead resource recovery stopped"),Source->GetNumericAttribute(UUmbraAttributeSet::GetResourceAttribute()),Resource);
 auto* PS=Cast<AUmbraPlayerState>(Source->GetOwnerActor());
 for(const auto Stat:{EUmbraCombatStat::Thorn,EUmbraCombatStat::DodgeChance,EUmbraCombatStat::BlockChance,EUmbraCombatStat::BlockReduction,EUmbraCombatStat::ShieldStrength,EUmbraCombatStat::HealingBonus,EUmbraCombatStat::ShieldGeneration,EUmbraCombatStat::LuckyHitChance,EUmbraCombatStat::AbilityHaste,EUmbraCombatStat::HealthRegeneration,EUmbraCombatStat::ResourceRegeneration})
  TestTrue(TEXT("Secondary panel is live GAS"),UmbraCombatStats::Read(PS,Stat).Status==EUmbraCombatStatStatus::Live);
 Source->GenericGameplayEventCallbacks.FindOrAdd(Tag).Clear();
 World->DestroyWorld(false);GEngine->DestroyWorldContext(World);return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSecondaryAffixTest, "Umbra.Items.SecondaryAffixes", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSecondaryAffixTest::RunTest(const FString& Parameters)
{
 auto* World=UWorld::CreateWorld(EWorldType::Game,false);
 auto* Owner=World->SpawnActor<AUmbraPlayerState>();auto* ASC=Owner->GetUmbraAbilitySystemComponent();
 ASC->InitializeComponent();ASC->InitAbilityActorInfo(Owner,Owner);ASC->AddAttributeSetSubobject(Owner->GetAttributeSet());
 auto* Equipment=Owner->GetEquipmentComponent();Equipment->bEnableEquipment=true;
 Owner->FindComponentByClass<UUmbraDerivedStatsComponent>()->bUseWeaponDerivedPower=true;Owner->InitializeAttributes();
 const auto Attrs=UUmbraEquipmentEffect::Attributes();
 const TArray<FString> Pools={TEXT("/Game/Items/GeneratedEquipment/V2/DA_Pool_Armor"),TEXT("/Game/Items/GeneratedEquipment/V2/DA_Pool_Weapon"),TEXT("/Game/Items/GeneratedEquipment/V2/DA_Pool_Ranged"),TEXT("/Game/Items/GeneratedEquipment/V2/DA_Pool_Shield"),TEXT("/Game/Items/GeneratedEquipment/V2/DA_Pool_Catalyst"),TEXT("/Game/Items/NativeAccessoriesV1/DA_Pool_Amulet"),TEXT("/Game/Balance/V1/DA_AffixPool")};
 for(const auto& Path:Pools)
 {
  auto* Pool=LoadObject<UUmbraAffixPool>(nullptr,*Path);if(!TestNotNull(TEXT("Production pool saved"),Pool))continue;
  int32 Count=0;for(const auto& E:Pool->Entries)if(E.Affix && !E.Affix->Tiers.IsEmpty() && E.Affix->Tiers[0].Values.Kind==EUmbraAffixKind::Attribute && E.Affix->Tiers[0].Values.Attribute>=EUmbraEquipmentAffixStat::HealthRegen && E.Affix->Tiers[0].Values.Attribute<=EUmbraEquipmentAffixStat::LuckyHitChance)++Count;
  TestEqual(TEXT("All eleven affixes present once"),Count,11);
  auto* Item=NewObject<UUmbraItemDefinition>(Owner);Item->DefinitionId=TEXT("SecondaryPoolTest");Item->ItemCategory=EUmbraItemCategory::Armor;Item->AllowedSlots={EUmbraEquipmentSlot::Head};
  auto* Profile=NewObject<UUmbraItemGenerationProfile>(Owner);Profile->Pool=Pool;Item->GenerationProfile=Profile;
  if(Path.Contains(TEXT("/Balance/V1/"))) Profile->Balance=LoadObject<UUmbraGenerationBalance>(nullptr,TEXT("/Game/Balance/V1/DA_GenerationBalance"));
  FUmbraGenerationRarity R;R.Rarity=EUmbraItemRarity::Rare;R.AffixCount=4;Profile->Rarities={R};
  FUmbraGenerationContext Context;Context.SourceLevel=1;TSet<FName> Seen;FString Error;
  for(int32 Seed=0;Seed<2048 && Seen.Num()<11;++Seed)
  {
   FUmbraItemInstance Instance;
   if(!UmbraItemGeneration::Generate(Owner,Item,Context,Seed,FGuid::NewGuid(),Instance,Error)){AddError(Path+TEXT(": ")+Error);break;}
   for(const auto& Roll:Instance.RolledAffixes)
    if(Roll.Kind==EUmbraAffixKind::Attribute && Roll.Attribute>=EUmbraEquipmentAffixStat::HealthRegen && Roll.Attribute<=EUmbraEquipmentAffixStat::LuckyHitChance)Seen.Add(Roll.AffixId);
  }
  TestEqual(TEXT("Real generator can produce all11 from each production pool"),Seen.Num(),11);
 }
 // Generate each actual asset deterministically, equip it and verify exact GAS removal.
 for(int32 Stat=int32(EUmbraEquipmentAffixStat::HealthRegen);Stat<=int32(EUmbraEquipmentAffixStat::LuckyHitChance);++Stat)
 {
  const auto Kind=EUmbraEquipmentAffixStat(Stat);const auto Name=StaticEnum<EUmbraEquipmentAffixStat>()->GetNameStringByValue(Stat);
  auto* Affix=LoadObject<UUmbraAffixDefinition>(nullptr,*(TEXT("/Game/Balance/V1/DA_Affix_")+Name));
  if(!TestNotNull(*Name,Affix))continue;
  auto* Item=NewObject<UUmbraItemDefinition>(Owner);Item->DefinitionId=FName(*Name);Item->ItemCategory=EUmbraItemCategory::Armor;Item->AllowedSlots={EUmbraEquipmentSlot::Head};
  auto* Profile=NewObject<UUmbraItemGenerationProfile>(Owner);Item->GenerationProfile=Profile;Profile->Pool=NewObject<UUmbraAffixPool>(Owner);
  Profile->Balance=LoadObject<UUmbraGenerationBalance>(nullptr,TEXT("/Game/Balance/V1/DA_GenerationBalance"));
  FUmbraAffixPoolEntry Entry;Entry.Affix=Affix;Profile->Pool->Entries={Entry};FUmbraGenerationRarity R;R.Rarity=EUmbraItemRarity::Magic;R.AffixCount=1;Profile->Rarities={R};
  FUmbraGenerationContext Context;Context.SourceLevel=1;FUmbraItemInstance Instance;FString Error;
  if(!TestTrue(*Name,UmbraItemGeneration::Generate(Owner,Item,Context,123,FGuid::NewGuid(),Instance,Error)))continue;
  const auto Attribute=Attrs[UUmbraEquipmentEffect::AffixIndex(Kind)];const float Before=ASC->GetNumericAttribute(Attribute);
  TestTrue(TEXT("Equip generated secondary affix"),Equipment->EquipInstance(EUmbraEquipmentSlot::Head,Instance)==EUmbraEquipResult::Success);
  TestTrue(TEXT("Roll reaches actual GAS once"),FMath::IsNearlyEqual(ASC->GetNumericAttribute(Attribute),Before+Instance.RolledAffixes[0].Value,.00001f));
  auto Tip=UUmbraItemTooltipDataBuilder::FromEquipment(Equipment->GetSnapshot(),EUmbraEquipmentSlot::Head,Instance.InstanceId,Item,Equipment);
  TestTrue(TEXT("Generated secondary tooltip valid"),Tip.bValid);
  for(const auto& Row:Tip.AffixEntries) for(int32 Tier=1;Tier<=6;++Tier) TestFalse(TEXT("No content tier label in displayed affix"),Row.ValueText.ToString().Contains(FString::Printf(TEXT("T%d"),Tier)));
  TestTrue(TEXT("Unequip succeeds"),Equipment->Unequip(EUmbraEquipmentSlot::Head));
  TestTrue(TEXT("Unequip removes only its own contribution"),FMath::IsNearlyEqual(ASC->GetNumericAttribute(Attribute),Before,.00001f));
 }
 World->DestroyWorld(false);return true;
}

#endif
