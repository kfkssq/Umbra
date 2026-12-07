#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Skills/UmbraSkillDamage.h"
#include "UmbraPeriodicEnchantmentComponent.generated.h"

USTRUCT()
struct FUmbraPeriodicEnchantment
{
	GENERATED_BODY()
	UPROPERTY() TWeakObjectPtr<UAbilitySystemComponent> Source;
	UPROPERTY() TWeakObjectPtr<UAbilitySystemComponent> Target;
	UPROPERTY() TWeakObjectPtr<AActor> SourceAvatar;
	UPROPERTY() TWeakObjectPtr<AActor> TargetAvatar;
	UPROPERTY() TObjectPtr<const UUmbraSweepDefinition> Definition;
	UPROPERTY() TObjectPtr<UUmbraDamageRules> Rules;
	UPROPERTY() FUmbraSkillDamageSnapshot Snapshot;
	float Total = 0.f;
    bool bStatusOwned = false;
	double Started = 0., PreviousBoundary = 0.;
	int32 TickIndex = 1;
	uint64 Id = 0;
	FTimerHandle Timer;
	FDelegateHandle HealthHandle;
};

/** Authority-only scheduler on the target ASC owner. No replicated or independently ticking actor. */
UCLASS()
class UMBRA_API UUmbraPeriodicEnchantmentComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	static bool Attach(UAbilitySystemComponent* Source, UAbilitySystemComponent* Target,
		const UUmbraSweepDefinition* Definition, const FUmbraSkillDamageSnapshot& Snapshot,
		UUmbraDamageRules* Rules, float Total, bool bStatusOwned = false);
    void CancelStatusElement(EUmbraWeaponDamageType Element);
	/** Consume the existing poison payload with its status; other elemental DOTs remain intact. */
    void CancelElement(EUmbraWeaponDamageType Element);
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
	UPROPERTY() TArray<FUmbraPeriodicEnchantment> Entries;
	uint64 NextId = 0;
	void Pulse(uint64 Id);
	void Schedule(FUmbraPeriodicEnchantment& Entry);
	void Cancel(uint64 Id);
};
