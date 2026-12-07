#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Skills/UmbraSweepDefinition.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraReactionScalingTest,"Umbra.Combat.ReactionScaling",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraReactionScalingTest::RunTest(const FString&)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL()); World->BeginPlay();
    auto* Owner=World->SpawnActor<AUmbraPlayerState>();
    auto* Source=Owner->GetUmbraAbilitySystemComponent();
    if (!Source->HasBeenInitialized()) Source->InitializeComponent();
    Source->InitAbilityActorInfo(Owner,Owner); Owner->InitializeAttributes();
    int32 Group=0;
    const auto Spawn=[&](FVector Location)
    {
        FActorSpawnParameters P; P.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* E=World->SpawnActor<AUmbraEnemyCharacter>(Location,FRotator::ZeroRotator,P);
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
        return E;
    };
    const auto Run=[&](FUmbraDamageRequest Trigger, EUmbraWeaponDamageType Element, float Expected, bool Defended=false)
    {
        const FVector Origin(++Group*1500.f,0,0);
        auto* Center=Spawn(Origin); auto* Near=Spawn(Origin+FVector(100,0,0)); auto* Far=Spawn(Origin+FVector(221,0,0));
        FUmbraDamageRequest Prime(EUmbraDamageSource::Skill);
        Prime.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels; Prime.Config.Typed.bCanCritical=false;
        auto& C=Prime.Config.Typed.Channels.AddDefaulted_GetRef(); C.BaseDamage=1;
        C.Type=Element==EUmbraWeaponDamageType::Fire ? EUmbraWeaponDamageType::Poison : EUmbraWeaponDamageType::Fire;
        TestTrue(TEXT("Prime status"),UmbraDamage::Apply(Source,Center->GetUmbraAbilitySystemComponent(),Prime));
        auto* A=Near->GetUmbraAbilitySystemComponent();
        if (Defended)
        {
            A->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(),100);
            A->SetNumericAttributeBase(UUmbraAttributeSet::GetFireResistanceAttribute(),.5f);
            A->AddLooseGameplayTag(UmbraGameplayTags::State_Vulnerable);
            A->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),10);
        }
        ++GFrameCounter;
        const float Before=A->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())+A->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute());
        TestTrue(TEXT("Trigger accepted"),UmbraDamage::Apply(Source,Center->GetUmbraAbilitySystemComponent(),Trigger));
        const float Loss=Before-A->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())-A->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute());
        TestTrue(FString::Printf(TEXT("Reaction %.3f equals %.3f"),Loss,Expected),FMath::IsNearlyEqual(Loss,Expected,.03f));
        TestEqual(TEXT("One reaction"),Center->Statuses->GetPoisonFireCount(),1u);
        TestEqual(TEXT("Outside radius unchanged"),Far->GetUmbraAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),10000.f);
    };
    auto* Definition=NewObject<UUmbraSweepDefinition>();
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.SkillDefinition=Definition;
    Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels; Hit.Config.Typed.bCanCritical=false;
    Hit.SkillDamage.bEnabled=Hit.SkillDamage.bHasEnchantment=true;
    Hit.SkillDamage.Physical.Minimum=Hit.SkillDamage.Physical.Maximum=1;
    Hit.SkillDamage.Enchantment.Minimum=Hit.SkillDamage.Enchantment.Maximum=40;
    Hit.SkillDamage.Enchantment.Coefficient=.8f; Hit.SkillDamage.Level=2;
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),100);
    TestTrue(TEXT("Capture cast offense"),UmbraDamage::CaptureOffense(Source,Hit));
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),1000);
    for (auto Element : {EUmbraWeaponDamageType::Fire,EUmbraWeaponDamageType::Poison})
    { Hit.SkillDamage.Element=Element; Run(Hit,Element,60); }
    Hit.CapturedAP=0; Run(Hit,Hit.SkillDamage.Element,20); Hit.CapturedAP=100;
    auto Delayed=Hit; Delayed.bOffenseCaptured=false;
    FUmbraSkillDamageSnapshot Captured;
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),100);
    TestTrue(TEXT("Capture skill reaction offense"),UmbraSkillDamage::Capture(Definition,Source,{},2,Captured));
    Delayed.SkillDamage.bReactionOffenseCaptured=Captured.bReactionOffenseCaptured;
    Delayed.SkillDamage.ReactionAP=Captured.ReactionAP;
    Delayed.SkillDamage.ReactionSourceTags=Captured.ReactionSourceTags;
    Delayed.SkillDamage.ReactionBonuses=Captured.ReactionBonuses;
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),1000);
    Run(Delayed,Delayed.SkillDamage.Element,60);
    Delayed.SkillDamage.EnchantmentDelivery=EUmbraEnchantmentDelivery::Periodic;
    Delayed.SkillDamage.PeriodicDuration=4; Delayed.SkillDamage.PeriodicInterval=.5f;
    Run(Delayed,Delayed.SkillDamage.Element,60);
    Hit.SkillDamage.Level=4; Hit.SkillDamage.Enchantment.Minimum=Hit.SkillDamage.Enchantment.Maximum=80;
    Hit.SkillDamage.Enchantment.Coefficient=1.2f; Run(Hit,Hit.SkillDamage.Element,100);
    Hit.SkillDamage.Enchantment.Minimum=Hit.SkillDamage.Enchantment.Maximum=40; Hit.SkillDamage.Enchantment.Coefficient=.8f;
    Hit.SkillDamage.EnchantmentDelivery=EUmbraEnchantmentDelivery::Periodic;
    Hit.SkillDamage.PeriodicDuration=4; Hit.SkillDamage.PeriodicInterval=.5f;
    Run(Hit,Hit.SkillDamage.Element,60); // Entire 120-point payload, not a 15-point tick.
    Hit.SkillDamage.EnchantmentDelivery=EUmbraEnchantmentDelivery::Direct;
    UmbraDamageBonuses::FCapturedBonus A; A.Bonus.AttackSource=EUmbraBonusAttackSource::Skill; A.Bonus.Magnitude=FScalableFloat(.5f);
    Hit.CapturedBonuses.Add(A);
    A.Bonus.AttackSource=EUmbraBonusAttackSource::BasicAttack; A.Bonus.Magnitude=FScalableFloat(9); Hit.CapturedBonuses.Add(A);
    A.Bonus.AttackSource=EUmbraBonusAttackSource::Any; A.Bonus.Bucket=EUmbraDamageBucket::Multiplicative; A.Bonus.Magnitude=FScalableFloat(2); Hit.CapturedBonuses.Add(A);
    Hit.CapturedCriticalChance=1; Hit.CapturedCriticalMultiplier=10;
    auto* Rules=NewObject<UUmbraDamageRules>(); Rules->bUsePercentageResistance=true;
    Rules->DefenseK=100; Rules->DefenseKPerAttackerLevel=0;
    Hit.Config.Typed.Rules=Rules;
    Run(Hit,Hit.SkillDamage.Element,54,true); // 60 * 1.5 * 2 * 1.2 / 2 / 2.
    auto* FocusDefinition=NewObject<UUmbraSweepDefinition>(); FocusDefinition->bSchoolGatedFire=true;
    FocusDefinition->FocusEnchantmentAP=FScalableFloat(.6f);
    auto* FocusEffect=NewObject<UGameplayEffect>(); FocusEffect->DurationPolicy=EGameplayEffectDurationType::Infinite;
    FGameplayEffectSpec FocusSpec(FocusEffect,Source->MakeEffectContext(),3);
    auto Handle=Source->ApplyGameplayEffectSpecToSelf(FocusSpec);
    FUmbraSkillDamageSnapshot School; School.bHasEnchantment=true; School.Element=EUmbraWeaponDamageType::Poison; School.Level=3;
    Source->TrackFocusVisual(Handle,FocusDefinition,School);
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),100);
    FUmbraDamageRequest Basic(EUmbraDamageSource::BasicAttack); Basic.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;
    auto& Weapon=Basic.Config.Typed.Channels.AddDefaulted_GetRef(); Weapon.Type=EUmbraWeaponDamageType::Poison; Weapon.BaseDamage=500;
    TestTrue(TEXT("Capture focus at cast"),UmbraDamage::CaptureOffense(Source,Basic));
    const float FocusExpected=.5f*(Basic.CapturedFocusPayload.Enchantment.Minimum+100*Basic.CapturedFocusPayload.Enchantment.Coefficient);
    Source->RemoveActiveGameplayEffect(Handle); Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),1000);
    Run(Basic,EUmbraWeaponDamageType::Poison,FocusExpected);
    World->DestroyWorld(false); GEngine->DestroyWorldContext(World); return true;
}
#endif
