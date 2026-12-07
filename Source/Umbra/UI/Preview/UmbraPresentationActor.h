#pragma once
#include "GameFramework/Actor.h"
#include "UmbraPresentationActor.generated.h"

/** Independent studio rig. Blueprint defaults own mesh, idle, framing and render target. */
UCLASS(Blueprintable)
class UMBRA_API AUmbraPresentationActor : public AActor
{
    GENERATED_BODY()
public:
    AUmbraPresentationActor();
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<class USkeletalMeshComponent> PortraitMesh;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<class USceneCaptureComponent2D> PortraitCapture;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<class UPointLightComponent> KeyLight;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<class UPointLightComponent> FillLight;
};
