#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "UmbraEnchantmentAudio.generated.h"

class USoundBase;
class USoundAttenuation;
class USceneComponent;
class UAudioComponent;

/** Skill definition owns tuning. Runtime snapshots it once for the active enchantment. */
USTRUCT(BlueprintType)
struct FUmbraEnchantmentAudio
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<USoundBase> Loop;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<USoundBase> DetailLoop;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<TObjectPtr<USoundBase>> Accents;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float LoopVolume = .3f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float DetailVolume = .12f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0")) float AccentVolume = .35f;
    /** Seconds after the preceding accent finishes (also before the first accent). */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0.05", Units="s")) float IntervalMin = .8f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0.05", Units="s")) float IntervalMax = 2.4f;
};

/** Local cosmetic playback. Owner lifecycle cancels all timers and attached voices. */
UCLASS()
class UMBRA_API UUmbraEnchantmentAudioComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    void Start(const FUmbraEnchantmentAudio& Settings, USceneComponent* AttachTo,
        USoundAttenuation* Attenuation, float SkillVolume, FName Socket = NAME_None);
    void Stop();
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    UPROPERTY() FUmbraEnchantmentAudio Config;
    UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Loops;
    UPROPERTY() TObjectPtr<UAudioComponent> Accent;
    UPROPERTY() TObjectPtr<USceneComponent> Attachment;
    UPROPERTY() TObjectPtr<USoundAttenuation> AttenuationSettings;
    FName AttachSocket;
    FTimerHandle AccentTimer;
    float Volume = 1.f;
    bool bStarted = false;
    void ScheduleAccent();
    void PlayAccent();
    UFUNCTION() void OnAccentFinished();
};
