#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSweepAbility.h"
#include "UI/UmbraSkillBar.h"
#include "Player/UmbraPlayerState.h"
#include "UmbraPlayerController.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "HAL/IConsoleManager.h"
#include "Misc/ScopeExit.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSweepSectorTest,"Umbra.Skills.SweepSector",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSweepSectorTest::RunTest(const FString& Parameters)
{
    auto* Narrow=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Prototype/DA_Sweep"));
    auto* Wide=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Prototype/DA_WideSweep"));
    if (!TestNotNull(TEXT("Saved sweep definition"),Narrow) || !TestNotNull(TEXT("Saved variant definition"),Wide)) return false;
    FString Reason;
    TestTrue(TEXT("Base validates"),Narrow->Validate(Reason)); TestTrue(TEXT("Variant validates"),Wide->Validate(Reason));
    const FVector O=FVector::ZeroVector, F=FVector::ForwardVector;
    TestTrue(TEXT("Forward target"),Narrow->ContainsTarget(O,F,FVector(180,0,0)));
    TestFalse(TEXT("Behind is excluded"),Narrow->ContainsTarget(O,F,FVector(-100,0,0)));
    TestFalse(TEXT("Vertical floor separation"),Narrow->ContainsTarget(O,F,FVector(100,0,200)));
    TestFalse(TEXT("Base excludes outer target"),Narrow->ContainsTarget(O,F,FVector(300,0,0)));
    TestTrue(TEXT("Variant includes outer target"),Wide->ContainsTarget(O,F,FVector(300,0,0)));
    TestFalse(TEXT("Base excludes side target"),Narrow->ContainsTarget(O,F,FVector(60,190,0)));
    TestTrue(TEXT("Variant includes side target"),Wide->ContainsTarget(O,F,FVector(60,190,0)));
    TestTrue(TEXT("Variants share a montage"),Narrow->Montage==Wide->Montage);
    TestTrue(TEXT("Variant tradeoff lowers weapon multiplier"),Wide->Damage.Typed.WeaponMultiplier<Narrow->Damage.Typed.WeaponMultiplier);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSkillCooldownViewTest,"Umbra.Skills.CooldownView",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSkillCooldownViewTest::RunTest(const FString& Parameters)
{
    auto* Ignore = IConsoleManager::Get().FindConsoleVariable(TEXT("umbra.Skills.IgnoreCooldowns"));
    const int32 Previous = Ignore->GetInt();
    ON_SCOPE_EXIT { Ignore->Set(Previous, ECVF_SetByCode); };
    Ignore->Set(0, ECVF_SetByCode);
    auto* Definition=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Prototype/DA_Sweep"));
    if (!TestNotNull(TEXT("Definition"),Definition)) return false;
    UWorld* World=UWorld::CreateWorld(EWorldType::Game,false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL());
    auto* PC=World->SpawnActor<APlayerController>(); PC->Player=NewObject<ULocalPlayer>(GEngine);
    auto* PS=World->SpawnActor<AUmbraPlayerState>(); PC->PlayerState=PS;
    FUmbraSkillSlot SkillSlot; SkillSlot.Definition=Definition; SkillSlot.InputTag=UmbraGameplayTags::Input_Skill_One; SkillSlot.KeyLabel=FText::FromString(TEXT("Q"));
    PS->InitialSkillSlots.Add(SkillSlot);
    auto* ASC=PS->GetUmbraAbilitySystemComponent(); ASC->InitAbilityActorInfo(PS,PS); PS->InitializeAttributes(); PS->GrantInitialAbilities();
    auto* Widget=NewObject<UUmbraSkillSlotWidget>(PC); Widget->SetOwningPlayer(PC);
    TestTrue(TEXT("UI observes granted source object"),Widget->ReadViewState().bGranted);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetResourceAttribute(),100.f);
    auto Cost=ASC->MakeOutgoingSpec(UUmbraSkillCostEffect::StaticClass(),1,ASC->MakeEffectContext());
    Cost.Data->SetSetByCallerMagnitude(FName(TEXT("SkillCost")),-15.f); ASC->ApplyGameplayEffectSpecToSelf(*Cost.Data.Get());
    TestEqual(TEXT("Cost uses GAS resource"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetResourceAttribute()),85.f);
    auto Cooldown=ASC->MakeOutgoingSpec(UUmbraSkillCooldownEffect::StaticClass(),1,ASC->MakeEffectContext());
    Cooldown.Data->SetDuration(4.f,true); Cooldown.Data->DynamicGrantedTags.AddTag(Definition->CooldownTag);
    const auto CooldownHandle=ASC->ApplyGameplayEffectSpecToSelf(*Cooldown.Data.Get());
    TestTrue(TEXT("Cooldown granted tag is present"),ASC->HasMatchingGameplayTag(Definition->CooldownTag));
    auto View=Widget->ReadViewState();
    TestTrue(TEXT("UI observes actual active effect"),View.CooldownRemaining>3.9f && View.CooldownFraction>0.97f);
    Ignore->Set(1, ECVF_SetByCode);
    TestEqual(TEXT("Debug bypass hides existing cooldown"),Widget->ReadViewState().CooldownRemaining,0.f);
    TestTrue(TEXT("Debug bypass preserves authored duration"),Definition->CooldownSeconds>0.f);
    Ignore->Set(0, ECVF_SetByCode);
    TestTrue(TEXT("Restoring cooldown observes the same GE"),Widget->ReadViewState().CooldownRemaining>0.f);
    ASC->RemoveActiveGameplayEffect(CooldownHandle);
    TestEqual(TEXT("Removing effect resets UI without a local timer"),Widget->ReadViewState().CooldownRemaining,0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetResourceAttribute(),0.f);
    TestFalse(TEXT("Unaffordable state uses GAS"),Widget->ReadViewState().bAffordable);
    ASC->AddLooseGameplayTag(UmbraGameplayTags::State_Stunned);
    TestTrue(TEXT("Stunned state blocks the slot"),Widget->ReadViewState().bBlocked);
    PS->InitialSkillSlots.Reset(); TestFalse(TEXT("Missing slot clears view"),Widget->ReadViewState().bGranted);
    GEngine->DestroyWorldContext(World); World->DestroyWorld(false);
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraGreystoneExpansionTest,"Umbra.Skills.GreystoneExpansion",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraGreystoneExpansionTest::RunTest(const FString& Parameters)
{
    TSet<FGameplayTag> Cooldowns;
    for (const TCHAR* Name : {TEXT("SwordStorm"), TEXT("LeapSlam"), TEXT("Guard"), TEXT("StoneRecovery")})
    {
        auto* Definition = LoadObject<UUmbraSweepDefinition>(nullptr, *FString::Printf(TEXT("/Game/Skills/Greystone/DA_%s"), Name));
        if (!TestNotNull(Name, Definition)) return false;
        FString Reason;
        TestTrue(Name, Definition->Validate(Reason));
        TestNotNull(TEXT("Configured icon"), Definition->Icon.Get());
        if (Definition->Execution == EUmbraSkillExecution::SwordStorm && !Definition->bOrbitSword)
            TestTrue(TEXT("Storm animation spans the six pulses"), Definition->Montage && Definition->Montage->GetPlayLength()/Definition->PlayRate >= 3.f);
        if (Definition->bOrbitSword) { TestNotNull(TEXT("Orbit uses extracted sword mesh"), Definition->OrbitSwordMesh.Get()); TestTrue(TEXT("Summon is a single swing"), Definition->Montage && Definition->Montage->SlotAnimTracks[0].AnimTrack.AnimSegments[0].LoopingCount == 1); }
        TestTrue(TEXT("Montage uses the character's output slot"), Definition->Montage && Definition->Montage->SlotAnimTracks.Num() == 1
            && Definition->Montage->SlotAnimTracks[0].SlotName == TEXT("UpperBody"));
        if (Definition->Execution == EUmbraSkillExecution::StoneRecovery && Definition->Montage)
        {
            const auto& Segments = Definition->Montage->SlotAnimTracks[0].AnimTrack.AnimSegments;
            const auto* Animation = Segments.Num() ? Cast<UAnimSequence>(Segments[0].GetAnimReference()) : nullptr;
            if (Definition->bSkyRecovery)
            {
                TestTrue(TEXT("Sky descent is owned by CharacterMovement, animation root stays locked"),
                    Animation && Animation->bForceRootLock && !Animation->bEnableRootMotion);
                TestTrue(TEXT("Recovery has separate fall and landing sections"),
                    Definition->Montage->GetSectionIndex(TEXT("Fall")) != INDEX_NONE && Definition->Montage->GetSectionIndex(TEXT("Land")) != INDEX_NONE);
                TestTrue(TEXT("Roar is resolve-only"), Definition->ResolveVoice && !Definition->CastVoice);
            }
            else TestTrue(TEXT("Legacy recovery keeps bounded visual slam"), Animation && !Animation->bForceRootLock
                && !Animation->bEnableRootMotion && Animation->GetName() == TEXT("A_StoneRecovery_Slam"));
        }
        Cooldowns.Add(Definition->CooldownTag);
        if (Definition->Execution != EUmbraSkillExecution::Guard)
        {
            TestTrue(TEXT("Circular skill includes rear targets"), Definition->ContainsTarget(FVector::ZeroVector,FVector::ForwardVector,FVector(-Definition->Radius*.6f,0,0)));
            TestFalse(TEXT("Circular skill excludes another floor"), Definition->ContainsTarget(FVector::ZeroVector,FVector::ForwardVector,FVector(0,0,500)));
        }
        auto* Invalid = DuplicateObject<UUmbraSweepDefinition>(Definition, GetTransientPackage());
        switch (Invalid->Execution)
        {
        case EUmbraSkillExecution::SwordStorm: Invalid->PulseInterval = 0.f; break;
        case EUmbraSkillExecution::LeapSlam: Invalid->LeapDuration = 0.f; break;
        case EUmbraSkillExecution::Guard: Invalid->GuardShieldFraction = -1.f; break;
        case EUmbraSkillExecution::StoneRecovery: Invalid->HealMaxHealthFraction = 2.f; break;
        default: break;
        }
        TestFalse(TEXT("Unsafe tuning rejected"), Invalid->Validate(Reason));
    }
    TestEqual(TEXT("Independent cooldown tags"), Cooldowns.Num(), 4);

    UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL());
    auto* PS = World->SpawnActor<AUmbraPlayerState>();
    auto* ASC = PS->GetUmbraAbilitySystemComponent();
    ASC->InitAbilityActorInfo(PS, PS); PS->InitializeAttributes();
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetSlashingResistanceAttribute(), 0.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 100.f);
    FUmbraDamageRequest Damage(EUmbraDamageSource::Skill);
    Damage.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
    Damage.Config.Typed.bCanCritical = false;
    auto& Channel = Damage.Config.Typed.Channels.AddDefaulted_GetRef();
    Channel.Type = EUmbraWeaponDamageType::Slashing;
    Channel.BaseDamage = 30.f;
    TestTrue(TEXT("Baseline typed damage"), UmbraDamage::Apply(ASC, ASC, Damage));
    const float Baseline = 100.f - ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 100.f);
    auto* ShieldDefinition = NewObject<UUmbraSweepDefinition>();
    ShieldDefinition->GuardDuration = 5.f;
    ShieldDefinition->GuardShieldFraction = .3f;
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 100.f);
    ASC->GrantGuardShield(ShieldDefinition);
    TestEqual(TEXT("Shield snapshots 30 percent max health"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()), 30.f);
    Channel.BaseDamage = 20.f;
    TestTrue(TEXT("Shielded typed damage"), UmbraDamage::Apply(ASC, ASC, Damage));
    TestEqual(TEXT("Shield absorbs health damage"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()), 100.f);
    TestEqual(TEXT("Shield consumes post-mitigation damage"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()), 10.f);
    TestTrue(TEXT("Overflow typed damage"), UmbraDamage::Apply(ASC, ASC, Damage));
    TestEqual(TEXT("Overflow reaches health"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()), 90.f);
    TestEqual(TEXT("Broken shield is cleared"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()), 0.f);
    ASC->GrantGuardShield(ShieldDefinition);
    ASC->GrantGuardShield(ShieldDefinition);
    TestEqual(TEXT("Recast refreshes without stacking"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()), 30.f);
    ASC->ClearGuardShield();
    TestEqual(TEXT("Expiry clears shield"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()), 0.f);
    TestEqual(TEXT("Guard no longer grants armor"), ASC->GetNumericAttribute(UUmbraAttributeSet::GetArmorAttribute()), 0.f);
    auto Heal = ASC->MakeOutgoingSpec(UUmbraSkillHealEffect::StaticClass(),1.f,ASC->MakeEffectContext());
    Heal.Data->SetSetByCallerMagnitude(FName(TEXT("SkillHeal")),1000.f);
    ASC->ApplyGameplayEffectSpecToSelf(*Heal.Data.Get());
    TestEqual(TEXT("Healing clamps to MaxHealth"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()));
    GEngine->DestroyWorldContext(World); World->DestroyWorld(false);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraLeapGroundCrackTest,"Umbra.Skills.LeapGroundCrack",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraLeapGroundCrackTest::RunTest(const FString& Parameters)
{
    auto* D=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Greystone/DA_LeapSlam"));
    if (!TestNotNull(TEXT("Leap definition"),D)) return false;
    // Preserve coverage for the optional compound mode after the actual skill switches to RockSmash.
    D=DuplicateObject<UUmbraSweepDefinition>(D,GetTransientPackage());
    D->bLeapRockSmash=false; D->bLeapGroundCrack=true;
    D->Radius=150.f;
    const FVector Landing(150,-240,0), Facing(0,1,0);
    const FVector Center=D->GetLeapImpactOrigin(Landing,Facing);
    TestTrue(TEXT("Sword offset rotates with aim"),Center.Equals(Landing+FVector(-D->LeapContactOffset.Y,D->LeapContactOffset.X,0),.01f));
    const auto Point=[&](float X,float Y,float Z=90.f){ return Center+FVector(-Y,X,Z); };
    TestTrue(TEXT("Rear crater edge inside"),D->ContainsTarget(Center,Facing,Point(-D->Radius+1,0)));
    TestFalse(TEXT("Rear crater edge outside"),D->ContainsTarget(Center,Facing,Point(-D->Radius-1,0)));
    TestTrue(TEXT("Crack far corner inside"),D->ContainsTarget(Center,Facing,Point(D->LeapCrackLength-1,D->LeapCrackHalfWidth-1)));
    TestFalse(TEXT("Crack end outside"),D->ContainsTarget(Center,Facing,Point(D->LeapCrackLength+1,0)));
    TestFalse(TEXT("Crack side outside"),D->ContainsTarget(Center,Facing,Point(D->LeapCrackLength*.7f,D->LeapCrackHalfWidth+1)));
    TestTrue(TEXT("Circle rectangle overlap belongs to union"),D->ContainsTarget(Center,Facing,Point(D->Radius*.5f,0)));
    TestFalse(TEXT("Different floor excluded"),D->ContainsTarget(Center,Facing,Point(0,0,D->HeightTolerance+1)));
    TestTrue(TEXT("Broadphase includes far corners"),D->GetImpactQueryRadius()>=FMath::Sqrt(FMath::Square(D->LeapCrackLength)+FMath::Square(D->LeapCrackHalfWidth)));
    auto* Invalid=DuplicateObject<UUmbraSweepDefinition>(D,GetTransientPackage());
    Invalid->LeapCrackHalfWidth=0; FString Reason;
    TestFalse(TEXT("Empty crack rejected"),Invalid->Validate(Reason));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraLeapRockSmashTest,"Umbra.Skills.LeapRockSmash",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraLeapRockSmashTest::RunTest(const FString& Parameters)
{
    auto* D=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Greystone/DA_LeapSlam"));
    if (!TestNotNull(TEXT("Actual leap"),D)) return false;
    TestTrue(TEXT("Radial contact enabled"),D->bLeapRockSmash && !D->bLeapGroundCrack);
    TestEqual(TEXT("RockSmash visual"),GetNameSafe(D->StrikeVisualClass.Get()),FString(TEXT("BP_Barbar_Skill_RockSmash_C")));
    FString Reason; TestTrue(TEXT("Valid radial configuration"),D->Validate(Reason));
    const FVector Center=D->GetLeapImpactOrigin(FVector(350,0,0),FVector::ForwardVector);
    for (int32 I=0; I<8; ++I)
    {
        const FVector Direction=FRotator(0,I*45.f,0).Vector();
        TestTrue(TEXT("All radial edges inside"),D->ContainsTarget(Center,FVector::ForwardVector,Center+Direction*(D->Radius-1)+FVector(0,0,90)));
        TestFalse(TEXT("All radial edges outside"),D->ContainsTarget(Center,FVector::ForwardVector,Center+Direction*(D->Radius+1)+FVector(0,0,90)));
    }
    TestFalse(TEXT("Old forward crack no longer hits"),D->ContainsTarget(Center,FVector::ForwardVector,Center+FVector(899,0,90)));
    TestEqual(TEXT("Radial query extent"),D->GetImpactQueryRadius(),D->Radius);
    return true;
}
#endif
