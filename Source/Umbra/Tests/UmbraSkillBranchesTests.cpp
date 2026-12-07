#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
#include "Engine/CurveTable.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Skills/UmbraSweepAbility.h"
#include "Skills/UmbraSweepDefinition.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSkillBranchesTest,"Umbra.Skills.Branches.PointsAndSnapshots",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraSkillBranchesTest::RunTest(const FString&)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    auto* PS=World->SpawnActor<AUmbraPlayerState>();
    auto* ASC=PS->GetUmbraAbilitySystemComponent();ASC->InitializeComponent();ASC->InitAbilityActorInfo(PS,PS);
    auto* P=PS->GetProgressionComponent();P->CharacterGrowth=NewObject<UCurveTable>();P->InitializeGrowth();
    auto* D=NewObject<UUmbraSweepDefinition>();D->SkillId=TEXT("BranchTest");D->bEnableBranches=true;
    D->Execution=EUmbraSkillExecution::Projectile;D->bTargetedDirection=true;D->TargetLineLength=1000;D->TargetLineHalfWidth=50;D->HeightTolerance=100;
    FGameplayAbilitySpec Spec(UUmbraSweepAbility::StaticClass(),1);Spec.SourceObject=D;const auto Handle=ASC->GiveAbility(Spec);
    const int32 Budget=P->SkillPoints;
    for(int32 I=0;I<5;++I)P->UpgradeBranch(D->SkillId,1);
    TestEqual(TEXT("Bonus capped at three ranks"),P->GetSkillBranches(D->SkillId).First,3);
    TestEqual(TEXT("Each accepted rank costs one"),P->SkillPoints,Budget-3);
    P->UpgradeBranch(D->SkillId,4);P->UpgradeBranch(D->SkillId,5);P->UpgradeBranch(D->SkillId,4);
    TestEqual(TEXT("Mutation exclusivity"),P->GetSkillBranches(D->SkillId).Mutation,4);
    TestEqual(TEXT("Rejected mutation does not charge"),P->SkillPoints,Budget-4);
    const auto Cast=UmbraSkillBranches::Capture(D,ASC);
    TestTrue(TEXT("Speed only does not extend range"),FMath::IsNearlyEqual(Cast.Speed,1.3f)&&Cast.Range==1.f);
    P->UpgradeSkill(D->SkillId);P->ResetSkillBranches(D->SkillId);P->ResetSkillBranches(D->SkillId);
    TestEqual(TEXT("Refund once, excludes base upgrade"),P->SkillPoints,Budget-1);
    TestEqual(TEXT("Base level retained"),ASC->FindAbilitySpecFromHandle(Handle)->Level,2);
    TestEqual(TEXT("Old cast retains mutation after reset"),Cast.Mutation,4);
    P->RefundSkillNode(D->SkillId,0);P->RefundSkillNode(D->SkillId,0);
    TestEqual(TEXT("Base refund stops at granted level"),ASC->FindAbilitySpecFromHandle(Handle)->Level,1);
    TestEqual(TEXT("Base refund returns only purchased point"),P->SkillPoints,Budget);
    P->UpgradeBranch(D->SkillId,2);P->UpgradeBranch(D->SkillId,2);P->RefundSkillNode(D->SkillId,2);
    TestEqual(TEXT("Single rank refund"),P->GetSkillBranches(D->SkillId).Second,1);
    P->UpgradeBranch(D->SkillId,4);P->RefundSkillNode(D->SkillId,4);P->UpgradeBranch(D->SkillId,5);
    TestEqual(TEXT("Mutation refund allows alternative"),P->GetSkillBranches(D->SkillId).Mutation,5);
    const FString Description=UmbraSkillBranches::Describe(D,1,1).ToString();
    TestTrue(TEXT("Current and next branch values"),Description.Contains(TEXT("当前（1/3）"))&&Description.Contains(TEXT("下一级（2/3）")));
    TestTrue(TEXT("Max rank has no imaginary next rank"),UmbraSkillBranches::Describe(D,1,3).ToString().Contains(TEXT("已满级")));
    P->ResetSkillBranches(D->SkillId);
    P->SkillPoints=0;P->UpgradeBranch(D->SkillId,1);TestEqual(TEXT("No points cannot unlock"),P->GetSkillBranches(D->SkillId).First,0);
    FUmbraSkillBranchState State;State.Second=3;State.Third=3;
    const auto Wide=UmbraSkillBranches::Resolve(D,State);
    TestTrue(TEXT("Extended strip contains target"),UmbraSkillBranches::ContainsWaveTarget(D,Wide,FVector::ZeroVector,FVector::ForwardVector,FVector(1200,58,0)));
    TestFalse(TEXT("Width boundary excludes target"),UmbraSkillBranches::ContainsWaveTarget(D,Wide,FVector::ZeroVector,FVector::ForwardVector,FVector(1200,60,0)));
    TestFalse(TEXT("Height boundary excludes target"),UmbraSkillBranches::ContainsWaveTarget(D,Wide,FVector::ZeroVector,FVector::ForwardVector,FVector(100,0,101)));
    D->Execution=EUmbraSkillExecution::SwordStorm;D->bOrbitSword=true;State.First=3;State.Mutation=5;
    const auto Giant=UmbraSkillBranches::Resolve(D,State);
    TestTrue(TEXT("Giant visual/hit scale explicit; orbit unchanged"),Giant.VisualScale==1.5f&&Giant.HitRadiusScale==1.5f&&Giant.Range==1.f);
    FUmbraSkillDamageSnapshot Damage;Damage.Physical.Minimum=100;Damage.Physical.Coefficient=1;Damage.Enchantment.Maximum=80;Damage.Enchantment.AdditionalAD=.5f;Damage.PeriodicDuration=4;
    Damage.ScaleSource(.65f);
    TestTrue(TEXT("Physical and elemental source scale together"),FMath::IsNearlyEqual(Damage.Physical.Minimum,65.f)&&FMath::IsNearlyEqual(Damage.Enchantment.Maximum,52.f)&&FMath::IsNearlyEqual(Damage.Enchantment.AdditionalAD,.325f));
    TestEqual(TEXT("Damage scale preserves DOT duration"),Damage.PeriodicDuration,4.f);
    P->SkillPoints=10;P->ResetSkillBranches(D->SkillId);
    D->Execution=EUmbraSkillExecution::RapidFire;
    TestFalse(TEXT("Rogue has no unapproved bonus nodes"),P->CanUpgradeBranch(D->SkillId,1));
    P->UpgradeBranch(D->SkillId,4);
    const auto Bounce=UmbraSkillBranches::Capture(D,ASC);
    TestTrue(TEXT("Bounce captures range and damage"),Bounce.BounceRange==450.f&&FMath::IsNearlyEqual(Bounce.SecondaryArrowDamage,.6f));
    P->ResetSkillBranches(D->SkillId);P->UpgradeBranch(D->SkillId,5);
    const auto Fast=UmbraSkillBranches::Capture(D,ASC);
    TestTrue(TEXT("Acceleration changes cadence only"),Fast.BowCadence==1.5f&&Fast.Damage==1.f&&Fast.Speed==1.f&&Fast.BounceRange==0.f);
    TestEqual(TEXT("Reset preserves the previous arrow snapshot"),Bounce.Mutation,4);
    D->Execution=EUmbraSkillExecution::PenetratingShot;
    const auto GiantArrow=UmbraSkillBranches::Capture(D,ASC);
    TestTrue(TEXT("Giant arrow separates visual and collision scales"),GiantArrow.VisualScale==1.7f&&GiantArrow.HitRadiusScale==1.5f&&GiantArrow.Damage==1.f);
    P->ResetSkillBranches(D->SkillId);P->UpgradeBranch(D->SkillId,4);
    const auto Split=UmbraSkillBranches::Capture(D,ASC);
    TestTrue(TEXT("Split snapshots side angle and coefficient"),Split.SpreadDegrees==35.f&&Split.SecondaryArrowDamage==.5f);
    D->BranchTuning.BowRapidSpeed=NAN;
    TestFalse(TEXT("Invalid bow tuning rejected"),D->BranchTuning.IsValid());
    World->DestroyWorld(false);return true;
}
#endif
