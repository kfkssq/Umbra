#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "UI/UmbraSkillFramePresentation.h"
#include "Engine/World.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Skills/UmbraSweepAbility.h"
#include "Skills/UmbraSweepDefinition.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSkillFrameTest,"Umbra.UI.SkillFrame",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraSkillFrameTest::RunTest(const FString&)
{
    TestEqual(TEXT("Integer seconds round up"),UmbraSkillFrame::CooldownText(7.2f),FString(TEXT("8")));
    TestEqual(TEXT("Last second"),UmbraSkillFrame::CooldownText(.6f),FString(TEXT("0.6")));
    TestEqual(TEXT("Positive remaining never shows zero"),UmbraSkillFrame::CooldownText(.001f),FString(TEXT("0.1")));
    TestTrue(TEXT("Ready hides digits"),UmbraSkillFrame::CooldownText(0).IsEmpty());
    TestTrue(TEXT("Full ring flash bright"),FMath::IsNearlyEqual(UmbraSkillFrame::ToggleBrightness(0),1.f));
    TestTrue(TEXT("Full ring flash dim"),FMath::IsNearlyEqual(UmbraSkillFrame::ToggleBrightness(.6),.18f));
    const auto Half=UmbraSkillFrame::RemainingPerimeter(.5f);
    TestTrue(TEXT("Half sweep starts at bottom and leaves right half"),Half[0].Equals(FVector2f(.5f,1.f),.001f)&&Half[1].X>.99f);
    TestEqual(TEXT("Full perimeter includes all four corners"),UmbraSkillFrame::RemainingPerimeter(1).Num(),6);
    TestTrue(TEXT("Ended ring is absent"),UmbraSkillFrame::RemainingPerimeter(0).IsEmpty());
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    auto* PS=World->SpawnActor<AUmbraPlayerState>();auto* ASC=PS->GetUmbraAbilitySystemComponent();
    ASC->InitializeComponent();ASC->InitAbilityActorInfo(PS,PS);PS->InitializeAttributes();
    auto* Guard=NewObject<UUmbraSweepDefinition>();Guard->Execution=EUmbraSkillExecution::Guard;Guard->GuardDuration=5.f;
    ASC->GrantGuardShield(Guard);float Remaining=0,Duration=0;
    TestTrue(TEXT("Legacy shield exposes actual timer without stat GE"),ASC->ReadSkillEffectTime(Guard,Remaining,Duration));
    TestEqual(TEXT("Shield timer duration"),Duration,5.f);
    ASC->NotifyGuardAbsorbed(true);
    TestFalse(TEXT("Shield break immediately removes effect ring"),ASC->ReadSkillEffectTime(Guard,Remaining,Duration));
    auto* Focus=NewObject<UUmbraSweepDefinition>();Focus->Execution=EUmbraSkillExecution::BattleFocus;
    auto* Other=NewObject<UUmbraSweepDefinition>();Other->Execution=EUmbraSkillExecution::BattleFocus;
    auto Context=ASC->MakeEffectContext();Context.AddSourceObject(Focus);
    auto Spec=ASC->MakeOutgoingSpec(UUmbraSkillFocusEffect::StaticClass(),1.f,Context);
    Spec.Data->SetDuration(6.f,true);Spec.Data->SetSetByCallerMagnitude(TEXT("FocusCriticalChance"),0.f);Spec.Data->SetSetByCallerMagnitude(TEXT("FocusSpeedMultiplier"),1.f);
    const auto Handle=ASC->ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
    TestTrue(TEXT("Focus reads live GE independently of cast"),ASC->ReadSkillEffectTime(Focus,Remaining,Duration));
    TestFalse(TEXT("Other definition cannot borrow buff"),ASC->ReadSkillEffectTime(Other,Remaining,Duration));
    ASC->RemoveActiveGameplayEffect(Handle);
    TestFalse(TEXT("Dispel removes ring immediately"),ASC->ReadSkillEffectTime(Focus,Remaining,Duration));
    World->DestroyWorld(false);return true;
}
#endif
