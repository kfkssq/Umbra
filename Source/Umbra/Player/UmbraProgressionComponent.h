#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Items/UmbraWeaponProfile.h"
#include "Skills/UmbraSkillBranches.h"
#include "UmbraProgressionComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FUmbraProgressionChanged);

/** Session progression owned by PlayerState; only authority grants rewards. */
UCLASS(ClassGroup=(Umbra), meta=(BlueprintSpawnableComponent))
class UMBRA_API UUmbraProgressionComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	UUmbraProgressionComponent();
	/** Curve rows use integer character levels; configured on PlayerState's component. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Progression") TObjectPtr<class UCurveTable> CharacterGrowth;
	UPROPERTY(ReplicatedUsing=OnRep_Progression, BlueprintReadOnly, Category="Progression") int32 PrimaryPoints = 0;
	UPROPERTY(ReplicatedUsing=OnRep_Progression, BlueprintReadOnly, Category="Progression") int32 SkillPoints = 0;
	UPROPERTY(ReplicatedUsing=OnRep_Progression, BlueprintReadOnly, Category="Progression") TArray<int32> AllocatedPrimaries = {0,0,0,0};
	/** Called after the ASC's one-time initial attributes, before equipment projection. */
	void InitializeGrowth();
	UFUNCTION(BlueprintCallable, Server, Reliable, Category="Progression") void AllocatePrimary(EUmbraPrimaryAttribute Attribute, int32 Points);
	UFUNCTION(BlueprintCallable, Server, Reliable, Category="Progression") void RefundPrimary(EUmbraPrimaryAttribute Attribute, int32 Points);
	UFUNCTION(BlueprintCallable, Server, Reliable, Category="Progression") void UpgradeSkill(FName SkillId);
    UPROPERTY(ReplicatedUsing=OnRep_Progression, BlueprintReadOnly, Category="Progression") TArray<FUmbraSkillBranchState> SkillBranches;
    UFUNCTION(BlueprintPure, Category="Progression") FUmbraSkillBranchState GetSkillBranches(FName SkillId) const;
    UFUNCTION(BlueprintPure, Category="Progression") bool CanUpgradeBranch(FName SkillId, int32 Node) const;
    UFUNCTION(BlueprintCallable, Server, Reliable, Category="Progression") void UpgradeBranch(FName SkillId, int32 Node);
    UFUNCTION(BlueprintCallable, Server, Reliable, Category="Progression") void RefundSkillNode(FName SkillId, int32 Node);
    UFUNCTION(BlueprintCallable, Server, Reliable, Category="Progression") void ResetSkillBranches(FName SkillId);
	UPROPERTY(ReplicatedUsing=OnRep_Progression, BlueprintReadOnly, Category="Progression") int32 Level = 1;
	UPROPERTY(ReplicatedUsing=OnRep_Progression, BlueprintReadOnly, Category="Progression") int32 Experience = 0;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Progression", meta=(ClampMin="1", ClampMax="1000")) int32 MaxLevel = 100;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Progression", meta=(ClampMin="1")) int32 BaseExperience = 100;
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Progression", meta=(ClampMin="0")) int32 ExperiencePerLevel = 50;
	UPROPERTY(BlueprintAssignable, Category="Progression") FUmbraProgressionChanged OnProgressionChanged;
	UFUNCTION(BlueprintPure, Category="Progression") int32 GetRequiredExperience() const;
	UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Progression") bool GrantExperience(int32 Amount);
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
protected:
	virtual void BeginPlay() override;
private:
	bool bGrowthInitialized = false;
	float GrowthValue(FName Row, float Fallback) const;
	void ApplyGrowth();
	UFUNCTION() void OnRep_Progression();
	void Publish();
};
