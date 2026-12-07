#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "UmbraForgeAffixRow.generated.h"

UENUM(BlueprintType)
enum class EUmbraForgeChangeKind : uint8 { Pending, Unchanged, Improved, Reduced, Added, Removed, Replaced };

/** Presentation supplied by the crafting preview/result; never calculates an upgrade. */
USTRUCT(BlueprintType)
struct FUmbraForgeAffixChange
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Label;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Before;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) FText After;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) EUmbraForgeChangeKind Change = EUmbraForgeChangeKind::Pending;
};

UCLASS(Blueprintable, meta=(DisableNativeTick))
class UMBRA_API UUmbraForgeAffixRow : public UUserWidget
{
    GENERATED_BODY()
public:
    void SetChange(const FUmbraForgeAffixChange& Data);
protected:
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> AffixLabel;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> BeforeValue;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> AfterValue;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<class UTextBlock> ChangeMarker;
    UPROPERTY(EditDefaultsOnly, Category="Forge Style") FLinearColor NeutralColor = FLinearColor(.84f,.79f,.66f);
    UPROPERTY(EditDefaultsOnly, Category="Forge Style") FLinearColor ImprovedColor = FLinearColor(.42f,.82f,.52f);
    UPROPERTY(EditDefaultsOnly, Category="Forge Style") FLinearColor ReducedColor = FLinearColor(.9f,.38f,.3f);
    UPROPERTY(EditDefaultsOnly, Category="Forge Style") FLinearColor ChangedColor = FLinearColor(.85f,.63f,.3f);
};
