#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "UmbraItemValue.generated.h"

struct FUmbraItemInstance;

/** Shared per-unit appraisal. Game config owns tuning; UI never computes prices. */
UCLASS(Config=Game, DefaultConfig)
class UMBRA_API UUmbraItemValueRules : public UObject
{
    GENERATED_BODY()
public:
    UPROPERTY(Config) double BaseValue = 20.;
    UPROPERTY(Config) double ValuePerLevel = 8.;
    UPROPERTY(Config) double AffixStrengthWeight = .25;
    UPROPERTY(Config) double UpgradeWeight = .15;
    UPROPERTY(Config) double PrimaryReference = 10.;
    UPROPERTY(Config) double PointsReference = 50.;
    UPROPERTY(Config) double FractionReference = .1;
    UPROPERTY(Config) TArray<double> RarityMultipliers = {1., 1.5, 2.5, 4., 7., 10.};
    int64 Evaluate(const FUmbraItemInstance& Item) const;
};
