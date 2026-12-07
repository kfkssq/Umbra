#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraSurvivalTestLibrary.generated.h"

UCLASS()
class UUmbraSurvivalTestLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable) static AActor* SpawnPotionFixture(AActor* Player,FVector Location);
    UFUNCTION(BlueprintCallable) static FString InspectNiagaraSources(class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable) static bool CaptureSurvivalViewport(AActor* Player,const FString& Filename);
    UFUNCTION(BlueprintCallable) static bool BuildSurvivalFlask(class UStaticMesh* Mesh,class UMaterialInterface* Body,class UMaterialInterface* Metal,class UMaterialInterface* Cork);
    UFUNCTION(BlueprintCallable) static void ConfigureSurvivalCurve(class UCurveFloat* Curve);
    UFUNCTION(BlueprintCallable) static bool ConfigureSurvivalMontage(class UAnimMontage* Montage);
    UFUNCTION(BlueprintCallable) static bool AuthorGreystoneEvade(class UAnimSequence* Source,class UAnimSequence* Idle,class UAnimSequence* Destination,class UCurveFloat* Progress);
    UFUNCTION(BlueprintCallable) static float ReadEvadeMontageWeight(class ACharacter* Character,class UAnimMontage* Montage);
};
