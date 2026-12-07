#include "AbilitySystem/Damage/UmbraTypedDamage.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Curves/CurveFloat.h"
#include "GameplayEffect.h"
#include "Characters/UmbraEnemyCharacter.h"

FName UmbraTypedDamage::BaseName(int32 Index) { return FName(*FString::Printf(TEXT("Umbra.Typed.Base.%d"), Index)); }
FName UmbraTypedDamage::ADName(int32 Index) { return FName(*FString::Printf(TEXT("Umbra.Typed.AD.%d"), Index)); }
FName UmbraTypedDamage::APName(int32 Index) { return FName(*FString::Printf(TEXT("Umbra.Typed.AP.%d"), Index)); }

bool UmbraTypedDamage::Prepare(UAbilitySystemComponent* Source, UAbilitySystemComponent* Target,
	const FUmbraTypedDamageConfig& Config, FGameplayEffectSpec& Spec)
{
	if (!Source || !Target || !Source->IsOwnerActorAuthoritative() || !Target->IsOwnerActorAuthoritative()
		|| !Source->GetSet<UUmbraAttributeSet>() || !Target->GetSet<UUmbraAttributeSet>()) return false;
	// A prepared hit keeps its original sample even if a caller attempts preparation again.
	if (Spec.GetSetByCallerMagnitude(ReadyName, false, 0.f) == 1.f) return true;
	const auto Nonnegative = [](float Value) { return FMath::IsFinite(Value) && Value >= 0.f; };
	const UUmbraDamageRules* Rules = Config.Rules ? Config.Rules.Get() : GetDefault<UUmbraDamageRules>();
	if (Config.bUseDamageBuckets && (!FMath::IsFinite(Rules->BaseCriticalMultiplier) || Rules->BaseCriticalMultiplier < 1.f
		|| !FMath::IsFinite(Rules->BaseVulnerableMultiplier) || Rules->BaseVulnerableMultiplier < 1.f)) return false;
	int32 DefenderLevel = 1;
	if (const AActor* Owner = Target->GetOwnerActor())
		if (const auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>()) DefenderLevel = Equipment->CharacterLevel;
	int32 AttackerLevel = 1;
	if (const AActor* Owner = Source->GetOwnerActor())
		if (const auto* Equipment = Owner->FindComponentByClass<UUmbraEquipmentComponent>()) AttackerLevel = Equipment->CharacterLevel;
	if (const auto* Enemy = Cast<AUmbraEnemyCharacter>(Source->GetAvatarActor())) AttackerLevel = Enemy->GetCombatLevel();
	const float K = Rules->bUsePercentageResistance ? Rules->DefenseK + Rules->DefenseKPerAttackerLevel * FMath::Max(1, AttackerLevel)
		: Rules->DefenseKByLevel ? Rules->DefenseKByLevel->GetFloatValue(float(DefenderLevel)) : Rules->DefenseK;
	Spec.SetSetByCallerMagnitude(TEXT("Umbra.Typed.PercentageResistance"), Rules->bUsePercentageResistance ? 1.f : 0.f);
	Spec.SetSetByCallerMagnitude(TEXT("Umbra.Typed.ResistanceCap"), FMath::Clamp(Rules->MaximumTypeResistance, 0.f, 1.f));
	if (DefenderLevel < 1 || !FMath::IsFinite(K) || K <= 0.f) return false;
	TArray<FUmbraAttackDamageChannel> Channels;
	if (Config.Model == EUmbraDamageModel::WeaponChannels)
	{
		// Explicit terms would otherwise be silently ignored: reject ambiguous configurations.
		if (!Config.Channels.IsEmpty() || !Nonnegative(Config.WeaponMultiplier)) return false;
		const auto* Derived = Source->GetOwnerActor() ? Source->GetOwnerActor()->FindComponentByClass<UUmbraDerivedStatsComponent>() : nullptr;
		if (!Derived || !Derived->IsDerivedPowerActive() || Derived->IsPublishing()) return false;
		const auto Snapshot = Derived->GetSnapshot();
		if (!Snapshot.bValid) return false;
		// Catch unsupported direct writes that would diverge GAS AD/AP from the channel projection.
		if (Source->GetNumericAttribute(UUmbraAttributeSet::GetAttackPowerAttribute()) != Snapshot.AttackPower
			|| Source->GetNumericAttribute(UUmbraAttributeSet::GetAbilityPowerAttribute()) != Snapshot.AbilityPower) return false;
		for (const auto& DerivedChannel : Snapshot.Channels)
		{
			const float Min = DerivedChannel.MinBaseDamage, Max = DerivedChannel.MaxBaseDamage;
			if (!Nonnegative(Min) || !Nonnegative(Max) || Max < Min) return false;
			const double Sample = Min == Max ? double(Min) : FMath::Lerp(double(Min), double(Max), double(FMath::FRand()));
			// Scaling is additive damage points in this project's existing weapon model.
			const double Damage = (Min == Max ? double(DerivedChannel.Damage) : Sample + DerivedChannel.ScalingDamage) * Config.WeaponMultiplier;
			if (!FMath::IsFinite(Damage) || Damage < 0. || Damage > MAX_flt) return false;
			auto& Channel = Channels.AddDefaulted_GetRef();
			Channel.Type = DerivedChannel.Type;
			Channel.BaseDamage = float(Damage);
		}
	}
	else if (Config.Model == EUmbraDamageModel::ExplicitChannels) Channels = Config.Channels;
	else return false;
	if (Channels.Num() > 9) return false;
	for (int32 Index = 0; Index < 9; ++Index)
	{
		Spec.SetSetByCallerMagnitude(BaseName(Index), 0.f);
		Spec.SetSetByCallerMagnitude(ADName(Index), 0.f);
		Spec.SetSetByCallerMagnitude(APName(Index), 0.f);
	}
	TSet<EUmbraWeaponDamageType> Seen;
	for (const auto& Channel : Channels)
	{
		if (uint8(Channel.Type) > uint8(EUmbraWeaponDamageType::Shadow) || Seen.Contains(Channel.Type)
			|| !Nonnegative(Channel.BaseDamage) || !Nonnegative(Channel.AttackPowerCoefficient)
			|| !Nonnegative(Channel.AbilityPowerCoefficient)) return false;
		Seen.Add(Channel.Type);
		Spec.SetSetByCallerMagnitude(BaseName(uint8(Channel.Type)), Channel.BaseDamage);
		Spec.SetSetByCallerMagnitude(ADName(uint8(Channel.Type)), Channel.AttackPowerCoefficient);
		Spec.SetSetByCallerMagnitude(APName(uint8(Channel.Type)), Channel.AbilityPowerCoefficient);
	}
	Spec.SetSetByCallerMagnitude(DefenseKName, K);
	Spec.SetSetByCallerMagnitude(CanCriticalName, Config.bCanCritical ? 1.f : 0.f);
	Spec.SetSetByCallerMagnitude(ReadyName, 1.f);
	Spec.SetSetByCallerMagnitude(BucketsName, Config.bUseDamageBuckets ? 1.f : 0.f);
	Spec.SetSetByCallerMagnitude(BaseCriticalName, Config.bUseDamageBuckets ? Rules->BaseCriticalMultiplier : 1.f);
	Spec.SetSetByCallerMagnitude(BaseVulnerableName, Config.bUseDamageBuckets ? Rules->BaseVulnerableMultiplier : 1.f);
	return true;
}
