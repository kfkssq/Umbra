#include "Skills/UmbraRecoveryLavaAudio.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Components/AudioComponent.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "NiagaraComponent.h"
#include "Umbra.h"

void UUmbraRecoveryLavaAudio::Initialize(const UUmbraSweepDefinition* Data)
{
    Definition = Data;
    if (!Data || GetNetMode() == NM_DedicatedServer) return;
    TInlineComponentArray<UNiagaraComponent*> Components(GetOwner());
    for (auto* Component : Components)
    {
        if (Component->GetFName() != Data->RecoveryLavaAudioComponentName) continue;
        Lava = Component;
        Component->OnComponentActivated.AddDynamic(this, &ThisClass::OnLavaActivated);
        Component->OnSystemFinished.AddDynamic(this, &ThisClass::OnLavaFinished);
        if (Component->IsActive()) OnLavaActivated(Component, false);
        return;
    }
    UE_LOG(LogUmbra, Warning, TEXT("RecoveryLavaAudio: missing Niagara component %s on %s"),
        *Data->RecoveryLavaAudioComponentName.ToString(), *GetNameSafe(GetOwner()));
}

void UUmbraRecoveryLavaAudio::OnLavaActivated(UActorComponent* Component, bool bReset)
{
    // Scalability reactivation must not retrigger the one-shot eruption.
    if (bStarted || !Definition || !Lava.IsValid()) return;
    bStarted = true;
    const FVector Location = Lava->GetComponentLocation();
    // World-owned auto-destroy components survive their visual owner long enough to fade.
    // No shared concurrency: the loop and blast must coexist with the landing layers.
    if (Definition->RecoveryLavaLoopSound)
        Loop = UGameplayStatics::SpawnSoundAtLocation(this, Definition->RecoveryLavaLoopSound, Location,
            FRotator::ZeroRotator, Definition->SkillSoundVolume * Definition->RecoveryLavaLoopVolume,
            1.f, 0.f, Definition->SkillAttenuation, nullptr, true);
    if (Definition->RecoveryEruptionSound)
        UGameplayStatics::SpawnSoundAtLocation(this, Definition->RecoveryEruptionSound, Location,
            FRotator::ZeroRotator, Definition->SkillSoundVolume * Definition->RecoveryEruptionVolume,
            1.f, 0.f, Definition->SkillAttenuation, nullptr, true);
    UE_LOG(LogUmbra, Log, TEXT("RecoveryLavaAudio: actual Niagara activation %s"), *GetNameSafe(Component));
}

void UUmbraRecoveryLavaAudio::StopLoop(bool bFade)
{
    if (Loop.IsValid())
    {
        if (bFade && Definition && Definition->RecoveryLavaFadeOut > 0.f)
            Loop->FadeOut(Definition->RecoveryLavaFadeOut, 0.f);
        else Loop->Stop();
        Loop.Reset();
    }
}

void UUmbraRecoveryLavaAudio::OnLavaFinished(UNiagaraComponent* Component)
{
    StopLoop(true);
}

void UUmbraRecoveryLavaAudio::EndPlay(EEndPlayReason::Type Reason)
{
    if (Lava.IsValid())
    {
        Lava->OnComponentActivated.RemoveDynamic(this, &ThisClass::OnLavaActivated);
        Lava->OnSystemFinished.RemoveDynamic(this, &ThisClass::OnLavaFinished);
    }
    StopLoop(Reason == EEndPlayReason::Destroyed);
    Super::EndPlay(Reason);
}
