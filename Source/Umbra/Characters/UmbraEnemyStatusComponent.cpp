#include "Characters/UmbraEnemyStatusComponent.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraElementalVisual.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "AbilitySystem/UmbraElementalStatusEffects.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamageNotification.h"
#include "AbilitySystemComponent.h"
#include "Items/UmbraWeaponProfile.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraComponent.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Skills/UmbraPeriodicEnchantmentComponent.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "Audio/UmbraAudioSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "Umbra.h"

namespace
{
    TArray<FGameplayTag> StatusTags()
    {
        return {UmbraGameplayTags::State_Frozen, UmbraGameplayTags::State_Burning, UmbraGameplayTags::State_Poisoned};
    }
}

UUmbraEnemyStatusComponent::UUmbraEnemyStatusComponent()
{
    SetIsReplicatedByDefault(true);
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.bStartWithTickEnabled = false;
}

void UUmbraEnemyStatusComponent::Initialize(UAbilitySystemComponent* InASC)
{
    if (ASC.IsValid()) return;
    ASC = InASC;
    if (!ASC.IsValid()) return;
    Effects.SetNum(3);
    for (const auto Tag : StatusTags())
        TagHandles.Add(ASC->RegisterGameplayTagEvent(Tag, EGameplayTagEventType::NewOrRemoved)
            .AddUObject(this, &ThisClass::OnStatusChanged));
    RefreshPresentation();
}

void UUmbraEnemyStatusComponent::ReceiveSettledHit(const FGameplayEffectSpec& Spec, bool bPoisonedBeforeHit, float HealthDamage,
    bool bFrozenBeforeHit, bool bBurningBeforeHit)
{
    if (!GetOwner()->HasAuthority() || !ASC.IsValid()
        || ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f
        || ASC->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute()) > 0.f
        || Spec.GetSetByCallerMagnitude(TEXT("Umbra.Status.Direct"), false, 0.f) != 1.f) return;
    const auto* Source = Spec.GetContext().GetOriginalInstigatorAbilitySystemComponent();
    const auto* Pawn = Source ? Cast<APawn>(Source->GetAvatarActor()) : nullptr;
    const bool bPlayerSource = Source && ((Pawn && Pawn->IsPlayerControlled()) || Cast<APlayerState>(Source->GetOwnerActor()));
    const auto HasElement = [&](EUmbraWeaponDamageType Element)
    {
        const float Allowed=Spec.GetSetByCallerMagnitude(TEXT("Umbra.Status.AllowedElement"),false,0.f);
        if (Allowed!=0.f && Allowed!=float(Element)+1.f) return false;
        const float Amount = Spec.GetSetByCallerMagnitude(UmbraDamageNumbers::ResultKey(int32(Element)), false, 0.f);
        return (FMath::IsFinite(Amount) && Amount > 0.f)
            || Spec.GetSetByCallerMagnitude(TEXT("Umbra.Status.PeriodicElement"), false, 0.f) == float(Element) + 1.f;
    };
    const bool bThaw = bFrozenBeforeHit && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen) && HasElement(EUmbraWeaponDamageType::Fire);
    const bool bExtinguish = bBurningBeforeHit && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning) && HasElement(EUmbraWeaponDamageType::Cold);
    if (bPlayerSource && (bThaw || bExtinguish))
    {
        // Damage has already executed with the pre-hit vulnerability. Consume before
        // control, and suppress ALL new statuses from this thermal-removal hit.
        ++ThermalRemovalCount;
        if (bThaw) ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(UmbraGameplayTags::State_Frozen));
        if (bExtinguish)
        {
            ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(UmbraGameplayTags::State_Burning));
            if (auto* Periodic = GetOwner()->FindComponentByClass<UUmbraPeriodicEnchantmentComponent>()) Periodic->CancelElement(EUmbraWeaponDamageType::Fire);
        }
        if (auto* Control = GetOwner()->FindComponentByClass<UUmbraEnemyControlComponent>()) Control->Stun(ThermalStunDuration);
        return;
    }
    if (TryPoisonFireReaction(Spec, bPoisonedBeforeHit && HasElement(EUmbraWeaponDamageType::Fire),
        bBurningBeforeHit && HasElement(EUmbraWeaponDamageType::Poison), HealthDamage)) return;
    // The explosion may kill the center. Never attach statuses to its corpse.
    if (ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f) return;
    const EUmbraWeaponDamageType Elements[] = {EUmbraWeaponDamageType::Cold, EUmbraWeaponDamageType::Fire, EUmbraWeaponDamageType::Poison};
    const float Durations[] = {FrozenDuration, BurningDuration, PoisonedDuration};
    const UGameplayEffect* Definitions[] = {GetDefault<UUmbraFrozenEffect>(), GetDefault<UUmbraBurningEffect>(), GetDefault<UUmbraPoisonedEffect>()};
    const auto Tags = StatusTags();
    for (int32 I = 0; I < 3; ++I)
    {
        if (!HasElement(Elements[I])) continue;
        const float Result = Spec.GetSetByCallerMagnitude(UmbraDamageNumbers::ResultKey(int32(Elements[I])), false, 0.f);
        const bool bPeriodic = Spec.GetSetByCallerMagnitude(TEXT("Umbra.Status.PeriodicElement"), false, 0.f) == float(Elements[I]) + 1.f;
        if ((!FMath::IsFinite(Result) || Result <= 0.f) && !bPeriodic) continue;
        if (!FMath::IsFinite(Durations[I]) || Durations[I] <= 0.f) continue;
        FGameplayEffectSpec Status(Definitions[I], Spec.GetContext(), 1.f);
        const float PeriodicDuration = Spec.GetSetByCallerMagnitude(TEXT("Umbra.Status.PeriodicDuration"), false, 0.f);
        Status.SetDuration(bPeriodic && FMath::IsFinite(PeriodicDuration) && PeriodicDuration > 0.f ? PeriodicDuration : Durations[I], true);
        Status.DynamicGrantedTags.AddTag(Tags[I]);
        // The freeze GE owns this contribution, preserving unrelated vulnerability
        // sources on expiry. Damage execution reads it before settled-hit removal.
        if (I == 0) Status.DynamicGrantedTags.AddTag(UmbraGameplayTags::State_Vulnerable);
        ASC->ApplyGameplayEffectSpecToSelf(Status);
    }
}

void UUmbraEnemyStatusComponent::ClearStatuses()
{
    if (GetOwner()->HasAuthority() && ASC.IsValid())
        for (const auto Tag : StatusTags()) ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(Tag));
    RefreshPresentation();
}

void UUmbraEnemyStatusComponent::OnStatusChanged(FGameplayTag Tag, int32 Count)
{
    if (Count == 0 && GetOwner()->HasAuthority())
        if (auto* Periodic = GetOwner()->FindComponentByClass<UUmbraPeriodicEnchantmentComponent>())
        {
            if (Tag == UmbraGameplayTags::State_Burning) Periodic->CancelStatusElement(EUmbraWeaponDamageType::Fire);
            if (Tag == UmbraGameplayTags::State_Poisoned) Periodic->CancelStatusElement(EUmbraWeaponDamageType::Poison);
        }
    RefreshPresentation();
}

void UUmbraEnemyStatusComponent::ClearBurningPresentation()
{
    for (const auto& Part : BurningParts) if (IsValid(Part)) Part->DestroyComponent();
    BurningParts.Reset();
    bBurningPresentationStarted = false;
}

void UUmbraEnemyStatusComponent::RefreshPresentation()
{
    auto* Enemy = Cast<AUmbraEnemyCharacter>(GetOwner());
    if (!Enemy || !ASC.IsValid()) return;
    const bool bAlive = !Enemy->IsDead() && ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) > 0.f;
    const bool bNowFrozen = bAlive && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen);
    if (bNowFrozen != bFrozen)
    {
        bFrozen = bNowFrozen;
        auto* Move = Enemy->GetCharacterMovement();
        if (bFrozen)
        {
            if (Enemy->HasAuthority())
            {
                // End existing movement owners before capturing the mode to restore on thaw.
                ASC->CancelAllAbilities();
                if (Enemy->CrowdControl) Enemy->CrowdControl->ClearForFreeze();
                if (auto* Controller = Enemy->GetController()) Controller->StopMovement();
                PreviousMovementMode = Move->MovementMode;
                PreviousCustomMode = Move->CustomMovementMode;
                Move->StopMovementImmediately();
                Move->DisableMovement();
            }
            bWasAnimationPaused = Enemy->GetMesh()->bPauseAnims;
            Enemy->GetMesh()->bPauseAnims = true;
        }
        else
        {
            Enemy->GetMesh()->bPauseAnims = bWasAnimationPaused;
            if (Enemy->HasAuthority() && bAlive && Move->MovementMode == MOVE_None)
                Move->SetMovementMode(EMovementMode(PreviousMovementMode), PreviousCustomMode);
        }
    }
    if (GetNetMode() != NM_DedicatedServer)
    {
        if (bNowFrozen && FrozenPresentationClass)
        {
            if (!IsValid(FrozenPresentation))
            {
                FActorSpawnParameters Spawn; Spawn.Owner = Enemy;
                Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
                FrozenPresentation = GetWorld()->SpawnActor<AUmbraElementalVisual>(FrozenPresentationClass, Enemy->GetActorTransform(), Spawn);
            }
            if (IsValid(FrozenPresentation)) FrozenPresentation->BeginFreeze(Enemy);
        }
        else if (IsValid(FrozenPresentation)) FrozenPresentation->EndFreeze(!bAlive);
    }
    if (Effects.Num() != 3) return;
    const bool bBurningNow = bAlive && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Burning);
    if (!bBurningNow) ClearBurningPresentation();
    else if (!BurningAttachments.IsEmpty() && !bBurningPresentationStarted && GetNetMode() != NM_DedicatedServer)
    {
        // Tag refreshes and changes to other statuses reuse this complete set.
        bBurningPresentationStarted = true;
        auto* Mesh = Enemy->GetMesh();
        FVector CameraLocation = Enemy->GetActorLocation() + Enemy->GetActorForwardVector();
        FRotator CameraRotation;
        if (auto* PC = GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(CameraLocation, CameraRotation);
        for (const auto& Attachment : BurningAttachments)
        {
            if (!Attachment.System || !Mesh->DoesSocketExist(Attachment.Bone)) continue;
            auto* Part = UNiagaraFunctionLibrary::SpawnSystemAttached(Attachment.System, Mesh, Attachment.Bone,
                FVector::ZeroVector, FRotator::ZeroRotator, EAttachLocation::KeepRelativeOffset, false);
            if (!Part) continue;
            Part->SetAbsolute(false, true, false);
            Part->SetWorldRotation(FRotator::ZeroRotator);
            Part->SetRelativeScale3D(Attachment.Scale);
            const FVector Position = Mesh->GetSocketLocation(Attachment.Bone);
            const FVector Outward = (CameraLocation - Position).GetSafeNormal2D();
            Part->SetWorldLocation(Position + Outward * Attachment.SurfaceOffset + FVector(0, 0, Attachment.HeightOffset));
            BurningParts.Add(Part);
        }
    }
    const auto Tags = StatusTags();
    UNiagaraSystem* Templates[] = {FrozenEffect, BurningEffect, PoisonedEffect};
    const bool bBakedPoison = PoisonedBakedMesh && PoisonedBakedMaterial;
    RefreshBakedPoison(bAlive && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Poisoned) && bBakedPoison);
    for (int32 I = 0; I < 3; ++I)
    {
        const bool bActive = bAlive && ASC->HasMatchingGameplayTag(Tags[I]) && (I != 1 || BurningAttachments.IsEmpty()) && (I != 2 || !bBakedPoison);
        if (!bActive && Effects[I])
        {
            Effects[I]->DestroyComponent();
            Effects[I] = nullptr;
            if (I == 2 && !PoisonedBakedVisual) SetComponentTickEnabled(false);
        }
        else if (bActive && !Effects[I] && Templates[I] && GetNetMode() != NM_DedicatedServer)
        {
            const bool bConfiguredPoison = I == 2 && !PoisonedEffectParameters.IsEmpty();
            Effects[I] = UNiagaraFunctionLibrary::SpawnSystemAttached(Templates[I], Enemy->GetRootComponent(), NAME_None,
                bConfiguredPoison ? FVector::ZeroVector : EffectOffset, FRotator::ZeroRotator, EAttachLocation::KeepRelativeOffset, false, false);
            if (Effects[I])
            {
                Effects[I]->SetRelativeScale3D(bConfiguredPoison ? FVector::OneVector : EffectScale);
                if (bConfiguredPoison)
                {
                    for (const auto& Parameter : PoisonedEffectParameters) Effects[I]->SetVariableFloat(Parameter.Key, Parameter.Value);
                    PoisonedPresentationAge = 0.f;
                    if (PoisonedFadeIn > 0.f && PoisonedEffectParameters.Contains(TEXT("User._AllAlpha")))
                    {
                        Effects[I]->SetVariableFloat(TEXT("User._AllAlpha"), 0.f);
                        SetComponentTickEnabled(true);
                    }
                }
                Effects[I]->Activate(true);
            }
        }
    }
}

void UUmbraEnemyStatusComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    if (PoisonedBakedVisual) { TickBakedPoison(DeltaTime); return; }
    if (Effects.Num() != 3 || !IsValid(Effects[2])) { SetComponentTickEnabled(false); return; }
    PoisonedPresentationAge += DeltaTime;
    const float T = PoisonedFadeIn > 0.f ? FMath::Clamp(PoisonedPresentationAge / PoisonedFadeIn, 0.f, 1.f) : 1.f;
    Effects[2]->SetVariableFloat(TEXT("User._AllAlpha"), PoisonedEffectParameters.FindRef(TEXT("User._AllAlpha")) * T * T * (3.f - 2.f * T));
    if (T >= 1.f) SetComponentTickEnabled(false);
}

void UUmbraEnemyStatusComponent::EndPlay(const EEndPlayReason::Type Reason)
{
    RefreshBakedPoison(false);
    ClearBurningPresentation();
    if (IsValid(FrozenPresentation)) FrozenPresentation->Destroy();
    FrozenPresentation = nullptr;
    const auto Tags = StatusTags();
    if (ASC.IsValid())
        for (int32 I = 0; I < TagHandles.Num(); ++I)
            ASC->RegisterGameplayTagEvent(Tags[I], EGameplayTagEventType::NewOrRemoved).Remove(TagHandles[I]);
    for (const auto& Effect : Effects) if (IsValid(Effect)) Effect->DestroyComponent();
    Effects.Reset();
    ASC.Reset();
    Super::EndPlay(Reason);
}

// This is called only after authoritative health/tolerance settlement. Lock before GAS
// removal delegates: reentrant hits cannot spend the same poison twice, even at interval 0.
bool UUmbraEnemyStatusComponent::TryPoisonFireReaction(const FGameplayEffectSpec& Spec, bool bFireOnPoison, bool bPoisonOnFire, float HealthDamage)
{
    const float Fire = Spec.GetSetByCallerMagnitude(UmbraDamageNumbers::ResultKey(int32(EUmbraWeaponDamageType::Fire)), false, 0.f);
    const float Poison = Spec.GetSetByCallerMagnitude(UmbraDamageNumbers::ResultKey(int32(EUmbraWeaponDamageType::Poison)), false, 0.f);
    const float PeriodicElement = Spec.GetSetByCallerMagnitude(TEXT("Umbra.Status.PeriodicElement"), false, 0.f);
    const bool bFireDelivery = (FMath::IsFinite(Fire) && Fire > 0.f) || PeriodicElement == float(EUmbraWeaponDamageType::Fire) + 1.f;
    const bool bPoisonDelivery = (FMath::IsFinite(Poison) && Poison > 0.f) || PeriodicElement == float(EUmbraWeaponDamageType::Poison) + 1.f;
    const auto HasEffect = [&](FGameplayTag Tag)
    {
        return !ASC->GetActiveEffects(FGameplayEffectQuery::MakeQuery_MatchAnyOwningTags(FGameplayTagContainer(Tag))).IsEmpty();
    };
    const bool bEligible = (bFireOnPoison && bFireDelivery && HasEffect(UmbraGameplayTags::State_Poisoned))
        || (bPoisonOnFire && bPoisonDelivery && HasEffect(UmbraGameplayTags::State_Burning));
    auto* Source = Spec.GetContext().GetOriginalInstigatorAbilitySystemComponent();
    auto* World = GetWorld();
    if (!bEligible || !FMath::IsFinite(HealthDamage) || HealthDamage <= 0.f
        || !IsValid(Source) || !World
        || Spec.GetSetByCallerMagnitude(TEXT("Umbra.Damage.SourceReaction"), false, 0.f) != 0.f
        || !FMath::IsFinite(PoisonFireDamageMultiplier) || PoisonFireDamageMultiplier <= 0.f
        || !FMath::IsFinite(PoisonFireRadius) || PoisonFireRadius <= 0.f
        || !FMath::IsFinite(PoisonFireMinimumInterval) || PoisonFireMinimumInterval < 0.f
        || LastPoisonFireFrame == GFrameCounter
        || World->GetTimeSeconds() - LastPoisonFireTime < PoisonFireMinimumInterval) return false;
    const FVector Origin = GetOwner()->GetActorLocation();
    const float Radius = PoisonFireRadius;
    FUmbraDamageRequest Explosion(EUmbraDamageSource::Reaction);
    if (!UmbraDamage::BuildReaction(Spec, bFireOnPoison && bFireDelivery ? EUmbraWeaponDamageType::Fire : EUmbraWeaponDamageType::Poison,
        PoisonFireDamageMultiplier, Explosion)) return false;
    if (PoisonFireDamageRules) Explosion.Config.Typed.Rules = PoisonFireDamageRules;
    Explosion.bOverrideDamageAudio = true;
    Explosion.bSuppressImpactAudio = true;
    Explosion.DamageAudioOverride.Form = EUmbraDamageAudioForm::MagicBurst;
    Explosion.DamageAudioOverride.bFireLayer = false;
    if (bEnablePoisonFireChain) return StartPoisonFireChain(Explosion, Source);
    const auto& Channel = Explosion.Config.Typed.Channels[0];
    LastPoisonFireFrame = GFrameCounter;
    LastPoisonFireTime = World->GetTimeSeconds();
    ++PoisonFireCount;
    ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(UmbraGameplayTags::State_Poisoned));
    ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(UmbraGameplayTags::State_Burning));
    if (auto* Periodic = GetOwner()->FindComponentByClass<UUmbraPeriodicEnchantmentComponent>())
    {
        Periodic->CancelElement(EUmbraWeaponDamageType::Poison);
        Periodic->CancelElement(EUmbraWeaponDamageType::Fire);
    }
    MulticastPoisonFirePresentation(Origin, Radius);
    UE_LOG(LogUmbra, Log, TEXT("PoisonFireReaction center=%s radius=%.1f base=%.1f sequence=%u"),
        *GetNameSafe(GetOwner()), Radius, Channel.BaseDamage, PoisonFireCount);
    // Snapshot membership before any damage callbacks can move/destroy/spawn actors.
    TArray<TWeakObjectPtr<UAbilitySystemComponent>> Victims;
    for (TActorIterator<AUmbraEnemyCharacter> It(World); It; ++It)
    {
        auto* Candidate = It->GetUmbraAbilitySystemComponent();
        if (IsValid(Candidate) && Candidate != Source && !It->IsDead()
            && FVector::DistSquared(It->GetActorLocation(), Origin) <= FMath::Square(Radius))
            Victims.Add(Candidate);
    }
    for (auto Victim : Victims)
    {
        if (!Victim.IsValid() || !IsValid(Source)) continue;
        const float Before=Victim->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
        UmbraDamage::Apply(Source, Victim.Get(), Explosion);
        auto* Enemy=Cast<AUmbraEnemyCharacter>(Victim->GetAvatarActor());
        if (!Enemy || Enemy->IsDead() || Victim->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())>=Before
            || !FMath::IsFinite(PoisonFirePushSpeed) || PoisonFirePushSpeed<=0
            || !FMath::IsFinite(PoisonFireLaunchSpeed) || PoisonFireLaunchSpeed<=0) continue;
        FVector Direction=(Enemy->GetActorLocation()-Origin).GetSafeNormal2D();
        if (Direction.IsNearlyZero() && Source->GetAvatarActor())
            Direction=(Origin-Source->GetAvatarActor()->GetActorLocation()).GetSafeNormal2D();
        if (Direction.IsNearlyZero()) Direction=Source->GetAvatarActor() ? Source->GetAvatarActor()->GetActorForwardVector().GetSafeNormal2D() : FVector::ForwardVector;
        if (auto* Control=Enemy->FindComponentByClass<UUmbraEnemyControlComponent>())
            Control->ReceiveExplosionLaunch(Direction*PoisonFirePushSpeed+FVector(0,0,PoisonFireLaunchSpeed));
    }
    return true;
}

void UUmbraEnemyStatusComponent::MulticastPoisonFirePresentation_Implementation(FVector Origin, float Radius)
{
    if (GetNetMode() == NM_DedicatedServer) return;
    if (auto* Audio = GetWorld()->GetSubsystem<UUmbraAudioSubsystem>())
        Audio->Play(this, EUmbraAudioEvent::PoisonFireExplosion, FUmbraAudioContext(), Origin);
    if (PoisonFirePresentationClass)
    {
        FActorSpawnParameters Spawn; Spawn.Owner = GetOwner();
        Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        if (auto* Visual = GetWorld()->SpawnActor<AUmbraElementalVisual>(PoisonFirePresentationClass, FTransform(Origin), Spawn))
        {
            float HalfHeight = 0.f;
            if (const auto* Enemy = Cast<ACharacter>(GetOwner())) HalfHeight = Enemy->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
            Visual->BeginPoisonFire(Origin - FVector(0,0,HalfHeight-3.f), Radius);
        }
        return;
    }
    if (!PoisonFireEffect) return;
    if (auto* Effect = UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, PoisonFireEffect, Origin,
        FRotator::ZeroRotator, PoisonFireEffectScale, true, false))
    {
        for (const auto& Parameter : PoisonFireEffectParameters)
            Effect->SetVariableFloat(Parameter.Key, Parameter.Value);
        Effect->Activate(true);
        // Independent of the victim's lifetime: a lethal hit must not leave an orphaned burst.
        FTimerHandle CleanupHandle;
        TWeakObjectPtr<UNiagaraComponent> WeakEffect(Effect);
        GetWorld()->GetTimerManager().SetTimer(CleanupHandle, [WeakEffect]()
        {
            if (WeakEffect.IsValid()) WeakEffect->DestroyComponent();
        }, FMath::Max(.1f, PoisonFireEffectLifetime), false);
    }
}
