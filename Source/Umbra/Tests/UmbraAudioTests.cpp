#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Audio/UmbraLootAudioPlayback.h"
#include "Audio/UmbraAudioLibrary.h"
#include "Audio/UmbraAudioSubsystem.h"
#include "Audio/UmbraAudioComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Sound/SoundCue.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraLootLoopResumeTest, "Umbra.Audio.LootLoopResume",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraLootLoopResumeTest::RunTest(const FString&)
{
	using UmbraLootAudioPlayback::ResumeOffset;
	TestEqual(TEXT("First playback starts at zero"), ResumeOffset(0, 1, 42), 0.f);
	TestEqual(TEXT("Retry continues rather than restarts"), ResumeOffset(8, 1, 42), 8.f);
	TestEqual(TEXT("Pitch applied to timeline"), ResumeOffset(8, 1.25f, 42), 10.f);
	TestEqual(TEXT("Long absence wraps at the loop duration"), ResumeOffset(94, 1, 42), 10.f);
	TestEqual(TEXT("Invalid duration cannot seek"), ResumeOffset(8, 1, 0), 0.f);
	return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraAudioSelectionTest, "Umbra.Audio.ContextSelection",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraAudioSelectionTest::RunTest(const FString& Parameters)
{
	auto* Library = NewObject<UUmbraAudioLibrary>();
	FUmbraAudioEntry Base;
	Base.Event = EUmbraAudioEvent::Hit;
	Library->Events.Add(Base);
	FUmbraAudioEntry Weapon = Base;
	Weapon.Match.Weapon = EUmbraWeaponType::OneHandedSword;
	Library->Events.Add(Weapon);
	FUmbraAudioEntry Surface = Weapon;
	Surface.Match.Surface = SurfaceType1;
	Library->Events.Add(Surface);
	FUmbraAudioContext Context;
	TestTrue(TEXT("Generic fallback"), Library->Find(Base.Event, Context) == &Library->Events[0]);
	Context.Weapon = EUmbraWeaponType::OneHandedSword;
	TestTrue(TEXT("Weapon variant"), Library->Find(Base.Event, Context) == &Library->Events[1]);
	Context.Surface = SurfaceType1;
	TestTrue(TEXT("Weapon plus material wins"), Library->Find(Base.Event, Context) == &Library->Events[2]);
	Library->Events.Add(Surface);
	TestTrue(TEXT("Equal specificity first row is stable"), Library->Find(Base.Event, Context) == &Library->Events[2]);
    FUmbraAudioEntry Skill=Base; Skill.Match.SkillId=TEXT("BreachSlash");
    Library->Events.Add(Skill); Context.SkillId=TEXT("BreachSlash");
    TestTrue(TEXT("Skill overrides generic weapon and surface"),Library->Find(Base.Event,Context)==&Library->Events.Last());
    Context.SkillId=TEXT("LeapSlam");
    TestTrue(TEXT("Other skill cannot select sword-wave sound"),Library->Find(Base.Event,Context)==&Library->Events[2]);
    Context.SkillId=NAME_None;
	TestNull(TEXT("Unconfigured event silent"), Library->Find(EUmbraAudioEvent::Footstep, Context));
	auto* Item = NewObject<UUmbraItemDefinition>();
	Item->Rarity = EUmbraItemRarity::Unique;
	Item->WeaponType = EUmbraWeaponType::OneHandedMace;
	const auto ItemContext = FUmbraAudioContext::FromItem(Item);
	TestTrue(TEXT("Actual definition rarity captured"), ItemContext.bHasRarity && ItemContext.Rarity == EUmbraItemRarity::Unique);
	TestEqual(TEXT("Actual weapon captured"), ItemContext.Weapon, EUmbraWeaponType::OneHandedMace);
	FUmbraAudioEntry Rarity;
	Rarity.Match.bHasRarity = true;
	Rarity.Match.Rarity = EUmbraItemRarity::Common;
	TestEqual(TEXT("Unknown item is not Common"), Rarity.MatchScore(Rarity.Event, {}), INDEX_NONE);
	for (EUmbraAudioEvent Event : { EUmbraAudioEvent::LootSpawn, EUmbraAudioEvent::LootRarity })
	{
		Library->Events.Reset();
		Base.Event = Event;
		Library->Events.Add(Base);
		Rarity.Event = Event;
		Rarity.Match.Rarity = EUmbraItemRarity::Unique;
		Library->Events.Add(Rarity);
		TestTrue(TEXT("Loot uses actual rarity override, including intentionally empty rows"), Library->Find(Event, ItemContext) == &Library->Events[1]);
		TestTrue(TEXT("Unmapped rarity uses generic fallback"), Library->Find(Event, {}) == &Library->Events[0]);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSwordImpactAssetTest, "Umbra.Audio.SwordImpactAssetFiltering",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraSwordImpactAssetTest::RunTest(const FString& Parameters)
{
	auto* Library = LoadObject<UUmbraAudioLibrary>(nullptr, TEXT("/Game/Asset/Audio/Libraries/DA_Audio_Default.DA_Audio_Default"));
	if (!TestNotNull(TEXT("Saved audio library loads"), Library)) return false;
	FUmbraAudioContext Context;
	for (EUmbraWeaponType Weapon : {EUmbraWeaponType::Unknown, EUmbraWeaponType::OneHandedMace, EUmbraWeaponType::Dagger})
	{
		Context.Weapon = Weapon;
		const auto* Entry = Library->Find(EUmbraAudioEvent::Hit, Context);
		TestTrue(TEXT("Non-sword damage has no sword fallback"), !Entry || Entry->Sounds.IsEmpty());
	}
	for (EUmbraWeaponType Weapon : {EUmbraWeaponType::OneHandedSword, EUmbraWeaponType::TwoHandedSword, EUmbraWeaponType::Rapier})
	{
		Context.Weapon = Weapon;
		const auto* Entry = Library->Find(EUmbraAudioEvent::Hit, Context);
		TestTrue(TEXT("Sword hit retains five variants"), Entry && Entry->Sounds.Num() == 5);
	}
	Context.Weapon = EUmbraWeaponType::Unknown;
	const auto* Fallback = Library->Find(EUmbraAudioEvent::SkillHit, Context);
	TestTrue(TEXT("Unknown skill has no sword fallback"), !Fallback || Fallback->Sounds.IsEmpty());
	for (const FName Skill : {FName(TEXT("BreachSlash")), FName(TEXT("SwordStorm")), FName(TEXT("LeapSlam")), FName(TEXT("StoneRecovery"))})
	{
		Context.SkillId = Skill;
		const auto* Entry = Library->Find(EUmbraAudioEvent::SkillHit, Context);
		TestTrue(TEXT("Explicit skill impact preserved"), Entry && !Entry->Sounds.IsEmpty());
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraCriticalPitchTest, "Umbra.Audio.CriticalPitchChain",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraCriticalPitchTest::RunTest(const FString& Parameters)
{
	FUmbraCriticalPitchState First, Other;
	TestTrue(TEXT("First AOE critical plays"),First.ConsumeCue(0.));
	TestFalse(TEXT("Simultaneous victim does not stack critical audio"),First.ConsumeCue(0.));
	First.Advance(false,0.,1.5f,.03f,1.12f);
	TestFalse(TEXT("Normal victim in mixed AOE cannot reopen cue gate"),First.ConsumeCue(.005));
	TestTrue(TEXT("Different attacker remains independent"),Other.ConsumeCue(0.));
	TestTrue(TEXT("Later critical can play without waiting for previous tail"),First.ConsumeCue(.1));
	auto Advance = [](FUmbraCriticalPitchState& State, bool bCrit, double Time) { return State.Advance(bCrit, Time, 1.5f, .03f, 1.12f); };
	TestEqual(TEXT("First critical is original pitch"), Advance(First,true,0.),1.f);
	TestEqual(TEXT("Second critical rises"), Advance(First,true,1.),1.03f);
	TestEqual(TEXT("Same-time area victims do not increase pitch"), Advance(First,true,1.),1.03f);
	TestEqual(TEXT("Different attackers are independent"), Advance(Other,true,1.),1.f);
	for (int32 I=2;I<12;++I) Advance(First,true,double(I));
	TestEqual(TEXT("Chain is capped"),First.Pitch,1.12f);
	TestEqual(TEXT("Idle resets chain"),Advance(First,true,14.),1.f);
	Advance(First,true,15.);Advance(First,false,15.5);
	TestEqual(TEXT("Normal damage breaks critical chain"),Advance(First,true,16.),1.f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraAudioPolicyTest, "Umbra.Audio.SilentAndRatePolicy",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraAudioPolicyTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	auto* Audio = World->GetSubsystem<UUmbraAudioSubsystem>();
	auto* First = World->SpawnActor<AActor>();
	auto* Second = World->SpawnActor<AActor>();
	auto* Library = NewObject<UUmbraAudioLibrary>(World);
	FUmbraAudioEntry Entry;
	Entry.Event = EUmbraAudioEvent::Hit;
	Entry.Sounds.Add(nullptr);
	Library->Events.Add(Entry);
	TestFalse(TEXT("Null emitter"), Audio->Play(nullptr, Entry.Event, {}, FVector::ZeroVector, Library));
	TestFalse(TEXT("Configured empty resource is silent"), Audio->Play(First, Entry.Event, {}, FVector::ZeroVector, Library));
	TestFalse(TEXT("Loot ambience cannot escape through fire-and-forget playback"), Audio->Play(First, EUmbraAudioEvent::LootRarity, {}, FVector::ZeroVector, Library));
	// A transient empty cue exercises dispatch policy, not audible playback or any saved asset.
	Library->Events[0].Sounds.Add(NewObject<USoundCue>(Library));
	Library->Events[0].Probability = 0.f;
	TestFalse(TEXT("Probability zero"), Audio->Play(First, Entry.Event, {}, FVector::ZeroVector, Library));
	Library->Events[0].Probability = 1.f;
	Library->Events[0].Cooldown = 10.f;
	Library->Events[0].GlobalCooldown = 0.f;
	TestTrue(TEXT("Null rows ignored; valid cue dispatched"), Audio->Play(First, Entry.Event, {}, FVector::ZeroVector, Library));
	TestFalse(TEXT("Per-emitter repeated hit suppressed"), Audio->Play(First, Entry.Event, {}, FVector::ZeroVector, Library));
	Library->Events[0].GlobalCooldown = 10.f;
	TestTrue(TEXT("Independent emitter allowed"), Audio->Play(Second, Entry.Event, {}, FVector::ZeroVector, Library));
	auto* Third = World->SpawnActor<AActor>();
	TestFalse(TEXT("Many-target burst global suppression"), Audio->Play(Third, Entry.Event, {}, FVector::ZeroVector, Library));
	World->DestroyWorld(false);
	GEngine->DestroyWorldContext(World);
	return true;
}
#endif
