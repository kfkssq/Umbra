#include "Audio/UmbraDamageAudio.h"
#include "Audio/UmbraDamageAudioPayload.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Skills/UmbraFocusVisual.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Audio/UmbraAudioComponent.h"
#include "AbilitySystemComponent.h"
#include "GameplayEffect.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

FUmbraDamageAudio FUmbraDamageAudio::Capture(UAbilitySystemComponent* Target, const FGameplayEffectSpec& Spec, float Damage, float HealthBefore,
	TOptional<EPhysicalSurface> SettledSurface)
{
	FUmbraDamageAudio Result;
	if (!Target || !Target->IsOwnerActorAuthoritative() || !FMath::IsFinite(Damage) || Damage <= 0.f
		|| !FMath::IsFinite(HealthBefore) || HealthBefore <= 0.f) return Result;
	Result.Victim = UUmbraAudioComponent::Find(Target->GetAvatarActor());
	if (!Result.Victim.IsValid()) return Result;
	Result.Position = Target->GetAvatarActor()->GetActorLocation();
	Result.VictimContext = Result.Victim->GetContext();
	Result.HitContext = Result.VictimContext;
	// A victim's equipped weapon says nothing about the incoming damage.
	Result.HitContext.Weapon = EUmbraWeaponType::Unknown;
	if (const UAbilitySystemComponent* Source = Spec.GetContext().GetOriginalInstigatorAbilitySystemComponent())
	{
		Result.Attacker = UUmbraAudioComponent::Find(Source->GetAvatarActor());
		if (Result.Attacker.IsValid())
		{
			Result.AttackerContext = Result.Attacker->GetContext();
			Result.AttackerPosition = Source->GetAvatarActor()->GetActorLocation();
			Result.HitContext.Weapon = Result.AttackerContext.Weapon;
		}
	}
	if (const FHitResult* Hit = Spec.GetContext().GetHitResult())
		if (Hit->PhysMaterial.IsValid()) Result.HitContext.Surface = UPhysicalMaterial::DetermineSurfaceType(Hit->PhysMaterial.Get());
	// Enemy toughness is an authoritative hit-time surface, above mesh physical materials.
	if (SettledSurface.IsSet()) Result.HitContext.Surface = SettledSurface.GetValue();
	Result.bCritical = Spec.GetSetByCallerMagnitude(UmbraGameplayTags::Damage_ResultCritical, false, 0.f) == 1.f;
	FGameplayTagContainer Tags;
	Spec.GetAllAssetTags(Tags);
	Result.bSkill = Tags.HasTagExact(UmbraGameplayTags::Damage_Source_Skill);
	// Only an explicitly classified basic attack inherits the attacker's weapon.
	// Skills select their own impact family; unspecified damage must not invent a sword hit.
	if (Result.bSkill || !Tags.HasTagExact(UmbraGameplayTags::Damage_Source_BasicAttack))
		Result.HitContext.Weapon = EUmbraWeaponType::Unknown;
	if (Result.bSkill)
		if (const auto* Skill=Cast<UUmbraSweepDefinition>(Spec.GetContext().GetSourceObject())) Result.HitContext.SkillId=Skill->SkillId;
    // Enchant real sword basic hits, without adding fire to unrelated AoE/DOT or orbit hits.
    if (Tags.HasTagExact(UmbraGameplayTags::Damage_Source_BasicAttack)
        && (Result.HitContext.Weapon == EUmbraWeaponType::OneHandedSword || Result.HitContext.Weapon == EUmbraWeaponType::TwoHandedSword))
        if (const auto* Source = Cast<UUmbraAbilitySystemComponent>(Spec.GetContext().GetOriginalInstigatorAbilitySystemComponent()))
            Result.FocusVisual = Source->GetActiveFocusVisual();
	using namespace UmbraDamageAudioPayload;
	Result.HitContext.DamageForm = EUmbraDamageAudioForm(ReadEnum(Spec, Form, int32(EUmbraDamageAudioForm::Poison)));
	Result.HitContext.DamageStyle = EUmbraDamageAudioStyle(ReadEnum(Spec, Style, 2));
	Result.HitContext.DamagePhase = EUmbraDamageAudioPhase(ReadEnum(Spec, Phase, 5));
	Result.bConfigured = Result.HitContext.DamageForm != EUmbraDamageAudioForm::None;
	if (Result.bConfigured)
	{
		if (Spec.GetSetByCallerMagnitude(PrimaryResult, false, 0.f) > 0.f) Result.Layers.Add(Result.HitContext);
		if (Spec.GetSetByCallerMagnitude(FireLayer, false, 0.f) == 1.f
			&& Spec.GetSetByCallerMagnitude(FireResult, false, 0.f) > 0.f
			&& Result.HitContext.DamageForm != EUmbraDamageAudioForm::Burn)
		{
			auto Burn = Result.HitContext; Burn.DamageForm = EUmbraDamageAudioForm::Burn; Burn.DamageStyle = EUmbraDamageAudioStyle::Any;
			Result.Layers.Add(Burn);
		}
		Result.FocusVisual.Reset(); // Its legacy audio must not duplicate the confirmed fire layer.
	}
	Result.bValid = true;
    Result.bSuppressImpact = Spec.GetSetByCallerMagnitude(TEXT("Umbra.Audio.SuppressImpact"), false, 0.f) == 1.f;
	return Result;
}

void FUmbraDamageAudio::Dispatch(float HealthAfter) const
{
	if (!bValid) return;
    if (!bSuppressImpact && FocusVisual.IsValid()) FocusVisual->MulticastFireHit(Position);
	FUmbraAudioContext CriticalContext = HitContext;
	if (Attacker.IsValid()) CriticalContext.PitchMultiplier = Attacker->RegisterDamagePitch(bCritical);
	const bool bPlayCritical = bCritical && (!Attacker.IsValid() || Attacker->ConsumeCriticalCue());
	if (Victim.IsValid())
	{
        if (!bSuppressImpact)
        {
            if (bConfigured) Victim->PlayDamageAuthority(Layers, Position);
            else Victim->PlayAuthority(bSkill ? EUmbraAudioEvent::SkillHit : EUmbraAudioEvent::Hit, HitContext, Position);
        }
		if (bPlayCritical) Victim->PlayAuthority(EUmbraAudioEvent::Critical, CriticalContext, Position);
		Victim->PlayAuthority(HealthAfter <= 0.f ? EUmbraAudioEvent::Death : EUmbraAudioEvent::Hurt, VictimContext, Position);
	}
	if (bPlayCritical && Attacker.IsValid() && Attacker != Victim)
		Attacker->PlayAuthority(EUmbraAudioEvent::CriticalVoice, AttackerContext, AttackerPosition);
	if (HealthAfter <= 0.f && Attacker.IsValid() && Attacker != Victim)
		Attacker->PlayAuthority(EUmbraAudioEvent::Kill, AttackerContext, AttackerPosition);
}
