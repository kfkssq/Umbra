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
#include "GameFramework/CharacterMovementComponent.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraStatusDamageTest, "Umbra.Combat.StatusDamageAndThermalRemoval",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraStatusDamageTest::RunTest(const FString& Parameters)
{
    auto* World = UWorld::CreateWorld(EWorldType::Game, false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL()); World->BeginPlay();
    auto* Owner = World->SpawnActor<AUmbraPlayerState>();
    auto* Source = Owner->GetUmbraAbilitySystemComponent();
    if (!Source->HasBeenInitialized()) Source->InitializeComponent();
    Source->InitAbilityActorInfo(Owner, Owner); Owner->InitializeAttributes();
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(), 100.f);
    auto* Definition = NewObject<UUmbraSweepDefinition>(); Definition->bUseLevelDamage = true;
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.SkillDefinition = Definition;
    Hit.Config.Typed.bCanCritical = false;
    Hit.SkillDamage.bEnabled = Hit.SkillDamage.bHasEnchantment = true;
    Hit.SkillDamage.Physical.Minimum = Hit.SkillDamage.Physical.Maximum = 1.f;
    Hit.SkillDamage.Enchantment.Minimum = Hit.SkillDamage.Enchantment.Maximum = 0.f;
    Hit.SkillDamage.Enchantment.Coefficient = .6f;
    int32 TargetIndex = 0;
    const auto MakeTarget = [&]()
    {
        // Independent cases must neither block spawning nor receive one another's AoE.
        FActorSpawnParameters Spawn;
        Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* Enemy = World->SpawnActor<AUmbraEnemyCharacter>(FVector(++TargetIndex * 1000.f, 0, 0), FRotator::ZeroRotator, Spawn);
        if (!Enemy->HasActorBegunPlay()) Enemy->DispatchBeginPlay();
        // These assertions partition one payload across three one-second ticks.
        // Production status-duration tuning must not change this isolated fixture.
        Enemy->Statuses->FrozenDuration = 3.f;
        Enemy->Statuses->BurningDuration = 3.f;
        Enemy->Statuses->PoisonedDuration = 3.f;
        // The isolated test world has no floor. Thermal stun is a grounded control;
        // put this fixture on ground explicitly instead of testing airborne priority.
        Enemy->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        auto* ASC = Enemy->GetUmbraAbilitySystemComponent();
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 10000.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 10000.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthRegenAttribute(), 0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(), 0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(), 0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(), 0.f);
        return ASC;
    };
    const auto Advance = [&](float Time)
    { for (int32 I=0; I<FMath::RoundToInt(Time*100.f); ++I) { ++GFrameCounter; World->Tick(LEVELTICK_All,.01f); } };
    const auto Health = [](UAbilitySystemComponent* ASC) { return ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()); };
    const auto Near = [&](const TCHAR* Label, float Actual, float Expected)
    { TestTrue(FString::Printf(TEXT("%s: %g == %g"), Label, Actual, Expected), FMath::IsNearlyEqual(Actual, Expected, .03f)); };
    for (auto Element : {EUmbraWeaponDamageType::Fire, EUmbraWeaponDamageType::Poison})
    {
        auto* Target = MakeTarget(); Hit.SkillDamage.Element = Element;
        Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),100.f);
        TestTrue(TEXT("Direct elemental skill accepted"), UmbraDamage::Apply(Source, Target, Hit));
        const float AfterHit = Health(Target);
        Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),0.f);
        Advance(1.1f); Near(TEXT("First status tick uses captured AP"), AfterHit-Health(Target),20.f);
        Advance(2.1f); Near(TEXT("Expiry retains final tick, total AP coefficient once"),AfterHit-Health(Target),60.f);
        Advance(1.f); Near(TEXT("No damage after expiry"),AfterHit-Health(Target),60.f);
    }
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),100.f);
    for (auto First : {EUmbraWeaponDamageType::Fire, EUmbraWeaponDamageType::Poison})
    {
        auto* ReactionTarget = MakeTarget();
        Hit.SkillDamage.Element = First;
        UmbraDamage::Apply(Source,ReactionTarget,Hit);
        Hit.SkillDamage.Element = First == EUmbraWeaponDamageType::Fire ? EUmbraWeaponDamageType::Poison : EUmbraWeaponDamageType::Fire;
        UmbraDamage::Apply(Source,ReactionTarget,Hit);
        const float AfterExplosion = Health(ReactionTarget);
        TestFalse(TEXT("Reaction leaves no burning"),ReactionTarget->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
        TestFalse(TEXT("Reaction leaves no poison"),ReactionTarget->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
        Advance(3.5f);
        Near(TEXT("Triggering skill cannot recreate status DOT"),Health(ReactionTarget),AfterExplosion);
    }
    auto* Target = MakeTarget(); Hit.SkillDamage.Element = EUmbraWeaponDamageType::Fire;
    UmbraDamage::Apply(Source,Target,Hit);
    Hit.SkillDamage.Element = EUmbraWeaponDamageType::Cold;
    UmbraDamage::Apply(Source,Target,Hit);
    TestFalse(TEXT("Cold removes burn without freezing"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen));
    TestFalse(TEXT("Burn removed"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    TestTrue(TEXT("Removal stuns"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned));
    const float AfterExtinguish = Health(Target);
    Advance(.5f); TestTrue(TEXT("Stun holds"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned));
    Advance(.6f); TestFalse(TEXT("One second stun expires"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned));
    Advance(2.f); Near(TEXT("Extinguish cancels future fire DOT"),AfterExtinguish-Health(Target),0.f);
    UmbraDamage::Apply(Source,Target,Hit);
    TestTrue(TEXT("Later cold can freeze"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen));
    const float BeforeThaw = Health(Target);
    Hit.SkillDamage.Element = EUmbraWeaponDamageType::Fire; UmbraDamage::Apply(Source,Target,Hit);
    Near(TEXT("Thaw hit retains existing vulnerability multiplier"),BeforeThaw-Health(Target),61.f*1.2f);
    TestFalse(TEXT("Thaw removes freeze"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen));
    TestFalse(TEXT("Thaw removes owned vulnerability"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Vulnerable));
    TestFalse(TEXT("Thaw does not immediately ignite"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    const float AfterThaw=Health(Target); Advance(3.2f); Near(TEXT("Thaw hit creates no hidden fire DOT"),AfterThaw-Health(Target),0.f);
    Target=MakeTarget(); Hit.SkillDamage.EnchantmentDelivery=EUmbraEnchantmentDelivery::Periodic;
    Hit.SkillDamage.PeriodicDuration=2.5f; Hit.SkillDamage.PeriodicInterval=1.f;
    UmbraDamage::Apply(Source,Target,Hit); const float AfterPeriodicHit=Health(Target);
    Advance(2.7f); Near(TEXT("Periodic skill has exactly one payload including tail"),AfterPeriodicHit-Health(Target),60.f);
    TestFalse(TEXT("Periodic status shares payload duration"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    Target=MakeTarget(); Hit.SkillDamage.EnchantmentDelivery=EUmbraEnchantmentDelivery::Direct;
    UmbraDamage::Apply(Source,Target,Hit);
    Hit.SkillDamage.Enchantment.Coefficient=.3f;
    UmbraDamage::Apply(Source,Target,Hit);
    const float AfterRefresh=Health(Target); Advance(3.2f);
    Near(TEXT("Same skill refresh replaces old total rather than adding"),AfterRefresh-Health(Target),30.f);
    Target=MakeTarget(); Hit.SkillDamage.Enchantment.Coefficient=.6f;
    UmbraDamage::Apply(Source,Target,Hit);
    auto* SecondDefinition=NewObject<UUmbraSweepDefinition>(); SecondDefinition->bUseLevelDamage=true;
    Hit.SkillDefinition=SecondDefinition;Hit.SkillDamage.Enchantment.Coefficient=.3f;
    UmbraDamage::Apply(Source,Target,Hit);
    const float AfterTwoSkills=Health(Target);Advance(3.2f);
    Near(TEXT("Different skill payloads retain existing independent totals"),AfterTwoSkills-Health(Target),90.f);
    Target=MakeTarget();
    auto* LegacyDefinition=NewObject<UUmbraSweepDefinition>();
    FUmbraDamageRequest Explicit(EUmbraDamageSource::Skill);Explicit.SkillDefinition=LegacyDefinition;
    Explicit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;Explicit.Config.Typed.bCanCritical=false;
    auto& LegacyFire=Explicit.Config.Typed.Channels.AddDefaulted_GetRef();LegacyFire.Type=EUmbraWeaponDamageType::Fire;LegacyFire.AbilityPowerCoefficient=.25f;
    UmbraDamage::Apply(Source,Target,Explicit);const float AfterExplicit=Health(Target);Advance(3.2f);
    Near(TEXT("Authored explicit-channel skill AP coefficient supplies status DOT"),AfterExplicit-Health(Target),25.f);
    auto* FocusDefinition=NewObject<UUmbraSweepDefinition>();FocusDefinition->bSchoolGatedFire=true;
    FocusDefinition->FocusEnchantmentAP=FScalableFloat(.6f);
    auto* FocusEffect=NewObject<UGameplayEffect>();FocusEffect->DurationPolicy=EGameplayEffectDurationType::Infinite;
    FGameplayEffectSpec FocusSpec(FocusEffect,Source->MakeEffectContext(),2.f);
    const auto FocusHandle=Source->ApplyGameplayEffectSpecToSelf(FocusSpec);
    FUmbraSkillDamageSnapshot School;School.bHasEnchantment=true;School.Element=EUmbraWeaponDamageType::Poison;School.Level=2.f;
    Source->TrackFocusVisual(FocusHandle,FocusDefinition,School);
    FUmbraSkillDamageSnapshot FocusPayload;const UUmbraSweepDefinition* FocusSource=nullptr;
    TestTrue(TEXT("Focus retains source skill payload"),Source->ReadFocusStatusPayload(FocusPayload,FocusSource));
    TestEqual(TEXT("Focus status retains providing skill level"),FocusPayload.Level,2.f);
    TestTrue(TEXT("Focus status retains providing skill definition"),FocusSource==FocusDefinition);
    Target=MakeTarget();FUmbraDamageRequest Basic(EUmbraDamageSource::BasicAttack);
    Basic.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;Basic.Config.Typed.bCanCritical=false;
    auto& Physical=Basic.Config.Typed.Channels.AddDefaulted_GetRef();Physical.Type=EUmbraWeaponDamageType::Slashing;Physical.BaseDamage=1.f;
    UmbraDamage::Apply(Source,Target,Basic);const float AfterFocus=Health(Target);Advance(3.2f);
    Near(TEXT("Focus poison on a basic attack receives exactly one skill-derived DOT"),AfterFocus-Health(Target),60.f);
    Source->RemoveActiveGameplayEffect(FocusHandle);
    // Ordinary elemental weapon damage cannot grant, refresh or remove statuses.
    Basic.Config.Typed.Channels[0].Type=EUmbraWeaponDamageType::Fire;
    Basic.Config.Typed.Channels[0].BaseDamage=8.f;
    Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),0.f);
    Target=MakeTarget(); UmbraDamage::Apply(Source,Target,Basic);
    TestFalse(TEXT("Ordinary fire basic cannot ignite"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    Hit.SkillDamage.Enchantment.Minimum=Hit.SkillDamage.Enchantment.Maximum=8.f;
    Hit.SkillDamage.StatusDamageBase=6.f; Hit.SkillDamage.Element=EUmbraWeaponDamageType::Cold;
    UmbraDamage::Apply(Source,Target,Hit); UmbraDamage::Apply(Source,Target,Basic);
    TestTrue(TEXT("Ordinary fire basic cannot thaw"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen));
    for (auto Element : {EUmbraWeaponDamageType::Fire,EUmbraWeaponDamageType::Poison})
    {
        Target=MakeTarget(); Hit.SkillDamage.Element=Element;
        const float BeforeBase=Health(Target); UmbraDamage::Apply(Source,Target,Hit);
        Near(TEXT("AP zero still deals authored elemental base plus physical"),BeforeBase-Health(Target),9.f);
        const float AfterBase=Health(Target);Advance(3.2f);
        Near(TEXT("Status base is whole duration, not each tick"),AfterBase-Health(Target),6.f);
    }
    FocusDefinition->FocusEnchantmentBase=FScalableFloat(4.f);
    FocusDefinition->StatusDamageBase=FScalableFloat(4.f);
    const auto BaseFocusHandle=Source->ApplyGameplayEffectSpecToSelf(FocusSpec);
    Source->TrackFocusVisual(BaseFocusHandle,FocusDefinition,School);
    Target=MakeTarget();const float BeforeFocusBase=Health(Target);
    UmbraDamage::Apply(Source,Target,Basic);
    Near(TEXT("AP zero Focus adds base to existing basic damage"),BeforeFocusBase-Health(Target),12.f);
    TestTrue(TEXT("AP zero Focus poison applies"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    TestFalse(TEXT("Focus poison does not authorize weapon fire status"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    const float AfterFocusBase=Health(Target);Advance(3.2f);
    Near(TEXT("AP zero Focus status total"),AfterFocusBase-Health(Target),4.f);
    auto Delayed=Basic;
    TestTrue(TEXT("Capture Focus projectile offense"),UmbraDamage::CaptureOffense(Source,Delayed));
    Source->RemoveActiveGameplayEffect(BaseFocusHandle);
    Target=MakeTarget();UmbraDamage::Apply(Source,Target,Delayed);
    TestTrue(TEXT("Delayed Focus retains cast status eligibility after buff expiry"),Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    const float AfterDelayed=Health(Target);Advance(3.2f);
    Near(TEXT("Delayed Focus retains captured status base"),AfterDelayed-Health(Target),4.f);

    World->DestroyWorld(false); GEngine->DestroyWorldContext(World); return true;
}
#endif
