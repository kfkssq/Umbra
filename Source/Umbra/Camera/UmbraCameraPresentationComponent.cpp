#include "Camera/UmbraCameraPresentationComponent.h"
#include "UmbraPlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/SpringArmComponent.h"

UUmbraCameraPresentationComponent::UUmbraCameraPresentationComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

void UUmbraCameraPresentationComponent::SyncPawn()
{
    auto* PC = Cast<AUmbraPlayerController>(GetOwner());
    auto* Pawn = PC ? Cast<AUmbraPlayerCharacter>(PC->GetPawn()) : nullptr;
    if (CameraPawn.Get() == Pawn) return;
    RestoreCutaways();
    CameraPawn = Pawn;
    if (!Pawn || !Pawn->GetCameraBoom()) return;
    // Capture after Blueprint defaults/construction, never assume the native 900 cm value.
    const TWeakObjectPtr<AUmbraPlayerCharacter> Key(Pawn);
    if (!PawnMediumDistances.Contains(Key)) PawnMediumDistances.Add(Key, Pawn->GetCameraBoom()->TargetArmLength);
    MediumDistance = PawnMediumDistances[Key];
    ZoomStart = Pawn->GetCameraBoom()->TargetArmLength;
    ZoomElapsed = 0.f;
}

void UUmbraCameraPresentationComponent::StepZoom(int32 Direction)
{
    auto* PC = Cast<AUmbraPlayerController>(GetOwner());
    if (!PC || !PC->IsLocalController() || PC->IsCharacterMenuOpen() || Direction == 0) return;
    SyncPawn();
    auto* Pawn = CameraPawn.Get();
    if (!Pawn || !Pawn->GetCameraBoom()) return;
    const int32 Next = FMath::Clamp(ZoomTier + (Direction > 0 ? 1 : -1), 0, 2);
    if (Next == ZoomTier) return;
    ZoomTier = Next;
    ZoomStart = Pawn->GetCameraBoom()->TargetArmLength;
    ZoomElapsed = 0.f;
}

void UUmbraCameraPresentationComponent::RefreshCandidates()
{
    Candidates.Reset();
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag(TEXT("UmbraCameraKeep"))) continue;
        TInlineComponentArray<UStaticMeshComponent*> Meshes(*It);
        for (auto* Mesh : Meshes)
        {
            if (!Mesh->GetStaticMesh() || Mesh->ComponentHasTag(TEXT("UmbraCameraKeep")) || Mesh->ComponentHasTag(TEXT("UmbraCameraManaged"))) continue;
            const FString Path = Mesh->GetStaticMesh()->GetPathName();
            const FString Name = Mesh->GetStaticMesh()->GetName();
            const bool bKnownRoof = bRecognizeTheDungeonsRoofs && Path.StartsWith(TEXT("/Game/Asset/TheDungeons_MGS/"))
                && (Name.Contains(TEXT("_Ceiling")) || Name.Contains(TEXT("_Roof_"))
                    // The vendor builds the ceiling rim separately; it can still cover the avatar after the vault cuts.
                    || Name.Contains(TEXT("_Trim_")) || Name.Contains(TEXT("_Column_")));
            if (bKnownRoof || It->ActorHasTag(TEXT("UmbraCameraRoof")) || Mesh->ComponentHasTag(TEXT("UmbraCameraRoof")))
                Candidates.Add(Mesh);
        }
    }
}

void UUmbraCameraPresentationComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction)
{
    Super::TickComponent(DeltaTime, TickType, TickFunction);
    auto* PC = Cast<AUmbraPlayerController>(GetOwner());
    if (!PC || !PC->IsLocalController()) return;
    SyncPawn();
    auto* Pawn = CameraPawn.Get();
    if (!Pawn || !Pawn->GetCameraBoom() || PC->GetViewTarget() != Pawn) { RestoreCutaways(); return; }
    const float Multiplier = ZoomTier == 0 ? FMath::Clamp(NearMultiplier,.2f,.99f) : ZoomTier == 2 ? FMath::Clamp(FarMultiplier,1.01f,2.f) : 1.f;
    ZoomElapsed += DeltaTime;
    const float Alpha = FMath::Clamp(ZoomElapsed / FMath::Max(.01f,ZoomDuration),0.f,1.f);
    Pawn->GetCameraBoom()->TargetArmLength = FMath::Lerp(ZoomStart,MediumDistance*Multiplier,Alpha*Alpha*(3.f-2.f*Alpha));
    if (!bEnableRoofCutaway || !PC->PlayerCameraManager) { RestoreCutaways(); return; }
    ScanElapsed += DeltaTime;
    if (ScanElapsed >= 1.f) { RefreshCandidates(); ScanElapsed = 0.f; }
    // Recovery detaches the boom to keep the view grounded while the avatar is airborne/hidden.
    const FVector Target = Pawn->GetCameraBoom()->GetAttachParent() ? Pawn->GetActorLocation() : Pawn->GetCameraBoom()->GetComponentLocation();
    const FVector Camera = PC->PlayerCameraManager->GetCameraLocation();
    const double Now = GetWorld()->GetTimeSeconds();
    TSet<TWeakObjectPtr<UPrimitiveComponent>> Blocking;
    for (const auto& Weak : Candidates)
    {
        auto* Mesh = Weak.Get();
        if (!Mesh || Mesh->ComponentHasTag(TEXT("UmbraCameraManaged")) || !Mesh->IsRegistered() || !Mesh->IsVisible() || Mesh->bHiddenInGame || Mesh->GetOwner()->IsHidden()) continue;
        const FBox Bounds = Mesh->Bounds.GetBox();
        // Do not cut lower floors/roof pieces that are being used as the player's ground.
        if (Bounds.Max.Z <= Target.Z + 80.f) continue;
        const FBox Expanded = Bounds.ExpandBy(FMath::Max(0.f,Clearance));
        if (!FMath::LineBoxIntersection(Expanded,Camera,Target,Target-Camera)) continue;
        Blocking.Add(Mesh);
        if (!HiddenByUs.Contains(Mesh) && !PC->HiddenPrimitiveComponents.Contains(Mesh))
        {
            PC->HiddenPrimitiveComponents.Add(Mesh);
            HiddenByUs.Add(Mesh,Now);
        }
        if (double* Seen = HiddenByUs.Find(Mesh)) *Seen = Now;
    }
    for (auto It = HiddenByUs.CreateIterator(); It; ++It)
        if (!It.Key().IsValid() || (!Blocking.Contains(It.Key()) && Now-It.Value() >= FMath::Max(0.f,RestoreDelay)))
        {
            PC->HiddenPrimitiveComponents.Remove(It.Key());
            It.RemoveCurrent();
        }
}

void UUmbraCameraPresentationComponent::AddCursorIgnoredComponents(FCollisionQueryParams& Query) const
{
    for (const auto& Entry : HiddenByUs) if (auto* Component = Entry.Key.Get()) Query.AddIgnoredComponent(Component);
}

void UUmbraCameraPresentationComponent::RestoreCutaways()
{
    if (auto* PC = Cast<AUmbraPlayerController>(GetOwner()))
        for (const auto& Entry : HiddenByUs) PC->HiddenPrimitiveComponents.Remove(Entry.Key);
    HiddenByUs.Reset();
}

void UUmbraCameraPresentationComponent::EndPlay(const EEndPlayReason::Type Reason)
{
    RestoreCutaways();
    Super::EndPlay(Reason);
}
