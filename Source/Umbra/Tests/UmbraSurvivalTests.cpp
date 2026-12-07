#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraSurvivalComponent.h"
#include "Player/UmbraSurvivalVisual.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Curves/CurveFloat.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSurvivalDefinitions,"Umbra.Skills.Survival.Definitions",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraSurvivalDefinitions::RunTest(const FString&)
{
    auto* Class=LoadClass<AUmbraPlayerState>(nullptr,TEXT("/Game/Blueprints/Player/BP_UmbraPlayerState.BP_UmbraPlayerState_C"));
    if(!TestNotNull(TEXT("PlayerState Blueprint"),Class))return false;
    const auto* PS=Class->GetDefaultObject<AUmbraPlayerState>();
    if(!TestTrue(TEXT("Eight slots"),PS->InitialSkillSlots.Num()>=8))return false;
    TestTrue(TEXT("Potion input"),PS->InitialSkillSlots[6].InputTag==UmbraGameplayTags::Input_HealingPotion);
    TestTrue(TEXT("Dash input"),PS->InitialSkillSlots[7].InputTag==UmbraGameplayTags::Input_BlinkDash);
    for(int32 I=6;I<8;++I)
    {
        const auto* D=PS->InitialSkillSlots[I].Definition.Get();if(!TestNotNull(TEXT("Definition"),D))continue;
        FString Error;TestTrue(TEXT("Saved utility validates without attack montage"),D->Validate(Error));
        TestEqual(TEXT("No resource cost"),D->ResourceCost,0.f);
    }
    TestEqual(TEXT("Four bottle capacity"),PS->SurvivalComponent->PotionCapacity,4);
    TestEqual(TEXT("Thirty second refill"),PS->SurvivalComponent->PotionRefillSeconds,30.f);
    TestNotNull(TEXT("Fire dash VFX configured"),PS->SurvivalComponent->FireDashEffect.Get());
    const auto* Dash=PS->InitialSkillSlots[7].Definition.Get();
    if(Dash && TestNotNull(TEXT("Evade progress curve"),Dash->DashProgressCurve.Get()))
    {
        float Prev=-.001f;
        for(int32 I=0;I<=32;++I)
        {
            const float V=Dash->DashProgressCurve->GetFloatValue(I/32.f);
            TestTrue(TEXT("Progress remains bounded and monotonic"),FMath::IsFinite(V)&&V>=Prev&&V>=0.f&&V<=1.f);Prev=V;
        }
        TestEqual(TEXT("Starts at origin"),Dash->DashProgressCurve->GetFloatValue(0),0.f);
        TestEqual(TEXT("Ends at target"),Dash->DashProgressCurve->GetFloatValue(1),1.f);
    }
    const auto* Montage=PS->SurvivalComponent->DashMontage.Get();
    TestTrue(TEXT("Greystone uses authored timing"),PS->SurvivalComponent->bUseAuthoredDashTiming);
    if(Dash)TestTrue(TEXT("Greystone movement has readable duration"),FMath::IsNearlyEqual(Dash->DashDuration,.55f));
    if(TestNotNull(TEXT("Evade has authored montage"),Montage))
    {
        TestTrue(TEXT("Recovery continues after movement"),Dash && Montage->GetPlayLength()>Dash->DashDuration+.1f);
        TestTrue(TEXT("Uses full-body slot"),Montage->SlotAnimTracks.Num()==1&&Montage->SlotAnimTracks[0].SlotName==TEXT("DefaultSlot"));
        for(const auto& Section:Montage->CompositeSections)TestTrue(TEXT("Evade never loops"),Section.NextSectionName.IsNone());
        for(const auto& Track:Montage->SlotAnimTracks)for(const auto& Segment:Track.AnimTrack.AnimSegments)
            if(const auto* Anim=Cast<UAnimSequence>(Segment.GetAnimReference()))TestFalse(TEXT("Montage does not add a second root motion source"),Anim->bEnableRootMotion);
    }
    TestNotNull(TEXT("Ordinary evade has dust"),PS->SurvivalComponent->DustVisualClass.Get());
    TestTrue(TEXT("Drink and pickup use distinct audio"),PS->SurvivalComponent->DrinkSound&&PS->SurvivalComponent->PickupSound&&PS->SurvivalComponent->DrinkSound!=PS->SurvivalComponent->PickupSound);
    return true;
}
#endif
