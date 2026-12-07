#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Audio/UmbraAudioTypes.h"
#include "UmbraAudioComponent.generated.h"

class UUmbraAudioLibrary;

UCLASS(ClassGroup=(Umbra), meta=(BlueprintSpawnableComponent))
class UMBRA_API UUmbraAudioComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	UUmbraAudioComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction) override;
    /** Evaluate the final blended pose; replaces footstep notifies only on opted-in characters. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio|Feet") bool bFootContactSteps = false;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio|Feet") TArray<FName> FootBones = {TEXT("foot_l"),TEXT("foot_r")};
    /** cm above traced ground; hysteresis prevents repeats while the foot remains planted. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio|Feet", meta=(Units="cm")) float FootContactHeight = 5.f;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio|Feet", meta=(Units="cm")) float FootLiftHeight = 12.f;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio") TObjectPtr<UUmbraAudioLibrary> LibraryOverride;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio") FName CharacterType;
	/** Fallback for enemies and characters without an equipped main-hand definition. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio") EUmbraWeaponType DefaultWeapon = EUmbraWeaponType::Unknown;
	/** Used only when authoritative damage has no physical-material HitResult. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Audio") TEnumAsByte<EPhysicalSurface> HitSurface = SurfaceType_Default;
	UFUNCTION(BlueprintPure, Category="Audio") FUmbraAudioContext GetContext() const;
	/** Local animation presentation. Do not also multicast this event. */
	UFUNCTION(BlueprintCallable, Category="Audio") void PlayLocal(EUmbraAudioEvent Event, FUmbraAudioContext Context, FVector Location);
	/** Authority-only presentation; no server RPC or gameplay mutation. */
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Audio") void PlayAuthority(EUmbraAudioEvent Event, FUmbraAudioContext Context, FVector Location);
	void PlayDamageAuthority(const TArray<FUmbraAudioContext>& Layers, FVector Location);
	static UUmbraAudioComponent* Find(const AActor* Actor);
	/** Seconds between critical hits before returning to the original pitch. */
	UPROPERTY(EditDefaultsOnly, Category="Audio|Critical", meta=(ClampMin="0.1", ClampMax="5")) float CriticalChainWindow = 1.5f;
	UPROPERTY(EditDefaultsOnly, Category="Audio|Critical", meta=(ClampMin="0", ClampMax="0.05")) float CriticalPitchStep = 0.03f;
	UPROPERTY(EditDefaultsOnly, Category="Audio|Critical", meta=(ClampMin="1", ClampMax="1.2")) float CriticalPitchCap = 1.12f;
	float RegisterDamagePitch(bool bCritical);
	bool ConsumeCriticalCue();
private:
	FUmbraCriticalPitchState CriticalPitchState;
	UFUNCTION(NetMulticast, Unreliable) void MulticastAudio(EUmbraAudioEvent Event, FUmbraAudioContext Context, FVector_NetQuantize Location);
	UFUNCTION(NetMulticast, Unreliable) void MulticastDamageAudio(const TArray<FUmbraAudioContext>& Layers, FVector_NetQuantize Location);
	bool bDeathSent = false;
    TArray<bool> FeetArmed;
    FVector PreviousFootOwnerPosition = FVector::ZeroVector;
    double LastFootTime = -100.;
};
