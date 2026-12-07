#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "AbilitySystemComponent.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Characters/UmbraEnemyRecoveryProfile.h"
#include "GameFramework/GameStateBase.h"
#include "Net/UnrealNetwork.h"
#include "Engine/World.h"
#include "AbilitySystem/UmbraAttributeSet.h"

bool UUmbraEnemyControlComponent::CanReceivePoiseReaction() const
{
    const auto* Enemy=Cast<AUmbraEnemyCharacter>(GetOwner());
    return bUsePoiseReactions && Enemy && Enemy->HasAuthority() && !Enemy->IsDead()
        && Enemy->GetAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute())<=0.f;
}
void UUmbraEnemyControlComponent::ReceivePoiseHit(FVector Origin)
{
    if (!CanReceivePoiseReaction() || GetWorld()->GetTimeSeconds()<NextPoiseReaction) return;
    const auto Previous=State;
    Knockback((GetOwner()->GetActorLocation()-Origin).GetSafeNormal2D()*FMath::Max(0.f,BrokenPoiseKnockbackSpeed));
    if (Previous!=State) NextPoiseReaction=GetWorld()->GetTimeSeconds()+FMath::Max(0.f,HitReactionCooldown);
}
void UUmbraEnemyControlComponent::ReceiveExplosionLaunch(FVector Velocity)
{
    if (!CanReceivePoiseReaction() || Velocity.ContainsNaN() || Velocity.Z<=0.f) return;
    const auto* Enemy=Cast<AUmbraEnemyCharacter>(GetOwner());
    const auto* ASC=Enemy->GetAbilitySystemComponent();
    if (ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_SuperArmor)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen)) return;
    // A settled hit may already have started light recoil. Upgrade only that phase,
    // without allowing overlapping chain explosions to restart knockdown recovery.
    if (State==EUmbraEnemyControlState::Knockback) ClearControl();
    const auto Revision=ControlFrame.Revision;
    Launch(Velocity);
    if (Revision!=ControlFrame.Revision)
        NextPoiseReaction=GetWorld()->GetTimeSeconds()+FMath::Max(0.f,HitReactionCooldown);
}
bool UUmbraEnemyControlComponent::OwnsControlChain(const AActor* Source,const FGuid& CastId) const
{
    return CastId.IsValid() && CastId==ControlCastId && Source && Source==ControlSource.Get()
        && (State==EUmbraEnemyControlState::FallingDown || State==EUmbraEnemyControlState::Downed);
}
bool UUmbraEnemyControlComponent::ApplyHitReaction(const FUmbraHitReactionConfig& Config,AActor* Source,FVector Origin,FVector Facing,const FGuid& CastId)
{
    auto* Enemy=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!bUsePoiseReactions || !Enemy || !Enemy->HasAuthority() || Enemy->IsDead() || Config.Control==EUmbraHitControl::None) return false;
    const bool bChain=Config.Control==EUmbraHitControl::Launch && Config.bContinueOwnKnockdown && OwnsControlChain(Source,CastId);
    if (Config.bRequireEmptyPoise && !CanReceivePoiseReaction() && !bChain) return false;
    if (!bChain && GetWorld()->GetTimeSeconds()<NextPoiseReaction) return false;
    if (!FMath::IsFinite(Config.HorizontalSpeed) || !FMath::IsFinite(Config.VerticalSpeed) || !FMath::IsFinite(Config.DownedHold)) return false;
    FVector Direction=(Enemy->GetActorLocation()-Origin).GetSafeNormal2D();
    if (Config.Direction==EUmbraReactionDirection::AwayFromSource && Source) Direction=(Enemy->GetActorLocation()-Source->GetActorLocation()).GetSafeNormal2D();
    if (Config.Direction==EUmbraReactionDirection::AlongFacing) Direction=Facing.GetSafeNormal2D();
    if (Direction.IsNearlyZero()) Direction=Source ? Source->GetActorForwardVector().GetSafeNormal2D() : -Enemy->GetActorForwardVector();
    const auto Previous=ControlFrame.Revision;
    switch(Config.Control)
    {
    case EUmbraHitControl::DefaultKnockback: Knockback(Direction*FMath::Max(0.f,BrokenPoiseKnockbackSpeed)); break;
    case EUmbraHitControl::Knockback: Knockback(Direction*FMath::Max(0.f,Config.HorizontalSpeed)); break;
    case EUmbraHitControl::Knockdown: Knockdown(Config.DownedHold); break;
    case EUmbraHitControl::Launch: Launch(Direction*FMath::Max(0.f,Config.HorizontalSpeed)+FVector(0,0,FMath::Max(0.f,Config.VerticalSpeed)),bChain); break;
    default: return false;
    }
    if (Previous==ControlFrame.Revision) return false;
    NextPoiseReaction=GetWorld()->GetTimeSeconds()+FMath::Max(0.f,HitReactionCooldown);
    if (Config.Control==EUmbraHitControl::Knockdown) { ControlCastId=CastId;ControlSource=Source; }
    else { ControlCastId.Invalidate();ControlSource.Reset(); }
    return true;
}

UUmbraEnemyControlComponent::UUmbraEnemyControlComponent()
{ PrimaryComponentTick.bCanEverTick=true; SetIsReplicatedByDefault(true); }
void UUmbraEnemyControlComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{ Super::GetLifetimeReplicatedProps(OutLifetimeProps); DOREPLIFETIME(UUmbraEnemyControlComponent,ControlFrame); }
float UUmbraEnemyControlComponent::ServerTime() const
{
    const auto* GS=GetWorld()->GetGameState();
    return GS ? GS->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
}
bool UUmbraEnemyControlComponent::HasRecovery() const
{
    const auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!RecoveryProfile || !C || !C->GetMesh()->GetSkeletalMeshAsset()) return false;
    const auto* Skeleton=C->GetMesh()->GetSkeletalMeshAsset()->GetSkeleton();
    for (auto* Clip : {RecoveryProfile->Knockback.Get(), RecoveryProfile->Knockdown.Get(), RecoveryProfile->Airborne.Get(),
                      RecoveryProfile->Landing.Get(), RecoveryProfile->Downed.Get(), RecoveryProfile->GetUp.Get()})
        if (!Clip || Clip->GetSkeleton()!=Skeleton || Clip->IsValidAdditive() || Clip->GetPlayLength()<=0.f) return false;
    return true;
}
float UUmbraEnemyControlComponent::ClipDuration(UAnimSequence* Clip) const
{ return Clip ? FMath::Max(.05f,Clip->GetPlayLength()) : .1f; }
void UUmbraEnemyControlComponent::SetPhase(EUmbraEnemyControlState NewState,float Duration)
{
    ControlFrame.State=NewState; ControlFrame.StartedAt=ServerTime(); ControlFrame.Duration=FMath::Max(0.f,Duration); ++ControlFrame.Revision;
    OnRep_State(); GetOwner()->ForceNetUpdate();
}
bool UUmbraEnemyControlComponent::BeginControl(EUmbraEnemyControlState NewState,float Duration)
{
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!C || !C->HasAuthority() || C->IsDead()) return false;
    auto* ASC=C->GetAbilitySystemComponent();
    if (ASC->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute()) > 0.f) return false;
    if (ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_SuperArmor) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen)) return false;
    ASC->CancelAllAbilities();
    if (auto* Controller=C->GetController()) Controller->StopMovement();
    C->GetCharacterMovement()->StopMovementImmediately();
    if (!bOwnsStun)
    {
        ASC->AddLooseGameplayTag(UmbraGameplayTags::State_Stunned,1,EGameplayTagReplicationState::TagOnly); bOwnsStun=true;
    }
    SetPhase(NewState,Duration); return true;
}
bool UUmbraEnemyControlComponent::Pull(AActor* Source,FVector Center,float Duration,float Speed,float StopRadius,float Acceleration,bool bMatchRemainingTime)
{
    if (State!=EUmbraEnemyControlState::None && State!=EUmbraEnemyControlState::Pulled) return false;
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!C || !C->GetCharacterMovement()->IsMovingOnGround() || !BeginControl(EUmbraEnemyControlState::Pulled,Duration)) return false;
    bPullMatchRemainingTime=bMatchRemainingTime;
    PullSource=Source; PullCenter=Center; PullSpeed=Speed; PullStopRadius=StopRadius;
    PullAcceleration=Acceleration; PullVelocity=0; PullVisualVelocity=FVector::ZeroVector; PullStartDistance=FMath::Max(1.f,FVector::Dist2D(Center,C->GetActorLocation())); return true;
}
void UUmbraEnemyControlComponent::Stagger(float Duration)
{
    if (HasRecovery() && State!=EUmbraEnemyControlState::None && State!=EUmbraEnemyControlState::Pulled) return;
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!C || C->GetCharacterMovement()->IsFalling()) return;
    if (BeginControl(EUmbraEnemyControlState::Staggered,Duration))
        Cast<AUmbraEnemyCharacter>(GetOwner())->GetCharacterMovement()->DisableMovement();
}
void UUmbraEnemyControlComponent::Stun(float Duration)
{
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!C || !FMath::IsFinite(Duration) || Duration<=0.f) return;
    // Do not abandon airborne/downed recovery or restore walking in mid-air.
    if (C->GetCharacterMovement()->IsFalling() || ShouldPreserveDeathPose()) return;
    if (BeginControl(EUmbraEnemyControlState::Stunned,Duration)) C->GetCharacterMovement()->DisableMovement();
}
void UUmbraEnemyControlComponent::Launch(FVector Velocity,bool bInterruptGroundRecovery)
{
    if (Velocity.ContainsNaN()) return;
    if (HasRecovery())
    {
        const bool bGroundRecovery=State==EUmbraEnemyControlState::FallingDown || State==EUmbraEnemyControlState::Downed || State==EUmbraEnemyControlState::Landing;
        if (State!=EUmbraEnemyControlState::None && State!=EUmbraEnemyControlState::Pulled && State!=EUmbraEnemyControlState::Staggered
            && !(bInterruptGroundRecovery && bGroundRecovery)) return;
        Velocity=Velocity.GetClampedToMaxSize(FMath::Max(0.f,RecoveryProfile->MaxLaunchSpeed));
        if (Velocity.Z<=0.f) { Knockback(Velocity); return; }
    }
    if (!BeginControl(EUmbraEnemyControlState::Airborne,4.f)) return;
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    C->GetCharacterMovement()->SetMovementMode(MOVE_Falling); C->LaunchCharacter(Velocity,true,true);
    bWasFalling=false; FloorHold=HasRecovery() ? FMath::Clamp(RecoveryProfile->DownedDuration,0.f,5.f) : 0.f;
}
void UUmbraEnemyControlComponent::Knockdown(float HoldDuration)
{
    if (!HasRecovery()) { Stagger(HoldDuration>0.f ? HoldDuration : .8f); return; }
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!FMath::IsFinite(HoldDuration) || !C || C->GetCharacterMovement()->IsFalling()
        || (State!=EUmbraEnemyControlState::None && State!=EUmbraEnemyControlState::Pulled && State!=EUmbraEnemyControlState::Staggered)) return;
    if (!BeginControl(EUmbraEnemyControlState::FallingDown,ClipDuration(RecoveryProfile->Knockdown))) return;
    FloorHold=FMath::Clamp(HoldDuration<0.f ? RecoveryProfile->DownedDuration : HoldDuration,0.f,5.f);
    C->GetCharacterMovement()->DisableMovement();
}
void UUmbraEnemyControlComponent::Knockback(FVector Velocity)
{
    if (!HasRecovery() || Velocity.ContainsNaN() || State!=EUmbraEnemyControlState::None) return;
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!C) return;
    const auto* Move=C->GetCharacterMovement();
    const bool bAttackLocked=Move->MovementMode==MOVE_None && C->GetAbilitySystemComponent()->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking);
    if (!Move->IsMovingOnGround() && !bAttackLocked) return;
    // Select by force relative to the current facing; never spin the victim to face a hit.
    const FVector Local=C->GetActorQuat().UnrotateVector(Velocity.GetSafeNormal2D());
    const auto PreviousDirection=ControlFrame.HitDirection;
    ControlFrame.HitDirection=FMath::Abs(Local.X)>=FMath::Abs(Local.Y)
        ? (Local.X>0.f ? EUmbraEnemyHitDirection::Back : EUmbraEnemyHitDirection::Front)
        : (Local.Y>0.f ? EUmbraEnemyHitDirection::Left : EUmbraEnemyHitDirection::Right);
    const float Duration=RecoveryProfile->KnockbackDuration>0.f ? RecoveryProfile->KnockbackDuration : ClipDuration(GetKnockbackAnimation());
    if (!BeginControl(EUmbraEnemyControlState::Knockback,FMath::Clamp(Duration,.1f,3.f)))
    { ControlFrame.HitDirection=PreviousDirection; return; }
    Velocity.Z=0.f; KnockbackVelocity=Velocity.GetClampedToMaxSize(FMath::Max(0.f,RecoveryProfile->MaxKnockbackSpeed));
    C->GetCharacterMovement()->DisableMovement();
}
void UUmbraEnemyControlComponent::ClearForFreeze()
{
    // Recovery keeps its phase and pose during freeze; thaw resumes rather than snapping upright.
    if (!HasRecovery()) ClearControl();
}
bool UUmbraEnemyControlComponent::ShouldPreserveDeathPose() const
{
    return HasRecovery() && (State==EUmbraEnemyControlState::FallingDown || State==EUmbraEnemyControlState::Landing
        || State==EUmbraEnemyControlState::Downed || State==EUmbraEnemyControlState::GettingUp);
}
void UUmbraEnemyControlComponent::CancelPull(AActor* Source)
{ if (GetOwner()->HasAuthority() && State==EUmbraEnemyControlState::Pulled && PullSource==Source) ClearControl(); }
void UUmbraEnemyControlComponent::ClearControl()
{
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (C && bOwnsStun)
    {
        C->GetAbilitySystemComponent()->RemoveLooseGameplayTag(UmbraGameplayTags::State_Stunned,1,EGameplayTagReplicationState::TagOnly);
        bOwnsStun=false;
        if (!C->IsDead() && C->GetCharacterMovement()->MovementMode==MOVE_None) C->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    }
    bWasFalling=false; bRecoveryFrozen=false; KnockbackVelocity=FVector::ZeroVector;
    ControlCastId.Invalidate();ControlSource.Reset();
    PullVisualVelocity=FVector::ZeroVector;
    PullSource.Reset(); SetPhase(EUmbraEnemyControlState::None,0.f);
    if (C) C->ForceNetUpdate();
}
void UUmbraEnemyControlComponent::OnRep_State()
{
    State=ControlFrame.State;
    UpdatePullIndicator(0.f);
    PoseAge=FMath::Max(0.f,ServerTime()-ControlFrame.StartedAt);
    Remaining=FMath::Max(0.f,ControlFrame.Duration-PoseAge);
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!C || !C->GetMesh()) return;
    auto* Anim=C->GetMesh()->GetAnimInstance();
    if (!Anim) return;
    if (StaggerMontage) Anim->Montage_Stop(.08f,StaggerMontage);
    StaggerMontage=nullptr;
    if (State!=EUmbraEnemyControlState::Staggered || C->IsDead() || !StaggerAnimation) return;
    // Paragon hit reactions are additive: the ABP slot applies the authored delta to locomotion.
    StaggerMontage=Anim->PlaySlotAnimationAsDynamicMontage(StaggerAnimation,TEXT("DefaultSlot"),.05f,.1f,1.f,1);
}
UAnimSequence* UUmbraEnemyControlComponent::GetKnockbackAnimation() const
{
    if (!RecoveryProfile) return nullptr;
    UAnimSequence* Clip=nullptr;
    switch(ControlFrame.HitDirection)
    {
    case EUmbraEnemyHitDirection::Back: Clip=RecoveryProfile->KnockbackFromBack; break;
    case EUmbraEnemyHitDirection::Left: Clip=RecoveryProfile->KnockbackFromLeft; break;
    case EUmbraEnemyHitDirection::Right: Clip=RecoveryProfile->KnockbackFromRight; break;
    default: break;
    }
    // Partial profiles remain usable, but incompatible optional clips must never enter the graph.
    return Clip && Clip->GetSkeleton()==RecoveryProfile->Knockback->GetSkeleton() && !Clip->IsValidAdditive()
        && Clip->GetPlayLength()>0.f ? Clip : RecoveryProfile->Knockback.Get();
}
UAnimSequence* UUmbraEnemyControlComponent::GetControlAnimation() const
{
    if (State==EUmbraEnemyControlState::Stunned)
    {
        const auto* C=Cast<AUmbraEnemyCharacter>(GetOwner());
        return C && C->GetMesh()->GetSkeletalMeshAsset() && StunAnimation
            && StunAnimation->GetSkeleton()==C->GetMesh()->GetSkeletalMeshAsset()->GetSkeleton()
            && !StunAnimation->IsValidAdditive() ? StunAnimation.Get() : nullptr;
    }
    if (!HasRecovery()) return nullptr;
    switch (State)
    {
    case EUmbraEnemyControlState::Pulled:
        return RecoveryProfile->Pull && RecoveryProfile->Pull->GetSkeleton()==RecoveryProfile->Knockback->GetSkeleton()
            && !RecoveryProfile->Pull->IsValidAdditive() ? RecoveryProfile->Pull.Get() : nullptr;
    case EUmbraEnemyControlState::Knockback: return GetKnockbackAnimation();
    case EUmbraEnemyControlState::FallingDown: return RecoveryProfile->Knockdown;
    case EUmbraEnemyControlState::Airborne: return RecoveryProfile->Airborne;
    case EUmbraEnemyControlState::Landing: return RecoveryProfile->Landing;
    case EUmbraEnemyControlState::Downed: return RecoveryProfile->Downed;
    case EUmbraEnemyControlState::GettingUp: return RecoveryProfile->GetUp;
    default: return nullptr;
    }
}
float UUmbraEnemyControlComponent::GetControlAnimationTime() const
{
    auto* Clip=GetControlAnimation();
    if (!Clip) return 0.f;
    if (State==EUmbraEnemyControlState::Stunned) return FMath::Fmod(PoseAge,FMath::Max(.001f,Clip->GetPlayLength()));
    if (State==EUmbraEnemyControlState::Pulled) return FMath::Clamp(PoseAge,0.f,FMath::Min(RecoveryProfile->PullHoldTime,Clip->GetPlayLength()));
    const float Age=State==EUmbraEnemyControlState::Knockback && ControlFrame.Duration>0.f
        ? PoseAge*Clip->GetPlayLength()/ControlFrame.Duration : PoseAge;
    return FMath::Clamp(Age,0.f,Clip->GetPlayLength());
}
void UUmbraEnemyControlComponent::UpdatePose(float Delta)
{
    PoseAge+=Delta;
}
void UUmbraEnemyControlComponent::TickComponent(float Delta,ELevelTick Tick,FActorComponentTickFunction* Function)
{
    Super::TickComponent(Delta,Tick,Function);
    UpdatePullIndicator(Delta);
    if (State==EUmbraEnemyControlState::None) return;
    auto* C=Cast<AUmbraEnemyCharacter>(GetOwner()); if (!C) return;
    if (C->IsDead()) { if (C->HasAuthority()) ClearControl(); return; }
    if (HasRecovery())
    {
        if (C->GetAbilitySystemComponent()->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen))
        { bRecoveryFrozen=true; return; }
        if (bRecoveryFrozen)
        {
            bRecoveryFrozen=false;
            if (C->HasAuthority()) { ControlFrame.StartedAt=ServerTime()-PoseAge; ++ControlFrame.Revision; C->ForceNetUpdate(); }
        }
    }
    UpdatePose(Delta);
    if (!C->HasAuthority()) return;
    Remaining-=Delta;
    if (State==EUmbraEnemyControlState::Pulled)
    {
        if (!PullSource.IsValid()) { ClearControl(); return; }
        auto* Move=C->GetCharacterMovement(); Move->StopMovementImmediately();
        const FVector Toward=(PullCenter-C->GetActorLocation()).GetSafeNormal2D();
        const float Distance=FVector::Dist2D(PullCenter,C->GetActorLocation());
        // Per-target timing preserves the deadline without forcing distant targets to sprint.
        const float Speed=bPullMatchRemainingTime ? FMath::Min(PullSpeed,
            FMath::Max(0.f,Distance-PullStopRadius)/FMath::Max(.15f,Remaining)) : PullSpeed;
        // Bounded gravitational acceleration: ease into the pull, strengthen toward the center, never overshoot.
        const float Strength=1.f+FMath::Clamp(1.f-Distance/PullStartDistance,0.f,1.f);
        const float PreviousVelocity=PullVelocity;
        PullVelocity=FMath::Min(Speed,PullVelocity+PullAcceleration*Strength*Delta);
        if (bSmoothPull)
        {
            // Brake for both the stop circle and the end of this cast. Movement
            // remains authoritative/swept; animation observes achieved displacement.
            const float Brake=FMath::Max(1.f,PullAcceleration*2.f);
            PullVelocity=FMath::Min(PullVelocity,FMath::Sqrt(2.f*Brake*FMath::Max(0.f,Distance-PullStopRadius)));
            PullVelocity=FMath::Min(PullVelocity,Brake*FMath::Max(0.f,Remaining));
        }
        const FVector Step=Toward*FMath::Min((PreviousVelocity+PullVelocity)*.5f*Delta,FMath::Max(0.f,Distance-PullStopRadius));
        const FVector Feet=C->GetActorLocation()+Step-FVector(0,0,C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
        FCollisionQueryParams Q(SCENE_QUERY_STAT(EnemyPullFloor),false,C); Q.AddIgnoredActor(PullSource.Get());
        FHitResult Floor;
        const FVector Before=C->GetActorLocation();
        if (GetWorld()->LineTraceSingleByChannel(Floor,Feet+FVector(0,0,50),Feet-FVector(0,0,60),ECC_WorldStatic,Q) && Move->IsWalkable(Floor))
            C->AddActorWorldOffset(Step,true);
        PullVisualVelocity=Delta>SMALL_NUMBER ? (C->GetActorLocation()-Before)/Delta : FVector::ZeroVector;
        UpdatePullIndicator(0.f);
    }
    if (HasRecovery())
    {
        auto* Move=C->GetCharacterMovement();
        if (State==EUmbraEnemyControlState::Airborne)
        {
            bWasFalling |= Move->IsFalling();
            if (bWasFalling && PoseAge>.1f && Move->IsMovingOnGround())
            { Move->StopMovementImmediately(); Move->DisableMovement(); SetPhase(EUmbraEnemyControlState::Landing,ClipDuration(RecoveryProfile->Landing)); }
            // A timer must never restore walking in mid-air.
            return;
        }
        if (State==EUmbraEnemyControlState::Knockback)
        {
            const float TravelTime=RecoveryProfile->KnockbackTravelDuration>0.f
                ? FMath::Min(RecoveryProfile->KnockbackTravelDuration,ControlFrame.Duration) : ControlFrame.Duration;
            // Integrate the impulse exactly across this tick (including the last partial frame).
            // Settling animation continues after translation stops, avoiding a full-body ice slide.
            const auto Travel=[TravelTime](float Age)
            { const float T=FMath::Clamp(Age,0.f,TravelTime); return T-T*T/(2.f*TravelTime); };
            const FVector Step=KnockbackVelocity*(Travel(PoseAge)-Travel(PoseAge-Delta));
            const FVector Feet=C->GetActorLocation()+Step-FVector(0,0,C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
            FCollisionQueryParams Q(SCENE_QUERY_STAT(EnemyKnockbackFloor),false,C); FHitResult Floor;
            if (GetWorld()->LineTraceSingleByChannel(Floor,Feet+FVector(0,0,30),Feet-FVector(0,0,50),ECC_WorldStatic,Q) && Move->IsWalkable(Floor))
                C->AddActorWorldOffset(Step,true);
        }
        if (Remaining<=0.f)
        {
            if (State==EUmbraEnemyControlState::FallingDown || State==EUmbraEnemyControlState::Landing)
            { SetPhase(EUmbraEnemyControlState::Downed,FloorHold); return; }
            if (State==EUmbraEnemyControlState::Downed)
            { SetPhase(EUmbraEnemyControlState::GettingUp,ClipDuration(RecoveryProfile->GetUp)); return; }
        }
    }
    else if (State==EUmbraEnemyControlState::Airborne && PoseAge>.1f && C->GetCharacterMovement()->IsMovingOnGround()) { ClearControl(); return; }
    if (Remaining>0) return;
    ClearControl();
}
void UUmbraEnemyControlComponent::EndPlay(EEndPlayReason::Type Reason)
{ if (GetOwner()->HasAuthority()) ClearControl(); DestroyPullIndicator(); Super::EndPlay(Reason); }


