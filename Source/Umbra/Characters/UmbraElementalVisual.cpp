#include "Characters/UmbraElementalVisual.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Components/SceneComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

AUmbraElementalVisual::AUmbraElementalVisual()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    SetActorEnableCollision(false);
}

UStaticMeshComponent* AUmbraElementalVisual::MakeMesh(UStaticMesh* Mesh, UMaterialInterface* Material)
{
    if (!Mesh || !Material) return nullptr;
    auto* Part = NewObject<UStaticMeshComponent>(this);
    Part->SetupAttachment(GetRootComponent()); Part->SetStaticMesh(Mesh);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision); Part->SetGenerateOverlapEvents(false);
    Part->SetCastShadow(false); Part->SetReceivesDecals(false);
    for (int32 I = 0; I < Part->GetNumMaterials(); ++I) Part->SetMaterial(I, Material);
    Part->RegisterComponent();
    return Part;
}

void AUmbraElementalVisual::BeginFreeze(AUmbraEnemyCharacter* Enemy)
{
    if (!Enemy || GetNetMode() == NM_DedicatedServer) { Destroy(); return; }
    if (FrozenEnemy.IsValid()) { bThawing = false; return; }
    FrozenEnemy = Enemy; SetActorLocation(Enemy->GetActorLocation());
    AttachToComponent(Enemy->GetRootComponent(), FAttachmentTransformRules::KeepWorldTransform);
    FootZ = -Enemy->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    FrostMID = FrostMaterial ? UMaterialInstanceDynamic::Create(FrostMaterial, this) : nullptr;
    CrystalMID = CrystalMaterial ? UMaterialInstanceDynamic::Create(CrystalMaterial, this) : nullptr;
    TInlineComponentArray<USkeletalMeshComponent*> Meshes(Enemy);
    for (auto* Source : Meshes)
    {
        if (!Source->IsVisible() || !Source->GetSkeletalMeshAsset() || !FrostMID) continue;
        auto* Shell = NewObject<USkeletalMeshComponent>(this);
        Shell->SetupAttachment(Source); Shell->SetSkeletalMeshAsset(Source->GetSkeletalMeshAsset());
        Shell->SetLeaderPoseComponent(Source); Shell->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Shell->SetGenerateOverlapEvents(false); Shell->SetCastShadow(false); Shell->SetReceivesDecals(false);
        for (int32 Slot = 0; Slot < Source->GetNumMaterials(); ++Slot) Shell->SetMaterial(Slot, FrostMID);
        Shell->RegisterComponent();
        // Share the identical-asset cloth pose; EndPlay unbinds this follower (UE 5.8 does not alter the leader).
        Shell->BindClothToLeaderPoseComponent();
        Shells.Add(Shell);
    }
    // Weapon gets its own shell; never replace the source material or highlight overlay.
    TInlineComponentArray<UStaticMeshComponent*> Statics(Enemy);
    for (auto* Source : Statics)
    {
        if (!Source->IsVisible() || !Source->GetStaticMesh() || !FrostMID
            || !Cast<USkeletalMeshComponent>(Source->GetAttachParent())) continue;
        if (auto* Shell = MakeMesh(Source->GetStaticMesh(), FrostMID))
            Shell->AttachToComponent(Source, FAttachmentTransformRules::SnapToTargetIncludingScale);
    }
    auto* Body = Enemy->GetMesh();
    const FName Bones[] = {TEXT("spine_03"), TEXT("upperarm_l"), TEXT("upperarm_r"), TEXT("calf_l"), TEXT("calf_r"), TEXT("pelvis")};
    for (int32 I = 0; I < UE_ARRAY_COUNT(Bones); ++I)
    {
        auto* Crystal = MakeMesh(CrystalMesh, CrystalMID);
        if (!Crystal) continue;
        if (Body->DoesSocketExist(Bones[I]))
        {
            Crystal->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale, Bones[I]);
            Crystal->SetRelativeLocation(FVector(0, I % 2 ? -7.f : 7.f, 0));
        }
        else
        {
            // Bounds-relative fallback remains local, including non-humanoid enemies.
            const float A = I * 2.f * PI / UE_ARRAY_COUNT(Bones);
            Crystal->SetRelativeLocation(FVector(FMath::Cos(A)*23.f, FMath::Sin(A)*23.f, FootZ*.25f + (I%3)*22.f));
        }
        Crystal->SetRelativeRotation(FRotator(I%2 ? -25.f : 25.f, I*63.f, 12.f));
        const float Longest = 2.f * CrystalMesh->GetBounds().BoxExtent.GetMax();
        const float Scale = FMath::Max(1.f, CrystalLength) / FMath::Max(1.f, Longest);
        CrystalScales.Add(FVector(Scale*.65f, Scale*.7f, Scale)); Crystals.Add(Crystal);
    }
    for (int32 I = 0; I < 5; ++I)
    {
        auto* MID = MistMaterial ? UMaterialInstanceDynamic::Create(MistMaterial, this) : nullptr;
        if (auto* Card = MakeMesh(CardMesh, MID)) { Cards.Add(Card); CardMaterials.Add(MID); }
    }
    Tick(0.f);
}

void AUmbraElementalVisual::EndFreeze(bool bImmediate)
{
    if (bImmediate) Destroy(); else bThawing = true;
}

void AUmbraElementalVisual::BeginPoisonFire(FVector Center, float Radius)
{
    bBurst = true; EffectRadius = FMath::Max(1.f, Radius); SetActorLocation(Center);
    RingMID = RingMaterial ? UMaterialInstanceDynamic::Create(RingMaterial, this) : nullptr;
    Ring = MakeMesh(CardMesh, RingMID);
    for (int32 I = 0; I < 14; ++I)
    {
        auto* MID = BurstMaterial ? UMaterialInstanceDynamic::Create(BurstMaterial, this) : nullptr;
        if (auto* Card = MakeMesh(CardMesh, MID)) { Cards.Add(Card); CardMaterials.Add(MID); }
    }
    Tick(0.f);
}

void AUmbraElementalVisual::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds); Age += DeltaSeconds;
    FVector CameraLocation; FRotator CameraRotation;
    if (auto* PC = GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(CameraLocation, CameraRotation);
    if (bBurst)
    {
        const float T = FMath::Clamp(Age / FMath::Max(.1f, BurstDuration), 0.f, 1.f);
        if (T >= 1.f) { Destroy(); return; }
        if (Ring)
        {
            // The thin final ring is the actual damage radius, not a second damage application.
            const float Expand = FMath::Clamp(Age/.16f, .12f, 1.f);
            Ring->SetRelativeScale3D(FVector(EffectRadius/50.f*Expand));
            RingMID->SetScalarParameterValue(TEXT("Opacity"), .75f*(1.f-T));
        }
        for (int32 I = 0; I < Cards.Num(); ++I)
        {
            const float Angle = I*2.f*PI/FMath::Max(1, Cards.Num());
            const float Reach = EffectRadius*(.12f+.60f*T)*(I%2 ? 1.f : .65f);
            Cards[I]->SetRelativeLocation(FVector(FMath::Cos(Angle)*Reach,FMath::Sin(Angle)*Reach,15.f+T*55.f));
            Cards[I]->SetWorldRotation((CameraLocation-Cards[I]->GetComponentLocation()).Rotation()+FRotator(90,0,0));
            const float Size = EffectRadius*.005f*(.42f+.55f*T);
            Cards[I]->SetRelativeScale3D(FVector(Size*.6f,Size,Size));
            const FLinearColor Color = FMath::Lerp(FLinearColor(.14f,.65f,.025f),FLinearColor(2.2f,.24f,.018f),FMath::Clamp(Age/.13f,0.f,1.f));
            CardMaterials[I]->SetVectorParameterValue(TEXT("Tint"),Color);
            CardMaterials[I]->SetScalarParameterValue(TEXT("Opacity"),.72f*FMath::Square(1.f-T));
        }
        return;
    }
    if (!FrozenEnemy.IsValid() || FrozenEnemy->IsDead()) { Destroy(); return; }
    FrostAmount = FMath::Clamp(FrostAmount + DeltaSeconds*(bThawing ? -1.f/FMath::Max(.01f,ThawTime) : 1.f/FMath::Max(.01f,FreezeInTime)),0.f,1.f);
    if (bThawing && FrostAmount <= 0.f) { Destroy(); return; }
    if (FrostMID) FrostMID->SetScalarParameterValue(TEXT("Opacity"),FrostAmount*.65f);
    if (CrystalMID) CrystalMID->SetScalarParameterValue(TEXT("Opacity"),FrostAmount*.8f);
    for (int32 I=0; I<Crystals.Num(); ++I) Crystals[I]->SetRelativeScale3D(CrystalScales[I]*FMath::Max(.02f,FrostAmount));
    for (int32 I=0; I<Cards.Num(); ++I)
    {
        const float Angle = I*2.f*PI/FMath::Max(1,Cards.Num())+Age*.17f;
        Cards[I]->SetRelativeLocation(FVector(FMath::Cos(Angle)*28.f,FMath::Sin(Angle)*28.f,FootZ+14.f+FMath::Sin(Age+I)*5.f));
        Cards[I]->SetWorldRotation((CameraLocation-Cards[I]->GetComponentLocation()).Rotation()+FRotator(90,0,0));
        Cards[I]->SetRelativeScale3D(FVector(.65f,.30f,.30f));
        CardMaterials[I]->SetScalarParameterValue(TEXT("Opacity"),FrostAmount*.14f);
    }
}

void AUmbraElementalVisual::EndPlay(const EEndPlayReason::Type Reason)
{
    for (USkeletalMeshComponent* Shell : Shells) if (IsValid(Shell)) Shell->UnbindClothFromLeaderPoseComponent(true);
    Super::EndPlay(Reason);
}
