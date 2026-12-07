#pragma once
#include "Characters/UmbraEnemyCharacter.h"
#include "AbilitySystem/Damage/UmbraPhysicalDamage.h"
#include "UmbraTrollBoss.generated.h"

class UAnimSequence;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class EUmbraTrollState : uint8 { Idle, Alert, Chasing, Turning, Attacking, Recovery, Kneeling, Exposed, GettingUp, Returning, Dead, Disabled, TurningInPlace };

USTRUCT(BlueprintType)
struct FUmbraTrollTurn
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Animation;
    /** Unwrapped source root yaw at 60 Hz. Root is removed from the clip and applied to the actor exactly once. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<float> RootYawSamples;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float PlayRate=1.4f;
};

USTRUCT(BlueprintType)
struct FUmbraTrollHitWindow
{
    GENERATED_BODY()
    /** Seconds in the source clip, before playback rate. Each window is one independently deduplicated strike. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float Start=1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float End=1.3f;
};

USTRUCT(BlueprintType)
struct FUmbraTrollAttack
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FName Id;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TObjectPtr<UAnimSequence> Animation;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float PlayRate=1.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FUmbraTrollHitWindow> Windows;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FUmbraPhysicalDamageConfig Damage;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float MinimumRange=0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float MaximumRange=600.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float Cooldown=6.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float Recovery=1.f;
    /** Tracking ends this many SOURCE seconds after starting. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float FacingLockTime=.7f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float FacingTolerance=30.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float MinimumFacingAngle=0.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<float> RootYawSamples;
    /** Source root displacement in mesh coordinates at 60 Hz; swept against the world during attacks. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<FVector> RootTranslationSamples;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bStomp=false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float StompRadius=330.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) FName StompBone=TEXT("foot_r");
    UPROPERTY(EditAnywhere, BlueprintReadOnly) float SweepRadius=55.f;
};

/** Single-player prototype boss. GAS settles damage; this state machine owns attack windows and stance breaks. */
UCLASS()
class UMBRA_API AUmbraTrollBoss : public AUmbraEnemyCharacter
{
    GENERATED_BODY()
public:
    AUmbraTrollBoss();
    virtual void Tick(float DeltaSeconds) override;
    virtual void ReceiveSettledDamage(const FGameplayEffectSpec& Spec, float Damage) override;
    virtual bool CanBeAttacked_Implementation() const override;
    /** Behavior review only: retain AI, but exclude this boss from damage and player attack targeting. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|Testing") bool bBehaviorTestOnly=true;
    /** F7 in PIE or a Blueprint call tests the same kneel chain without damage. */
    UFUNCTION(BlueprintCallable, Category="Boss|Testing") bool TriggerTestStanceBreak();
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Boss") TObjectPtr<UStaticMeshComponent> Club;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Boss|Attacks") TArray<FUmbraTrollAttack> Attacks;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Boss|Animation") TArray<FUmbraTrollTurn> Turns;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|Animation") float AnimationBlendTime=.25f;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") int32 ActiveTurn=INDEX_NONE;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") TArray<int32> TurnCounts;
    UPROPERTY(EditDefaultsOnly, Category="Boss|Animation") TObjectPtr<UAnimSequence> AlertAnimation;
    UPROPERTY(EditDefaultsOnly, Category="Boss|Animation") TObjectPtr<UAnimSequence> KneelStart;
    UPROPERTY(EditDefaultsOnly, Category="Boss|Animation") TObjectPtr<UAnimSequence> KneelLoop;
    UPROPERTY(EditDefaultsOnly, Category="Boss|Animation") TObjectPtr<UAnimSequence> KneelEnd;
    UPROPERTY(EditDefaultsOnly, Category="Boss|Animation") TObjectPtr<UAnimSequence> StandingDeath;
    UPROPERTY(EditDefaultsOnly, Category="Boss|Animation") TObjectPtr<UAnimSequence> KneelingDeath;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|AI") float DetectionRange=1400.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|AI") float LeashRadius=2600.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|AI") float LoseSightTime=6.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|AI") float TurnSpeed=70.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|Stance") float StanceThreshold=350.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|Stance") float ExposedDuration=4.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|Stance") float StanceProtection=5.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|Stance") float StanceDecayDelay=6.f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Boss|Stance") float StanceDecayPerSecond=30.f;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") EUmbraTrollState BossState=EUmbraTrollState::Idle;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") float StanceDamage=0.f;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") int32 ActiveAttack=INDEX_NONE;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") int32 StanceBreakCount=0;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") int32 ConfirmedHitCount=0;
    UPROPERTY(BlueprintReadOnly, Category="Boss|Runtime") TArray<int32> AttackCounts;
    UPROPERTY(EditAnywhere, Category="Boss|Debug") bool bDrawAttackWindows=false;
protected:
    virtual void BeginPlay() override;
private:
    void Enter(EUmbraTrollState State, float Duration=0.f);
    float PlayClip(UAnimSequence* Clip, float Rate=1.f, bool bLoop=false);
    void StopAttack();
    void ReturnHome();
    void ResetEncounter();
    void Face(FVector Position,float Delta);
    bool BeginTurn(FVector Goal,bool bReturning=false);
    void TickTurn();
    static float SampleYaw(const TArray<float>& Samples,float SourceTime);
    bool HasSight(const AActor* Other) const;
    void Move(FVector Goal,float Acceptance);
    int32 ChooseAttack(float Distance,float Angle) const;
    void BeginAttack(int32 Index);
    void TickAttack(float Delta);
    void SampleClub(TArray<FVector>& Points) const;
    void ApplyStrike(int32 Window,const TArray<FVector>& Previous,const TArray<FVector>& Current);
    TWeakObjectPtr<class AUmbraPlayerCharacter> Target;
    FVector Home;
    FRotator HomeRotation;
    double StateStarted=0,StateEnds=0,NextPath=0,LastSight=0,NextDecision=0,ProtectedUntil=0,LastStanceHit=0;
    float PreviousAttackTime=0;
    float LastRootYaw=0.f,TurnStartYaw=0.f;
    float AttackRootBaseYaw=0.f;
    FVector LastRootTranslation=FVector::ZeroVector;
    bool bReturnAfterTurn=false;
    int32 LastAttack=INDEX_NONE;
    TArray<double> Cooldowns;
    TArray<TSet<TWeakObjectPtr<AActor>>> HitActors;
    TArray<FVector> PreviousClub;
    UPROPERTY(Transient) TObjectPtr<UAnimMontage> ActiveMontage;
};
