#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Inventory/UmbraInventoryComponent.h"
#include "Styling/SlateBrush.h"
#include "UmbraServiceActor.generated.h"

USTRUCT(BlueprintType)
struct FUmbraMerchantStockRow
{
 GENERATED_BODY()
 UPROPERTY(EditAnywhere, BlueprintReadWrite) TObjectPtr<UUmbraItemDefinition> Definition;
 UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ClampMin="1")) int32 Quantity = 1;
};

class USkeletalMeshComponent;
class UStaticMeshComponent;
class UAudioComponent;
class UAnimSequence;
class USoundBase;
class UUserWidget;
class UMaterialInterface;
class AUmbraPlayerController;
class UWidgetComponent;
class UBoxComponent;
class UTexture2D;

/** Neutral service presentation. UI owns its contents; this actor owns no economy rules. */
UCLASS()
class UMBRA_API AUmbraServiceActor : public AActor
{
    GENERATED_BODY()
public:
    AUmbraServiceActor();
    virtual void OnConstruction(const FTransform& Transform) override;
    void SetConversationActive(APawn* Player);
    virtual void Tick(float DeltaSeconds) override;
    UAnimSequence* GetCurrentTurnAnimation() const { return CurrentTurnAnimation; }
    float GetTurnProgress() const { return TurnDuration > 0.f ? FMath::Clamp(TurnElapsed / TurnDuration, 0.f, 1.f) : 1.f; }
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Turn") TObjectPtr<UAnimSequence> TurnLeft90;
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Turn") TObjectPtr<UAnimSequence> TurnRight90;
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Turn") TObjectPtr<UAnimSequence> TurnLeft180;
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Turn") TObjectPtr<UAnimSequence> TurnRight180;
    /** Average degrees per second; easing applies within a 0.55-1.4 second turn. */
    UPROPERTY(EditDefaultsOnly, Category="Presentation|Turn", meta=(ClampMin="30", Units="deg/s")) float ConversationTurnSpeed = 140.f;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Presentation") TObjectPtr<UWidgetComponent> ConversationIndicator;
    UPROPERTY(EditDefaultsOnly, Category="Presentation") TObjectPtr<UTexture2D> ConversationIcon;
    /** Local mesh forward-axis correction in degrees; Paragon characters face +Y. */
    UPROPERTY(EditDefaultsOnly, Category="Presentation") float ConversationYawOffset = -90.f;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Service") TObjectPtr<UBoxComponent> PropBlocker;
    UPROPERTY(EditAnywhere, Category="Service") bool bBlockPropWalking = false;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Trade") TObjectPtr<UUmbraInventoryComponent> MerchantInventory;
    /** Granted once on authority BeginPlay; Blueprint owns catalog and quantities. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Trade") TArray<FUmbraMerchantStockRow> InitialStock;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<USkeletalMeshComponent> CharacterMesh;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UStaticMeshComponent> PropMesh;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UAudioComponent> Voice;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Service") FText DisplayName;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Service", meta=(ClampMin="100", Units="cm")) float InteractionRange = 240.f;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Service") TSubclassOf<UUserWidget> ServiceWidgetClass;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Service") TSubclassOf<UUserWidget> TradeWidgetClass;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Service") TSubclassOf<UUserWidget> ForgeWidgetClass;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Presentation") TObjectPtr<UAnimSequence> IdleAnimation;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Presentation") TObjectPtr<UMaterialInterface> HoverMaterial;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Voice") TObjectPtr<USoundBase> GreetingVoice;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Voice") TObjectPtr<USoundBase> FarewellVoice;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Voice") TObjectPtr<USoundBase> ResponseVoice;
    /** Seconds between utterances, including repeat clicks. BP defaults override these values. */
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Voice", meta=(ClampMin="0", Units="s")) float VoiceCooldown = 3.f;
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Voice", meta=(ClampMin="0", ClampMax="2")) float VoiceVolume = .7f;
    UFUNCTION(BlueprintCallable, Category="Service") void SetServiceHighlighted(bool bHighlighted);
    UFUNCTION(BlueprintPure, Category="Service") bool IsInInteractionRange(const APawn* Player) const;
    UFUNCTION(BlueprintCallable, Category="Voice") bool PlayServiceVoice(USoundBase* Sound);
    UFUNCTION(BlueprintImplementableEvent, Category="Service") void BP_ServiceOpened(AUmbraPlayerController* Player);
    UFUNCTION(BlueprintImplementableEvent, Category="Service") void BP_ServiceClosed(AUmbraPlayerController* Player);
protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    void StartConversationTurn();
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> CurrentTurnAnimation;
    FRotator DesiredConversationRotation = FRotator::ZeroRotator;
    FRotator TurnStartRotation = FRotator::ZeroRotator;
    float TurnYawDelta = 0.f;
    float TurnElapsed = 0.f;
    float TurnDuration = 0.f;
    bool bConversationActive = false;
    FSlateBrush ConversationBrush;
    TOptional<FRotator> RotationBeforeConversation;
    double NextVoiceTime = -1;
};
