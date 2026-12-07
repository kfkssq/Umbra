#include "Skills/UmbraArrow.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/UmbraSecondaryRecoveryEffect.h"
#include "Umbra.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "GameFramework/Character.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Particles/ParticleSystemComponent.h"
#include "Interfaces/UmbraAttackable.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Net/UnrealNetwork.h"
#include "Engine/OverlapResult.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "Skills/UmbraArrowTrail.h"
#include "EngineUtils.h"

namespace
{
    // The imported systems size world-space sprites through this exposed parameter.
    // Preserve the authored value as the baseline; component scale alone misses those layers.
    void ScaleArrowSystem(UNiagaraComponent* Component, const FVector& Scale)
    {
        bool bHasSize=false;
        const float SourceSize=Component->GetVariableFloat(TEXT("User._Size"),bHasSize);
        if (bHasSize && SourceSize>0.f && Scale.Equals(FVector(Scale.X)))
            Component->SetVariableFloat(TEXT("User._Size"),SourceSize*Scale.X);
        else Component->SetRelativeScale3D(Scale);
    }
}

AUmbraArrow::AUmbraArrow()
{
    bReplicates = true; SetReplicateMovement(true); PrimaryActorTick.bCanEverTick = true;
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ArrowMesh"));
    Mesh->SetupAttachment(RootComponent); Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Effect = CreateDefaultSubobject<UParticleSystemComponent>(TEXT("Flight"));
    Effect->SetupAttachment(RootComponent); Effect->bAutoActivate = false;
    Effect->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

AUmbraArrow* AUmbraArrow::Launch(ACharacter* C, const UUmbraSweepDefinition* D, const FVector& Aim,
    const FUmbraDamageRequest& Damage, float ResourceRecovery, int32 VolleyIndex)
{
    if (!C || !C->HasAuthority() || !D || Aim.ContainsNaN()) return nullptr;
    const FVector Center = C->GetActorLocation();
    FVector Muzzle = Center + FVector(0,0,15);
    if (!D->CastSocket.IsNone() && C->GetMesh()->DoesSocketExist(D->CastSocket))
        Muzzle = C->GetMesh()->GetSocketLocation(D->CastSocket);
    const FVector Facing = (Aim-Muzzle).GetSafeNormal();
    if (Facing.IsNearlyZero()) return nullptr;
    const FTransform Transform(Facing.Rotation(), Muzzle);
    auto* Arrow = C->GetWorld()->SpawnActorDeferred<AUmbraArrow>(StaticClass(), Transform, C, C,
        ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    if (!Arrow) return nullptr;
    Arrow->Definition=D; Arrow->Request=Damage; Arrow->Direction=Facing;
    Arrow->Branches=Damage.SkillDamage.Branches;Arrow->HitGroup=MakeShared<FUmbraSkillHitGroup>();
    Arrow->RangeBudget=D->TargetLineLength;
    if (D->Execution==EUmbraSkillExecution::RapidFire && Damage.Source==EUmbraDamageSource::Skill)
    {
        static const float Spread[]={0.f,-1.f,.65f,1.f,-.65f};
        const float Offset=Spread[FMath::Abs(VolleyIndex)%UE_ARRAY_COUNT(Spread)];
        Arrow->CurveOffset=FVector::UpVector*D->ArrowArcHeight*(1.f-.2f*FMath::Abs(Offset))
            +FVector::CrossProduct(FVector::UpVector,Facing).GetSafeNormal()*D->ArrowLateralSpread*Offset;
    }
    Arrow->VisualSchool=Damage.SkillDamage.bHasEnchantment ? Damage.SkillDamage.Element : EUmbraWeaponDamageType::Slashing;
    Arrow->Request.bOverrideDamageAudio=true;
    Arrow->Request.DamageAudioOverride.Form=EUmbraDamageAudioForm::Arrow;
    Arrow->Source=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(C);
    if (!UmbraDamage::CaptureOffense(Arrow->Source,Arrow->Request)) { Arrow->Destroy(); return nullptr; }
    Arrow->Recovery=ResourceRecovery;
    Arrow->FinishSpawning(Transform);
    // Launch presentation belongs to the accepted arrow, at the bow rather than capsule center.
    // Impacts remain exclusively in the settled GAS damage/audio path.
    if (auto* ASC=Cast<UUmbraAbilitySystemComponent>(Arrow->Source))
        ASC->MulticastSkillPresentation(D,Muzzle,Facing.Rotation(),
            Damage.SkillDamage.bHasEnchantment && Damage.SkillDamage.Element==EUmbraWeaponDamageType::Fire);
    UE_LOG(LogUmbra,Log,TEXT("[Arrow] Launch arrow=%s skill=%s time=%.4f muzzle=%s direction=%s school=%d mutation=%d"),
        *Arrow->GetName(),*D->SkillId.ToString(),C->GetWorld()->GetTimeSeconds(),*Muzzle.ToString(),*Facing.ToString(),
        int32(Arrow->VisualSchool),Arrow->Branches.Mutation);
    // The arrow cannot appear on the other side of a wall when the bow clips through it.
    FCollisionQueryParams Query(SCENE_QUERY_STAT(ArrowMuzzle),false,C); Query.AddIgnoredActor(Arrow);
    // Use the same object set as flight: a wall that ignores Visibility must still block the bow.
    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic);
    Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    Objects.AddObjectTypesToQuery(ECC_Pawn);
    FHitResult Hit;
    if (C->GetWorld()->SweepSingleByObjectType(Hit,Center,Muzzle,FQuat::Identity,Objects,
        FCollisionShape::MakeSphere(D->ProjectileRadius*Arrow->Branches.HitRadiusScale),Query))
    {
        UE_LOG(LogUmbra,Log,TEXT("[Arrow] MuzzleCollision arrow=%s target=%s skill=%s time=%.4f"),
            *Arrow->GetName(),*GetNameSafe(Hit.GetActor()),*D->SkillId.ToString(),C->GetWorld()->GetTimeSeconds());
        Arrow->PresentImpact(Hit.ImpactPoint); Arrow->HitTarget(Hit.GetActor()); Arrow->Retire();
    }
    return Arrow;
}

AUmbraArrow* AUmbraArrow::Rain(ACharacter* C,const UUmbraSweepDefinition* D,const FVector& Ground,
    const FUmbraDamageRequest& Damage)
{
    if (!C || !C->HasAuthority() || !D) return nullptr;
    const FTransform Transform(FRotator::ZeroRotator,Ground);
    auto* Arrow=C->GetWorld()->SpawnActorDeferred<AUmbraArrow>(StaticClass(),Transform,C,C,ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    if (!Arrow) return nullptr;
    Arrow->Definition=D; Arrow->Request=Damage; Arrow->bRain=true;
    Arrow->Request.bOverrideDamageAudio=true;
    Arrow->Request.DamageAudioOverride.Form=EUmbraDamageAudioForm::Arrow;
    Arrow->Source=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(C);
    if (!UmbraDamage::CaptureOffense(Arrow->Source,Arrow->Request)) { Arrow->Destroy(); return nullptr; }
    Arrow->FinishSpawning(Transform); return Arrow;
}

void AUmbraArrow::BeginPlay()
{
    Super::BeginPlay(); SetActorTickEnabled(HasAuthority() || bRain);
    if (!Definition) { if (HasAuthority()) Destroy(); return; }
    if (!bRain)
    {
        Mesh->SetStaticMesh(Definition->ProjectileMesh);
        Mesh->SetRelativeScale3D(Definition->ProjectileMeshScale);
        Mesh->SetRelativeRotation(Definition->ArrowMeshRotation);
    }
    else if (GetNetMode()!=NM_DedicatedServer)
    {
        // One cosmetic volley. These meshes never apply damage or determine target coverage.
        constexpr int32 VisualCount=18;
        for (int32 I=0;I<VisualCount;++I)
        {
            auto* Falling=NewObject<UStaticMeshComponent>(this);
            Falling->SetupAttachment(RootComponent);
            Falling->SetStaticMesh(Definition->ProjectileMesh);
            Falling->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            const float Angle=I*2.39996323f;
            const float Radius=Definition->Radius*.9f*FMath::Sqrt((I+.5f)/VisualCount);
            Falling->SetRelativeLocation(FVector(FMath::Cos(Angle)*Radius,FMath::Sin(Angle)*Radius,600.f));
            Falling->SetRelativeRotation((FRotator(-90,0,0).Quaternion()*Definition->ArrowMeshRotation.Quaternion()).Rotator());
            Falling->SetRelativeScale3D(Definition->ProjectileMeshScale);
            Falling->RegisterComponent();
        }
        if (Definition->TargetIndicatorMaterial)
        {
            auto* Material=UMaterialInstanceDynamic::Create(Definition->TargetIndicatorMaterial,this);
            Material->SetVectorParameterValue(TEXT("Tint"),FLinearColor(.9f,.75f,.15f));
            Material->SetScalarParameterValue(TEXT("LineWidth"),3.f/Definition->Radius);
            UGameplayStatics::SpawnDecalAtLocation(this,Material,FVector(40,Definition->Radius,Definition->Radius),
                GetActorLocation()+FVector(0,0,8),FRotator(-90,0,0),Definition->RainDelay+.1f);
        }
    }
    Effect->SetTemplate(bRain ? Definition->ActiveEffect : Definition->ProjectileEffect);
    if (GetNetMode()!=NM_DedicatedServer)
    {
        const auto ResolvedVisual=ResolveVisual();const auto* Visual=&ResolvedVisual;
        if (!bRain && Visual->TrailMaterial && Visual->TrailMesh)
        {
            PathTrail=GetWorld()->SpawnActor<AUmbraArrowTrail>();
            if (PathTrail) PathTrail->Initialize(this,*Visual);
        }
        if (!bRain && Visual->Flight)
        {
            // Only render the source system. Vendor Blueprint movement/collision never runs.
            auto* Flight = UNiagaraFunctionLibrary::SpawnSystemAttached(Visual->Flight, RootComponent,
                NAME_None, FVector::ZeroVector, Visual->Rotation, EAttachLocation::KeepRelativeOffset, true, false);
            if (Flight)
            {
                ScaleArrowSystem(Flight,Visual->Scale);
                for (const auto& Parameter : Visual->FlightFloatParameters)
                    Flight->SetVariableFloat(Parameter.Key,Parameter.Value);
                for (const auto& Parameter : Visual->FlightColorParameters)
                    Flight->SetVariableLinearColor(Parameter.Key,Parameter.Value);
                // Source packs expose these switches. Central audio owns all combat sounds.
                Flight->SetVariableBool(TEXT("User.AudioOn"),false);
                Flight->SetVariableBool(TEXT("User.ShowCaseMode"),false);
                Flight->SetVariableBool(TEXT("User.NoLaunchVFX"),true);
                Flight->Activate(true);
            }
            Mesh->SetVisibility(!Visual->bReplaceArrowMesh);
        }
        else Effect->ActivateSystem();
    }
    if (HasAuthority()) SetLifeSpan(bRain ? Definition->RainDelay+2.f : Definition->ProjectileLifetime+.1f);
}

void AUmbraArrow::HitTarget(AActor* Target)
{
    if (!IsValid(Target) || Target==GetOwner() || Victims.Contains(Target) || (HitGroup&&HitGroup->Contacts.Contains(Target))
        || !Target->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Target)) return;
    Victims.Add(Target); // Deduplicate before GAS callbacks can re-enter.
    if(HitGroup)HitGroup->Contacts.Add(Target);
    auto* TargetASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target);
    const float Before=TargetASC ? TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())
        +TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()) : 0.f;
    if (!UmbraDamage::Apply(Source,TargetASC,Request)) return;
    if (Recovery>0 && TargetASC && Before>TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())
        +TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute()))
    {
        // Resource is recovered on a settled hit, never on launch or an evaded hit.
        auto Spec=Source->MakeOutgoingSpec(UUmbraSecondaryRecoveryEffect::StaticClass(),1.f,Source->MakeEffectContext());
        if (Spec.IsValid())
        {
            Spec.Data->SetSetByCallerMagnitude(TEXT("Recovery.Health"),0.f);
            Spec.Data->SetSetByCallerMagnitude(TEXT("Recovery.Resource"),Recovery);
            Source->ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
        }
    }
    FGameplayEventData Event; Event.EventTag=UmbraGameplayTags::Event_Combat_HitReceived;
    Event.Instigator=GetOwner(); Event.Target=Target;
    UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Target,Event.EventTag,Event);
}

void AUmbraArrow::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Definition || bResolved) return;
    // A hitch may span the expiry instant. Only sweep the portion during which the arrow exists.
    const float FlightSeconds=FMath::Clamp(Definition->ProjectileLifetime-Age,0.f,FMath::Max(DeltaSeconds,0.f));
    Age+=FMath::Max(DeltaSeconds,0.f);
    if (bRain)
    {
        TInlineComponentArray<UStaticMeshComponent*> Arrows; GetComponents(Arrows);
        for (auto* Falling:Arrows)
            if (Falling!=Mesh)
            {
                FVector Position=Falling->GetRelativeLocation();
                Position.Z=600.f*(1.f-FMath::Clamp(Age/Definition->RainDelay,0.f,1.f));
                Falling->SetRelativeLocation(Position);
                Falling->SetVisibility(Age<Definition->RainDelay);
            }
        if (HasAuthority() && Age>=Definition->RainDelay) ResolveRain();
        return;
    }
    if (!HasAuthority()) return;
    const float Distance=FMath::Min(Definition->ProjectileInitialSpeed*FlightSeconds,
        FMath::Max(RangeBudget-Travelled,0.f));
    if (Distance<=0.f) { Retire(); return; }
    // Subdivide the curved path so a slow frame still sweeps walls along the actual trajectory.
    const int32 Steps=CurveOffset.IsNearlyZero()?1:FMath::Max(1,FMath::CeilToInt(Distance/50.f));
    for(int32 Step=0;Step<Steps;++Step)
    {
    const float StepDistance=Distance/Steps;
    const float Before=FMath::Sin(PI*Travelled/FMath::Max(RangeBudget,1.f));
    const float After=FMath::Sin(PI*(Travelled+StepDistance)/FMath::Max(RangeBudget,1.f));
    const FVector Delta=Direction*StepDistance+CurveOffset*(After-Before);
    const FVector End=GetActorLocation()+Delta;
    SetActorRotation(Delta.Rotation());
    FCollisionQueryParams Q(SCENE_QUERY_STAT(ArrowFlight),false,GetOwner()); Q.AddIgnoredActor(this);
    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic); Objects.AddObjectTypesToQuery(ECC_Pawn);
    for (const auto& Victim:Victims) if (Victim.IsValid()) Q.AddIgnoredActor(Victim.Get());
    if(HitGroup)for(const auto& Victim:HitGroup->Contacts)if(Victim.IsValid())Q.AddIgnoredActor(Victim.Get());
    // Repeat the same swept interval after a penetrating hit; each target is ignored next time.
    for (int32 Guard=0;Guard<128;++Guard)
    {
        FHitResult Hit;
        if (!GetWorld()->SweepSingleByObjectType(Hit,GetActorLocation(),End,FQuat::Identity,Objects,
            FCollisionShape::MakeSphere(Definition->ProjectileRadius*Branches.HitRadiusScale),Q)) break;
        AActor* Target=Hit.GetActor();
        PresentImpact(Hit.ImpactPoint);
        UE_LOG(LogUmbra,Log,TEXT("[Arrow] Collision arrow=%s target=%s skill=%s time=%.4f"),*GetName(),*GetNameSafe(Target),*Definition->SkillId.ToString(),GetWorld()->GetTimeSeconds());
        const bool Attackable=Target && Target->Implements<UUmbraAttackable>() && IUmbraAttackable::Execute_CanBeAttacked(Target);
        HitTarget(Target);
        if(Attackable&&!bSecondary)BranchAfterContact(Hit.Location);
        if (!Attackable || bSecondary || Definition->Execution!=EUmbraSkillExecution::PenetratingShot)
        { SetActorLocation(Hit.Location); Retire(); return; }
        Q.AddIgnoredActor(Target);
        if (Guard==127) { Retire(); return; }
    }
    SetActorLocation(End); Travelled+=StepDistance;
    }
    if (Travelled>=RangeBudget || Age>=Definition->ProjectileLifetime) Retire();
}

FUmbraArrowVisual AUmbraArrow::ResolveVisual() const
{
    const auto* School=!bRain?Definition->ArrowSchoolVisuals.Find(VisualSchool):nullptr;
    auto V=School?*School:Definition->ArrowBaseVisual;
    if(Branches.VisualScale>1.f)
    {
        V.Scale*=Branches.VisualScale;V.ImpactScale*=.65f/.35f;
        V.TrailLength=750.f;V.TrailSeconds=.32f;
        V.TrailWidth=VisualSchool==EUmbraWeaponDamageType::Cold?32.f:24.f;
    }
    return V;
}

void AUmbraArrow::SpawnSecondary(const FVector& Start,const FVector& Facing)
{
    if(!HasAuthority()||bSecondary||!Source||Facing.IsNearlyZero())return;
    const float Remaining=RangeBudget-Travelled-FVector::Distance(GetActorLocation(),Start);
    if(Remaining<1.f)return;
    const FTransform Transform(Facing.Rotation(),Start);
    auto* Arrow=GetWorld()->SpawnActorDeferred<AUmbraArrow>(StaticClass(),Transform,GetOwner(),GetInstigator(),ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
    if(!Arrow)return;
    Arrow->Definition=Definition;Arrow->Source=Source;Arrow->Direction=Facing;
    Arrow->Request=Request;Arrow->Request.SkillDamage.ScaleSource(Branches.SecondaryArrowDamage);
    Arrow->Branches=Branches;Arrow->VisualSchool=VisualSchool;Arrow->bSecondary=true;
    Arrow->HitGroup=HitGroup;Arrow->RangeBudget=Remaining;Arrow->Age=Age;
    Arrow->FinishSpawning(Transform);
    UE_LOG(LogUmbra,Log,TEXT("[Arrow] Secondary parent=%s arrow=%s skill=%s multiplier=%.2f"),*GetName(),*Arrow->GetName(),*Definition->SkillId.ToString(),Branches.SecondaryArrowDamage);
}

void AUmbraArrow::BranchAfterContact(const FVector& Location)
{
    if(Branches.Mutation!=4||bSecondary)return;
    if(Definition->Execution==EUmbraSkillExecution::PenetratingShot)
    {
        for(float Sign:{-1.f,1.f})SpawnSecondary(Location,Direction.RotateAngleAxis(Sign*Branches.SpreadDegrees,FVector::UpVector));
        return;
    }
    if(Definition->Execution!=EUmbraSkillExecution::RapidFire||Branches.BounceRange<=0.f)return;
    AActor* Best=nullptr;FVector BestAim;float BestDistance=FMath::Square(Branches.BounceRange);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(ArrowBounce),false,GetOwner());Query.AddIgnoredActor(this);
    if(HitGroup)for(const auto& Contact:HitGroup->Contacts)if(Contact.IsValid())Query.AddIgnoredActor(Contact.Get());
    FCollisionObjectQueryParams Objects;Objects.AddObjectTypesToQuery(ECC_WorldStatic);Objects.AddObjectTypesToQuery(ECC_WorldDynamic);Objects.AddObjectTypesToQuery(ECC_Pawn);
    for(TActorIterator<AActor> It(GetWorld());It;++It)
    {
        auto* Target=*It;
        if(Target==GetOwner()||!Target->Implements<UUmbraAttackable>()||!IUmbraAttackable::Execute_CanBeAttacked(Target)||(HitGroup&&HitGroup->Contacts.Contains(Target)))continue;
        const FVector Aim=Target->GetActorLocation()+FVector(0,0,15);
        const float Distance=FVector::DistSquared(Location,Aim);
        if(Distance>=BestDistance)continue;
        FHitResult Wall;
        if(GetWorld()->SweepSingleByObjectType(Wall,Location,Aim,FQuat::Identity,Objects,FCollisionShape::MakeSphere(Definition->ProjectileRadius),Query)&&Wall.GetActor()!=Target)continue;
        Best=Target;BestAim=Aim;BestDistance=Distance;
    }
    if(Best)SpawnSecondary(Location,(BestAim-Location).GetSafeNormal());
}

void AUmbraArrow::ResolveRain()
{
    bResolved=true;
    TArray<FOverlapResult> Hits;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(ArrowRain),false,GetOwner());
    GetWorld()->OverlapMultiByObjectType(Hits,GetActorLocation(),FQuat::Identity,FCollisionObjectQueryParams(ECC_Pawn),
        FCollisionShape::MakeSphere(Definition->Radius+Definition->HeightTolerance),Q);
    for (const auto& Hit:Hits)
    {
        AActor* Target=Hit.GetActor();
        if (!Target || !Definition->ContainsTarget(GetActorLocation(),FVector::ForwardVector,Target->GetActorLocation())) continue;
        FHitResult Wall;
        if (GetWorld()->LineTraceSingleByChannel(Wall,GetActorLocation()+FVector(0,0,100),Target->GetActorLocation(),ECC_Visibility,Q)
            && Wall.GetActor()!=Target) continue;
        HitTarget(Target);
    }
    if (auto* ASC=Cast<UUmbraAbilitySystemComponent>(Source))
        ASC->MulticastSkillPresentation(Definition,GetActorLocation(),FRotator::ZeroRotator,Request.SkillDamage.bHasEnchantment && Request.SkillDamage.Element==EUmbraWeaponDamageType::Fire);
    SetLifeSpan(1.f);
}

void AUmbraArrow::Retire() { bResolved=true; Destroy(); }
void AUmbraArrow::EndPlay(const EEndPlayReason::Type Reason)
{
    if (IsValid(PathTrail))
    {
        if (Reason==EEndPlayReason::Destroyed) PathTrail->Finish(GetActorLocation());
        else PathTrail->Destroy();
        PathTrail=nullptr;
    }
    Super::EndPlay(Reason);
}
void AUmbraArrow::PresentImpact_Implementation(FVector_NetQuantize Location)
{
    if (GetNetMode()==NM_DedicatedServer || !Definition) return;
    const auto ResolvedVisual=ResolveVisual();const auto* Visual=&ResolvedVisual;
    if (!bRain && Visual->Impact)
    {
        auto* Impact=UNiagaraFunctionLibrary::SpawnSystemAtLocation(this,Visual->Impact,Location,GetActorRotation(),FVector::OneVector,true,false);
        if (Impact)
        {
            ScaleArrowSystem(Impact,Visual->ImpactScale);
            for (const auto& Parameter : Visual->ImpactFloatParameters)
                Impact->SetVariableFloat(Parameter.Key,Parameter.Value);
            Impact->SetVariableBool(TEXT("User.AudioOn"),false);
            Impact->Activate(true);
        }
    }
    else if (Definition->ImpactEffect)
        UGameplayStatics::SpawnEmitterAtLocation(GetWorld(),Definition->ImpactEffect,Location,GetActorRotation());
}
void AUmbraArrow::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{ Super::GetLifetimeReplicatedProps(OutLifetimeProps); DOREPLIFETIME(AUmbraArrow,Definition); DOREPLIFETIME(AUmbraArrow,bRain); DOREPLIFETIME(AUmbraArrow,VisualSchool); DOREPLIFETIME(AUmbraArrow,Branches); DOREPLIFETIME(AUmbraArrow,bSecondary); }
