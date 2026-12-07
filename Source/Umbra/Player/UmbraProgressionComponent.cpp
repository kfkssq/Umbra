#include "Player/UmbraProgressionComponent.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Net/UnrealNetwork.h"
#include "GameFramework/PlayerState.h"
#include "UmbraPlayerController.h"
#include "Engine/CurveTable.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSweepDefinition.h"

UUmbraProgressionComponent::UUmbraProgressionComponent()
{
	SetIsReplicatedByDefault(true);
}

void UUmbraProgressionComponent::BeginPlay()
{
	Super::BeginPlay();
	if (GetOwner()->HasAuthority()) Publish();
}

int32 UUmbraProgressionComponent::GetRequiredExperience() const
{
	if (Level >= FMath::Clamp(MaxLevel, 1, 1000)) return 0;
	if (CharacterGrowth) return FMath::Max(1, FMath::RoundToInt(GrowthValue(TEXT("ExperienceNext"), 100.f)));
	return int32(FMath::Clamp<int64>(int64(BaseExperience) + int64(Level - 1) * FMath::Max(0, ExperiencePerLevel), 1, MAX_int32));
}

bool UUmbraProgressionComponent::GrantExperience(int32 Amount)
{
	if (!GetOwner() || !GetOwner()->HasAuthority() || Amount <= 0 || GetRequiredExperience() == 0) return false;
	int64 Remaining = int64(Experience) + Amount;
	const int32 PreviousLevel = Level;
	while (GetRequiredExperience() > 0 && Remaining >= GetRequiredExperience())
	{
		Remaining -= GetRequiredExperience();
		++Level;
		if (CharacterGrowth)
		{
			PrimaryPoints += FMath::Max(0, FMath::RoundToInt(GrowthValue(TEXT("PrimaryPointsAward"), 0.f)));
			SkillPoints += FMath::Max(0, FMath::RoundToInt(GrowthValue(TEXT("SkillPointsAward"), 0.f)));
		}
	}
	Experience = GetRequiredExperience() == 0 ? 0 : int32(Remaining);
	Publish();
	// Trigger from the grant, never replication/initialization: joining must not replay a level-up.
	if (Level > PreviousLevel)
	{
		if (const auto* State = Cast<APlayerState>(GetOwner()))
		{
			if (auto* Controller = Cast<AUmbraPlayerController>(State->GetOwner()))
				Controller->ClientLevelUp(Level);
		}
	}
	return true;
}

void UUmbraProgressionComponent::Publish()
{
	if (bGrowthInitialized) ApplyGrowth();
	if (auto* Equipment = GetOwner()->FindComponentByClass<UUmbraEquipmentComponent>())
	{
		if (Equipment->CharacterLevel != Level)
		{
			Equipment->CharacterLevel = Level;
			Equipment->Refresh();
		}
	}
	GetOwner()->ForceNetUpdate();
	OnProgressionChanged.Broadcast();
}

void UUmbraProgressionComponent::OnRep_Progression() { OnProgressionChanged.Broadcast(); }

void UUmbraProgressionComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UUmbraProgressionComponent, Level);
	DOREPLIFETIME_CONDITION(UUmbraProgressionComponent, Experience, COND_OwnerOnly);
	DOREPLIFETIME_CONDITION(UUmbraProgressionComponent, PrimaryPoints, COND_OwnerOnly);
	DOREPLIFETIME_CONDITION(UUmbraProgressionComponent, SkillPoints, COND_OwnerOnly);
	DOREPLIFETIME_CONDITION(UUmbraProgressionComponent, AllocatedPrimaries, COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(UUmbraProgressionComponent, SkillBranches, COND_OwnerOnly);
}

float UUmbraProgressionComponent::GrowthValue(FName Row, float Fallback) const
{
	const auto* Curve = CharacterGrowth ? CharacterGrowth->FindCurve(Row, TEXT("Character growth"), false) : nullptr;
	return Curve ? Curve->Eval(float(Level)) : Fallback;
}

void UUmbraProgressionComponent::InitializeGrowth()
{
	if (bGrowthInitialized || !CharacterGrowth || !GetOwner()->HasAuthority()) return;
	bGrowthInitialized = true;
	// Initial budgets are separate from recurring level awards; optional growth rows override prototype defaults.
	PrimaryPoints = FMath::Max(0, FMath::RoundToInt(GrowthValue(TEXT("InitialPrimaryPoints"), 99.f)));
	SkillPoints = FMath::Max(0, FMath::RoundToInt(GrowthValue(TEXT("InitialSkillPoints"), 99.f)));
	ApplyGrowth();
	if (auto* ASC = UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner()))
	{
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(), ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()));
		ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetResourceAttribute(), ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxResourceAttribute()));
	}
}

void UUmbraProgressionComponent::ApplyGrowth()
{
	auto* ASC = UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner());
	if (!ASC || !CharacterGrowth) return;
	// Set base inputs only: active equipment modifiers remain additive and are never baked into growth.
	ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxHealthAttribute(), GrowthValue(TEXT("MaxHealth"), 690.f));
	ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetMaxResourceAttribute(), GrowthValue(TEXT("MaxResource"), 100.f));
	const FGameplayAttribute Attributes[] = {UUmbraAttributeSet::GetStrengthAttribute(), UUmbraAttributeSet::GetDexterityAttribute(), UUmbraAttributeSet::GetIntelligenceAttribute(), UUmbraAttributeSet::GetFaithAttribute()};
	const FName Rows[] = {TEXT("Strength"), TEXT("Dexterity"), TEXT("Intelligence"), TEXT("Faith")};
	for (int32 I = 0; I < 4; ++I)
		ASC->SetNumericAttributeBase(Attributes[I], GrowthValue(Rows[I], 10.f) + (AllocatedPrimaries.IsValidIndex(I) ? AllocatedPrimaries[I] : 0));
}

void UUmbraProgressionComponent::AllocatePrimary_Implementation(EUmbraPrimaryAttribute Attribute, int32 Points)
{
	const int32 Index = int32(Attribute);
	if (!bGrowthInitialized || Points <= 0 || Points > PrimaryPoints || !AllocatedPrimaries.IsValidIndex(Index)) return;
	AllocatedPrimaries[Index] += Points;
	PrimaryPoints -= Points;
	Publish();
}

void UUmbraProgressionComponent::RefundPrimary_Implementation(EUmbraPrimaryAttribute Attribute, int32 Points)
{
    const int32 Index=int32(Attribute);
    if (!bGrowthInitialized || Points<=0 || !AllocatedPrimaries.IsValidIndex(Index)
        || Points>AllocatedPrimaries[Index] || PrimaryPoints>MAX_int32-Points) return;
    AllocatedPrimaries[Index]-=Points;PrimaryPoints+=Points;Publish();
}

void UUmbraProgressionComponent::UpgradeSkill_Implementation(FName SkillId)
{
	if (!bGrowthInitialized || SkillPoints <= 0 || SkillId.IsNone()) return;
	auto* ASC = UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner());
	if (!ASC) return;
	for (auto& Spec : ASC->GetActivatableAbilities())
	{
		const auto* Definition = Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get());
		if (!Definition || Definition->SkillId != SkillId || Spec.Level >= 5 || Spec.IsActive()) continue;
        if(Definition->Execution==EUmbraSkillExecution::HealingPotion || Definition->Execution==EUmbraSkillExecution::BlinkDash)return;
		++Spec.Level; --SkillPoints;
		ASC->MarkAbilitySpecDirty(Spec);
		Publish(); return;
	}
}

FUmbraSkillBranchState UUmbraProgressionComponent::GetSkillBranches(FName SkillId) const
{
    for(const auto& State:SkillBranches)if(State.SkillId==SkillId)return State;
    FUmbraSkillBranchState Empty;Empty.SkillId=SkillId;return Empty;
}
bool UUmbraProgressionComponent::CanUpgradeBranch(FName SkillId,int32 Node) const
{
    if(SkillPoints<=0||Node<1||Node>5)return false;
    const auto State=GetSkillBranches(SkillId);
    if(State.Rank(Node)>=(Node<=3?3:1)||(Node>=4&&State.Mutation!=0))return false;
    const auto* ASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner());
    if(!ASC)return false;
    for(const auto& Spec:ASC->GetActivatableAbilities())
        if(const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get());D&&D->SkillId==SkillId&&UmbraSkillBranches::Supports(D))
              return UmbraSkillBranches::SupportsNode(D,Node)&&Spec.Level>=1&&!Spec.IsActive()&&D->BranchTuning.IsValid();
    return false;
}
void UUmbraProgressionComponent::UpgradeBranch_Implementation(FName SkillId,int32 Node)
{
    if(!bGrowthInitialized||!CanUpgradeBranch(SkillId,Node))return;
    auto State=GetSkillBranches(SkillId);
    if(Node==1)++State.First;else if(Node==2)++State.Second;else if(Node==3)++State.Third;else State.Mutation=Node;
    if(auto* Existing=SkillBranches.FindByPredicate([&](const auto& V){return V.SkillId==SkillId;}))*Existing=State;
    else SkillBranches.Add(State);
    --SkillPoints;Publish();
}
void UUmbraProgressionComponent::ResetSkillBranches_Implementation(FName SkillId)
{
    if(!bGrowthInitialized)return;
    auto* ASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner());if(!ASC)return;
    bool bGranted=false;
    for(const auto& Spec:ASC->GetActivatableAbilities())
        if(const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get());D&&D->SkillId==SkillId&&UmbraSkillBranches::Supports(D))
        { if(Spec.IsActive())return;bGranted=true;break; }
    if(!bGranted)return;
    const int32 Index=SkillBranches.IndexOfByPredicate([&](const auto& S){return S.SkillId==SkillId;});
    if(Index==INDEX_NONE)return;
    SkillPoints=int32(FMath::Min<int64>(MAX_int32,int64(SkillPoints)+SkillBranches[Index].Spent()));
    SkillBranches.RemoveAt(Index);Publish();
}

void UUmbraProgressionComponent::RefundSkillNode_Implementation(FName SkillId,int32 Node)
{
    if(!bGrowthInitialized || Node<0 || Node>5 || SkillPoints==MAX_int32)return;
    auto* ASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner());if(!ASC)return;
    for(auto& Spec:ASC->GetActivatableAbilities())
    {
        const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get());
        if(!D||D->SkillId!=SkillId)continue;
        if(Spec.IsActive())return;
        if(Node==0)
        {
            // Initial granted level is not a purchased point.
            if(Spec.Level<=1||D->Execution==EUmbraSkillExecution::HealingPotion||D->Execution==EUmbraSkillExecution::BlinkDash)return;
            --Spec.Level;ASC->MarkAbilitySpecDirty(Spec);
        }
        else
        {
            if(!UmbraSkillBranches::Supports(D))return;
            auto* State=SkillBranches.FindByPredicate([&](const auto& V){return V.SkillId==SkillId;});
            if(!State||State->Rank(Node)<=0)return;
            if(Node==1)--State->First;else if(Node==2)--State->Second;else if(Node==3)--State->Third;else State->Mutation=0;
        }
        ++SkillPoints;Publish();return;
    }
}
