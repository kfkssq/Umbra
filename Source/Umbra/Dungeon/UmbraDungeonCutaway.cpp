#include "Dungeon/UmbraDungeonCutaway.h"
#include "Camera/PlayerCameraManager.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Components/PrimitiveComponent.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

AUmbraDungeonCutaway::AUmbraDungeonCutaway()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickInterval = 0.04f;
    PrimaryActorTick.TickGroup = TG_PostUpdateWork;
}

void AUmbraDungeonCutaway::BeginPlay()
{
    Super::BeginPlay();
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (!It->ActorHasTag(OccluderTag)) continue;
        TInlineComponentArray<UPrimitiveComponent*> Components(*It);
        for (UPrimitiveComponent* Component : Components)
        {
            Entries.Add({Component, Component->bHiddenInGame != 0, false});
        }
    }
}

void AUmbraDungeonCutaway::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
    if (!PC || !PC->GetPawn() || !PC->PlayerCameraManager) return;
    const FVector Player = PC->GetPawn()->GetActorLocation();
    const FVector Camera = PC->PlayerCameraManager->GetCameraLocation();
    TArray<FVector, TInlineAllocator<32>> Targets;
    Targets.Add(Player - FVector(0,0,65));
    Targets.Add(Player + FVector(0,0,50));
    for (TActorIterator<AUmbraEnemyCharacter> It(GetWorld()); It; ++It)
    {
        if (FVector::DistSquared(It->GetActorLocation(), Player) <= FMath::Square(CombatRadius))
            Targets.Add(It->GetActorLocation() - FVector(0,0,65));
    }
    for (FEntry& Entry : Entries)
    {
        UPrimitiveComponent* Component = Entry.Component.Get();
        if (!Component || Entry.bOriginallyHidden) continue;
        // A small release margin avoids flashing at the edge while orbiting.
        const FBox Box = Component->Bounds.GetBox().ExpandBy(Clearance + (Entry.bCut ? 35.f : 0.f));
        bool bCut = false;
        for (const FVector& Target : Targets)
        {
            if (FMath::LineBoxIntersection(Box, Camera, Target, Target-Camera))
            {
                bCut = true;
                break;
            }
        }
        if (bCut != Entry.bCut)
        {
            Component->SetHiddenInGame(bCut);
            Entry.bCut = bCut;
        }
    }
}

void AUmbraDungeonCutaway::EndPlay(const EEndPlayReason::Type Reason)
{
    for (const FEntry& Entry : Entries)
        if (UPrimitiveComponent* Component = Entry.Component.Get())
            Component->SetHiddenInGame(Entry.bOriginallyHidden);
    Super::EndPlay(Reason);
}
