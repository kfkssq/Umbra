#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Characters/UmbraTrollBoss.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraTrollStanceTest,"Umbra.Combat.TrollBoss.StanceSettlement",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraTrollStanceTest::RunTest(const FString& Parameters)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL());World->BeginPlay();
    auto* Boss=World->SpawnActor<AUmbraTrollBoss>(FVector(1000,0,300),FRotator::ZeroRotator);
    auto* Player=World->SpawnActor<AUmbraPlayerCharacter>();
    auto* PS=World->SpawnActor<AUmbraPlayerState>();
    auto* Source=PS->GetUmbraAbilitySystemComponent();
    Source->InitAbilityActorInfo(PS,Player);
    if(!Boss->HasActorBegunPlay())Boss->DispatchBeginPlay();
    auto* Target=Boss->GetUmbraAbilitySystemComponent();
    Boss->StanceThreshold=25.f;
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBluntResistanceAttribute(),0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),0.f);
    FUmbraDamageRequest Hit(EUmbraDamageSource::BasicAttack);
    Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;Hit.Config.Typed.bCanCritical=false;
    auto& Channel=Hit.Config.Typed.Channels.AddDefaulted_GetRef();Channel.BaseDamage=10.f;
    auto Apply=[&] { return UmbraDamage::Apply(Source,Target,Hit); };
    const float PreviewHealth=Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    TestFalse(TEXT("Behavior review rejects incoming damage"),Apply());
    TestFalse(TEXT("Behavior review rejects outgoing damage"),UmbraDamage::Apply(Target,Source,Hit));
    TestFalse(TEXT("Behavior review excludes player attack targeting"),Boss->CanBeAttacked_Implementation());
    TestEqual(TEXT("Behavior review preserves health"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),PreviewHealth);
    TestEqual(TEXT("Behavior review does not accumulate stance"),Boss->StanceDamage,0.f);
    Boss->bBehaviorTestOnly=false;
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),100.f);
    TestTrue(TEXT("Shielded hit submitted"),Apply());TestEqual(TEXT("Shield-only hit has no stance"),Boss->StanceDamage,0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),1.f);
    Apply();TestEqual(TEXT("Evaded hit has no stance"),Boss->StanceDamage,0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0.f);
    Hit.bStatusPeriodicDamage=true;Hit.bIndependentPeriodicDamage=true;Apply();TestEqual(TEXT("Periodic damage has no stance"),Boss->StanceDamage,0.f);
    Hit.bStatusPeriodicDamage=false;Hit.bIndependentPeriodicDamage=false;Apply();TestEqual(TEXT("Ordinary physical basic attack builds stance"),Boss->StanceDamage,10.f);
    Apply();TestEqual(TEXT("Subthreshold hits do not interrupt"),Boss->BossState,EUmbraTrollState::Idle);
    Apply();TestEqual(TEXT("Threshold enters kneel"),Boss->BossState,EUmbraTrollState::Kneeling);
    TestEqual(TEXT("Threshold consumes stance"),Boss->StanceDamage,0.f);
    Apply();TestEqual(TEXT("Kneeling cannot retrigger"),Boss->StanceBreakCount,1);
    Channel.BaseDamage=10000.f;Apply();Boss->Tick(0.f);
    TestEqual(TEXT("Lethal damage ends in dead state"),Boss->BossState,EUmbraTrollState::Dead);
    TestEqual(TEXT("Death cannot trigger another kneel"),Boss->StanceBreakCount,1);
    World->DestroyWorld(false);GEngine->DestroyWorldContext(World);return true;
}
#endif
