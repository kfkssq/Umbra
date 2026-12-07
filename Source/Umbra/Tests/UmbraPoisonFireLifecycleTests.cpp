#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "Skills/UmbraPeriodicEnchantmentComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraPoisonFireLifecycleTest, "Umbra.Combat.PoisonFireLifecycle",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraPoisonFireLifecycleTest::RunTest(const FString& Parameters)
{
    auto* World = UWorld::CreateWorld(EWorldType::Game, false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL()); World->BeginPlay();
    const auto Spawn = [&](FVector Position)
    {
        FActorSpawnParameters P; P.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* E=World->SpawnActor<AUmbraEnemyCharacter>(Position,FRotator::ZeroRotator,P);
        if (!E->HasActorBegunPlay()) E->DispatchBeginPlay();
        auto* ASC=E->GetUmbraAbilitySystemComponent();
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),10000.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),10000.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthRegenAttribute(),0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(),0.f);
        ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetFireResistanceAttribute(),0.f);
        E->Statuses->PoisonFireMinimumInterval=0.f;
        return E;
    };
    auto* A=Spawn(FVector(1000,0,0))->GetUmbraAbilitySystemComponent();
    auto* B=Spawn(FVector(1100,0,0))->GetUmbraAbilitySystemComponent();
    auto* Center=Spawn(FVector::ZeroVector);
    auto* Target=Center->GetUmbraAbilitySystemComponent();
    auto* Edge=Spawn(FVector(220,0,0))->GetUmbraAbilitySystemComponent();
    auto* Beyond=Spawn(FVector(220.1,0,0))->GetUmbraAbilitySystemComponent();
    const auto Hit = [&](UAbilitySystemComponent* From,UAbilitySystemComponent* To,EUmbraWeaponDamageType Type)
    {
        FUmbraDamageRequest R(EUmbraDamageSource::Skill);
        R.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;R.Config.Typed.bCanCritical=false;
        auto& C=R.Config.Typed.Channels.AddDefaulted_GetRef();C.Type=Type;C.BaseDamage=5.f;
        TestTrue(TEXT("Hit accepted by unified path"),UmbraDamage::Apply(From,To,R));
    };
    Hit(A,Target,EUmbraWeaponDamageType::Poison);
    const float EdgeBefore=Edge->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    const float BeyondBefore=Beyond->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    bool bReentered=false;
    const auto Handle=Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute())
        .AddLambda([&](const FOnAttributeChangeData& Change)
        {
            if (!bReentered && Change.NewValue<Change.OldValue)
            {
                bReentered=true;
                Hit(B,Target,EUmbraWeaponDamageType::Fire);
            }
        });
    Hit(A,Target,EUmbraWeaponDamageType::Fire);
    Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(Handle);
    TestTrue(TEXT("Second source hit reentered through health delegate"),bReentered);
    TestEqual(TEXT("Two sources atomically consume one poison with skill-derived damage"),Center->Statuses->GetPoisonFireCount(),1u);
    TestEqual(TEXT("Exact radius receives half the triggering five-point skill"),EdgeBefore-Edge->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),2.5f);
    TestEqual(TEXT("Just outside actor-center radius is untouched"),Beyond->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),BeyondBefore);

    // Attach through the existing periodic-enchantment implementation, never a second DOT.
    auto* DotEnemy=Spawn(FVector(3000,0,0));auto* DotTarget=DotEnemy->GetUmbraAbilitySystemComponent();
    Hit(A,DotTarget,EUmbraWeaponDamageType::Poison);
    auto* PoisonDefinition=NewObject<UUmbraSweepDefinition>();
    auto* FireDefinition=NewObject<UUmbraSweepDefinition>();
    FUmbraSkillDamageSnapshot S;S.bEnabled=true;S.bHasEnchantment=true;
    S.EnchantmentDelivery=EUmbraEnchantmentDelivery::Periodic;
    S.Enchantment.Minimum=S.Enchantment.Maximum=300.f;
    S.PeriodicDuration=.3f;S.PeriodicInterval=.1f;S.Element=EUmbraWeaponDamageType::Poison;
    TestTrue(TEXT("Existing poison periodic attached"),UUmbraPeriodicEnchantmentComponent::Attach(A,DotTarget,PoisonDefinition,S,nullptr,300.f));
    S.Element=EUmbraWeaponDamageType::Fire;S.Enchantment.Minimum=S.Enchantment.Maximum=30.f;
    TestTrue(TEXT("Independent fire periodic attached"),UUmbraPeriodicEnchantmentComponent::Attach(A,DotTarget,FireDefinition,S,nullptr,30.f));
    Hit(A,DotTarget,EUmbraWeaponDamageType::Fire);
    const float AfterReaction=DotTarget->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    for (int32 I=0;I<36;++I) { ++GFrameCounter;World->Tick(LEVELTICK_All,.01f); }
    const float PeriodicLoss=AfterReaction-DotTarget->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    TestTrue(TEXT("Reaction cancels both fire and poison payloads"),FMath::IsNearlyZero(PeriodicLoss,.02f));
    TestEqual(TEXT("Remaining fire DOT never causes another reaction"),DotEnemy->Statuses->GetPoisonFireCount(),1u);
    TestFalse(TEXT("Consumed poison is not refreshed by old periodic ticks"),DotTarget->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    TestFalse(TEXT("Consumed fire is not reapplied by triggering hit"),DotTarget->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    Hit(A,DotTarget,EUmbraWeaponDamageType::Fire);
    S.Element=EUmbraWeaponDamageType::Fire;
    TestTrue(TEXT("Reverse fire payload attached"),UUmbraPeriodicEnchantmentComponent::Attach(A,DotTarget,FireDefinition,S,nullptr,30.f));
    S.Element=EUmbraWeaponDamageType::Poison;
    TestTrue(TEXT("Reverse poison payload attached"),UUmbraPeriodicEnchantmentComponent::Attach(A,DotTarget,PoisonDefinition,S,nullptr,300.f));
    ++GFrameCounter;
    Hit(A,DotTarget,EUmbraWeaponDamageType::Poison);
    const float ReverseHealth=DotTarget->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    for (int32 I=0;I<36;++I) { ++GFrameCounter;World->Tick(LEVELTICK_All,.01f); }
    TestEqual(TEXT("Reverse reaction committed"),DotEnemy->Statuses->GetPoisonFireCount(),2u);
    TestTrue(TEXT("Reverse cancels both periodic payloads"),FMath::IsNearlyEqual(ReverseHealth,DotTarget->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),.02f));
    TestFalse(TEXT("Reverse leaves no poison"),DotTarget->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    TestFalse(TEXT("Reverse leaves no fire"),DotTarget->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    World->DestroyWorld(false);GEngine->DestroyWorldContext(World);
    return true;
}
#endif
