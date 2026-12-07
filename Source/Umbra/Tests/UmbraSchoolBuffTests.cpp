#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSweepAbility.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSkillDamage.h"
#include "GameplayTags/UmbraGameplayTags.h"
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSchoolBuffTest,"Umbra.Skills.SchoolBuffGrowth",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraSchoolBuffTest::RunTest(const FString&)
{
 auto* World=UWorld::CreateWorld(EWorldType::Game,false);
 auto* PS=World->SpawnActor<AUmbraPlayerState>();auto* ASC=PS->GetUmbraAbilitySystemComponent();
 ASC->InitializeComponent();ASC->InitAbilityActorInfo(PS,PS);PS->InitializeAttributes();
 ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),1000.f);
 ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),100.f);
 ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetLightningResistanceAttribute(),.1f);
 ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldGenerationAttribute(),0.f);
 auto* D=NewObject<UUmbraSweepDefinition>();D->Execution=EUmbraSkillExecution::Guard;D->bUseSchoolBuffGrowth=true;
 D->GuardBase=FScalableFloat(50.f);D->GuardHealthFraction=FScalableFloat(.08f);D->GuardArmorHealthFraction=FScalableFloat(.02f);D->GuardElementResistance=FScalableFloat(.05f);
 FUmbraSkillDamageSnapshot School;School.bHasEnchantment=true;School.Element=EUmbraWeaponDamageType::Lightning;
 ASC->GrantGuardShield(D,1.f,School);
 TestEqual(TEXT("Shield is a separate 130 point pool"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()),130.f);
 TestEqual(TEXT("Max health does not increase"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()),1000.f);
 TestEqual(TEXT("Armor gains two percent maximum health"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetArmorAttribute()),120.f);
 TestTrue(TEXT("Only selected elemental resistance added"),FMath::IsNearlyEqual(ASC->GetNumericAttribute(UUmbraAttributeSet::GetLightningResistanceAttribute()),.15f));
 ASC->GrantGuardShield(D,1.f,School);
 TestEqual(TEXT("Recast does not stack armor"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetArmorAttribute()),120.f);
 ASC->ClearGuardShield();TestEqual(TEXT("Removal restores armor"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetArmorAttribute()),100.f);
 ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetAttackSpeedAttribute(),2.f);
 auto Buff=ASC->MakeOutgoingSpec(UUmbraSkillFocusEffect::StaticClass(),1.f,ASC->MakeEffectContext());
 Buff.Data->SetDuration(6.f,true);Buff.Data->SetSetByCallerMagnitude(TEXT("FocusCriticalChance"),.1f);Buff.Data->SetSetByCallerMagnitude(TEXT("FocusSpeedMultiplier"),1.2f);
 const auto Handle=ASC->ApplyGameplayEffectSpecToSelf(*Buff.Data.Get());
 TestTrue(TEXT("Speed is independently multiplied"),FMath::IsNearlyEqual(ASC->GetNumericAttribute(UUmbraAttributeSet::GetAttackSpeedAttribute()),2.4f));
 D->Execution=EUmbraSkillExecution::BattleFocus;D->bSchoolGatedFire=true;D->FocusEnchantmentAP=FScalableFloat(.2f);
 ASC->TrackFocusVisual(Handle,D,School);EUmbraWeaponDamageType Element;float Coefficient=0.f;
 TestTrue(TEXT("Active buff exposes snapshot enchantment"),ASC->ReadFocusEnchantment(Element,Coefficient));
 TestEqual(TEXT("Snapshot element"),Element,EUmbraWeaponDamageType::Lightning);TestEqual(TEXT("Snapshot coefficient"),Coefficient,.2f);
 ASC->RemoveActiveGameplayEffect(Handle);TestFalse(TEXT("Dispel removes enchantment"),ASC->ReadFocusEnchantment(Element,Coefficient));
 TestEqual(TEXT("Dispel restores speed"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetAttackSpeedAttribute()),2.f);
 D->Execution=EUmbraSkillExecution::SwordStorm;D->bUseLevelDamage=true;D->bUseSchoolBuffGrowth=false;D->bOrbitSword=true;D->bBaseDamageIsCastTotal=true;
 D->BaseHitDamage.Minimum=D->BaseHitDamage.Maximum=FScalableFloat(6.f);D->BaseHitDamage.PowerCoefficient=FScalableFloat(.3f);
 FUmbraSkillDamageSnapshot Hit;TestTrue(TEXT("Orbit capture"),UmbraSkillDamage::Capture(D,ASC,UmbraGameplayTags::Input_Skill_Two,1.f,Hit));
 TestEqual(TEXT("Orbit per-hit base is never divided"),Hit.Physical.Minimum,6.f);TestEqual(TEXT("Orbit per-hit AD is never divided"),Hit.Physical.Coefficient,.3f);
 World->DestroyWorld(false);return true;
}
#endif
