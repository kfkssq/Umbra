#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraCombinedDefenseTest, "Umbra.Damage.CombinedDefense",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraCombinedDefenseTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	const auto CreateASC = [&]()
	{
		auto* Owner = World->SpawnActor<AUmbraPlayerState>();
		auto* ASC = Owner->GetUmbraAbilitySystemComponent();
		ASC->InitializeComponent(); ASC->InitAbilityActorInfo(Owner, Owner); Owner->InitializeAttributes();
		return ASC;
	};
	auto* Source = CreateASC(); auto* Target = CreateASC();
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), 1000.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetShieldAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetArmorAttribute(), 100.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetSlashingResistanceAttribute(), 20.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetPiercingResistanceAttribute(), 0.f);
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetFireResistanceAttribute(), 0.f);
	// Exercise the existing GAS base + active equipment-style additive modifier, not a parallel resistance cache.
	auto* Bonus = NewObject<UGameplayEffect>(Target);
	Bonus->DurationPolicy = EGameplayEffectDurationType::Infinite;
	auto& Modifier = Bonus->Modifiers.AddDefaulted_GetRef();
	Modifier.Attribute = UUmbraAttributeSet::GetSlashingResistanceAttribute();
	Modifier.ModifierOp = EGameplayModOp::Additive; Modifier.ModifierMagnitude = FScalableFloat(30.f);
	const auto BonusHandle = Target->ApplyGameplayEffectToSelf(Bonus, 1.f, Target->MakeEffectContext());
	TestTrue(TEXT("Resistance bonus active"), BonusHandle.IsValid());
	TestEqual(TEXT("Current slash resistance includes base20 + bonus30"), Target->GetNumericAttribute(Modifier.Attribute), 50.f);
	FUmbraDamageRequest Hit(EUmbraDamageSource::Skill);
	Hit.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
	Hit.Config.Typed.bCanCritical = false;
	Hit.Config.Typed.bUseDamageBuckets = true;
	auto* Rules = NewObject<UUmbraDamageRules>(); Rules->DefenseK = 100.f;
	Hit.Config.Typed.Rules = Rules;
	int32 Changes = 0;
	const auto Handle = Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute())
		.AddLambda([&](const FOnAttributeChangeData&) { ++Changes; });
	const auto Check = [&](const TArray<EUmbraWeaponDamageType>& Types, float Expected, const TCHAR* Label)
	{
		Hit.Config.Typed.Channels.Reset();
		for (const auto Type : Types)
		{
			auto& Channel = Hit.Config.Typed.Channels.AddDefaulted_GetRef();
			Channel.Type = Type; Channel.BaseDamage = 100.f;
		}
		Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f); Changes = 0;
		TestTrue(Label, UmbraDamage::Apply(Source, Target, Hit));
		const float Actual = 1000.f - Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
		TestTrue(Label, FMath::IsNearlyEqual(Actual, Expected, .0001f));
		TestEqual(TEXT("Exactly one health change"), Changes, 1);
		TestEqual(TEXT("Target has no shield"), Target->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()), 0.f);
		AddInfo(FString::Printf(TEXT("%s: actual health loss %.6f; expected %.6f"), Label, Actual, Expected));
	};
	Check({EUmbraWeaponDamageType::Slashing}, 40.f, TEXT("100 slash vs armor100 + slash50"));
	Check({EUmbraWeaponDamageType::Piercing}, 50.f, TEXT("100 pierce vs armor100 + pierce0"));
	Check({EUmbraWeaponDamageType::Fire}, 100.f, TEXT("100 fire vs MR0 + fire0"));
	Check({EUmbraWeaponDamageType::Slashing, EUmbraWeaponDamageType::Piercing, EUmbraWeaponDamageType::Fire},
		190.f, TEXT("Mixed hit preserves all three independent defenses"));
	Target->RemoveActiveGameplayEffect(BonusHandle);
	Check({EUmbraWeaponDamageType::Slashing}, 10000.f / 220.f, TEXT("Removing bonus immediately changes captured resistance"));
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetMagicResistanceAttribute(), 100.f);
	Check({EUmbraWeaponDamageType::Fire}, 50.f, TEXT("MR alone reduces elemental damage"));
	Target->SetNumericAttributeBase(UUmbraAttributeSet::GetFireResistanceAttribute(), 300.f);
	Check({EUmbraWeaponDamageType::Fire}, 20.f, TEXT("High resistance has no old 30 percent cap"));
	for (const float Invalid : {0.f, -1.f})
	{
		Rules->DefenseK = Invalid;
		Target->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), 1000.f);
		AddExpectedError(TEXT("Typed damage: invalid configuration"), EAutomationExpectedErrorFlags::Contains, 1);
		TestFalse(TEXT("Nonpositive KR rejected"), UmbraDamage::Apply(Source, Target, Hit));
		TestEqual(TEXT("Invalid KR causes no partial health loss"), Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()), 1000.f);
	}
	Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(Handle);
	World->DestroyWorld(false); return true;
}
#endif
