#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/WorldSettings.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraPeriodicEnchantmentTest, "Umbra.Skills.PeriodicEnchantment",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraPeriodicEnchantmentTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL()); World->BeginPlay();
	const auto MakeASC = [&]()
	{
		auto* Owner = World->SpawnActor<AUmbraPlayerState>(); auto* ASC = Owner->GetUmbraAbilitySystemComponent();
		if (!ASC->HasBeenInitialized()) ASC->InitializeComponent();
		ASC->InitAbilityActorInfo(Owner, Owner); Owner->InitializeAttributes();
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 1000.f);
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f);
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthRegenAttribute(), 0.f);
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 0.f);
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 0.f);
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetCriticalChanceAttribute(), 1.f);
		return ASC;
	};
	const auto Advance = [&](float Seconds)
	{
		for (int32 Frame = 0; Frame < FMath::RoundToInt(Seconds * 100.f); ++Frame)
		{ ++GFrameCounter; World->Tick(LEVELTICK_All, .01f); }
	};
	const auto Loss = [&](UAbilitySystemComponent* Target, float Expected, const TCHAR* Label)
	{
		const float Actual = 1000.f - Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
		TestTrue(FString::Printf(TEXT("%s actual=%g expected=%g"), Label, Actual, Expected), FMath::IsNearlyEqual(Actual, Expected, .002f));
	};
	auto* Source = MakeASC(); Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(), 100.f);
	auto* Definition = NewObject<UUmbraSweepDefinition>(); Definition->bUseLevelDamage = true;
	FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.SkillDefinition = Definition;
	Hit.Config.Typed.bCanCritical = false;
	Hit.SkillDamage.bEnabled = true; Hit.SkillDamage.bHasEnchantment = true;
	Hit.SkillDamage.Physical.Minimum = Hit.SkillDamage.Physical.Maximum = 1.f;
	Hit.SkillDamage.Enchantment.Minimum = Hit.SkillDamage.Enchantment.Maximum = 40.f;
	Hit.SkillDamage.Enchantment.Coefficient = .6f;
	Hit.SkillDamage.EnchantmentDelivery = EUmbraEnchantmentDelivery::Periodic;
	Hit.SkillDamage.PeriodicDuration = 2.5f; Hit.SkillDamage.PeriodicInterval = 1.f;
	Hit.SkillDamage.PeriodicAudio.Form = EUmbraDamageAudioForm::Burn;
	auto* Target = MakeASC();
	TestTrue(TEXT("Apply direct body and schedule DOT"), UmbraDamage::Apply(Source, Target, Hit)); Loss(Target, 1.f, TEXT("No immediate enchantment damage"));
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(), 0.f);
	Advance(.9f); Loss(Target, 1.f, TEXT("No early first tick"));
	Advance(.2f); Loss(Target, 41.f, TEXT("First tick40 keeps original AP, ignores crit chance1"));
	Advance(1.f); Loss(Target, 81.f, TEXT("Second tick40"));
	Advance(.5f); Loss(Target, 101.f, TEXT("Tail20 preserves total100"));
	Advance(1.f); Loss(Target, 101.f, TEXT("Expired DOT stops"));
	AddInfo(TEXT("DOT100 over2.5s/1s: health loss1 direct, then40/40/20, AP change ignored."));
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(), 100.f);
	Target = MakeASC(); UmbraDamage::Apply(Source, Target, Hit); Advance(1.1f);
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(), 200.f);
	UmbraDamage::Apply(Source, Target, Hit); Advance(.8f); Loss(Target, 42.f, TEXT("Replacement delays new first tick"));
	Advance(.3f); Loss(Target, 106.f, TEXT("Replacement uses new total160 and AP200"));
	Advance(1.5f); Loss(Target, 202.f, TEXT("Old remainder discarded: two bodies + old40 + new160"));
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(), 100.f);
	Target = MakeASC(); UmbraDamage::Apply(Source, Target, Hit); Advance(1.1f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 100.f);
	Advance(1.5f); Loss(Target, 71.f, TEXT("Live defense affects remaining ticks20+10"));
	Target = MakeASC(); Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 50.f);
	UmbraDamage::Apply(Source, Target, Hit); Advance(2.6f); Loss(Target, 51.f, TEXT("Shield-only body still attaches DOT"));
	TestEqual(TEXT("DOT consumes shield normally"), Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()), 0.f);
	Target = MakeASC(); Hit.SkillDamage.Physical.Minimum = Hit.SkillDamage.Physical.Maximum = 0.f;
	UmbraDamage::Apply(Source, Target, Hit); Advance(2.6f); Loss(Target, 0.f, TEXT("Zero-loss hit does not attach"));
	Hit.SkillDamage.Physical.Minimum = Hit.SkillDamage.Physical.Maximum = 1.f;
	Target = MakeASC(); UmbraDamage::Apply(Source, Target, Hit);
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 0.f);
	Advance(2.6f); Loss(Target, 101.f, TEXT("Source death does not stop existing DOT"));
	Source->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f);
	Target = MakeASC(); UmbraDamage::Apply(Source, Target, Hit);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f); Advance(3.f);
	Loss(Target, 0.f, TEXT("Dead target cancels rather than resuming after revival"));
	Target = MakeASC(); UmbraDamage::Apply(Source, Target, Hit);
	auto* OtherSource = MakeASC(); OtherSource->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(), 100.f);
	UmbraDamage::Apply(OtherSource, Target, Hit); Advance(2.6f); Loss(Target, 202.f, TEXT("Different casters independent"));
	Target = MakeASC(); UmbraDamage::Apply(Source, Target, Hit);
	auto* OtherDefinition = NewObject<UUmbraSweepDefinition>(); OtherDefinition->bUseLevelDamage = true;
	Hit.SkillDefinition = OtherDefinition; UmbraDamage::Apply(Source, Target, Hit); Advance(2.6f);
	Loss(Target, 202.f, TEXT("Different skills independent")); Hit.SkillDefinition = Definition;
	Target = MakeASC(); Hit.SkillDamage.PeriodicInterval = 4.f;
	UmbraDamage::Apply(Source, Target, Hit); Advance(2.4f); Loss(Target, 1.f, TEXT("Duration shorter than interval waits for end"));
	Advance(.2f); Loss(Target, 101.f, TEXT("Single proportional tail covers whole duration"));
	Hit.SkillDamage.PeriodicInterval = 1.f; Target = MakeASC();
	UmbraDamage::Apply(Source, Target, Hit);
	// Activate the timer before simulating a hitch; newly queued UE timers start on their first manager tick.
	Advance(.01f);
	const float OldMaxDelta = World->GetWorldSettings()->MaxUndilatedFrameTime;
	World->GetWorldSettings()->MaxUndilatedFrameTime = 10.f;
	const double BeforeHitch = World->GetTimeSeconds();
	++GFrameCounter; World->Tick(LEVELTICK_All, 3.f);
	TestTrue(TEXT("Fixture actually advanced three game seconds"), World->GetTimeSeconds() - BeforeHitch > 2.99);
	World->GetWorldSettings()->MaxUndilatedFrameTime = OldMaxDelta;
	Loss(Target, 101.f, TEXT("Delayed frame catches up all boundaries without losing tail"));
	float Total = 0.f; Hit.SkillDamage.Enchantment.Minimum = 30.f; Hit.SkillDamage.Enchantment.Maximum = 40.f;
	FRandomStream Actual(5), Expected(5);
	TestTrue(TEXT("Periodic random base samples once"), Hit.SkillDamage.SamplePeriodic(100.f, Total, &Actual));
	TestTrue(TEXT("Independent whole-DOT draw plus fixed AP"), FMath::IsNearlyEqual(Total, float(FMath::Lerp(30., 40., double(Expected.FRand())) + 60.), .0001f));
	Hit.SkillDamage.PeriodicInterval = 0.f; Target = MakeASC();
	TestFalse(TEXT("Unauthored timing rejects before direct health loss"), UmbraDamage::Apply(Source, Target, Hit)); Loss(Target, 0.f, TEXT("Invalid timing atomic"));
	World->DestroyWorld(false); GEngine->DestroyWorldContext(World); return true;
}
#endif
