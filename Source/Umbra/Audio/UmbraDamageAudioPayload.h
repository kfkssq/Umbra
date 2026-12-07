#pragma once
#include "Audio/UmbraDamageAudioDescriptor.h"
#include "GameplayEffect.h"

/** Private finite SetByCaller protocol; no UObject paths or independently calculated damage. */
namespace UmbraDamageAudioPayload
{
	inline const FName Form(TEXT("Umbra.Audio.Form")), Style(TEXT("Umbra.Audio.Style")), Phase(TEXT("Umbra.Audio.Phase")), FireLayer(TEXT("Umbra.Audio.FireLayer"));
	inline const FName PrimaryResult(TEXT("Umbra.Audio.PrimaryResult")), FireResult(TEXT("Umbra.Audio.FireResult"));
	inline void Write(FGameplayEffectSpec& Spec, const FUmbraDamageAudioDescriptor& Descriptor, EUmbraDamageAudioPhase InPhase)
	{
		Spec.SetSetByCallerMagnitude(Form, float(Descriptor.Form));
		Spec.SetSetByCallerMagnitude(Style, float(Descriptor.Style));
		Spec.SetSetByCallerMagnitude(Phase, float(InPhase));
		Spec.SetSetByCallerMagnitude(FireLayer, Descriptor.bFireLayer ? 1.f : 0.f);
	}
	inline int32 ReadEnum(const FGameplayEffectSpec& Spec, FName Key, int32 Max)
	{
		const float Value = Spec.GetSetByCallerMagnitude(Key, false, 0.f);
		return FMath::IsFinite(Value) && Value >= 0.f && Value <= Max && FMath::FloorToFloat(Value) == Value ? int32(Value) : 0;
	}
}
