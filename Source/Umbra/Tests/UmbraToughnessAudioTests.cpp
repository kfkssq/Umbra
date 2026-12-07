#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "Audio/UmbraAudioComponent.h"
#include "Audio/UmbraAudioLibrary.h"
#include "Audio/UmbraAudioSubsystem.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Sound/SoundCue.h"
#include "Engine/Engine.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraToughnessAudioTest,"Umbra.Audio.ToughnessSettlement",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraToughnessAudioTest::RunTest(const FString&)
{
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
    World->InitializeActorsForPlay(FURL()); World->BeginPlay();
    auto* Victim=World->SpawnActor<AUmbraEnemyCharacter>();
    auto* Attacker=World->SpawnActor<AUmbraEnemyCharacter>();
    if (!Victim->HasActorBegunPlay()) Victim->DispatchBeginPlay();
    if (!Attacker->HasActorBegunPlay()) Attacker->DispatchBeginPlay();
    auto* Target=Victim->GetUmbraAbilitySystemComponent();
    auto* Source=Attacker->GetUmbraAbilitySystemComponent();
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(),1000);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),1000);
    for (auto Attribute:{UUmbraAttributeSet::GetArmorAttribute(),UUmbraAttributeSet::GetSlashingResistanceAttribute(),
        UUmbraAttributeSet::GetDodgeChanceAttribute(),UUmbraAttributeSet::GetBlockChanceAttribute()}) Target->SetNumericAttributeBase(Attribute,0);
    Victim->Defenses->ToughnessLayers=1; Victim->Defenses->ResetDefenses();
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetToughnessAttribute(),150);
    auto* Library=NewObject<UUmbraAudioLibrary>(World);
    FUmbraAudioEntry Row; Row.Event=EUmbraAudioEvent::DamageImpact; Row.Match.DamageForm=EUmbraDamageAudioForm::Slash;
    Row.Sounds.Add(NewObject<USoundCue>(Library)); Row.Cooldown=Row.GlobalCooldown=0; Library->Events.Add(Row);
    Victim->AudioEvents->LibraryOverride=Library;
    Victim->AudioEvents->HitSurface=SurfaceType3; // Toughness must override the authored mesh surface.
    TArray<EPhysicalSurface> Heard;
    World->GetSubsystem<UUmbraAudioSubsystem>()->OnDispatchedForTest.AddLambda([&](UObject* Emitter,EUmbraAudioEvent Event,const FUmbraAudioContext& C)
    { if (Emitter==Victim && Event==EUmbraAudioEvent::DamageImpact) Heard.Add(C.Surface); });
    auto* Definition=NewObject<UUmbraSweepDefinition>(); Definition->DamageAudio.Form=EUmbraDamageAudioForm::Slash;
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.SkillDefinition=Definition;
    Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels; Hit.Config.Typed.bCanCritical=false;
    auto& Channel=Hit.Config.Typed.Channels.AddDefaulted_GetRef(); Channel.Type=EUmbraWeaponDamageType::Slashing; Channel.BaseDamage=100;
    auto Apply=[&]{TestTrue(TEXT("Authoritative hit accepted"),UmbraDamage::Apply(Source,Target,Hit));};
    Apply(); TestEqual(TEXT("Fully absorbed toughness hit is audible"),Heard.Num(),1);
    TestEqual(TEXT("No health loss while protected"),Victim->GetAttributeSet()->GetHealth(),1000.f);
    Apply(); Apply();
    TestEqual(TEXT("One impact per settlement"),Heard.Num(),3);
    if(Heard.Num()==3) TestTrue(TEXT("Metal, breaking hit metal, then flesh"),Heard[0]==SurfaceType2 && Heard[1]==SurfaceType2 && Heard[2]==SurfaceType1);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),1000); Apply();
    TestEqual(TEXT("Full shield still suppresses impact"),Heard.Num(),3);
    Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(),0); Channel.BaseDamage=0; Apply();
    TestEqual(TEXT("Zero damage silent"),Heard.Num(),3);
    Victim->Defenses->ResetDefenses(); Channel.BaseDamage=100; Apply();
    TestEqual(TEXT("Reset hit audible"),Heard.Num(),4);
    if (!Heard.IsEmpty()) TestEqual(TEXT("Reset restores metal feedback"),Heard.Last(),SurfaceType2);
    World->DestroyWorld(false); GEngine->DestroyWorldContext(World); return true;
}
#endif
