#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Audio/UmbraAudioSubsystem.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraPoisonFireTest, "Umbra.Combat.PoisonFireReaction",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraPoisonFireTest::RunTest(const FString& Parameters)
{
    auto* World = UWorld::CreateWorld(EWorldType::Game, false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL()); World->BeginPlay();
    const auto Spawn = [&](FVector Position)
    {
        FActorSpawnParameters SpawnInfo; SpawnInfo.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* E = World->SpawnActor<AUmbraEnemyCharacter>(Position, FRotator::ZeroRotator, SpawnInfo);
        if (!E->HasActorBegunPlay()) E->DispatchBeginPlay();
        auto* A = E->GetUmbraAbilitySystemComponent();
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 10000.f);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 10000.f);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(), 0.f);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(), 0.f);
        A->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(), 0.f);
        E->Statuses->PoisonFireMinimumInterval = 0.f;
        return E;
    };
    auto* Attacker = Spawn(FVector(1000, 0, 0));
    auto* Center = Spawn(FVector::ZeroVector);
    auto* Near = Spawn(FVector(150, 0, 0));
    auto* Far = Spawn(FVector(400, 0, 0));
    auto* Source = Attacker->GetUmbraAbilitySystemComponent();
    auto* Target = Center->GetUmbraAbilitySystemComponent();
    auto* Neighbor = Near->GetUmbraAbilitySystemComponent();
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill);
    Hit.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
    Hit.Config.Typed.bCanCritical = false;
    Hit.Config.Typed.Channels.AddDefaulted_GetRef().BaseDamage = 5.f;
    const auto Apply = [&](UAbilitySystemComponent* A, EUmbraWeaponDamageType Type)
    {
        Hit.Config.Typed.Channels[0].Type = Type;
        TestTrue(TEXT("Unified damage request accepted"), UmbraDamage::Apply(Source, A, Hit));
    };
    const auto Poison = [&] { Apply(Target, EUmbraWeaponDamageType::Poison); };
    const auto Fire = [&] { Apply(Target, EUmbraWeaponDamageType::Fire); };
    // Reaction counts remain independent of the skill-derived damage magnitude.
    const auto Count = [&] { return Center->Statuses->GetPoisonFireCount(); };
    int32 CenterAudioCount = 0, ReactionImpactCount = 0;
    auto* Audio = World->GetSubsystem<UUmbraAudioSubsystem>();
    const auto AudioHandle = Audio->OnDispatchedForTest.AddLambda([&](UObject*, EUmbraAudioEvent Event, const FUmbraAudioContext& Context)
    {
        if (Event == EUmbraAudioEvent::PoisonFireExplosion) ++CenterAudioCount;
        if (Event == EUmbraAudioEvent::DamageImpact && Context.DamageForm == EUmbraDamageAudioForm::MagicBurst) ++ReactionImpactCount;
    });
    Fire();
    TestEqual(TEXT("Fire on clean target does not react"), Count(), 0u);
    Center->Statuses->ClearStatuses(); Poison();
    Apply(Neighbor, EUmbraWeaponDamageType::Poison);
    const float NearBefore = Neighbor->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    const float FarBefore = Far->GetUmbraAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    Fire();
    TestEqual(TEXT("Poison followed by direct fire reacts once"), Count(), 1u);
    TestEqual(TEXT("One central audio dispatch despite multiple victims"), CenterAudioCount, 1);
    TestEqual(TEXT("No per-victim explosion impact audio"), ReactionImpactCount, 0);
    TestFalse(TEXT("Center poison consumed"), Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    TestFalse(TEXT("Trigger does not reapply burning"), Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    TestTrue(TEXT("Neighbor receives reaction damage"), Neighbor->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) < NearBefore);
    TestEqual(TEXT("Outside sphere remains untouched"), Far->GetUmbraAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()), FarBefore);
    TestTrue(TEXT("Poisoned neighbor retains poison; no chain"), Neighbor->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    TestEqual(TEXT("Neighbor never reacts to Reaction source"), Near->Statuses->GetPoisonFireCount(), 0u);
    Fire();
    TestEqual(TEXT("Repeated same-frame fire cannot spend consumed poison"), Count(), 1u);
    Poison(); Fire();
    TestEqual(TEXT("Same-frame reapplication still cannot double explode"), Count(), 1u);
    ++GFrameCounter;
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 1000.f);
    Fire(); TestEqual(TEXT("Full shield blocks reaction"), Count(), 1u);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
    Hit.bReflectedDamage = true; Fire(); Hit.bReflectedDamage = false;
    TestEqual(TEXT("Reflection cannot react"), Count(), 1u);
    Hit.Source = EUmbraDamageSource::Skill; Hit.bIndependentPeriodicDamage = true;
    Fire(); Hit.bIndependentPeriodicDamage = false; Hit.Source = EUmbraDamageSource::Skill;
    TestEqual(TEXT("Periodic fire cannot react"), Count(), 1u);
    Hit.Config.Typed.Channels[0].BaseDamage = 0.f; Fire();
    TestEqual(TEXT("Zero damage cannot react"), Count(), 1u);
    Hit.Config.Typed.Channels[0].BaseDamage = 5.f;
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(), 1000.f); Fire();
    TestEqual(TEXT("Nonempty tolerance blocks reaction"), Count(), 1u);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(), 0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), .01f); Fire();
    TestEqual(TEXT("Partial shield with health overflow reacts"), Count(), 2u);
    Center->Statuses->ClearStatuses(); ++GFrameCounter;
    auto& Added = Hit.Config.Typed.Channels.AddDefaulted_GetRef();
    Added.Type = EUmbraWeaponDamageType::Poison; Added.BaseDamage = 5.f;
    Fire();
    TestEqual(TEXT("New poison in same mixed hit cannot react"), Count(), 2u);
    TestTrue(TEXT("Mixed hit may grant initial poison"), Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    Hit.Config.Typed.Channels.SetNum(1);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), .001f); Fire();
    TestEqual(TEXT("Lethal trigger hit never explodes corpse"), Count(), 2u);
    TestFalse(TEXT("Death removes poison"), Target->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    auto* Reverse = Spawn(FVector(2000, 0, 0));
    auto* ReverseASC = Reverse->GetUmbraAbilitySystemComponent();
    Apply(ReverseASC, EUmbraWeaponDamageType::Fire);
    ++GFrameCounter;
    Apply(ReverseASC, EUmbraWeaponDamageType::Poison);
    TestEqual(TEXT("Poison on burning reacts once"), Reverse->Statuses->GetPoisonFireCount(), 1u);
    TestFalse(TEXT("Reverse consumes burning"), ReverseASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning));
    TestFalse(TEXT("Reverse trigger does not reapply poison"), ReverseASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned));
    Audio->OnDispatchedForTest.Remove(AudioHandle);
    World->DestroyWorld(false); GEngine->DestroyWorldContext(World);
    return true;
}
#endif
