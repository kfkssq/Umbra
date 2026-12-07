#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraPoisonFireChainTest,"Umbra.Combat.PoisonFireChain",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraPoisonFireChainTest::RunTest(const FString&)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL()); World->BeginPlay();
    auto* Owner=World->SpawnActor<AUmbraPlayerState>();
    auto* Source=Owner->GetUmbraAbilitySystemComponent();
    if (!Source->HasBeenInitialized()) Source->InitializeComponent();
    Source->InitAbilityActorInfo(Owner,Owner); Owner->InitializeAttributes();
    auto Spawn=[&](float X) {
        FActorSpawnParameters P; P.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* E=World->SpawnActor<AUmbraEnemyCharacter>(FVector(X,0,0),FRotator::ZeroRotator,P);
        if (!E->HasActorBegunPlay()) E->DispatchBeginPlay();
        auto* A=E->GetUmbraAbilitySystemComponent();
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),10000);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),10000);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),0);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),0);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(),0);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetFireResistanceAttribute(),0);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),0);
        E->Statuses->bEnablePoisonFireChain=true;
        E->Statuses->PoisonFireEffectParameters.Add(TEXT("User.EXP_Size"),800);
        E->Statuses->PoisonFireVisualRadiusRatio=.3f;
        E->Statuses->PoisonFirePushSpeed=0; // Isolate AoE topology from animation/collision.
        return E;
    };
    auto* A=Spawn(2000); auto* B=Spawn(2200); auto* C=Spawn(2400);
    auto* Overlap=Spawn(2100); auto* Outside=Spawn(2641);
    auto Health=[](AUmbraEnemyCharacter* E) { return E->GetUmbraAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()); };
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill);
    Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels; Hit.Config.Typed.bCanCritical=false;
    auto& Channel=Hit.Config.Typed.Channels.AddDefaulted_GetRef(); Channel.Type=EUmbraWeaponDamageType::Poison; Channel.BaseDamage=1;
    for (auto* E : {A,B,C}) TestTrue(TEXT("Prime authentic poison"),UmbraDamage::Apply(Source,E->GetUmbraAbilitySystemComponent(),Hit));
    const float BeforeC=Health(C);
    Channel.Type=EUmbraWeaponDamageType::Fire; Channel.BaseDamage=100;
    ++GFrameCounter;
    TestTrue(TEXT("Trigger chain"),UmbraDamage::Apply(Source,A->GetUmbraAbilitySystemComponent(),Hit));
    TestEqual(TEXT("Third node outside initial blast"),Health(C),BeforeC);
    for (int32 I=0;I<20;++I) { ++GFrameCounter; World->Tick(LEVELTICK_All,.05f); }
    for (auto* E : {A,B,C}) TestEqual(TEXT("Each poisoned carrier ignites once"),E->Statuses->GetPoisonFireCount(),1u);
    TestEqual(TEXT("Overlap takes two independent 50-point blasts"),Health(Overlap),9900.f);
    TestEqual(TEXT("Third node receives second and third blasts"),BeforeC-Health(C),100.f);
    TestEqual(TEXT("Outside final blast remains untouched"),Health(Outside),10000.f);
    TestEqual(TEXT("Unpoisoned overlap cannot propagate"),Overlap->Statuses->GetPoisonFireCount(),0u);
    TestEqual(TEXT("Radius follows visual size"),A->Statuses->GetPoisonFireEffectiveRadius(),240.f);
    A->Statuses->PoisonFireEffectParameters[TEXT("User.EXP_Size")]=400;
    TestEqual(TEXT("Half visual size halves radius"),A->Statuses->GetPoisonFireEffectiveRadius(),120.f);
    World->DestroyWorld(false); GEngine->DestroyWorldContext(World); return true;
}
#endif
