#include "Interaction/UmbraServiceActor.h"
#include "Items/UmbraItemGeneration.h"
#include "Umbra.h"
#include "Animation/AnimSequence.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Pawn.h"
#include "Sound/SoundBase.h"
#include "Components/BoxComponent.h"
#include "Components/WidgetComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Widgets/Images/SImage.h"
#include "Interaction/UmbraServiceAnimInstance.h"

AUmbraServiceActor::AUmbraServiceActor()
{
    bReplicates = true;
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = false;
    MerchantInventory = CreateDefaultSubobject<UUmbraInventoryComponent>(TEXT("MerchantInventory"));
    RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    CharacterMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("CharacterMesh"));
    CharacterMesh->SetupAttachment(RootComponent);
    PropMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PropMesh"));
    PropMesh->SetupAttachment(RootComponent);
    PropBlocker = CreateDefaultSubobject<UBoxComponent>(TEXT("PropBlocker"));
    PropBlocker->SetupAttachment(PropMesh);
    PropBlocker->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    PropBlocker->SetCollisionObjectType(ECC_WorldStatic);
    PropBlocker->SetCollisionResponseToAllChannels(ECR_Ignore);
    PropBlocker->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    PropBlocker->CanCharacterStepUpOn = ECB_No;
    PropBlocker->SetCanEverAffectNavigation(true);
    PropMesh->CanCharacterStepUpOn = ECB_No;
    ConversationIndicator = CreateDefaultSubobject<UWidgetComponent>(TEXT("ConversationIndicator"));
    ConversationIndicator->SetupAttachment(RootComponent);
    ConversationIndicator->SetWidgetSpace(EWidgetSpace::Screen);
    ConversationIndicator->SetDrawSize(FVector2D(32.f, 32.f));
    ConversationIndicator->SetRelativeLocation(FVector(0.f, 0.f, 220.f));
    ConversationIndicator->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    ConversationIndicator->SetVisibility(false);
    for (UMeshComponent* Mesh : {static_cast<UMeshComponent*>(CharacterMesh), static_cast<UMeshComponent*>(PropMesh)})
    {
        Mesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Mesh->SetCollisionObjectType(ECC_WorldDynamic);
        Mesh->SetCollisionResponseToAllChannels(ECR_Ignore);
        Mesh->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
        Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
        Mesh->SetCanEverAffectNavigation(true);
    }
    Voice = CreateDefaultSubobject<UAudioComponent>(TEXT("Voice"));
    Voice->SetupAttachment(RootComponent);
    Voice->bAutoActivate = false;
    // Voice is local to the interacting player; avoid camera-distance attenuation in top-down view.
    Voice->bAllowSpatialization = false;
    bReplicates = true;
    SetCanBeDamaged(false);
}

void AUmbraServiceActor::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    const UStaticMesh* Mesh = PropMesh->GetStaticMesh();
    if (bBlockPropWalking && Mesh)
    {
        const FBoxSphereBounds Bounds = Mesh->GetBounds();
        PropBlocker->SetRelativeLocation(Bounds.Origin);
        PropBlocker->SetBoxExtent(Bounds.BoxExtent);
    }
    PropBlocker->SetCollisionEnabled(bBlockPropWalking && Mesh ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

void AUmbraServiceActor::SetConversationActive(APawn* Player)
{
    const bool bActive = IsValid(Player) && CharacterMesh->GetSkeletalMeshAsset();
    bConversationActive = bActive;
    if (bActive)
    {
        if (!RotationBeforeConversation.IsSet()) RotationBeforeConversation = GetActorRotation();
        const FVector Direction = Player->GetActorLocation() - GetActorLocation();
        DesiredConversationRotation = GetActorRotation();
        if (!Direction.IsNearlyZero())
            DesiredConversationRotation.Yaw = Direction.Rotation().Yaw + ConversationYawOffset;
    }
    else if (RotationBeforeConversation.IsSet())
    {
        DesiredConversationRotation = RotationBeforeConversation.GetValue();
    }
    ConversationIndicator->SetVisibility(bActive && ConversationIcon);
    // Finish the current footstep before changing direction on close/reopen.
    if (RotationBeforeConversation.IsSet() && !IsActorTickEnabled()) StartConversationTurn();
}

void AUmbraServiceActor::StartConversationTurn()
{
    TurnStartRotation = GetActorRotation();
    TurnYawDelta = FMath::FindDeltaAngleDegrees(TurnStartRotation.Yaw, DesiredConversationRotation.Yaw);
    const float Angle = FMath::Abs(TurnYawDelta);
    if (Angle < 1.f)
    {
        CurrentTurnAnimation = nullptr;
        SetActorTickEnabled(false);
        if (!bConversationActive) RotationBeforeConversation.Reset();
        return;
    }
    TurnElapsed = 0.f;
    TurnDuration = FMath::Clamp(Angle / FMath::Max(30.f, ConversationTurnSpeed), .55f, 1.4f);
    CurrentTurnAnimation = Angle < 15.f ? nullptr : (TurnYawDelta < 0.f
        ? (Angle > 135.f ? TurnLeft180 : TurnLeft90) : (Angle > 135.f ? TurnRight180 : TurnRight90));
    SetActorTickEnabled(true);
}

void AUmbraServiceActor::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    TurnElapsed = FMath::Min(TurnElapsed + DeltaSeconds, TurnDuration);
    const float T = GetTurnProgress();
    // Quintic easing gives zero speed and acceleration at both ends.
    const float Alpha = T*T*T*(T*(T*6.f-15.f)+10.f);
    FRotator Rotation = TurnStartRotation;
    Rotation.Yaw += TurnYawDelta * Alpha;
    SetActorRotation(Rotation);
    if (T >= 1.f) StartConversationTurn();
}

void AUmbraServiceActor::BeginPlay()
{
    Super::BeginPlay();
    ConversationBrush.SetResourceObject(ConversationIcon);
    ConversationBrush.ImageSize = FVector2D(32.f, 32.f);
    ConversationIndicator->SetSlateWidget(SNew(SImage).Image(&ConversationBrush).Visibility(EVisibility::HitTestInvisible));
    if (HasAuthority()) for (const auto& Row : InitialStock)
    {
        if (!Row.Definition || Row.Quantity <= 0) continue;
        for (int32 I = 0; I < FMath::Min(Row.Quantity, 96); ++I)
        {
            FUmbraItemInstance Item; FString Error;
            FUmbraGenerationContext Context; Context.SourceLevel = FMath::Max(1, Row.Definition->ItemLevel);
            const bool Created = Row.Definition->GenerationProfile
                ? UmbraItemGeneration::Generate(this, Row.Definition, Context, FMath::Rand(), FGuid::NewGuid(), Item, Error)
                : FUmbraItemInstance::Create(this, Row.Definition, FGuid::NewGuid(), Item);
            if (!Created) { UE_LOG(LogUmbra, Error, TEXT("Merchant stock generation failed: %s %s"), *GetNameSafe(Row.Definition), *Error); break; }
            if (Item.CanStack()) Item.Quantity = Row.Quantity;
            if (MerchantInventory->AddInstance(Item) != EUmbraInventoryResult::Success) UE_LOG(LogUmbra, Error, TEXT("Merchant stock grant failed: %s"), *GetNameSafe(Row.Definition));
            if (Item.CanStack()) break;
        }
    }
    SetServiceHighlighted(false);
    if (IdleAnimation && CharacterMesh->GetSkeletalMeshAsset())
    {
        CharacterMesh->SetAnimInstanceClass(UUmbraServiceAnimInstance::StaticClass());
        CharacterMesh->AddTickPrerequisiteActor(this);
    }
}

void AUmbraServiceActor::SetServiceHighlighted(bool bHighlighted)
{
    for (UMeshComponent* Mesh : {static_cast<UMeshComponent*>(CharacterMesh), static_cast<UMeshComponent*>(PropMesh)})
        Mesh->SetOverlayMaterial(bHighlighted ? HoverMaterial : nullptr);
}

bool AUmbraServiceActor::IsInInteractionRange(const APawn* Player) const
{
    return IsValid(Player) && FVector::DistSquared(Player->GetActorLocation(), GetActorLocation())
        <= FMath::Square(FMath::Max(100.f, InteractionRange));
}

bool AUmbraServiceActor::PlayServiceVoice(USoundBase* Sound)
{
    if (!Sound || GetNetMode() == NM_DedicatedServer || Voice->IsPlaying() || GetWorld()->GetTimeSeconds() < NextVoiceTime) return false;
    Voice->SetSound(Sound);
    Voice->SetVolumeMultiplier(VoiceVolume);
    Voice->Play();
    NextVoiceTime = GetWorld()->GetTimeSeconds() + FMath::Max(0.f, VoiceCooldown);
    return true;
}

void AUmbraServiceActor::EndPlay(const EEndPlayReason::Type Reason)
{
    ConversationIndicator->SetVisibility(false);
    SetActorTickEnabled(false);
    CurrentTurnAnimation = nullptr;
    RotationBeforeConversation.Reset();
    Voice->Stop();
    SetServiceHighlighted(false);
    Super::EndPlay(Reason);
}
