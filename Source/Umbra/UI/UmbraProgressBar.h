#pragma once

#include "CoreMinimal.h"
#include "Components/ProgressBar.h"
#include "UmbraProgressBar.generated.h"

/** Static Slate fill; keeps the imported widgets' Blueprint update contract. */
UCLASS()
class UMBRA_API UUmbraProgressBar : public UProgressBar
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Progress")
    void SetProgressValue(double Value)
    {
        SetPercent(FMath::IsFinite(Value) ? FMath::Clamp(static_cast<float>(Value), 0.f, 1.f) : 0.f);
    }
};
