#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraRogueOffenseSnapshotTest,"Umbra.Rogue.OffenseSnapshot",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraRogueOffenseSnapshotTest::RunTest(const FString& Parameters)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    const auto Make=[&]()
    {
        auto* Owner=World->SpawnActor<AUmbraPlayerState>(); auto* ASC=Owner->GetUmbraAbilitySystemComponent();
        ASC->InitializeComponent(); ASC->InitAbilityActorInfo(Owner,Owner); Owner->InitializeAttributes(); return ASC;
    };
    auto* Source=Make(); auto* Target=Make();
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAttackPowerAttribute(),100.f);
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetCriticalChanceAttribute(),0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),2000.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),2000.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetPiercingResistanceAttribute(),0.f);
    FUmbraDamageRequest Arrow(EUmbraDamageSource::BasicAttack);
    Arrow.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;
    FUmbraAttackDamageChannel Channel; Channel.Type=EUmbraWeaponDamageType::Piercing; Channel.AttackPowerCoefficient=1.f;
    Arrow.Config.Typed.Channels={Channel};
    TestTrue(TEXT("Capture arrow offense"),UmbraDamage::CaptureOffense(Source,Arrow));
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAttackPowerAttribute(),900.f);
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetCriticalChanceAttribute(),1.f);
    TestTrue(TEXT("Arrow settles after source stat change"),UmbraDamage::Apply(Source,Target,Arrow));
    TestEqual(TEXT("In-flight AD and critical chance frozen"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),1900.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),100.f);
    TestTrue(TEXT("Second arrow against changed target defense"),UmbraDamage::Apply(Source,Target,Arrow));
    TestEqual(TEXT("Target defense remains live"),Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),1850.f);
    World->DestroyWorld(false); return true;
}
#endif
