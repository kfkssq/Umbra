#include "Characters/UmbraARPGEnemyCharacter.h"
#include "Characters/UmbraEnemyDefinition.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Characters/UmbraEnemyDefenseComponent.h"
#include "AI/UmbraARPGEnemyController.h"
#include "AI/UmbraEnemyAIProfile.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Abilities/GameplayAbility.h"
#include "GameplayEffect.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Net/UnrealNetwork.h"

AUmbraARPGEnemyCharacter::AUmbraARPGEnemyCharacter()
{
    AIControllerClass=AUmbraARPGEnemyController::StaticClass();
    for(int32 I=0;I<5;++I)
    {
        auto* Part=CreateDefaultSubobject<USkeletalMeshComponent>(*FString::Printf(TEXT("ArmorPart%d"),I));
        Part->SetupAttachment(GetMesh());Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        ArmorParts.Add(Part);
    }
    EquippedWeapon=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("EquippedWeapon"));
    EquippedWeapon->SetupAttachment(GetMesh());EquippedWeapon->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetCharacterMovement()->bUseRVOAvoidance=true;GetCharacterMovement()->AvoidanceConsiderationRadius=350.f;
    bUseControllerRotationYaw=false;GetCharacterMovement()->bOrientRotationToMovement=true;
    CrowdControl->bUsePoiseReactions=true;
}
void AUmbraARPGEnemyCharacter::ConfigureAppearance()
{
    if(!Definition)return;
    EnemyDisplayName=Definition->DisplayName;HitReactMontage=Definition->HitMontage;DeathMontage=Definition->DeathMontage;
    CrowdControl->RecoveryProfile=Definition->Recovery;
    Defenses->ToughnessLayers=Definition->ToughnessLayers;
    Defenses->ToughnessLifePerLayer=Definition->ToughnessLifePerLayer;
    // Attack options are granted explicitly; do not also grant the inherited single basic attack.
    BasicAttackAbilityClass=nullptr;bUseDebugInitialAttributes=false;
    if(Definition->Appearances.IsEmpty())return;
    FRandomStream Random(AppearanceSeed);AppearanceIndex=Random.RandRange(0,Definition->Appearances.Num()-1);
    const auto& Look=Definition->Appearances[AppearanceIndex];if(!Look.PoseMesh)return;
    GetMesh()->SetSkeletalMeshAsset(Look.PoseMesh);GetMesh()->SetAnimInstanceClass(Definition->AnimationClass);
    GetMesh()->SetRelativeLocation(FVector(0,0,-90));GetMesh()->SetRelativeRotation(FRotator(0,-90,0));
    bool bModular=Look.Parts.Num()==ArmorParts.Num();
    for(USkeletalMesh* Part:Look.Parts) bModular &= Part && Part->GetSkeleton()==Look.PoseMesh->GetSkeleton();
    // The hidden leader still evaluates bones for its visible followers and weapon socket.
    GetMesh()->SetVisibility(!bModular,false);GetMesh()->SetCastShadow(!bModular);
    GetMesh()->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    for(int32 I=0;I<ArmorParts.Num();++I)
    {
        ArmorParts[I]->SetSkeletalMeshAsset(bModular ? Look.Parts[I] : nullptr);
        ArmorParts[I]->SetLeaderPoseComponent(GetMesh());ArmorParts[I]->SetVisibility(bModular);
        ArmorParts[I]->EmptyOverrideMaterials();
        if(bModular && Look.PartMaterialOverrides.IsValidIndex(I) && Look.PartMaterialOverrides[I])ArmorParts[I]->SetMaterial(0,Look.PartMaterialOverrides[I]);
    }
    EquippedWeapon->SetStaticMesh(Look.Weapon);EquippedWeapon->AttachToComponent(GetMesh(),FAttachmentTransformRules::SnapToTargetNotIncludingScale,Look.WeaponBone);
    EquippedWeapon->SetRelativeTransform(Look.WeaponTransform);
}
void AUmbraARPGEnemyCharacter::OnConstruction(const FTransform& Transform){Super::OnConstruction(Transform);ConfigureAppearance();}
void AUmbraARPGEnemyCharacter::OnRep_Definition(){ConfigureAppearance();}
void AUmbraARPGEnemyCharacter::SetAttackHighlighted_Implementation(bool bHighlighted)
{
    Super::SetAttackHighlighted_Implementation(bHighlighted);
    auto* Material=bHighlighted && !IsDead() ? AttackHighlightMaterial.Get() : nullptr;
    for(USkeletalMeshComponent* Part:ArmorParts)Part->SetOverlayMaterial(Material);
    EquippedWeapon->SetOverlayMaterial(Material);
}
void AUmbraARPGEnemyCharacter::ApplySpawnAttributes()
{
    if(!HasAuthority() || !Definition)return;
    auto* ASC=GetUmbraAbilitySystemComponent();auto* GE=NewObject<UGameplayEffect>();GE->DurationPolicy=EGameplayEffectDurationType::Instant;
    const auto Add=[GE](FGameplayAttribute Attr,float Value){auto& M=GE->Modifiers.AddDefaulted_GetRef();M.Attribute=Attr;M.ModifierOp=EGameplayModOp::Override;M.ModifierMagnitude=FScalableFloat(Value);};
    const auto& A=Definition->Attributes;
    Add(UUmbraAttributeSet::GetMaxHealthAttribute(),FMath::Max(1.f,A.MaxHealth));
    Add(UUmbraAttributeSet::GetAttackPowerAttribute(),FMath::Max(0.f,A.AttackPower));
    Add(UUmbraAttributeSet::GetAbilityPowerAttribute(),FMath::Max(0.f,A.AbilityPower));
    Add(UUmbraAttributeSet::GetArmorAttribute(),FMath::Max(0.f,A.Armor));
    Add(UUmbraAttributeSet::GetMagicResistanceAttribute(),FMath::Max(0.f,A.MagicResistance));
    Add(UUmbraAttributeSet::GetMoveSpeedAttribute(),FMath::Max(0.f,A.MoveSpeed));
    Add(UUmbraAttributeSet::GetHealthRegenAttribute(),FMath::Max(0.f,A.HealthRegen));
    ASC->ApplyGameplayEffectToSelf(GE,1.f,ASC->MakeEffectContext());
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetHealthAttribute(),ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()));
}
void AUmbraARPGEnemyCharacter::BeginPlay()
{
    ConfigureAppearance();Super::BeginPlay();ApplySpawnAttributes();Defenses->ResetDefenses();AttackRandom.Initialize(AppearanceSeed^0x4A31);
    if(HasAuthority() && Definition)
    {
        NextAttackTimes.Init(0.,Definition->Attacks.Num());TSet<UClass*> Granted;
        for(const auto& Attack:Definition->Attacks)if(Attack.Ability && !Granted.Contains(Attack.Ability))
        {GetUmbraAbilitySystemComponent()->GiveAbility(FGameplayAbilitySpec(Attack.Ability,1));Granted.Add(Attack.Ability);}
    }
}
const UUmbraEnemyAIProfile* AUmbraARPGEnemyCharacter::GetAIProfile() const{return Definition ? Definition->AI.Get() : nullptr;}
float AUmbraARPGEnemyCharacter::MaximumAttackRange() const
{
    // Close to the shortest useful attack range so a cooling long-range option never stalls pursuit.
    float Range=MAX_flt;if(Definition)for(const auto& A:Definition->Attacks)if(A.Ability && A.Weight>0.f)Range=FMath::Min(Range,A.MaximumRange);
    return Range==MAX_flt ? 0.f : Range;
}
bool AUmbraARPGEnemyCharacter::TryAttack(float Distance)
{
    if(!HasAuthority() || !Definition || IsDead() || !IsAIBehaviorEnabled() || !GetCombatTarget() || CrowdControl->IsControlled())return false;
    auto* ASC=GetUmbraAbilitySystemComponent();
    if(ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Frozen))return false;
    const double Now=GetWorld()->GetTimeSeconds();TArray<int32> Eligible;float Weight=0;
    for(int32 I=0;I<Definition->Attacks.Num();++I)
    {
        const auto& A=Definition->Attacks[I];if(!NextAttackTimes.IsValidIndex(I) || !A.Ability || A.Weight<=0 || Distance<A.MinimumRange || Distance>A.MaximumRange || Now<NextAttackTimes[I])continue;
        Eligible.Add(I);Weight+=A.Weight;
    }
    float Roll=AttackRandom.FRand()*Weight;
    for(int32 I:Eligible)
    {
        const auto& A=Definition->Attacks[I];Roll-=A.Weight;if(Roll>0)continue;
        if(ASC->TryActivateAbilityByClass(A.Ability)){NextAttackTimes[I]=Now+FMath::Max(.1f,A.Cooldown);return true;}
        return false;
    }
    return false;
}
void AUmbraARPGEnemyCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{Super::GetLifetimeReplicatedProps(OutLifetimeProps);DOREPLIFETIME(AUmbraARPGEnemyCharacter,Definition);DOREPLIFETIME(AUmbraARPGEnemyCharacter,AppearanceSeed);}

