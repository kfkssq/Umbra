#include "Skills/UmbraRecoveryLava.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystemComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Net/UnrealNetwork.h"
#include "TimerManager.h"
#include "Umbra.h"

AUmbraRecoveryLava::AUmbraRecoveryLava()
{
    bReplicates=true; SetReplicateMovement(true);
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}
void AUmbraRecoveryLava::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{ Super::GetLifetimeReplicatedProps(OutLifetimeProps); DOREPLIFETIME(AUmbraRecoveryLava,Definition); }
TArray<AUmbraEnemyCharacter*> AUmbraRecoveryLava::GatherEnemies(UWorld* World,AActor* Caster,FVector Center,float Radius,float Height)
{
    TArray<AUmbraEnemyCharacter*> Result;
    if (!World) return Result;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RecoveryArea),false,Caster);
    for (TActorIterator<APawn> It(World); It; ++It) Q.AddIgnoredActor(*It);
    FCollisionObjectQueryParams Objects; Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    for (TActorIterator<AUmbraEnemyCharacter> It(World); It; ++It)
    {
        auto* Enemy=*It;
        if (Enemy->IsDead() || Enemy==Caster) continue;
        FVector Feet=Enemy->GetActorLocation()-FVector(0,0,Enemy->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
        if (FVector::DistSquared2D(Feet,Center)>FMath::Square(Radius) || FMath::Abs(Feet.Z-Center.Z)>Height) continue;
        FHitResult Wall;
        if (World->LineTraceSingleByObjectType(Wall,Center+FVector(0,0,60),Feet+FVector(0,0,60),Objects,Q)) continue;
        Result.Add(Enemy);
    }
    return Result;
}
void AUmbraRecoveryLava::Initialize(UAbilitySystemComponent* InSource,const UUmbraSweepDefinition* Data,FVector Center,float InLevel,const FUmbraSkillDamageSnapshot& InDamage)
{
    if (!HasAuthority() || !InSource || !Data || !Data->bRecoveryLava) { Destroy(); return; }
    bFireSchool=InDamage.bHasEnchantment && InDamage.Element==EUmbraWeaponDamageType::Fire;
    Source=InSource; Definition=Data; Level=InLevel; SetActorLocation(Center);
    AudioSnapshot.bAudioCaptured = InDamage.bAudioCaptured; AudioSnapshot.Audio = InDamage.Audio; AudioSnapshot.AudioPhases = InDamage.AudioPhases;
    AudioSnapshot.bControlCaptured=InDamage.bControlCaptured;AudioSnapshot.ControlCastId=InDamage.ControlCastId;
    AudioSnapshot.Reaction=InDamage.Reaction;AudioSnapshot.ReactionPhases=InDamage.ReactionPhases;
    Started=GetWorld()->GetTimeSeconds(); NextBurn=Data->RecoveryBurnInterval;
    for (auto* Enemy:GatherEnemies(GetWorld(),InSource->GetAvatarActor(),Center,Data->Radius,Data->HeightTolerance))
        if (Enemy->CrowdControl && !Enemy->CrowdControl->bUsePoiseReactions) Enemy->CrowdControl->Knockdown(Data->RecoveryKnockdownDuration);
    GetWorldTimerManager().SetTimer(Timer,this,&ThisClass::Advance,.025f,true);
    SetLifeSpan(Data->RecoveryLavaDuration+.1f);
    UE_LOG(LogUmbra,Log,TEXT("[RecoveryLava] created radius=%.1f lifetime=%.2f eruption=%.2f"),Data->Radius,Data->RecoveryLavaDuration,Data->RecoveryEruptionDelay);
}
void AUmbraRecoveryLava::Advance()
{
    if (!Source.IsValid() || !IsValid(Source->GetAvatarActor())) { Destroy(); return; }
    const float Age=GetWorld()->GetTimeSeconds()-Started;
    if (!bErupted && Age>=Definition->RecoveryEruptionDelay) { bErupted=true; Erupt(); }
    while (NextBurn<=FMath::Min(Age,Definition->RecoveryLavaDuration)+KINDA_SMALL_NUMBER)
    { Burn(Definition->RecoveryBurnInterval); NextBurn+=Definition->RecoveryBurnInterval; }
    if (Age>=Definition->RecoveryLavaDuration)
    {
        const float Tail = Definition->RecoveryLavaDuration - (NextBurn - Definition->RecoveryBurnInterval);
        if (Tail > KINDA_SMALL_NUMBER) Burn(Tail);
        Destroy();
    }
}
void AUmbraRecoveryLava::Burn(float Seconds)
{
    if(Definition->bSchoolGatedFire && !bFireSchool)return;
    FUmbraDamageRequest Request(EUmbraDamageSource::Skill); Request.SkillDefinition=Definition; Request.Level=Level;
    Request.bIndependentPeriodicDamage = true;
    Request.SkillDamage = AudioSnapshot;
    Request.AudioPhase = EUmbraDamageAudioPhase::LavaPeriodic;
    Request.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels;
    Request.Config.Typed.bCanCritical=false; Request.Config.Typed.bUseDamageBuckets=Definition->Damage.Typed.bUseDamageBuckets;
    Request.Config.Typed.Rules=Definition->Damage.Typed.Rules;
    const auto Fire=UmbraSkillDamage::ResolveLava(Definition,Level,Seconds);
    Request.Config.Typed.Channels.Add(Fire);
    for (auto* Enemy:GatherEnemies(GetWorld(),Source->GetAvatarActor(),GetActorLocation(),Definition->Radius,Definition->HeightTolerance))
        UmbraDamage::Apply(Source.Get(),Enemy->GetAbilitySystemComponent(),Request);
}
void AUmbraRecoveryLava::Erupt()
{
    int32 Count=0;
    for (auto* Enemy:GatherEnemies(GetWorld(),Source->GetAvatarActor(),GetActorLocation(),Definition->Radius,Definition->HeightTolerance))
        if (Enemy->CrowdControl)
        {
            if (!Enemy->CrowdControl->bUsePoiseReactions)
            { Enemy->CrowdControl->Launch(FVector(0,0,Definition->RecoveryLaunchVertical),true); ++Count; }
            else if (Enemy->CrowdControl->OwnsControlChain(Source->GetAvatarActor(),AudioSnapshot.ControlCastId))
            {
                FUmbraHitReactionConfig Reaction=AudioSnapshot.bControlCaptured ? AudioSnapshot.Reaction : Definition->HitReaction;
                const auto& Phases=AudioSnapshot.bControlCaptured ? AudioSnapshot.ReactionPhases : Definition->HitReactionPhases;
                if (const auto* Override=Phases.Find(EUmbraReactionPhase::RecoveryEruption)) Reaction=*Override;
                // This eruption is a control-only phase: admit only targets knocked down by this cast's settled landing.
                Count+=Enemy->CrowdControl->ApplyHitReaction(Reaction,Source->GetAvatarActor(),GetActorLocation(),Source->GetAvatarActor()->GetActorForwardVector(),AudioSnapshot.ControlCastId) ? 1 : 0;
            }
        }
    UE_LOG(LogUmbra,Log,TEXT("[RecoveryLava] eruption age=%.3f targets=%d"),GetWorld()->GetTimeSeconds()-Started,Count);
}
void AUmbraRecoveryLava::EndPlay(EEndPlayReason::Type Reason)
{ GetWorldTimerManager().ClearTimer(Timer); Super::EndPlay(Reason); }

