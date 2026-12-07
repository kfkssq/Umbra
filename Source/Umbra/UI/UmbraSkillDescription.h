#pragma once
#include "CoreMinimal.h"
#include "Components/RichTextBlock.h"
#include "Components/RichTextBlockDecorator.h"
#include "UmbraSkillDescription.generated.h"

struct FUmbraSkillSlot;
class UAbilitySystemComponent;

/** Short inline values/keywords with shared palette, underline and source tooltip. */
UCLASS()
class UMBRA_API UUmbraSkillDescriptionDecorator : public URichTextBlockDecorator
{
    GENERATED_BODY()
public:
    virtual TSharedPtr<ITextDecorator> CreateDecorator(URichTextBlock* InOwner) override;
};

UCLASS()
class UMBRA_API UUmbraSkillDescription : public URichTextBlock
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Description") FSlateBrush AttackPowerIcon;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Description") FSlateBrush AbilityPowerIcon;
    /** Add the existing numeric underline style without nesting existing rich runs. */
    static FText FormatNumericText(const FText& Text);
    void ShowSkill(const FUmbraSkillSlot& SkillSlot, UAbilitySystemComponent* Source, bool bDetailed);
    /** Shared live description; plain output keeps mechanics but omits source breakdown and growth preview. */
    static FText BuildDescription(const FUmbraSkillSlot& SkillSlot, UAbilitySystemComponent* Source, bool bDetailed, bool bRichText);
};
