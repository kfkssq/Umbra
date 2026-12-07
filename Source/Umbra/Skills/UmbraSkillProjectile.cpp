#include "Skills/UmbraSkillProjectile.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "Components/SceneComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Particles/ParticleSystemComponent.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "Kismet/GameplayStatics.h"
#include "Interfaces/UmbraAttackable.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Net/UnrealNetwork.h"
#include "Umbra.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/MovementComponent.h"

AUmbraSkillProjectile::AUmbraSkillProjectile()
{
    bReplicates = true;
    SetReplicateMovement(true);
    PrimaryActorTick.bCanEverTick = true;
    SetNetUpdateFrequency(60.f);
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    Flight = CreateDefaultSubobject<UParticleSystemComponent>(TEXT("Flight"));
    Flight->SetupAttachment(RootComponent);
    Flight->bAutoActivate = false;
    Flight->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    FlightAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("FlightAudio"));
    FlightAudio->SetupAttachment(RootComponent);
    FlightAudio->bAutoActivate = false;
    FlightAudio->bStopWhenOwnerDestroyed = true;
    FlightNiagara = CreateDefaultSubobject<UNiagaraComponent>(TEXT("FlightNiagara"));
    FlightNiagara->SetupAttachment(RootComponent);
    FlightNiagara->bAutoActivate = false;
    FlightMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FlightMesh"));
    FlightMesh->SetupAttachment(RootComponent);
    FlightMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    FlightMesh->SetCastShadow(false);
}

void AUmbraSkillProjectile::Initialize(const UUmbraSweepDefinition* InDefinition, FVector InDirection, AActor* InTarget, int32 InLevel, const FUmbraSkillDamageSnapshot& InDamage)
{
    CastDamage = InDamage;
    Branches=InDamage.Branches;
    HitGroup=MakeShared<FUmbraSkillHitGroup>();
    VisualSchool = InDamage.bHasEnchantment ? InDamage.Element : EUmbraWeaponDamageType::Slashing;
    Definition = InDefinition;
    Direction = InDirection.GetSafeNormal();
    HomingTarget = InTarget;
    AbilityLevel = InLevel;
    Speed = Definition->ProjectileInitialSpeed*Branches.Speed;
    LaunchOrigin=GetActorLocation();
}

void AUmbraSkillProjectile::BeginPlay()
{
    Super::BeginPlay();
    SetActorTickEnabled(HasAuthority());
    if (Definition && GetNetMode() != NM_DedicatedServer && !bImpacted)
    {
        const auto* SchoolVisual = VisualSchool != EUmbraWeaponDamageType::Slashing
            ? Definition->ProjectileSchoolVisuals.Find(VisualSchool) : nullptr;
        if (SchoolVisual && !SchoolVisual->VisualClass) SchoolVisual = nullptr;
        const TSubclassOf<AActor> VisualClass = SchoolVisual ? SchoolVisual->VisualClass : Definition->ProjectileVisualClass;
        const FRotator VisualRotation = SchoolVisual ? SchoolVisual->Rotation : Definition->ProjectileVisualRotation;
        const float ReferenceWidth = SchoolVisual ? SchoolVisual->ReferenceWidth : Definition->ProjectileVisualReferenceWidth;
        if (!SchoolVisual && Definition->ProjectileMesh)
        {
            FlightMesh->SetStaticMesh(Definition->ProjectileMesh);
            FlightMesh->SetRelativeScale3D(Definition->ProjectileMeshScale);
            if (Definition->ProjectileMaterial) FlightMesh->SetMaterial(0, Definition->ProjectileMaterial);
        }
        if (VisualClass)
        {
            // Spawn locally on each rendering peer. Vendor movement must not compete with GAS flight.
            FlightVisual = GetWorld()->SpawnActorDeferred<AActor>(VisualClass,
                GetActorTransform(), this, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
            if (FlightVisual)
            {
                FlightVisual->SetReplicates(false);
                FlightVisual->SetActorEnableCollision(false);
                FlightVisual->FinishSpawning(GetActorTransform());
                FlightVisual->SetActorTickEnabled(false);
                FlightVisual->SetLifeSpan(0.f);
                TInlineComponentArray<UMovementComponent*> Movement;
                FlightVisual->GetComponents(Movement);
                for (auto* Component : Movement)
                {
                    Component->StopMovementImmediately();
                    Component->Deactivate();
                    Component->SetComponentTickEnabled(false);
                }
                FlightVisual->AttachToActor(this, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
                FlightVisual->SetActorRelativeRotation(VisualRotation);
                const float Width = 2.f * (Definition->bTargetedDirection ? Definition->TargetLineHalfWidth*Branches.Width : Definition->ProjectileHalfWidth);
                FlightVisual->SetActorRelativeScale3D(FVector(Width > 0.f ? Width / ReferenceWidth : 1.f));
            }
        }
        else if (Definition->ProjectileNiagara)
        {
            FlightNiagara->SetAsset(Definition->ProjectileNiagara);
            FlightNiagara->Activate(true);
        }
        else
        {
            Flight->SetTemplate(Definition->ProjectileEffect);
            Flight->ActivateSystem();
        }
        if (Definition->ProjectileSound)
        {
            FlightAudio->SetSound(Definition->ProjectileSound);
            FlightAudio->SetVolumeMultiplier(Definition->SkillSoundVolume*.35f);
            FlightAudio->AttenuationSettings=Definition->SkillAttenuation;
            FlightAudio->Play();
        }
    }
    if (HasAuthority()) SetLifeSpan(Definition ? (Definition->bTargetedDirection ? Definition->TargetLineLength*Branches.Range/(Definition->ProjectileInitialSpeed*Branches.Speed) : Definition->ProjectileLifetime) + .1f : .1f);
    if (bImpacted) OnRep_Impact();
}

void AUmbraSkillProjectile::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (IsValid(FlightVisual)) FlightVisual->Destroy();
    FlightAudio->Stop();
    FlightNiagara->DeactivateImmediate();
    Super::EndPlay(EndPlayReason);
}

void AUmbraSkillProjectile::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Definition || bImpacted) return;
    // Bounded substeps retain steering/acceleration behavior under a slow server frame.
    const float Duration=Definition->bTargetedDirection ? Definition->TargetLineLength*Branches.Range/(Definition->ProjectileInitialSpeed*Branches.Speed) : Definition->ProjectileLifetime;
    float Remaining = FMath::Min(DeltaSeconds, Duration - Age);
    while (Remaining > KINDA_SMALL_NUMBER && !bImpacted)
    {
        const float Step = FMath::Min(Remaining, 1.f / 120.f);
        if (AActor* Target = HomingTarget.Get(); IsValid(Target) && Target->Implements<UUmbraAttackable>()
            && IUmbraAttackable::Execute_CanBeAttacked(Target))
            Direction = FMath::VInterpNormalRotationTo(Direction,
                (Target->GetActorLocation() - GetActorLocation()).GetSafeNormal(), Step, Definition->ProjectileTurnRate);
        const float AcceleratingTime = FMath::Max(0.f, Age + Step - Definition->ProjectileAccelerationDelay)
            - FMath::Max(0.f, Age - Definition->ProjectileAccelerationDelay);
        const float NextSpeed = FMath::Min(Definition->ProjectileMaxSpeed*Branches.Speed, Speed + Definition->ProjectileAcceleration*Branches.Speed * AcceleratingTime);
        if (Definition->bTargetedDirection)
        {
            if (!AdvanceTargeted((Speed+NextSpeed)*.5f*Step)) return;
            Speed=NextSpeed; Age+=Step; Remaining-=Step;
            continue;
        }
        const FVector Next = GetActorLocation() + Direction * ((Speed + NextSpeed) * .5f * Step);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(UmbraSkillProjectile), false, GetOwner());
        Query.AddIgnoredActor(this);
        FCollisionObjectQueryParams Objects;
        Objects.AddObjectTypesToQuery(ECC_WorldStatic);
        Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
        Objects.AddObjectTypesToQuery(ECC_Pawn);
        FHitResult Hit;
        const FCollisionShape Shape = Definition->ProjectileHalfWidth > 0.f
            ? FCollisionShape::MakeBox(FVector(Definition->ProjectileRadius, Definition->ProjectileHalfWidth, Definition->ProjectileRadius))
            : FCollisionShape::MakeSphere(Definition->ProjectileRadius);
        if (GetWorld()->SweepSingleByObjectType(Hit, GetActorLocation(), Next, Direction.Rotation().Quaternion(), Objects,
            Shape, Query)) Impact(Hit);
        else SetActorLocationAndRotation(Next, Direction.Rotation());
        Speed = NextSpeed;
        Age += Step;
        Remaining -= Step;
    }
    if (!bImpacted && Age >= Duration - KINDA_SMALL_NUMBER) Destroy();
}

void AUmbraSkillProjectile::Impact(const FHitResult& Hit)
{
    if (!HasAuthority() || bImpacted || !Definition) return;
    bImpacted = true; // set before GAS/events: no reentrant or repeated hits
    ImpactLocation = Hit.ImpactPoint;
    ImpactNormal = Hit.ImpactNormal.IsNearlyZero() ? -Direction : FVector(Hit.ImpactNormal);
    SetActorLocation(Hit.Location);
    AActor* Target = Hit.GetActor();
    const bool bDamageApplied = ApplyContact(Target);
    OnRep_Impact();
    ForceNetUpdate();
    SetActorTickEnabled(false);
    SetLifeSpan(.75f);
    UE_LOG(LogUmbra, Log, TEXT("[Pebble] Impact target=%s damage=%d"), *GetNameSafe(Target), bDamageApplied);
}

bool AUmbraSkillProjectile::ApplyContact(AActor* Target)
{
    bool bDamageApplied=false;
    if (IsValid(Target) && Target != GetOwner() && Target->Implements<UUmbraAttackable>()
        && IUmbraAttackable::Execute_CanBeAttacked(Target))
    {
        if(HitTargets.Contains(Target))return false;
        HitTargets.Add(Target);
        if(HitGroup && HitGroup->Contacts.Contains(Target))return false;
        if(HitGroup)HitGroup->Contacts.Add(Target);
        FUmbraDamageRequest Request(EUmbraDamageSource::Skill); Request.SkillDefinition=Definition;
        Request.Config = Definition->Damage;
        Request.SkillDamage = CastDamage;
        if(Branches.Mutation==5)Request.SkillDamage.ScaleSource(HitTargets.Num()==2?Branches.PierceSecondDamage:HitTargets.Num()>=3?Branches.PierceThirdDamage:1.f);
        Request.EffectClass = Definition->DamageEffect;
        Request.Level = AbilityLevel;
        bDamageApplied = UmbraDamage::Apply(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner()),
            UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target), Request);
        if (Definition->bScaleCastWithAttackSpeed)
            UE_LOG(LogUmbra,Log,TEXT("[WaveContact] projectile=%s target=%s time=%.4f applied=%d"),*GetName(),*GetNameSafe(Target),GetWorld()->GetTimeSeconds(),bDamageApplied);
        if (bDamageApplied)
        {
            FGameplayEventData Event;
            Event.EventTag = UmbraGameplayTags::Event_Combat_HitReceived;
            Event.Instigator = GetOwner();
            Event.Target = Target;
            UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Target, Event.EventTag, Event);
        }
    }
    return bDamageApplied;
}
void AUmbraSkillProjectile::MulticastPierceContact_Implementation(FVector_NetQuantize Location)
{
    if(!Definition||GetNetMode()==NM_DedicatedServer)return;
    if(Definition->ImpactNiagara)UNiagaraFunctionLibrary::SpawnSystemAtLocation(this,Definition->ImpactNiagara,Location,Direction.Rotation());
    else if(Definition->ImpactEffect)UGameplayStatics::SpawnEmitterAtLocation(GetWorld(),Definition->ImpactEffect,Location,Direction.Rotation(),FVector::OneVector,true);
}

void AUmbraSkillProjectile::OnRep_Impact()
{
    if (!bImpacted || bImpactPresented || !Definition) return;
    bImpactPresented = true;
    if (IsValid(FlightVisual)) FlightVisual->Destroy();
    Flight->DeactivateSystem();
    Flight->SetVisibility(false);
    FlightNiagara->DeactivateImmediate();
    FlightNiagara->SetVisibility(false);
    FlightMesh->SetVisibility(false);
    FlightAudio->Stop();
    if (GetNetMode() == NM_DedicatedServer) return;
    if (Definition->ImpactNiagara) UNiagaraFunctionLibrary::SpawnSystemAtLocation(this, Definition->ImpactNiagara,
        ImpactLocation, FVector(ImpactNormal).Rotation());
    else if (Definition->ImpactEffect) UGameplayStatics::SpawnEmitterAtLocation(GetWorld(), Definition->ImpactEffect,
        ImpactLocation, FVector(ImpactNormal).Rotation(), FVector::OneVector, true);
    if (Definition->ImpactSound) UGameplayStatics::PlaySoundAtLocation(this, Definition->ImpactSound, ImpactLocation);
}

void AUmbraSkillProjectile::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AUmbraSkillProjectile, Definition);
    DOREPLIFETIME(AUmbraSkillProjectile, Branches);
    DOREPLIFETIME(AUmbraSkillProjectile, VisualSchool);
    DOREPLIFETIME(AUmbraSkillProjectile, ImpactLocation);
    DOREPLIFETIME(AUmbraSkillProjectile, ImpactNormal);
    DOREPLIFETIME(AUmbraSkillProjectile, bImpacted);
}

// The ground strip describes target centers, not expanded enemy capsules. Preserve single-hit projectile behavior.
bool AUmbraSkillProjectile::AdvanceTargeted(float Distance)
{
    const float End=FMath::Min(Definition->TargetLineLength*Branches.Range,Travelled+Distance);
    const FVector Next=LaunchOrigin+Direction*End;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(TargetedWave),false,GetOwner());
    Query.AddIgnoredActor(this);
    for (TActorIterator<APawn> It(GetWorld()); It; ++It) Query.AddIgnoredActor(*It);
    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    FHitResult Wall;
    const bool bWall=GetWorld()->SweepSingleByObjectType(Wall,GetActorLocation(),Next,Direction.Rotation().Quaternion(),Objects,
        FCollisionShape::MakeBox(FVector(Definition->ProjectileRadius,Definition->TargetLineHalfWidth*Branches.Width,Definition->ProjectileRadius)),Query);
    float First=bWall ? Travelled+(End-Travelled)*Wall.Time : End;
    TArray<APawn*> Candidates;
    for (TActorIterator<APawn> It(GetWorld()); It; ++It)
    {
        AActor* Candidate=*It;
        if (Candidate==GetOwner() || !Candidate->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Candidate)
            || HitTargets.Contains(Candidate) || !UmbraSkillBranches::ContainsWaveTarget(Definition,Branches,LaunchOrigin,Direction,Candidate->GetActorLocation())) continue;
        const float Along=FVector::DotProduct(Candidate->GetActorLocation()-LaunchOrigin,Direction);
        if (Along>=Travelled-KINDA_SMALL_NUMBER && (bWall ? Along<First-KINDA_SMALL_NUMBER : Along<=First)) Candidates.Add(*It);
    }
    Candidates.Sort([&](const APawn& A,const APawn& B)
    {
        const float DA=FVector::DotProduct(A.GetActorLocation()-LaunchOrigin,Direction),DB=FVector::DotProduct(B.GetActorLocation()-LaunchOrigin,Direction);
        return DA==DB?A.GetUniqueID()<B.GetUniqueID():DA<DB;
    });
    for(APawn* Victim:Candidates)
    {
        if(!IsValid(Victim)||!IUmbraAttackable::Execute_CanBeAttacked(Victim))continue;
        const float Along=FVector::DotProduct(Victim->GetActorLocation()-LaunchOrigin,Direction);
        FHitResult Hit(Victim,Cast<UPrimitiveComponent>(Victim->GetRootComponent()),Victim->GetActorLocation(),-Direction);
        Hit.Location=LaunchOrigin+Direction*Along;Hit.ImpactPoint=Hit.Location;
        if(Branches.Mutation!=5)
        {
            // Resolve the visible transverse wavefront as a band, independent of substep ordering.
            const float BandEnd=FMath::Min(Definition->TargetLineLength*Branches.Range,Along+FMath::Max(0.f,Definition->WaveImpactDepth));
            for(TActorIterator<APawn> It(GetWorld());It;++It)
            {
                auto* Other=*It;
                if(Other==GetOwner()||!Other->Implements<UUmbraAttackable>()||!IUmbraAttackable::Execute_CanBeAttacked(Other)
                    ||!UmbraSkillBranches::ContainsWaveTarget(Definition,Branches,LaunchOrigin,Direction,Other->GetActorLocation()))continue;
                const float Depth=FVector::DotProduct(Other->GetActorLocation()-LaunchOrigin,Direction);
                if(Depth<Along-KINDA_SMALL_NUMBER||Depth>BandEnd)continue;
                FHitResult Occlusion;
                // Trace each lateral lane from behind the front, so a wall cannot hide inside the band.
                const FVector LaneStart=Other->GetActorLocation()-Direction*Depth;
                if(GetWorld()->LineTraceSingleByObjectType(Occlusion,LaneStart,Other->GetActorLocation(),Objects,Query))continue;
                ApplyContact(Other);
            }
            Impact(Hit);return false;
        }
        if(HitTargets.Num()>=2){Impact(Hit);return false;}
        ApplyContact(Victim);MulticastPierceContact(Hit.Location);
    }
    if (bWall) { Impact(Wall); return false; }
    SetActorLocationAndRotation(Next,Direction.Rotation()); Travelled=End;
    if (Travelled>=Definition->TargetLineLength*Branches.Range-KINDA_SMALL_NUMBER) { Destroy(); return false; }
    return true;
}
