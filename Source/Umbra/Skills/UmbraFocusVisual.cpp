#include "Skills/UmbraFocusVisual.h"
#include "Audio/UmbraEnchantmentAudio.h"
#include "Components/AudioComponent.h"
#include "Components/ChildActorComponent.h"
#include "Engine/SkeletalMesh.h"
#include "NiagaraSystem.h"
#include "Kismet/GameplayStatics.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameStateBase.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NiagaraComponent.h"
#include "Net/UnrealNetwork.h"

AUmbraFocusVisual::AUmbraFocusVisual()
{
    bReplicates = true;
    bNetUseOwnerRelevancy = true;
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostPhysics;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    SourceVisual = CreateDefaultSubobject<UChildActorComponent>(TEXT("FocusSourceVisual"));
    SourceVisual->SetupAttachment(GetRootComponent());
    FlameAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("FocusFlameAudio"));
    EnchantmentAudio = CreateDefaultSubobject<UUmbraEnchantmentAudioComponent>(TEXT("EnchantmentAudio"));
    FlameAudio->SetupAttachment(GetRootComponent());
    FlameAudio->bAutoActivate = false;
    FlameAudio->bStopWhenOwnerDestroyed = true;
    SwordGlow = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FocusSwordGlow"));
    SwordGlow->SetupAttachment(GetRootComponent());
    SwordGlow->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SwordGlow->SetGenerateOverlapEvents(false);
    SwordGlow->SetCastShadow(false);
    SwordTrail = CreateDefaultSubobject<UNiagaraComponent>(TEXT("FocusSwordTrail"));
    SwordTrail->SetupAttachment(GetRootComponent());
    SwordTrail->SetAutoActivate(false);
    SwordTrail->SetAbsolute(true, true, true);
    SwordTrail->AddTickPrerequisiteActor(this);
}

void AUmbraFocusVisual::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AUmbraFocusVisual, Definition);
    DOREPLIFETIME(AUmbraFocusVisual, StartTime);
    DOREPLIFETIME(AUmbraFocusVisual, bNeutralPresentation);
    DOREPLIFETIME(AUmbraFocusVisual, AudioSchool);
}

void AUmbraFocusVisual::Initialize(const UUmbraSweepDefinition* Data, bool bNeutral, EUmbraWeaponDamageType School)
{
    AudioSchool = School;
    bNeutralPresentation = bNeutral;
    Definition = Data;
    StartTime = GetWorld()->GetTimeSeconds();
    CreateVisuals();
}

void AUmbraFocusVisual::CreateVisuals()
{
    auto* Character = Cast<ACharacter>(GetOwner());
    if (bCreated || !Definition || !Character || GetNetMode() == NM_DedicatedServer) return;
    auto* Mesh = Character->GetMesh();
    if (!Mesh || !Mesh->GetSkeletalMeshAsset()) return;
    bCreated = true;
    AddTickPrerequisiteComponent(Mesh);
    AttachToActor(Character, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
    if (const auto* Audio = Definition->EnchantmentAudio.Find(AudioSchool))
        EnchantmentAudio->Start(*Audio, Mesh, Definition->SkillAttenuation, Definition->SkillSoundVolume, Definition->FocusSwordBone);
    if (!Definition->EnchantmentAudio.Contains(AudioSchool) && AudioSchool == EUmbraWeaponDamageType::Fire && !bNeutralPresentation && Definition->FocusLoopSound)
    {
        FlameAudio->AttachToComponent(Mesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, Definition->FocusSwordBone);
        FlameAudio->SetSound(Definition->FocusLoopSound);
        FlameAudio->AttenuationSettings = Definition->SkillAttenuation;
        FlameAudio->FadeIn(.1f, Definition->SkillSoundVolume * Definition->FocusLoopVolume);
    }
    auto MakeFX = [this](UNiagaraSystem* System)
    {
        auto* FX = NewObject<UNiagaraComponent>(this);
        FX->SetupAttachment(GetRootComponent());
        FX->SetAutoActivate(false);
        FX->SetAsset(System);
        FX->RegisterComponent();
        return FX;
    };
    // Shared base presentation for every school; elemental layers are additive.
    {
        if (Definition->FocusNeutralLoopNiagara)
        {
            NeutralRing = MakeFX(Definition->FocusNeutralLoopNiagara);
            NeutralRing->SetAbsolute(true,true,false);
            NeutralRing->SetWorldLocation((Mesh->DoesSocketExist(TEXT("pelvis")) ? Mesh->GetSocketLocation(TEXT("pelvis")) : Character->GetActorLocation()) + Definition->FocusNeutralLoopOffset);
            NeutralRing->SetWorldRotation(FRotator::ZeroRotator);
            NeutralRing->SetRelativeScale3D(Definition->FocusNeutralLoopScale);
            NeutralRing->Activate(true);
        }
        const float Clock = GetWorld()->GetGameState() ? GetWorld()->GetGameState()->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
        if (Definition->FocusNeutralStartNiagara && Clock-StartTime < .5f)
        {
            Burst = MakeFX(Definition->FocusNeutralStartNiagara);
            Burst->SetRelativeScale3D(Definition->FocusStartScale);
            Burst->Activate(true);
        }
    }
    if (const auto* Style = Definition->FocusSchoolVisuals.Find(AudioSchool); Style && Style->SourceVisual && Mesh->DoesSocketExist(Definition->FocusSwordBone))
    {
        UpdateSourceTransform();
        SourceVisual->SetChildActorClass(Style->SourceVisual);
        if (auto* Actor = SourceVisual->GetChildActor())
        {
            TArray<UNiagaraComponent*> Effects; Actor->GetComponents(Effects);
            for (auto* FX : Effects)
            {
                FX->AddTickPrerequisiteActor(this);
                FX->SetTickBehavior(ENiagaraTickBehavior::ForceTickLast);
            }
        }
        if (Style->Trail)
        {
            SwordTrail->SetAsset(Style->Trail);
            // Niagara's batched system tick uses attachment/DI prereqs, not our actor tick prerequisite.
            // Consume this PostPhysics blade sample in the same frame, including fast hand animations.
            SwordTrail->SetTickBehavior(ENiagaraTickBehavior::ForceTickLast);
            UpdateTrailFrame();
            SwordTrail->Activate(true);
        }
        return; // Complete source composition replaces legacy tinted glow/shoulder fire.
    }
    if (bNeutralPresentation) return;
    if (Definition->FocusLoopNiagara)
        for (const FName Bone : Definition->FocusAuraBones)
        {
            if (!Mesh->DoesSocketExist(Bone)) continue;
            auto* FX = MakeFX(Definition->FocusLoopNiagara);
            FX->ComponentTags.Add(Bone);
            FX->SetVariableLinearColor(TEXT("User.Color"), Definition->FocusColor);
            FX->SetVariableFloat(TEXT("User.SwordLength"), Definition->FocusFlameLength);
            FX->SetVariableVec2(TEXT("User.FlameSizeMin"), FVector2D(5.63,6.62)*Definition->FocusFlameSize);
            FX->SetVariableVec2(TEXT("User.FlameSizeMax"), FVector2D(10.5,12.1)*Definition->FocusFlameSize);
            FX->SetWorldLocationAndRotation(Mesh->GetSocketLocation(Bone), FRotator::ZeroRotator);
            FX->Activate(true);
            Flames.Add(FX);
        }
    if (Definition->FocusSwordMesh && Definition->FocusSwordMaterial && Mesh->DoesSocketExist(Definition->FocusSwordBone))
    {
        SwordGlow->SetStaticMesh(Definition->FocusSwordMesh);
        auto* Material = UMaterialInstanceDynamic::Create(Definition->FocusSwordMaterial, this);
        Material->SetVectorParameterValue(TEXT("Color"), Definition->FocusColor);
        for (int32 Slot=0; Slot<SwordGlow->GetNumMaterials(); ++Slot) SwordGlow->SetMaterial(Slot, Material);
        SwordGlow->SetWorldTransform(Mesh->GetSocketTransform(Definition->FocusSwordBone));
    }
    if (Definition->FocusTrailNiagara && Mesh->DoesSocketExist(Definition->FocusSwordBone)
        && !Definition->FocusTrailRoot.Equals(Definition->FocusTrailTip))
    {
        SwordTrail->SetAsset(Definition->FocusTrailNiagara);
        SwordTrail->SetVariableLinearColor(TEXT("User.Color"), Definition->FocusTrailColor);
        SwordTrail->SetVariableFloat(TEXT("User.TrailLifetime"), FMath::Clamp(Definition->FocusTrailLifetime, .02f, .5f));
        if (Definition->FocusTrailMaterial)
        {
            auto* Material = UMaterialInstanceDynamic::Create(Definition->FocusTrailMaterial, this);
            FLinearColor Core = Definition->FocusTrailColor * 300.f; Core.A = 1.f;
            Material->SetVectorParameterValue(TEXT("emissive color"), Core);
            SwordTrail->SetVariableMaterial(TEXT("User.TrailMaterial"), Material);
        }
        // Seed the current blade pose before emission; never connect a ribbon to world origin.
        UpdateTrailFrame();
        SwordTrail->Activate(true);
    }
    const float Clock = GetWorld()->GetGameState() ? GetWorld()->GetGameState()->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
    // Relevancy re-entry shows the persistent state, not another activation burst.
    if (!Burst && Definition->FocusStartNiagara && Clock-StartTime < .5f)
    {
        Burst = MakeFX(Definition->FocusStartNiagara);
        Burst->SetRelativeScale3D(Definition->FocusStartScale);
        Burst->Activate(true);
    }
}

void AUmbraFocusVisual::UpdateSourceTransform()
{
    auto* Character = Cast<ACharacter>(GetOwner());
    const auto* Style = Definition ? Definition->FocusSchoolVisuals.Find(AudioSchool) : nullptr;
    if (Character && Style)
        SourceVisual->SetWorldTransform(Style->SourceTransform * Character->GetMesh()->GetSocketTransform(Definition->FocusSwordBone));
}

void AUmbraFocusVisual::UpdateTrailFrame()
{
    auto* Character = Cast<ACharacter>(GetOwner());
    if (!Character || !Definition) return;
    auto* Mesh = Character->GetMesh();
    const FVector Center = Character->GetActorLocation();
    const FTransform BladeTransform = Mesh->GetSocketTransform(Definition->FocusSwordBone);
    const FVector Tip = BladeTransform.TransformPosition(Definition->FocusTrailTip);
    const FVector Root = BladeTransform.TransformPosition(Definition->FocusTrailRoot);
    // The existing ribbon uses local samples: translate its frame with the character,
    // but keep rotation fixed so old samples preserve the actual sword swing.
    SwordTrail->SetWorldLocationAndRotation(Center, FRotator::ZeroRotator);
    SwordTrail->SetWorldScale3D(FVector::OneVector);
    if (auto* Actor = SourceVisual->GetChildActor())
    {
        auto* SourceMesh = Actor->FindComponentByClass<USkeletalMeshComponent>();
        if (!SourceMesh || !SourceMesh->GetSkeletalMeshAsset() || !SwordTrail->GetAsset()) return;
        const auto Bounds = SourceMesh->GetSkeletalMeshAsset()->GetImportedBounds();
        const auto Transform = SourceMesh->GetComponentTransform();
        FVector SourceRoot = Transform.TransformPosition(Bounds.Origin - FVector(0,0,Bounds.BoxExtent.Z));
        FVector SourceTip = Transform.TransformPosition(Bounds.Origin + FVector(0,0,Bounds.BoxExtent.Z));
        // The authored prefab points its +Z tip along the held blade, never radially from the character.
        const FVector Facing = (SourceTip-SourceRoot).GetSafeNormal();
        const FVector LocalTip = SourceTip-Center;
        const float Width = SwordTrail->GetAsset()->GetExposedParameters().GetParameterValue<float>(
            FNiagaraVariable(FNiagaraTypeDefinition::GetFloatDef(),TEXT("User.OrbitTrailWidth")));
        SwordTrail->SetVariablePosition(TEXT("User.OrbitBladePosition"),LocalTip-Facing*(Width*.5f));
        SwordTrail->SetVariablePosition(TEXT("User.OrbitBladeTipPosition"),LocalTip);
        SwordTrail->SetVariableVec3(TEXT("User.OrbitBladeFacing"),Facing);
        const float Dt = FMath::Max(GetWorld()->GetDeltaSeconds(),.001f);
        SwordTrail->SetVariableFloat(TEXT("User.OrbitRibbonSpawnRate"),2.f/Dt);
        SwordTrail->SetVariableVec3(TEXT("User.OrbitBladeVelocity"),bHasPreviousTip ? (LocalTip-PreviousLocalTip)/Dt : FVector::ZeroVector);
        PreviousLocalTip=LocalTip; bHasPreviousTip=true;
        return;
    }
    SwordTrail->SetVariablePosition(TEXT("User.OrbitBladePosition"), (Root+Tip)*.5f-Center);
    SwordTrail->SetVariableVec3(TEXT("User.OrbitBladeFacing"), (Tip-Root).GetSafeNormal());
    SwordTrail->SetVariableFloat(TEXT("User.Trail Width"), FVector::Distance(Root,Tip));
}

void AUmbraFocusVisual::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!IsValid(GetOwner())) { if (HasAuthority()) Destroy(); return; }
    if (!bCreated) CreateVisuals();
    auto* Character = Cast<ACharacter>(GetOwner());
    if (!bCreated || !Character) return;
    auto* Mesh = Character->GetMesh();
    if (NeutralRing)
        NeutralRing->SetWorldLocation((Mesh->DoesSocketExist(TEXT("pelvis")) ? Mesh->GetSocketLocation(TEXT("pelvis")) : Character->GetActorLocation()) + Definition->FocusNeutralLoopOffset);
    // World-up flames follow animated shoulders without lying sideways as the bones rotate.
    SetActorHiddenInGame(!Mesh->IsVisible() || Mesh->bHiddenInGame);
    UpdateSourceTransform();
    if (auto* Actor = SourceVisual->GetChildActor()) Actor->SetActorHiddenInGame(!Mesh->IsVisible() || Mesh->bHiddenInGame);
    for (auto FX : Flames)
        FX->SetWorldLocationAndRotation(Mesh->GetSocketLocation(FX->ComponentTags[0]), FRotator::ZeroRotator);
    if (!bNeutralPresentation) SwordGlow->SetWorldTransform(Mesh->GetSocketTransform(Definition->FocusSwordBone));
    if (SwordTrail->GetAsset())
    {
        const bool bOwnerMeshHidden = !Mesh->IsVisible() || Mesh->bHiddenInGame;
        const bool bReset = FVector::DistSquared(SwordTrail->GetComponentLocation(), Character->GetActorLocation()) > FMath::Square(300.f);
        if (bReset || bOwnerMeshHidden || !SwordTrail->IsActive()) bHasPreviousTip=false;
        UpdateTrailFrame();
        if (bOwnerMeshHidden) SwordTrail->DeactivateImmediate();
        else if (bReset || !SwordTrail->IsActive()) SwordTrail->Activate(true);
    }
    if (Burst && GetGameTimeSinceCreation() > .8f) { Burst->DestroyComponent(); Burst=nullptr; }
}

void AUmbraFocusVisual::MulticastFireHit_Implementation(FVector_NetQuantize Location)
{
    if (bNeutralPresentation || AudioSchool != EUmbraWeaponDamageType::Fire || !Definition || !Definition->FocusHitSound || GetNetMode() == NM_DedicatedServer) return;
    UGameplayStatics::SpawnSoundAtLocation(this, Definition->FocusHitSound, Location, FRotator::ZeroRotator,
        Definition->FocusHitVolume, 1.f, 0.f, Definition->SkillAttenuation, Definition->SkillSoundConcurrency);
}
