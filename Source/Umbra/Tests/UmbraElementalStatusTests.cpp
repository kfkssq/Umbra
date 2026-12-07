#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraElementalStatusTest, "Umbra.Combat.ElementalStatuses",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraElementalStatusTest::RunTest(const FString& Parameters)
{
    auto* World = UWorld::CreateWorld(EWorldType::Game, false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL()); World->BeginPlay();
    auto* Enemy = World->SpawnActor<AUmbraEnemyCharacter>();
    auto* Attacker = World->SpawnActor<AUmbraEnemyCharacter>();
    if (!Enemy->HasActorBegunPlay()) Enemy->DispatchBeginPlay();
    if (!Attacker->HasActorBegunPlay()) Attacker->DispatchBeginPlay();
    auto* Target = Enemy->GetUmbraAbilitySystemComponent();
    auto* Source = Attacker->GetUmbraAbilitySystemComponent();
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 10000.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 10000.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(), 0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(), 0.f);
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill);
    Hit.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
    Hit.Config.Typed.bCanCritical = false;
    auto& Channel = Hit.Config.Typed.Channels.AddDefaulted_GetRef();
    Channel.Type = EUmbraWeaponDamageType::Cold; Channel.BaseDamage = 1.f;
    const auto Apply = [&] { TestTrue(TEXT("Damage accepted"), UmbraDamage::Apply(Source, Target, Hit)); };
    const auto Has = [&](FGameplayTag Tag) { return Target->HasMatchingGameplayTag(Tag); };
    const auto Advance = [&](float Seconds)
    {
        for (int32 I = 0; I < FMath::RoundToInt(Seconds * 100); ++I) { ++GFrameCounter; World->Tick(LEVELTICK_All, .01f); }
    };
    Apply();
    TestFalse(TEXT("Nonempty tolerance blocks freeze"), Has(UmbraGameplayTags::State_Frozen));
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(), 1.f);
    Enemy->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Apply();
    TestTrue(TEXT("Breaking hit freezes"), Has(UmbraGameplayTags::State_Frozen));
    TestTrue(TEXT("Freeze grants existing formula vulnerability"), Has(UmbraGameplayTags::State_Vulnerable));
    TestEqual(TEXT("Freeze locks movement"), Enemy->GetCharacterMovement()->MovementMode.GetValue(), MOVE_None);
    Channel.Type = EUmbraWeaponDamageType::Fire; Apply();
    Channel.Type = EUmbraWeaponDamageType::Poison; Apply();
    TestFalse(TEXT("Reverse reaction consumes burn"), Has(UmbraGameplayTags::State_Burning));
    TestFalse(TEXT("Reverse reaction suppresses incoming poison"), Has(UmbraGameplayTags::State_Poisoned));
    Advance(2.f);
    Channel.Type = EUmbraWeaponDamageType::Cold; Apply();
    Advance(1.1f);
    TestTrue(TEXT("Repeated cold refreshes only freeze"), Has(UmbraGameplayTags::State_Frozen));
    TestFalse(TEXT("Burn expires independently"), Has(UmbraGameplayTags::State_Burning));
    TestFalse(TEXT("Poison expires independently"), Has(UmbraGameplayTags::State_Poisoned));
    Enemy->Defenses->ResetDefenses();
    TestFalse(TEXT("Reset removes freeze"), Has(UmbraGameplayTags::State_Frozen));
    TestFalse(TEXT("Reset removes freeze-owned vulnerability"), Has(UmbraGameplayTags::State_Vulnerable));
    TestTrue(TEXT("Reset unlocks movement"), Enemy->GetCharacterMovement()->MovementMode != MOVE_None);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(), 0.f);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 100.f); Apply();
    TestFalse(TEXT("Shield-only hit cannot freeze"), Has(UmbraGameplayTags::State_Frozen));
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
    Hit.bReflectedDamage = true; Apply(); Hit.bReflectedDamage = false;
    TestFalse(TEXT("Reflection cannot freeze"), Has(UmbraGameplayTags::State_Frozen));
    Channel.BaseDamage = 0.f; Apply();
    TestFalse(TEXT("Zero damage cannot freeze"), Has(UmbraGameplayTags::State_Frozen));
    Channel.BaseDamage = 1.f; Apply();
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), .1f); Apply();
    TestFalse(TEXT("Death clears freeze"), Has(UmbraGameplayTags::State_Frozen));
    TestFalse(TEXT("Death clears freeze-owned vulnerability"), Has(UmbraGameplayTags::State_Vulnerable));
    TestEqual(TEXT("Death never unlocks movement"), Enemy->GetCharacterMovement()->MovementMode.GetValue(), MOVE_None);
    World->DestroyWorld(false); GEngine->DestroyWorldContext(World);
    return true;
}
#endif
