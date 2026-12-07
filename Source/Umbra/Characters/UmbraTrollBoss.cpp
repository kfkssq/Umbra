#include "Characters/UmbraTrollBoss.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "Characters/UmbraEnemyStatusComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "AIController.h"
#include "NavigationSystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "DrawDebugHelpers.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

AUmbraTrollBoss::AUmbraTrollBoss()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PostPhysics;
    AIControllerClass=AAIController::StaticClass();
    bUseControllerRotationYaw=false;
    GetCharacterMovement()->bOrientRotationToMovement=false;
    GetCharacterMovement()->bUseControllerDesiredRotation=false;
    GetCapsuleComponent()->InitCapsuleSize(135.f,300.f);
    GetMesh()->SetRelativeLocation(FVector(0,0,-300));
    GetMesh()->SetRelativeRotation(FRotator(0,-90,0));
    GetMesh()->SetRelativeScale3D(FVector(2.5));
    GetMesh()->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Club=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Club"));
    Club->SetupAttachment(GetMesh(),TEXT("hand_r"));
    Club->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Club->SetCanEverAffectNavigation(false);
    Defenses->ToughnessLayers=0;
    CrowdControl->bUsePoiseReactions=true;
    // This boss has its own stance break. Cold still deals damage, but cannot replace it with a full-body freeze.
    Statuses->FrozenDuration=0.f;
    bUseDebugInitialAttributes=true;
    DebugInitialAttributes.MaxHealth=4500.f;
    DebugInitialAttributes.AttackPower=35.f;
    DebugInitialAttributes.MoveSpeed=190.f;
    DebugInitialAttributes.Armor=15.f;
    DebugInitialAttributes.HealthRegen=0.f;
    EnemyDisplayName=NSLOCTEXT("Umbra","CaveTrollBoss","洞窟山妖");
    bEnableLoot=false; ExperienceReward=0; GoldMin=GoldMax=0; PotionDropChance=0;
    CorpseLifetime=30.f;
}

void AUmbraTrollBoss::BeginPlay()
{
    Super::BeginPlay();Home=GetActorLocation();HomeRotation=GetActorRotation();
    Cooldowns.Init(0.,Attacks.Num());AttackCounts.Init(0,Attacks.Num());
    TurnCounts.Init(0,Turns.Num());
    AbilitySystemComponent->AddLooseGameplayTag(UmbraGameplayTags::State_SuperArmor);
    Enter(EUmbraTrollState::Idle);
}

bool AUmbraTrollBoss::CanBeAttacked_Implementation() const
{
    return !bBehaviorTestOnly && Super::CanBeAttacked_Implementation();
}

bool AUmbraTrollBoss::TriggerTestStanceBreak()
{
    if(!bBehaviorTestOnly || !HasAuthority() || IsDead() || !IsAIBehaviorEnabled()
        || BossState==EUmbraTrollState::Returning || BossState==EUmbraTrollState::Kneeling
        || BossState==EUmbraTrollState::Exposed || BossState==EUmbraTrollState::GettingUp)return false;
    StanceDamage=0;StanceBreakCount++;StopAttack();
    Enter(EUmbraTrollState::Kneeling,PlayClip(KneelStart));
    return true;
}

void AUmbraTrollBoss::Enter(EUmbraTrollState State,float Duration)
{
    BossState=State;StateStarted=GetWorld()->GetTimeSeconds();StateEnds=StateStarted+Duration;
    if(State!=EUmbraTrollState::Chasing && State!=EUmbraTrollState::Returning)
    {
        if(auto* AI=Cast<AAIController>(GetController()))AI->StopMovement();
        GetCharacterMovement()->StopMovementImmediately();
    }
}

float AUmbraTrollBoss::PlayClip(UAnimSequence* Clip,float Rate,bool bLoop)
{
    auto* Anim=GetMesh()->GetAnimInstance();
    if(!Anim || !Clip)return .1f;
    GetMesh()->bPauseAnims=false;
    ActiveMontage=UAnimMontage::CreateSlotAnimationAsDynamicMontage(Clip,TEXT("DefaultSlot"),AnimationBlendTime,AnimationBlendTime,FMath::Max(.1f,Rate),bLoop ? 10000 : 1);
    // FAnimMontageInstance caches this flag at initialization: setting it after Play is too late.
    // Hold the final pose until the state transition blends into its successor, never through idle.
    if(ActiveMontage)
    {
        ActiveMontage->bEnableAutoBlendOut=false;
        if(Anim->Montage_Play(ActiveMontage,FMath::Max(.1f,Rate))<=0.f)ActiveMontage=nullptr;
    }
    return Clip->GetPlayLength()/FMath::Max(.1f,Rate);
}

void AUmbraTrollBoss::StopAttack()
{
    AbilitySystemComponent->RemoveLooseGameplayTag(UmbraGameplayTags::State_Attacking);
    ActiveAttack=INDEX_NONE;ActiveTurn=INDEX_NONE;HitActors.Reset();PreviousClub.Reset();
    if(auto* Anim=GetMesh()->GetAnimInstance())Anim->Montage_Stop(AnimationBlendTime);
}

bool AUmbraTrollBoss::HasSight(const AActor* Other) const
{
    if(!Other)return false;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(TrollSight),false,this);Q.AddIgnoredActor(Other);
    FCollisionObjectQueryParams O;O.AddObjectTypesToQuery(ECC_WorldStatic);O.AddObjectTypesToQuery(ECC_WorldDynamic);
    FHitResult H;
    // A low sight origin also checks walls between the club impact and a small player.
    const FVector Origin=GetActorLocation()-FVector(0,0,GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-100.f);
    return !GetWorld()->LineTraceSingleByObjectType(H,Origin,Other->GetActorLocation(),O,Q);
}

void AUmbraTrollBoss::Face(FVector Position,float Delta)
{
    const float Yaw=(Position-GetActorLocation()).Rotation().Yaw;
    SetActorRotation(FRotator(0,FMath::FixedTurn(GetActorRotation().Yaw,Yaw,TurnSpeed*Delta),0));
}

float AUmbraTrollBoss::SampleYaw(const TArray<float>& Samples,float SourceTime)
{
    if(Samples.IsEmpty())return 0.f;
    const float Frame=FMath::Clamp(SourceTime*60.f,0.f,float(Samples.Num()-1));
    const int32 Index=FMath::FloorToInt(Frame);
    return FMath::Lerp(Samples[Index],Samples[FMath::Min(Index+1,Samples.Num()-1)],Frame-Index)-Samples[0];
}

bool AUmbraTrollBoss::BeginTurn(FVector Goal,bool bReturning)
{
    const float Error=FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw,(Goal-GetActorLocation()).Rotation().Yaw);
    if(FMath::Abs(Error)<35.f)return false;
    int32 Best=INDEX_NONE;float BestError=FMath::Abs(Error);
    for(int32 I=0;I<Turns.Num();++I)
    {
        const auto& T=Turns[I];if(!T.Animation || T.RootYawSamples.Num()<2)continue;
        const float Angle=T.RootYawSamples.Last()-T.RootYawSamples[0];
        // A left 180 turn may serve either rear direction; never mirror asymmetric weapon poses.
        if(Angle*Error<0 && FMath::Abs(Angle)<170.f)continue;
        const float Residual=FMath::Abs(FMath::FindDeltaAngleDegrees(Angle,Error));
        if(Residual<BestError){Best=I;BestError=Residual;}
    }
    if(Best==INDEX_NONE)return false;
    StopAttack();ActiveTurn=Best;TurnCounts[Best]++;bReturnAfterTurn=bReturning;TurnStartYaw=GetActorRotation().Yaw;
    Enter(EUmbraTrollState::TurningInPlace,PlayClip(Turns[Best].Animation,Turns[Best].PlayRate));
    return true;
}

void AUmbraTrollBoss::TickTurn()
{
    if(!Turns.IsValidIndex(ActiveTurn)){Enter(bReturnAfterTurn ? EUmbraTrollState::Returning : EUmbraTrollState::Turning);return;}
    const auto& T=Turns[ActiveTurn];
    const float Time=float(GetWorld()->GetTimeSeconds()-StateStarted)*FMath::Max(.1f,T.PlayRate);
    SetActorRotation(FRotator(0,TurnStartYaw+SampleYaw(T.RootYawSamples,Time),0));
    if(GetWorld()->GetTimeSeconds()>=StateEnds)
    {
        StopAttack();NextPath=0;Enter(bReturnAfterTurn ? EUmbraTrollState::Returning : EUmbraTrollState::Turning);
    }
}

void AUmbraTrollBoss::Move(FVector Goal,float Acceptance)
{
    const double Now=GetWorld()->GetTimeSeconds();if(Now<NextPath)return;
    NextPath=Now+.5;
    if(auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))
    {
        FNavLocation Projected;
        // Home is the tall capsule's CENTER; the default projection height cannot reach its floor.
        if(!Nav->ProjectPointToNavigation(Goal,Projected,FVector(150,150,GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+150)))return;
        Goal=Projected.Location;
    }
    if(auto* AI=Cast<AAIController>(GetController()))AI->MoveToLocation(Goal,Acceptance,false,true,true,false,nullptr,false);
}

int32 AUmbraTrollBoss::ChooseAttack(float Distance,float Angle) const
{
    int32 Best=INDEX_NONE;int32 Count=MAX_int32;
    for(int32 I=0;I<Attacks.Num();++I)
    {
        const auto& A=Attacks[I];
        if(!A.Animation || A.Windows.IsEmpty() || !Cooldowns.IsValidIndex(I) || I==LastAttack || GetWorld()->GetTimeSeconds()<Cooldowns[I]
            || Distance<A.MinimumRange || Distance>A.MaximumRange || Angle>A.FacingTolerance || Angle<A.MinimumFacingAngle)continue;
        // Prefer less-used eligible attacks without allowing the previous attack to repeat.
        if(AttackCounts[I]<Count){Best=I;Count=AttackCounts[I];}
    }
    return Best;
}

void AUmbraTrollBoss::BeginAttack(int32 Index)
{
    const auto& A=Attacks[Index];
    ActiveAttack=Index;LastAttack=Index;AttackCounts[Index]++;
    HitActors.SetNum(A.Windows.Num());for(auto& H:HitActors)H.Reset();
    PreviousAttackTime=0;LastRootYaw=0;LastRootTranslation=FVector::ZeroVector;
    AttackRootBaseYaw=GetActorRotation().Yaw;SampleClub(PreviousClub);
    Cooldowns[Index]=GetWorld()->GetTimeSeconds()+A.Animation->GetPlayLength()/FMath::Max(.1f,A.PlayRate)+FMath::Max(0.f,A.Cooldown);
    AbilitySystemComponent->AddLooseGameplayTag(UmbraGameplayTags::State_Attacking);
    Enter(EUmbraTrollState::Attacking,PlayClip(A.Animation,A.PlayRate));
}

void AUmbraTrollBoss::SampleClub(TArray<FVector>& Points) const
{
    Points.Reset();FVector Lo,Hi;Club->GetLocalBounds(Lo,Hi);
    for(int32 I=0;I<7;++I)
        Points.Add(Club->GetComponentTransform().TransformPosition(FVector((Lo.X+Hi.X)*.5f,(Lo.Y+Hi.Y)*.5f,FMath::Lerp(Lo.Z,Hi.Z,I/6.f))));
}

void AUmbraTrollBoss::ApplyStrike(int32 Window,const TArray<FVector>& Previous,const TArray<FVector>& Current)
{
    if(bBehaviorTestOnly)return;
    const auto& A=Attacks[ActiveAttack];
    TSet<TWeakObjectPtr<AActor>> Candidates;
    if(A.bStomp)
    {
        const FVector Foot=GetMesh()->GetSocketLocation(A.StompBone);
        for(TActorIterator<AUmbraPlayerCharacter> It(GetWorld());It;++It)
        {
            const float Feet=It->GetActorLocation().Z-It->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
            if(FMath::Abs(Feet-Foot.Z)<150.f && FVector::DistSquared2D(Foot,It->GetActorLocation())<=FMath::Square(A.StompRadius))Candidates.Add(*It);
        }
        if(bDrawAttackWindows)DrawDebugCircle(GetWorld(),Foot+FVector(0,0,10),A.StompRadius,48,FColor::Orange,false,.1f,0,3,FVector::ForwardVector,FVector::RightVector,false);
    }
    else
    {
        FCollisionObjectQueryParams O(ECC_Pawn);FCollisionQueryParams Q(SCENE_QUERY_STAT(TrollClub),false,this);
        for(int32 I=0;I<Current.Num();++I)
        {
            TArray<FHitResult> Hits;
            GetWorld()->SweepMultiByObjectType(Hits,Previous.IsValidIndex(I) ? Previous[I] : Current[I],Current[I],FQuat::Identity,O,FCollisionShape::MakeSphere(A.SweepRadius),Q);
            for(const auto& H:Hits)if(Cast<AUmbraPlayerCharacter>(H.GetActor()))Candidates.Add(H.GetActor());
            if(bDrawAttackWindows)DrawDebugSphere(GetWorld(),Current[I],A.SweepRadius,8,FColor::Red,false,.08f);
        }
    }
    for(const auto& Candidate:Candidates)
    {
        auto* Player=Cast<AUmbraPlayerCharacter>(Candidate.Get());
        if(!Player || Player->IsDead() || HitActors[Window].Contains(Player) || !HasSight(Player))continue;
        HitActors[Window].Add(Player);
        FUmbraDamageRequest Request(EUmbraDamageSource::BasicAttack);Request.Config=A.Damage;
        Request.bOverrideDamageAudio=true;Request.DamageAudioOverride.Form=EUmbraDamageAudioForm::Blunt;
        if(UmbraDamage::Apply(GetAbilitySystemComponent(),Player->GetAbilitySystemComponent(),Request))ConfirmedHitCount++;
        // Reflection may kill the boss synchronously, cancelling any further victims/windows.
        if(IsDead())return;
    }
}

void AUmbraTrollBoss::TickAttack(float Delta)
{
    if(!Attacks.IsValidIndex(ActiveAttack))return;
    const auto& A=Attacks[ActiveAttack];
    const float Time=float(GetWorld()->GetTimeSeconds()-StateStarted)*FMath::Max(.1f,A.PlayRate);
    if(Time<A.FacingLockTime && Target.IsValid())
    {
        const float Before=GetActorRotation().Yaw;Face(Target->GetActorLocation(),Delta);
        AttackRootBaseYaw+=FMath::FindDeltaAngleDegrees(Before,GetActorRotation().Yaw);
    }
    const float RootYaw=SampleYaw(A.RootYawSamples,Time);
    AddActorWorldRotation(FRotator(0,RootYaw-LastRootYaw,0));LastRootYaw=RootYaw;
    if(!A.RootTranslationSamples.IsEmpty())
    {
        const float Frame=FMath::Clamp(Time*60.f,0.f,float(A.RootTranslationSamples.Num()-1));
        const int32 Index=FMath::FloorToInt(Frame);
        const FVector Position=FMath::Lerp(A.RootTranslationSamples[Index],A.RootTranslationSamples[FMath::Min(Index+1,A.RootTranslationSamples.Num()-1)],Frame-Index)-A.RootTranslationSamples[0];
        FVector Offset=GetMesh()->GetRelativeTransform().TransformVector(Position-LastRootTranslation);
        Offset=FRotator(0,AttackRootBaseYaw,0).RotateVector(Offset);Offset.Z=0.f;
        // The capsule sweeps the authored step. Never teleport through obstacles or apply vertical root motion.
        AddActorWorldOffset(Offset,true);LastRootTranslation=Position;
    }
    TArray<FVector> Points;SampleClub(Points);
    for(int32 I=0;I<A.Windows.Num();++I)
    {
        const auto& W=A.Windows[I];
        if(Time>=W.Start && PreviousAttackTime<=W.End)ApplyStrike(I,PreviousClub,Points);
        if(IsDead() || BossState!=EUmbraTrollState::Attacking)return;
    }
    PreviousClub=MoveTemp(Points);PreviousAttackTime=Time;
    if(GetWorld()->GetTimeSeconds()>=StateEnds)
    {
        const float Recovery=A.Recovery;
        StopAttack();Enter(EUmbraTrollState::Recovery,FMath::Max(.25f,Recovery));
    }
}

void AUmbraTrollBoss::ReceiveSettledDamage(const FGameplayEffectSpec& Spec,float Damage)
{
    if(bBehaviorTestOnly || !HasAuthority() || IsDead() || Damage<=0 || BossState==EUmbraTrollState::Returning || BossState==EUmbraTrollState::Disabled)return;
    // Only actual direct health damage builds stance. Shielded/evaded hits and DOT cannot stunlock the boss.
    if(Spec.GetSetByCallerMagnitude(TEXT("Umbra.Damage.Direct"),false,0.f)!=1.f)return;
    const auto* Source=Spec.GetContext().GetOriginalInstigatorAbilitySystemComponent();
    auto* Player=Source ? Cast<AUmbraPlayerCharacter>(Source->GetAvatarActor()) : nullptr;
    if(!Player || Player->IsDead())return;
    if(!Target.IsValid()){Target=Player;SetCombatTarget(Player);LastSight=GetWorld()->GetTimeSeconds();}
    const double Now=GetWorld()->GetTimeSeconds();
    if(Now<ProtectedUntil || BossState==EUmbraTrollState::Kneeling || BossState==EUmbraTrollState::Exposed || BossState==EUmbraTrollState::GettingUp)return;
    StanceDamage+=Damage;LastStanceHit=Now;
    if(StanceDamage>=FMath::Max(1.f,StanceThreshold))
    {
        StanceDamage=0;StanceBreakCount++;StopAttack();
        AbilitySystemComponent->CancelAllAbilities();
        Enter(EUmbraTrollState::Kneeling,PlayClip(KneelStart));
    }
}

void AUmbraTrollBoss::ReturnHome()
{
    StopAttack();Target.Reset();SetCombatTarget(nullptr);NextPath=0;
    Enter(EUmbraTrollState::Returning);
}

void AUmbraTrollBoss::ResetEncounter()
{
    StopAttack();Defenses->ResetDefenses();
    AbilitySystemComponent->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),AttributeSet->GetMaxHealth());
    StanceDamage=0;ProtectedUntil=0;LastAttack=INDEX_NONE;Cooldowns.Init(0.,Attacks.Num());
    // Keep the returned facing; a reset must not snap the whole body back to its spawn rotation.
    Enter(EUmbraTrollState::Idle);NextDecision=GetWorld()->GetTimeSeconds()+2.;
}

void AUmbraTrollBoss::Tick(float Delta)
{
    Super::Tick(Delta);if(!HasAuthority())return;
    const double Now=GetWorld()->GetTimeSeconds();
    if(IsDead())
    {
        if(BossState!=EUmbraTrollState::Dead)
        {
            const bool bKneel=BossState==EUmbraTrollState::Kneeling || BossState==EUmbraTrollState::Exposed;
            StopAttack();Enter(EUmbraTrollState::Dead,PlayClip(bKneel ? KneelingDeath.Get() : StandingDeath.Get()));
            if(ActiveMontage)ActiveMontage->bEnableAutoBlendOut=false;
        }
        if(Now>=StateEnds-.04)GetMesh()->bPauseAnims=true;
        return;
    }
    if(!IsAIBehaviorEnabled())
    {if(BossState!=EUmbraTrollState::Disabled){StopAttack();Target.Reset();SetCombatTarget(nullptr);Enter(EUmbraTrollState::Disabled);}return;}
    if(BossState==EUmbraTrollState::Disabled)Enter(EUmbraTrollState::Idle);
    if(bBehaviorTestOnly)
        if(auto* PC=GetWorld()->GetFirstPlayerController(); PC && PC->WasInputKeyJustPressed(EKeys::F7))TriggerTestStanceBreak();
    if(Now-LastStanceHit>StanceDecayDelay)StanceDamage=FMath::Max(0.f,StanceDamage-StanceDecayPerSecond*Delta);
    if(BossState==EUmbraTrollState::Returning)
    {
        if(FVector::DistSquared2D(Home,GetActorLocation())<FMath::Square(100.f)){ResetEncounter();return;}
        if(BeginTurn(Home,true))return;
        Face(Home,Delta);Move(Home,60.f);return;
    }
    if(Target.IsValid() && (Target->IsDead() || FVector::DistSquared2D(Home,GetActorLocation())>FMath::Square(LeashRadius)
        || FVector::DistSquared2D(Home,Target->GetActorLocation())>FMath::Square(LeashRadius))) {ReturnHome();return;}
    if(BossState==EUmbraTrollState::TurningInPlace){TickTurn();return;}
    if(BossState==EUmbraTrollState::Kneeling)
    {if(Now>=StateEnds){PlayClip(KneelLoop,1.f,true);Enter(EUmbraTrollState::Exposed,ExposedDuration);}return;}
    if(BossState==EUmbraTrollState::Exposed)
    {if(Now>=StateEnds)Enter(EUmbraTrollState::GettingUp,PlayClip(KneelEnd));return;}
    if(BossState==EUmbraTrollState::GettingUp)
    {if(Now>=StateEnds){StopAttack();ProtectedUntil=Now+StanceProtection;Enter(EUmbraTrollState::Recovery,1.f);}return;}
    if(BossState==EUmbraTrollState::Attacking){TickAttack(Delta);return;}
    if(BossState==EUmbraTrollState::Alert || BossState==EUmbraTrollState::Recovery)
    {if(Now<StateEnds)return;if(BossState==EUmbraTrollState::Alert)StopAttack();Enter(EUmbraTrollState::Turning);}
    if(Now<NextDecision)return;
    if(!Target.IsValid())
    {
        float Best=DetectionRange;
        for(TActorIterator<AUmbraPlayerCharacter> It(GetWorld());It;++It)
        {
            const float D=FVector::Dist2D(GetActorLocation(),It->GetActorLocation());
            if(!It->IsDead() && D<Best && HasSight(*It)){Target=*It;Best=D;}
        }
        if(!Target.IsValid()){NextDecision=Now+.25;return;}
        SetCombatTarget(Target.Get());LastSight=Now;Face(Target->GetActorLocation(),Delta);
        Enter(EUmbraTrollState::Alert,PlayClip(AlertAnimation));return;
    }
    const bool bSight=HasSight(Target.Get());if(bSight)LastSight=Now;
    if(Now-LastSight>LoseSightTime){ReturnHome();return;}
    const FVector Goal=Target->GetActorLocation();
    const float Distance=FVector::Dist2D(GetActorLocation(),Goal);
    const float Angle=FMath::Abs(FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw,(Goal-GetActorLocation()).Rotation().Yaw));
    const int32 Choice=bSight ? ChooseAttack(Distance,Angle) : INDEX_NONE;
    if(Choice!=INDEX_NONE){BeginAttack(Choice);return;}
    if(BeginTurn(Goal))return;
    if(Distance>400.f || !bSight)
    {if(BossState!=EUmbraTrollState::Chasing)Enter(EUmbraTrollState::Chasing);Face(Goal,Delta);Move(Goal,320.f);}
    else if(BossState!=EUmbraTrollState::Turning)Enter(EUmbraTrollState::Turning);
}
