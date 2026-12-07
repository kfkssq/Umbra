#include "Camera/UmbraCutawayRegion.h"
#include "Camera/UmbraCameraPresentationComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/StaticMesh.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/SpringArmComponent.h"

AUmbraCutawayRegion::AUmbraCutawayRegion()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickGroup = TG_PostUpdateWork;
    Region = CreateDefaultSubobject<UBoxComponent>(TEXT("Region"));
    SetRootComponent(Region);
    Region->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Region->SetBoxExtent(FVector(1000.f));
    Region->SetHiddenInGame(true);
}

void AUmbraCutawayRegion::BeginPlay()
{
    Super::BeginPlay();
    EffectiveHeight = CutHeight;
    RegisterMeshes();
}

void AUmbraCutawayRegion::RegisterMeshes()
{
    const FBox Box = Region->Bounds.GetBox();
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (It->ActorHasTag(TEXT("UmbraCameraKeep"))) continue;
        TInlineComponentArray<UStaticMeshComponent*> Meshes(*It);
        for (auto* Mesh : Meshes)
        {
            // Instance groups can span several rooms. They require per-instance authoring, not whole-group replacement.
            if (!Mesh->GetStaticMesh() || Cast<UInstancedStaticMeshComponent>(Mesh) || Managed.Contains(Mesh)
                || Mesh->ComponentHasTag(TEXT("UmbraCameraKeep")) || Mesh->ComponentHasTag(TEXT("UmbraCameraManaged"))
                || !Box.Intersect(Mesh->Bounds.GetBox())) continue;
            bool bAllSlotsSupported=Mesh->GetNumMaterials()>0;
            for (int32 Index=0; Index<Mesh->GetNumMaterials(); ++Index)
                if (!MaterialVariants.Contains(Mesh->GetMaterial(Index))) bAllSlotsSupported=false;
            if (!bAllSlotsSupported) continue;
            const FString MeshName=Mesh->GetStaticMesh()->GetName();
            const bool bWholeRoof=MeshName.Contains(TEXT("_Ceiling")) || MeshName.Contains(TEXT("_Roof_"));
            bool bAdded = false;
            for (int32 Index=0; Index<Mesh->GetNumMaterials(); ++Index)
            {
                UMaterialInterface* Original = Mesh->GetMaterial(Index);
                const auto* Variant = MaterialVariants.Find(Original);
                if (!Variant || !*Variant) continue;
                auto* Dynamic = UMaterialInstanceDynamic::Create(*Variant, this);
                if (!Dynamic) continue;
                Dynamic->SetScalarParameterValue(TEXT("UmbraCutFade"), 0.f);
                Dynamic->SetScalarParameterValue(TEXT("UmbraCutWholeRoof"), bWholeRoof ? 1.f : 0.f);
                FUmbraCutawayMaterialSlot Entry;
                Entry.Mesh=Mesh; Entry.Original=Original; Entry.Dynamic=Dynamic; Entry.Slot=Index;
                Slots.Add(Entry);
                Mesh->SetMaterial(Index, Dynamic);
                bAdded = true;
            }
            if (bAdded)
            {
                Mesh->ComponentTags.AddUnique(TEXT("UmbraCameraManaged"));
                Managed.Add(Mesh);
                if (bWholeRoof) WholeRoofs.Add(Mesh);
            }
        }
    }
}

void AUmbraCutawayRegion::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC = GetWorld()->GetFirstPlayerController();
    APawn* Pawn = PC ? PC->GetPawn() : nullptr;
    const auto* Presentation = PC ? PC->FindComponentByClass<UUmbraCameraPresentationComponent>() : nullptr;
    const bool bValidView = bEnabled && PC && PC->IsLocalController() && Pawn && PC->GetViewTarget()==Pawn
        && Presentation && Presentation->bEnableRoofCutaway;
    const auto* Boom=Pawn ? Pawn->FindComponentByClass<USpringArmComponent>() : nullptr;
    const FVector Focus=Pawn ? (Boom && !Boom->GetAttachParent() ? Boom->GetComponentLocation() : Pawn->GetActorLocation()) : FVector::ZeroVector;
    const FBox Box = Region->Bounds.GetBox();
    bOccupied = bValidView && Box.ExpandBy(bOccupied ? ExitMargin : 0.f).IsInsideOrOn(Focus);
    Fade = FMath::FInterpConstantTo(Fade, bOccupied ? 1.f : 0.f, DeltaSeconds, 1.f/FMath::Max(.05f,FadeDuration));
    // Preserve raised ground: cut above the current avatar, not through the floor on an ascending passage.
    if (bValidView) EffectiveHeight = FMath::FInterpTo(EffectiveHeight,FMath::Max(CutHeight,float(Focus.Z+140.f)),DeltaSeconds,8.f);
    if (bValidView && PC->PlayerCameraManager)
    {
        ViewPosition=PC->PlayerCameraManager->GetCameraLocation();
        FocusPosition=Focus;
    }
    ScanElapsed += DeltaSeconds;
    if (ScanElapsed >= 2.f) { RegisterMeshes(); ScanElapsed = 0.f; }
    const FVector Center=Box.GetCenter(), Extent=Box.GetExtent();
    for (auto& Entry : Slots)
    {
        if (!IsValid(Entry.Mesh) || !Entry.Dynamic) continue;
        Entry.Dynamic->SetVectorParameterValue(TEXT("UmbraCutCenter"),FLinearColor(Center.X,Center.Y,Center.Z,1));
        Entry.Dynamic->SetVectorParameterValue(TEXT("UmbraCutExtent"),FLinearColor(Extent.X,Extent.Y,Extent.Z,1));
        Entry.Dynamic->SetScalarParameterValue(TEXT("UmbraCutHeight"),EffectiveHeight);
        Entry.Dynamic->SetScalarParameterValue(TEXT("UmbraCutFade"),Fade);
        Entry.Dynamic->SetVectorParameterValue(TEXT("UmbraCutCamera"),FLinearColor(ViewPosition.X,ViewPosition.Y,ViewPosition.Z,1));
        Entry.Dynamic->SetVectorParameterValue(TEXT("UmbraCutFocus"),FLinearColor(FocusPosition.X,FocusPosition.Y,FocusPosition.Z,1));
    }
}

bool AUmbraCutawayRegion::ClipsPoint(const UPrimitiveComponent* Mesh, const FVector& Point) const
{
    const auto* StaticMesh = Cast<UStaticMeshComponent>(Mesh);
    if (!StaticMesh || !Managed.Contains(TWeakObjectPtr<UStaticMeshComponent>(const_cast<UStaticMeshComponent*>(StaticMesh)))) return false;
    const FBox Box=Region->Bounds.GetBox();
    // Match the fully removed interior of the shader; do not click through its feathered edge.
    if (Fade<.99f || !Box.ExpandBy(-80.f).IsInsideOrOn(Point)) return false;
    if (WholeRoofs.Contains(TWeakObjectPtr<UStaticMeshComponent>(const_cast<UStaticMeshComponent*>(StaticMesh))) && Point.Z>EffectiveHeight+40.f) return true;
    const FVector Ray=FocusPosition-ViewPosition;
    const float Depth=FVector::DotProduct(Point-ViewPosition,Ray)/FMath::Max(1.,Ray.SizeSquared());
    if (Depth>1.f) return false; // Retain the wall behind the focus plane, including during the feathered transition.
    const float T=FMath::Clamp(Depth,0.f,1.f);
    const float Radius=FMath::Lerp(180.f,420.f,T);
    return Point.Z>FocusPosition.Z-20.f && FVector::Dist(Point,ViewPosition+Ray*T)<Radius-60.f;
}

bool AUmbraCutawayRegion::TraceVisible(UWorld* World, FHitResult& Hit, const FVector& Start, const FVector& End,
    const FCollisionQueryParams& Query, const FCollisionObjectQueryParams* Objects)
{
    FVector From=Start;
    const FVector Direction=(End-Start).GetSafeNormal();
    FCollisionQueryParams VisibleQuery=Query;
    for (TActorIterator<AUmbraCutawayRegion> It(World); It; ++It)
        if (It->Fade>.01f) { VisibleQuery.bTraceComplex=true; break; }
    for (int32 Attempt=0; Attempt<32; ++Attempt)
    {
        const bool bHit=Objects ? World->LineTraceSingleByObjectType(Hit,From,End,*Objects,VisibleQuery)
            : World->LineTraceSingleByChannel(Hit,From,End,ECC_Visibility,VisibleQuery);
        if (!bHit) return false;
        bool bClipped=false;
        for (TActorIterator<AUmbraCutawayRegion> It(World); It; ++It)
            if (It->ClipsPoint(Hit.GetComponent(),Hit.ImpactPoint)) { bClipped=true; break; }
        if (!bClipped) return true;
        const FVector Next=Hit.ImpactPoint+Direction*2.f;
        if (FVector::DotProduct(Next-From,Direction)<.01f || FVector::DotProduct(End-Next,Direction)<=0.f) return false;
        From=Next;
    }
    Hit=FHitResult();
    return false;
}

void AUmbraCutawayRegion::EndPlay(const EEndPlayReason::Type Reason)
{
    for (auto& Entry : Slots)
        if (IsValid(Entry.Mesh))
        {
            if (Entry.Mesh->GetMaterial(Entry.Slot)==Entry.Dynamic) Entry.Mesh->SetMaterial(Entry.Slot,Entry.Original);
            Entry.Mesh->ComponentTags.Remove(TEXT("UmbraCameraManaged"));
        }
    Slots.Reset(); Managed.Reset(); WholeRoofs.Reset();
    Super::EndPlay(Reason);
}
