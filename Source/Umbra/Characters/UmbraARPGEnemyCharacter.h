#pragma once
#include "CoreMinimal.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "UmbraARPGEnemyCharacter.generated.h"
class UUmbraEnemyDefinition;
class UUmbraEnemyAIProfile;
class UStaticMeshComponent;

/** Data-authored enemy with deterministic, validated modular appearances. */
UCLASS()
class UMBRA_API AUmbraARPGEnemyCharacter : public AUmbraEnemyCharacter
{
    GENERATED_BODY()
public:
    AUmbraARPGEnemyCharacter();
    UPROPERTY(EditAnywhere,BlueprintReadOnly,ReplicatedUsing=OnRep_Definition,Category="Enemy") TObjectPtr<UUmbraEnemyDefinition> Definition;
    UPROPERTY(EditAnywhere,BlueprintReadOnly,ReplicatedUsing=OnRep_Definition,Category="Enemy") int32 AppearanceSeed=1;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Enemy") TArray<TObjectPtr<USkeletalMeshComponent>> ArmorParts;
    UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Enemy") TObjectPtr<UStaticMeshComponent> EquippedWeapon;
    UPROPERTY(BlueprintReadOnly,Category="Enemy") int32 AppearanceIndex=0;
    bool TryAttack(float Distance);
    float MaximumAttackRange() const;
    const UUmbraEnemyAIProfile* GetAIProfile() const;
    virtual void OnConstruction(const FTransform& Transform) override;
    virtual void SetAttackHighlighted_Implementation(bool bHighlighted) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& Props) const override;
protected:
    virtual void BeginPlay() override;
private:
    UFUNCTION() void OnRep_Definition();
    void ConfigureAppearance();
    void ApplySpawnAttributes();
    TArray<double> NextAttackTimes;
    FRandomStream AttackRandom;
};
