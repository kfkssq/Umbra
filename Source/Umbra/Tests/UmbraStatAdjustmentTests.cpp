#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Stats/UmbraStatTestingComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Engine/CurveTable.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraStatAdjustmentTest,"Umbra.UI.StatAdjustments.Gameplay",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraStatAdjustmentTest::RunTest(const FString&)
{
 auto* World=UWorld::CreateWorld(EWorldType::Game,false);GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
 World->InitializeActorsForPlay(FURL());World->BeginPlay();
 const auto Make=[&]()
 {
  auto* PS=World->SpawnActor<AUmbraPlayerState>();auto* ASC=PS->GetUmbraAbilitySystemComponent();
  if(!ASC->HasBeenInitialized())ASC->InitializeComponent();ASC->InitAbilityActorInfo(PS,PS);PS->InitializeAttributes();return PS;
 };
 auto* PS=Make();auto* TargetPS=Make();auto* ASC=PS->GetUmbraAbilitySystemComponent();auto* Target=TargetPS->GetUmbraAbilitySystemComponent();
 auto* Tests=UUmbraStatTestingComponent::FindOrAdd(PS);if(!TestNotNull(TEXT("Session component"),Tests))return false;
 ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),1000);
 ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),1000);
 Tests->Adjust(EUmbraCombatStat::MaxHealth,1);Tests->Adjust(EUmbraCombatStat::MaxHealth,-1);
 TestEqual(TEXT("Opposing cap clicks preserve current health"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),1000.f);
 Tests->ResetTests();TestEqual(TEXT("Reset does not clip current health"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),1000.f);
 Tests->Adjust(EUmbraCombatStat::CriticalChance,10);
 TestTrue(TEXT("Chance bounds"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetCriticalChanceAttribute())<=1.f);
 TestFalse(TEXT("Weapon output readonly"),Tests->Adjust(EUmbraCombatStat::BaseWeaponDamage,1));
 Tests->ResetTests();
 // Deterministic real damage through the common typed executor, not a UI-number assertion.
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),1000);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),0);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0);
 Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),0);
 FUmbraDamageRequest Hit(EUmbraDamageSource::Skill);Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;Hit.Config.Typed.bUseDamageBuckets=true;Hit.Config.Typed.bCanCritical=false;
 auto& C=Hit.Config.Typed.Channels.AddDefaulted_GetRef();C.Type=EUmbraWeaponDamageType::Blunt;C.BaseDamage=100;
 const auto Deal=[&]() {Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),1000);UmbraDamage::Apply(ASC,Target,Hit);return 1000-Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());};
 const float Base=Deal();Tests->Adjust(EUmbraCombatStat::AllDamage,1);
 TestTrue(TEXT("Damage test bonus changes actual settled damage"),FMath::IsNearlyEqual(Deal(),Base*1.05f,.001f));
 Tests->Adjust(EUmbraCombatStat::AllDamage,-1);TestTrue(TEXT("Minus restores damage"),FMath::IsNearlyEqual(Deal(),Base,.001f));
 Tests->Adjust(EUmbraCombatStat::BluntDamage,10);TestTrue(TEXT("Typed bonus uses real channel"),FMath::IsNearlyEqual(Deal(),Base*1.5f,.001f));
 Tests->ResetTests();TestTrue(TEXT("Reset removes only owned damage bonuses"),FMath::IsNearlyEqual(Deal(),Base,.001f));
 TestEqual(TEXT("Other character independent"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthRegenAttribute()),0.f);
 auto* Progress=PS->GetProgressionComponent();Progress->CharacterGrowth=LoadObject<UCurveTable>(nullptr,TEXT("/Game/Balance/V1/CT_CharacterGrowth"));Progress->InitializeGrowth();Progress->PrimaryPoints=3;
 const float Strength=ASC->GetNumericAttribute(UUmbraAttributeSet::GetStrengthAttribute());
 Progress->AllocatePrimary(EUmbraPrimaryAttribute::Strength,1);
 TestEqual(TEXT("Allocate spends one"),Progress->PrimaryPoints,2);
 TestEqual(TEXT("Allocate changes live strength"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetStrengthAttribute()),Strength+1);
 Progress->RefundPrimary(EUmbraPrimaryAttribute::Strength,1);
 TestEqual(TEXT("Refund point restored"),Progress->PrimaryPoints,3);
 TestEqual(TEXT("Refund strength restored"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetStrengthAttribute()),Strength);
 Progress->RefundPrimary(EUmbraPrimaryAttribute::Strength,1);TestEqual(TEXT("Cannot refund base attribute"),Progress->PrimaryPoints,3);
 GEngine->DestroyWorldContext(World);World->DestroyWorld(false);return true;
}
#endif
