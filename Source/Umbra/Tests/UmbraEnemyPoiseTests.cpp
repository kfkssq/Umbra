#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyRecoveryProfile.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Skills/UmbraSweepDefinition.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraEnemyPoiseTest,"Umbra.Combat.EnemyPoise",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraEnemyPoiseTest::RunTest(const FString& Parameters)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL());World->BeginPlay();
    auto* Enemy=World->SpawnActor<AUmbraEnemyCharacter>(FVector(200,0,100),FRotator::ZeroRotator);
    auto* Source=World->SpawnActor<AUmbraEnemyCharacter>();
    if(!Enemy->HasActorBegunPlay())Enemy->DispatchBeginPlay();
    if(!Source->HasActorBegunPlay())Source->DispatchBeginPlay();
    Enemy->GetMesh()->SetSkeletalMeshAsset(LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male/Meshes/SKM_DKM_Full_With_Sword")));
    auto* Control=Enemy->CrowdControl.Get();Control->bUsePoiseReactions=true;Control->HitReactionCooldown=0.f;
    Control->RecoveryProfile=LoadObject<UUmbraEnemyRecoveryProfile>(nullptr,TEXT("/Game/Enemies/DarkKnight/DA_DarkKnightRecovery"));
    auto* ASC=Enemy->GetUmbraAbilitySystemComponent();
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetBlockChanceAttribute(),0.f);
    Enemy->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    FUmbraDamageRequest Hit(EUmbraDamageSource::BasicAttack);
    Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;Hit.Config.Typed.bCanCritical=false;
    auto& Damage=Hit.Config.Typed.Channels.AddDefaulted_GetRef();Damage.Type=EUmbraWeaponDamageType::Slashing;Damage.BaseDamage=1.f;
    auto Apply=[&]{return UmbraDamage::Apply(Source->GetUmbraAbilitySystemComponent(),ASC,Hit);};
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(),0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetSlashingResistanceAttribute(),0.f);
    Enemy->Defenses->ToughnessLifePerLayer=.01f;
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),400.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),400.f);
    Enemy->Defenses->ResetDefenses();
    for(int I=0;I<3;++I){Apply();TestFalse(TEXT("Unbroken poise never interrupts"),Control->IsControlled());}
    Apply();TestEqual(TEXT("Breaking hit reacts immediately"),Control->State,EUmbraEnemyControlState::Knockback);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),400.f);
    Apply();TestEqual(TEXT("Repeated hit cannot replace current control"),Control->State,EUmbraEnemyControlState::Knockback);
    Control->ClearForDeath();Enemy->Defenses->ResetDefenses();
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),100.f);
    Apply();TestEqual(TEXT("Shield-only hit does not consume poise"),Enemy->GetAttributeSet()->GetToughness(),4.f);
    TestFalse(TEXT("Shield-only hit never controls"),Control->IsControlled());
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),1.f);
    Apply();TestEqual(TEXT("Dodged hit does not consume poise"),Enemy->GetAttributeSet()->GetToughness(),4.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),.01f);
    TestFalse(TEXT("Even partial poise recovery protects"),Control->CanReceivePoiseReaction());
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),0.f);
    TestTrue(TEXT("Zero poise allows a reaction"),Control->CanReceivePoiseReaction());
    Control->bUsePoiseReactions=false;TestFalse(TEXT("Legacy opt-out preserved"),Control->CanReceivePoiseReaction());
    Control->bUsePoiseReactions=true;Control->HitReactionCooldown=0.f;
    // No physics floor in this unit world; use a stationary grounded fixture for the transition test.
    Enemy->GetCharacterMovement()->DisableMovement();
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetDodgeChanceAttribute(),0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),1.f);
    Enemy->Defenses->PhysicalPhase=EUmbraDefensePhase::Guarded;
    auto* Skill=NewObject<UUmbraSweepDefinition>();
    Skill->HitReaction.Control=EUmbraHitControl::Knockdown;
    FUmbraDamageRequest PhaseHit(EUmbraDamageSource::Skill);PhaseHit.Config=Hit.Config;PhaseHit.SkillDefinition=Skill;
    UmbraSkillDamage::Capture(Skill,Source->GetUmbraAbilitySystemComponent(),FGameplayTag(),1.f,PhaseHit.SkillDamage);
    Skill->HitReaction.Control=EUmbraHitControl::None;
    UmbraDamage::Apply(Source->GetUmbraAbilitySystemComponent(),ASC,PhaseHit);
    TestEqual(TEXT("Cast snapshot chooses knockdown instead of default knockback"),Control->State,EUmbraEnemyControlState::FallingDown);
    FUmbraHitReactionConfig Launch;Launch.Control=EUmbraHitControl::Launch;Launch.bContinueOwnKnockdown=true;
    TestFalse(TEXT("Another cast cannot hijack downed target"),Control->ApplyHitReaction(Launch,Source,FVector::ZeroVector,FVector::ForwardVector,FGuid::NewGuid()));
    TestTrue(TEXT("Same cast can continue knockdown into launch"),Control->ApplyHitReaction(Launch,Source,FVector::ZeroVector,FVector::ForwardVector,PhaseHit.SkillDamage.ControlCastId));
    TestEqual(TEXT("Continuation launches"),Control->State,EUmbraEnemyControlState::Airborne);
    TestFalse(TEXT("Repeated launch cannot reset air phase"),Control->ApplyHitReaction(Launch,Source,FVector::ZeroVector,FVector::ForwardVector,PhaseHit.SkillDamage.ControlCastId));
    Control->ClearForDeath();Enemy->Defenses->ResetDefenses();Enemy->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    PhaseHit.SkillDamage.Reaction.Control=EUmbraHitControl::None;PhaseHit.SkillDamage.Reaction.bConsumesPoise=false;
    UmbraDamage::Apply(Source->GetUmbraAbilitySystemComponent(),ASC,PhaseHit);
    TestEqual(TEXT("Reaction opt-out never bypasses absorption"),Enemy->GetAttributeSet()->GetToughness(),3.f);
    TestFalse(TEXT("Intermediate phase never controls"),Control->IsControlled());
    Control->ReceiveExplosionLaunch(FVector(150,0,300));
    TestFalse(TEXT("Explosion preserves positive poise protection"),Control->IsControlled());
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),0.f);
    Control->HitReactionCooldown=10.f;
    Control->Knockback(FVector(150,0,0));
    TestEqual(TEXT("Explosion fixture begins in recoil"),Control->State,EUmbraEnemyControlState::Knockback);
    Control->ReceiveExplosionLaunch(FVector(150,0,300));
    TestEqual(TEXT("Explosion upgrades recoil to launch"),Control->State,EUmbraEnemyControlState::Airborne);
    Control->ClearForDeath();Enemy->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Control->Knockdown();
    Control->ReceiveExplosionLaunch(FVector(150,0,300));
    TestEqual(TEXT("Overlapping explosion preserves ground recovery"),Control->State,EUmbraEnemyControlState::FallingDown);
    World->DestroyWorld(false);GEngine->DestroyWorldContext(World);return true;
}
#endif
