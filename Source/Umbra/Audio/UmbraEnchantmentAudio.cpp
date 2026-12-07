#include "Audio/UmbraEnchantmentAudio.h"
#include "Components/AudioComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Sound/SoundBase.h"
#include "TimerManager.h"

void UUmbraEnchantmentAudioComponent::Start(const FUmbraEnchantmentAudio& Settings,
    USceneComponent* AttachTo, USoundAttenuation* Attenuation, float SkillVolume, FName Socket)
{
    if (bStarted || !AttachTo || GetNetMode() == NM_DedicatedServer) return;
    bStarted = true; Config = Settings; Attachment = AttachTo;
    AttenuationSettings = Attenuation; Volume = FMath::Max(0.f, SkillVolume); AttachSocket = Socket;
    auto MakeAudio = [this]()
    {
        auto* Audio = NewObject<UAudioComponent>(GetOwner());
        Audio->bAutoActivate = false; Audio->bAutoDestroy = false; Audio->bStopWhenOwnerDestroyed = true;
        Audio->SetupAttachment(Attachment, AttachSocket);
        Audio->AttenuationSettings = AttenuationSettings;
        Audio->RegisterComponent();
        return Audio;
    };
    for (int32 Index = 0; Index < 2; ++Index)
    {
        USoundBase* Sound = Index == 0 ? Config.Loop.Get() : Config.DetailLoop.Get();
        if (!Sound) continue;
        auto* Audio = MakeAudio(); Loops.Add(Audio); Audio->SetSound(Sound);
        Audio->FadeIn(.15f, Volume * FMath::Max(0.f, Index == 0 ? Config.LoopVolume : Config.DetailVolume));
    }
    Config.Accents.RemoveAll([](const auto& Sound) { return !Sound; });
    if (!Config.Accents.IsEmpty())
    {
        Accent = MakeAudio();
        Accent->OnAudioFinished.AddDynamic(this, &ThisClass::OnAccentFinished);
        ScheduleAccent();
    }
}

void UUmbraEnchantmentAudioComponent::ScheduleAccent()
{
    if (!bStarted || !Accent || !GetWorld()) return;
    const float Minimum = FMath::Max(.05f, Config.IntervalMin);
    const float Maximum = FMath::Max(Minimum, Config.IntervalMax);
    GetWorld()->GetTimerManager().SetTimer(AccentTimer, this, &ThisClass::PlayAccent,
        FMath::FRandRange(Minimum, Maximum), false);
}

void UUmbraEnchantmentAudioComponent::PlayAccent()
{
    if (!bStarted || !Accent || !IsValid(Attachment) || Config.Accents.IsEmpty()) return;
    Accent->SetSound(Config.Accents[FMath::RandHelper(Config.Accents.Num())]);
    Accent->SetVolumeMultiplier(Volume * FMath::Max(0.f, Config.AccentVolume));
    Accent->Play();
}

void UUmbraEnchantmentAudioComponent::OnAccentFinished() { ScheduleAccent(); }

void UUmbraEnchantmentAudioComponent::Stop()
{
    bStarted = false;
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(AccentTimer);
    if (Accent)
    {
        Accent->OnAudioFinished.RemoveDynamic(this, &ThisClass::OnAccentFinished);
        Accent->Stop(); Accent->DestroyComponent(); Accent = nullptr;
    }
    for (auto Audio : Loops) if (IsValid(Audio)) { Audio->Stop(); Audio->DestroyComponent(); }
    Loops.Reset(); Attachment = nullptr;
}

void UUmbraEnchantmentAudioComponent::EndPlay(const EEndPlayReason::Type Reason)
{
    Stop(); Super::EndPlay(Reason);
}
