#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Animation/AnimMontage.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraCastCadenceTest, "Umbra.Skills.CastCadence",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraCastCadenceTest::RunTest(const FString& Parameters)
{
    auto* Authored = LoadObject<UUmbraSweepDefinition>(nullptr, TEXT("/Game/Skills/Greystone/DA_BreachSlash"));
    if (!TestNotNull(TEXT("Skill one"), Authored)) return false;
    auto* D = DuplicateObject<UUmbraSweepDefinition>(Authored, GetTransientPackage());
    D->bScaleCastWithAttackSpeed = true;
    D->WindupEndTime = .1f; D->StrikeTime = .175f; D->WindupDuration = .5f; D->PlayRate = .8f;
    D->CastPhaseMinimumSeconds = FVector(.16, .06, .12);
    const FVector Normal = D->GetCastPhaseDurations(1);
    const FVector Double = D->GetCastPhaseDurations(2);
    const FVector High = D->GetCastPhaseDurations(10);
    TestTrue(TEXT("Normal release preserves authoring"), FMath::IsNearlyEqual(Normal.X+Normal.Y, .59375, .0001));
    TestTrue(TEXT("Double speed scales the sustained cycle"), Double.Equals(Normal/2., .0001));
    TestTrue(TEXT("High speed has no premature floor"), High.Equals(Normal/10., .0001));
    TestTrue(TEXT("No unbounded speed"), D->GetCastPhaseDurations(100).Equals(High));
    FString Reason;
    D->CastPhaseMinimumSeconds.Y = 0;
    TestFalse(TEXT("Zero-duration release rejected"), D->Validate(Reason));
    D->CastPhaseMinimumSeconds.Y = .06; D->WindupDuration = 0;
    TestFalse(TEXT("Missing preparation rejected"), D->Validate(Reason));
    return true;
}
#endif
