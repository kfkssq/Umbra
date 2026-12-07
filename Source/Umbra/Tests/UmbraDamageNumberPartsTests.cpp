#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "GameplayEffect.h"
#include "AbilitySystem/Damage/UmbraDamageNotification.h"
#include "GameplayTags/UmbraGameplayTags.h"
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraDamageNumberPartsTest,"Umbra.UI.DamageNumberParts",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraDamageNumberPartsTest::RunTest(const FString&)
{
 auto* Effect=NewObject<UGameplayEffect>(); FGameplayEffectSpec Spec(Effect,FGameplayEffectContextHandle(),1.f);
 Spec.SetSetByCallerMagnitude(TEXT("Umbra.Damage.DisplayTyped"),1.f);
 Spec.SetSetByCallerMagnitude(UmbraDamageNumbers::ResultKey(0),60.f);
 Spec.SetSetByCallerMagnitude(UmbraDamageNumbers::ResultKey(1),40.f);
 for(int32 I=3;I<9;++I) Spec.SetSetByCallerMagnitude(UmbraDamageNumbers::ResultKey(I),50.f);
 TArray<float> Amounts; TArray<uint8> Types;
 UmbraDamageNumbers::BuildParts(Spec,200.f,Amounts,Types);
 TestEqual(TEXT("Physical grouped, six elements separate"),Amounts.Num(),7);
 if(Amounts.Num()==7) {
  TestEqual(TEXT("Partial shared shield apportions physical"),Amounts[0],50.f);
  for(int32 I=1;I<7;++I) { TestEqual(TEXT("Element proportion"),Amounts[I],25.f); TestEqual(TEXT("Element style order"),Types[I],uint8(I+1)); }
 }
 UmbraDamageNumbers::BuildParts(Spec,0.f,Amounts,Types);TestTrue(TEXT("Fully shielded hit has no health number"),Amounts.IsEmpty());
 Spec.SetSetByCallerMagnitude(TEXT("Umbra.Damage.DisplayTyped"),0.f);
 Spec.SetSetByCallerMagnitude(UmbraGameplayTags::Damage_Type,1.f);
 UmbraDamageNumbers::BuildParts(Spec,35.f,Amounts,Types);
 TestEqual(TEXT("Legacy magic still displays"),Amounts.Num(),1);
 if(Amounts.Num()==1)TestEqual(TEXT("Legacy magic style"),Types[0],uint8(1));
 return !HasAnyErrors();
}
#endif
