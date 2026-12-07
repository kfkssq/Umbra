#include "Audio/UmbraAudioComponent.h"
#include "Umbra.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "Audio/UmbraAudioSubsystem.h"
#include "GameFramework/Pawn.h"
#include "Player/UmbraPlayerState.h"
#include "Engine/World.h"

UUmbraAudioComponent::UUmbraAudioComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostPhysics;
	SetIsReplicatedByDefault(true);
}

UUmbraAudioComponent* UUmbraAudioComponent::Find(const AActor* Actor)
{
	return IsValid(Actor) ? Actor->FindComponentByClass<UUmbraAudioComponent>() : nullptr;
}

FUmbraAudioContext UUmbraAudioComponent::GetContext() const
{
	FUmbraAudioContext Context;
	Context.CharacterType = CharacterType;
	Context.Weapon = DefaultWeapon;
	Context.Surface = HitSurface;
	const APawn* Pawn = Cast<APawn>(GetOwner());
	const AUmbraPlayerState* State = Pawn ? Pawn->GetPlayerState<AUmbraPlayerState>() : nullptr;
	if (State && State->GetEquipmentComponent())
	{
		for (const FUmbraEquippedItem& Item : State->GetEquipmentComponent()->GetSnapshot().Items)
			if (Item.Slot == EUmbraEquipmentSlot::MainHand && IsValid(Item.Definition))
			{
				Context.Weapon = Item.Definition->WeaponType;
				break;
			}
	}
	return Context;
}

void UUmbraAudioComponent::PlayLocal(EUmbraAudioEvent Event, FUmbraAudioContext Context, FVector Location)
{
	if (!GetWorld() || !GetOwner() || GetWorld()->GetNetMode() == NM_DedicatedServer) return;
	if (auto* Audio = GetWorld()->GetSubsystem<UUmbraAudioSubsystem>())
		Audio->Play(GetOwner(), Event, Context, Location, LibraryOverride);
}

void UUmbraAudioComponent::PlayAuthority(EUmbraAudioEvent Event, FUmbraAudioContext Context, FVector Location)
{
	if (!GetOwner() || !GetOwner()->HasAuthority() || !GetOwner()->HasActorBegunPlay()) return;
	if (Event == EUmbraAudioEvent::Death)
	{
		if (bDeathSent) return;
		bDeathSent = true;
	}
	MulticastAudio(Event, Context, Location);
}

float UUmbraAudioComponent::RegisterDamagePitch(bool bCritical)
{
	if (!GetWorld() || !GetOwner() || !GetOwner()->HasAuthority()) return 1.f;
	return CriticalPitchState.Advance(bCritical, GetWorld()->GetTimeSeconds(),
		FMath::Clamp(CriticalChainWindow, 0.1f, 5.f), FMath::Clamp(CriticalPitchStep, 0.f, 0.05f),
		FMath::Clamp(CriticalPitchCap, 1.f, 1.2f));
}

bool UUmbraAudioComponent::ConsumeCriticalCue()
{
	return GetWorld() && GetOwner() && GetOwner()->HasAuthority()
		&& CriticalPitchState.ConsumeCue(GetWorld()->GetTimeSeconds());
}

void UUmbraAudioComponent::MulticastAudio_Implementation(EUmbraAudioEvent Event, FUmbraAudioContext Context, FVector_NetQuantize Location)
{
	PlayLocal(Event, Context, Location);
}

void UUmbraAudioComponent::BeginPlay()
{
    Super::BeginPlay();
    auto* Character=Cast<ACharacter>(GetOwner());
    SetComponentTickEnabled(bFootContactSteps && Character && GetNetMode()!=NM_DedicatedServer);
    if (Character) AddTickPrerequisiteComponent(Character->GetMesh());
    FeetArmed.Init(false,FootBones.Num());
    if (GetOwner()) PreviousFootOwnerPosition=GetOwner()->GetActorLocation();
}
void UUmbraAudioComponent::TickComponent(float Dt,ELevelTick Type,FActorComponentTickFunction* Function)
{
    Super::TickComponent(Dt,Type,Function);
    auto* Character=Cast<ACharacter>(GetOwner());
    if (!bFootContactSteps || !Character) return;
    auto* Mesh=Character->GetMesh();
    const FVector Position=Character->GetActorLocation();
    const bool bTeleported=FVector::DistSquared(Position,PreviousFootOwnerPosition)>FMath::Square(150.f);
    PreviousFootOwnerPosition=Position;
    if (FeetArmed.Num()!=FootBones.Num()) FeetArmed.Init(false,FootBones.Num());
    if (bTeleported || !Character->GetCharacterMovement()->IsMovingOnGround()
        || Character->GetVelocity().SizeSquared2D()<FMath::Square(15.f) || !Mesh->IsVisible() || Mesh->bHiddenInGame)
    { for (int32 I=0;I<FeetArmed.Num();++I) FeetArmed[I]=false; return; }
    FCollisionQueryParams Query(SCENE_QUERY_STAT(UmbraFootContact),false,Character);
    Query.bReturnPhysicalMaterial=true;
    const float Contact=FMath::Clamp(FootContactHeight,0.f,20.f);
    const float Lift=FMath::Max(Contact+3.f,FootLiftHeight);
    for (int32 I=0;I<FootBones.Num();++I)
    {
        if (!Mesh->DoesSocketExist(FootBones[I])) continue;
        const FVector Foot=Mesh->GetSocketLocation(FootBones[I]);
        FHitResult Hit;
        if (!GetWorld()->LineTraceSingleByChannel(Hit,Foot+FVector(0,0,40),Foot-FVector(0,0,100),ECC_Visibility,Query)
            || Hit.ImpactNormal.Z<.5f) { FeetArmed[I]=false; continue; }
        const float Height=Foot.Z-Hit.ImpactPoint.Z;
        if (Height>Lift) FeetArmed[I]=true;
        if (FeetArmed[I] && Height<=Contact)
        {
            FeetArmed[I]=false;
            const double Now=GetWorld()->GetTimeSeconds();
            if (Now-LastFootTime<.09) continue;
            LastFootTime=Now;
            auto Context=GetContext(); Context.Surface=UPhysicalMaterial::DetermineSurfaceType(Hit.PhysMaterial.Get());
            PlayLocal(EUmbraAudioEvent::Footstep,Context,Hit.ImpactPoint);
            UE_LOG(LogUmbra,Verbose,TEXT("FootContact foot=%s height=%.2f speed=%.1f time=%.3f"),*FootBones[I].ToString(),Height,Character->GetVelocity().Size2D(),Now);
        }
    }
}

void UUmbraAudioComponent::PlayDamageAuthority(const TArray<FUmbraAudioContext>& Layers, FVector Location)
{
	if (GetOwner() && GetOwner()->HasAuthority() && GetOwner()->HasActorBegunPlay() && !Layers.IsEmpty()) MulticastDamageAudio(Layers, Location);
}
void UUmbraAudioComponent::MulticastDamageAudio_Implementation(const TArray<FUmbraAudioContext>& Layers, FVector_NetQuantize Location)
{
	for (const auto& Layer : Layers) PlayLocal(EUmbraAudioEvent::DamageImpact, Layer, Location);
}
