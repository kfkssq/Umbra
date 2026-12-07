#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Audio/UmbraAudioLibrary.h"
#include "Audio/UmbraAudioSubsystem.h"
#include "Audio/UmbraAudioComponent.h"
#include "Audio/UmbraDamageAudioPayload.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraPeriodicEnchantmentComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Sound/SoundCue.h"
#include "Misc/DataValidation.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraDamageAudioRoutingTest, "Umbra.Audio.DamageRouting",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraDamageAudioRoutingTest::RunTest(const FString&)
{
	auto* Library = LoadObject<UUmbraAudioLibrary>(nullptr, TEXT("/Game/Asset/Audio/Libraries/DA_Audio_Default.DA_Audio_Default"));
	if (!TestNotNull(TEXT("Library"), Library)) return false;
	FDataValidationContext Validation;
	TestTrue(TEXT("Unique valid damage keys"), Library->IsDataValid(Validation) == EDataValidationResult::Valid);
	for (int32 Surface = 0; Surface <= 3; ++Surface)
	{
		for (auto Form : {EUmbraDamageAudioForm::Slash, EUmbraDamageAudioForm::Blunt, EUmbraDamageAudioForm::MagicBurst, EUmbraDamageAudioForm::Burn})
		{
			FUmbraAudioContext C; C.DamageForm = Form; C.Surface = EPhysicalSurface(Surface);
			C.DamageStyle = Form == EUmbraDamageAudioForm::Slash ? EUmbraDamageAudioStyle::Sword : Form == EUmbraDamageAudioForm::Blunt ? EUmbraDamageAudioStyle::Rock : EUmbraDamageAudioStyle::Any;
			C.SkillId = TEXT("BreachSlash"); C.Weapon = EUmbraWeaponType::OneHandedSword;
			const auto* Row = Library->Find(EUmbraAudioEvent::DamageImpact, C);
			if (!TestTrue(TEXT("Every configured form/surface resolves"), Row && !Row->Sounds.IsEmpty())) continue;
			const FString Path = Row->Sounds[0]->GetPathName();
			const FString Material = Surface == 2 ? TEXT("Metal") : Surface == 3 ? TEXT("Wood") : TEXT("Flesh");
			if (Form == EUmbraDamageAudioForm::Slash || Form == EUmbraDamageAudioForm::Blunt)
				TestTrue(TEXT("Actual material asset family"), Path.Contains(Form == EUmbraDamageAudioForm::Blunt && Surface == 2 ? FString(TEXT("Metal_Armour_Break_")) : (Form == EUmbraDamageAudioForm::Slash ? FString(TEXT("Sword_On_")) : FString(TEXT("Club_On_"))) + Material));
			else TestTrue(TEXT("Independent magical family"), Path.Contains(Form == EUmbraDamageAudioForm::Burn ? TEXT("Fire_Hit_") : TEXT("SW_EpicSpellImpact")));
		}
	}
	auto* D = NewObject<UUmbraSweepDefinition>();
    FUmbraAudioContext Poison; Poison.DamageForm = EUmbraDamageAudioForm::Poison;
    const auto* PoisonEntry = Library->Find(EUmbraAudioEvent::DamageImpact, Poison);
    TestTrue(TEXT("Poison resolves existing corrosion one-shots with crowd throttling"), PoisonEntry
        && PoisonEntry->Sounds.Num() == 2 && PoisonEntry->Sounds[0]->GetPathName().Contains(TEXT("SW_Enchantment_Sizzle"))
        && PoisonEntry->Cooldown >= 1.f && PoisonEntry->GlobalCooldown >= .15f);
	D->DamageAudio.Form = EUmbraDamageAudioForm::MagicBurst;
	FUmbraSkillDamageSnapshot Snapshot;
	TestTrue(TEXT("Legacy numerical configuration also captures audio"), UmbraSkillDamage::Capture(D, nullptr, {}, 1.f, Snapshot));
	D->DamageAudio.Form = EUmbraDamageAudioForm::Slash;
	TestTrue(TEXT("Flight snapshot independent of later config"), Snapshot.bAudioCaptured && Snapshot.Audio.Form == EUmbraDamageAudioForm::MagicBurst);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraDamageAudioSettlementTest, "Umbra.Audio.DamageSettlement",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraDamageAudioSettlementTest::RunTest(const FString&)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	auto Create = [&]()
	{
		auto* Owner = World->SpawnActor<AUmbraPlayerState>();
		auto* ASC = Owner->GetUmbraAbilitySystemComponent();
		if (!ASC->HasBeenInitialized()) ASC->InitializeComponent();
		ASC->InitAbilityActorInfo(Owner, Owner); ASC->InitializeAttributes(nullptr);
		auto* Audio = NewObject<UUmbraAudioComponent>(Owner); Owner->AddInstanceComponent(Audio); Audio->RegisterComponent();
		Owner->DispatchBeginPlay();
		return ASC;
	};
	auto* Source = Create(); auto* Target = Create();
	auto* Victim = UUmbraAudioComponent::Find(Target->GetAvatarActor());
	Victim->HitSurface = SurfaceType2;
	auto* Library = NewObject<UUmbraAudioLibrary>(World);
	for (auto Form : {EUmbraDamageAudioForm::Slash, EUmbraDamageAudioForm::Blunt, EUmbraDamageAudioForm::MagicBurst, EUmbraDamageAudioForm::Burn})
	{
		FUmbraAudioEntry Row; Row.Event = EUmbraAudioEvent::DamageImpact; Row.Match.DamageForm = Form;
		Row.Cooldown = Row.GlobalCooldown = 0.f; Row.Sounds.Add(NewObject<USoundCue>(Library)); Library->Events.Add(Row);
	}
	Victim->LibraryOverride = Library;
	TArray<FUmbraAudioContext> Heard; int32 Legacy = 0;
	auto* Subsystem = World->GetSubsystem<UUmbraAudioSubsystem>();
	Subsystem->OnDispatchedForTest.AddLambda([&](UObject* Emitter, EUmbraAudioEvent Event, const FUmbraAudioContext& C)
	{
		if (Emitter != Target->GetAvatarActor()) return;
		if (Event == EUmbraAudioEvent::DamageImpact) Heard.Add(C);
		if (Event == EUmbraAudioEvent::Hit || Event == EUmbraAudioEvent::SkillHit) ++Legacy;
	});
	auto* Definition = NewObject<UUmbraSweepDefinition>();
	Definition->DamageAudio.Form = EUmbraDamageAudioForm::Slash; Definition->DamageAudio.Style = EUmbraDamageAudioStyle::Sword;
	FUmbraDamageRequest Request(EUmbraDamageSource::Skill); Request.SkillDefinition = Definition;
	Request.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels; Request.Config.Typed.bCanCritical = false;
	FUmbraAttackDamageChannel Physical; Physical.Type = EUmbraWeaponDamageType::Slashing; Physical.BaseDamage = 10.f;
	FUmbraAttackDamageChannel Fire; Fire.Type = EUmbraWeaponDamageType::Fire; Fire.BaseDamage = 10.f;
	Request.Config.Typed.Channels = {Physical, Fire};
	auto Run = [&](float Shield)
	{
		Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 100.f);
		Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), Shield);
		Heard.Reset(); Legacy = 0;
		TestTrue(TEXT("Request accepted"), UmbraDamage::Apply(Source, Target, Request));
	};
	Run(0); TestEqual(TEXT("Slash and actual fire both dispatch in one settlement"), Heard.Num(), 2);
	TestEqual(TEXT("New route excludes legacy impact"), Legacy, 0);
	if (Heard.Num() == 2) TestTrue(TEXT("Both layers carry target metal"), Heard[0].Surface == SurfaceType2 && Heard[1].Surface == SurfaceType2);
	Run(1000); TestEqual(TEXT("Shield fully absorbs: no impact"), Heard.Num(), 0);
	Run(1); TestEqual(TEXT("Partial shield retains both participating layers"), Heard.Num(), 2);
	Request.Config.Typed.Channels[1].BaseDamage = 0;
	Run(0); TestEqual(TEXT("Zero fire is not inferred from positive total"), Heard.Num(), 1);
	Request.Config.Typed.Channels[0].BaseDamage = 0;
	Run(0); TestEqual(TEXT("Zero damage silent"), Heard.Num(), 0);
	Request.Config.Typed.Channels[1].BaseDamage = 10;
	Definition->DamageAudio.Form = EUmbraDamageAudioForm::Burn;
	Request.AudioPhase = EUmbraDamageAudioPhase::LavaPeriodic;
	Run(0); TestEqual(TEXT("Burn primary is not duplicated by fire layer"), Heard.Num(), 1);
	if (Heard.Num()) TestTrue(TEXT("Lava phase reaches playback"), Heard[0].DamagePhase == EUmbraDamageAudioPhase::LavaPeriodic);
	Request.Config.Typed.Channels[0].BaseDamage = 10;
	Request.Config.Typed.Channels[1].BaseDamage = 0;
	Request.AudioPhase = EUmbraDamageAudioPhase::RockCrack;
	Run(0); TestEqual(TEXT("Authored crack burn sound follows physical delivery without inventing Fire damage"), Heard.Num(), 1);
	if (Heard.Num()) TestTrue(TEXT("Crack uses Burn form"), Heard[0].DamageForm == EUmbraDamageAudioForm::Burn && Heard[0].DamagePhase == EUmbraDamageAudioPhase::RockCrack);
	// Policy, not damage ticks, limits catch-up audio. Slash remains independent of Burn.
	Library->Events.Last().Cooldown = .2f;
	Run(0); TestEqual(TEXT("First periodic pulse"), Heard.Num(), 1);
	Run(0); TestEqual(TEXT("Catch-up pulse suppressed"), Heard.Num(), 0);
    FUmbraAudioEntry PoisonRow; PoisonRow.Event = EUmbraAudioEvent::DamageImpact;
    PoisonRow.Match.DamageForm = EUmbraDamageAudioForm::Poison;
    PoisonRow.Sounds.Add(NewObject<USoundCue>(Library)); Library->Events.Add(PoisonRow);
    for (auto& Row : Library->Events) Row.Cooldown = Row.GlobalCooldown = 0.f;
    for (int32 I=0; I<30; ++I) { ++GFrameCounter; World->Tick(LEVELTICK_All,.01f); }
    for (auto Element : {EUmbraWeaponDamageType::Fire, EUmbraWeaponDamageType::Poison})
    {
        for (float Shield : {0.f, 1000.f})
        {
            Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 100.f);
            Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), Shield);
            Heard.Reset(); Legacy = 0;
            FUmbraSkillDamageSnapshot Dot;
            Dot.bEnabled = Dot.bHasEnchantment = true; Dot.Element = Element;
            Dot.EnchantmentDelivery = EUmbraEnchantmentDelivery::Periodic;
            Dot.PeriodicDuration = Dot.PeriodicInterval = .1f;
            // A misleading skill sound must never leak into status-owned ticks.
            Dot.PeriodicAudio.Form = EUmbraDamageAudioForm::Slash;
            TestTrue(TEXT("Status payload accepted"), UUmbraPeriodicEnchantmentComponent::Attach(Source,Target,Definition,Dot,nullptr,10.f,true));
            for (int32 I=0; I<20; ++I) { ++GFrameCounter; World->Tick(LEVELTICK_All,.01f); }
            TestEqual(TEXT("Status impact only after health damage"),Heard.Num(),Shield > 0.f ? 0 : 1);
            TestEqual(TEXT("Status never falls back to legacy skill impact"),Legacy,0);
            if (Heard.Num()) TestTrue(TEXT("Tick uses its actual status delivery"),Heard[0].DamageForm ==
                (Element == EUmbraWeaponDamageType::Fire ? EUmbraDamageAudioForm::Burn : EUmbraDamageAudioForm::Poison));
        }
    }
	World->DestroyWorld(false); GEngine->DestroyWorldContext(World);
	return true;
}
#endif
