#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Skills/UmbraSweepDefinition.h"
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraRockStagesTest,"Umbra.Skills.RockSmashStages",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraRockStagesTest::RunTest(const FString&)
{
    auto* D=NewObject<UUmbraSweepDefinition>(); D->Radius=590;
    const FVector C(100,200,0), F(1,0,0);
    TestTrue(TEXT("Pit hits centre"),D->ContainsRockPhase(C,F,C+FVector(0,0,90),0));
    TestFalse(TEXT("Landing excludes outer ring"),D->ContainsRockPhase(C,F,C+FVector(450,0,90),0));
    TestFalse(TEXT("Gap stays safe"),D->ContainsRockPhase(C,F,C+FVector(230,0,90),1));
    TestFalse(TEXT("Crack not yet revealed"),D->ContainsRockPhase(C,F,C+FVector(0,-290,90),1,.1));
    TestTrue(TEXT("Crack revealed"),D->ContainsRockPhase(C,F,C+FVector(0,-290,90),1,1));
    TestTrue(TEXT("Rotated crack"),D->ContainsRockPhase(C,FVector(0,1,0),C+FVector(290,0,90),1));
    TestFalse(TEXT("Ring excludes pit"),D->ContainsRockPhase(C,F,C+FVector(0,0,90),2));
    TestFalse(TEXT("Ring excludes interior gap"),D->ContainsRockPhase(C,F,C+FVector(299,0,90),2));
    TestTrue(TEXT("Ring inner boundary inclusive"),D->ContainsRockPhase(C,F,C+FVector(300,0,90),2));
    TestTrue(TEXT("Ring outer boundary inclusive"),D->ContainsRockPhase(C,F,C+FVector(590,0,90),2));
    TestFalse(TEXT("Outside ring"),D->ContainsRockPhase(C,F,C+FVector(591,0,90),2));
    TestFalse(TEXT("Different elevation"),D->ContainsRockPhase(C,F,C+FVector(450,0,121),2));
    return true;
}
#endif
