#include "Characters/UmbraEnemyStatusComponent.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "Skills/UmbraPeriodicEnchantmentComponent.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "UObject/StrongObjectPtr.h"
#include "Umbra.h"

struct FUmbraPoisonFireChain
{
    FUmbraDamageRequest Damage{EUmbraDamageSource::Reaction};
    TStrongObjectPtr<UUmbraDamageRules> Rules;
    TWeakObjectPtr<UAbilitySystemComponent> Source;
    TWeakObjectPtr<UWorld> World;
    TSet<TWeakObjectPtr<AActor>> Ignited;
    FVector Facing=FVector::ForwardVector;
    float Radius=0, Delay=.12f, Speed=150, LaunchSpeed=300;
};

float UUmbraEnemyStatusComponent::GetPoisonFireEffectiveRadius() const
{
    if (!bEnablePoisonFireChain) return PoisonFireRadius;
    const float* Size=PoisonFireEffectParameters.Find(TEXT("User.EXP_Size"));
    if (!Size || !FMath::IsFinite(*Size) || !FMath::IsFinite(PoisonFireVisualRadiusRatio)) return 0.f;
    return FMath::Max(0.f,*Size*PoisonFireVisualRadiusRatio*FMath::Max(FMath::Abs(PoisonFireEffectScale.X),FMath::Abs(PoisonFireEffectScale.Y)));
}

bool UUmbraEnemyStatusComponent::ReservePoisonFireChainNode(const TSharedRef<FUmbraPoisonFireChain>& Chain)
{
    if (!IsValid(GetOwner()) || !GetOwner()->HasAuthority() || !ASC.IsValid() || Chain->Ignited.Contains(GetOwner())) return false;
    // Reserve before GAS removal delegates and damage: multiple overlapping blasts
    // may hurt a victim, but cannot schedule that victim as an ignition source twice.
    Chain->Ignited.Add(GetOwner());
    LastPoisonFireFrame=GFrameCounter; LastPoisonFireTime=GetWorld()->GetTimeSeconds(); ++PoisonFireCount;
    ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(UmbraGameplayTags::State_Poisoned));
    ASC->RemoveActiveEffectsWithGrantedTags(FGameplayTagContainer(UmbraGameplayTags::State_Burning));
    if (auto* Periodic=GetOwner()->FindComponentByClass<UUmbraPeriodicEnchantmentComponent>())
    { Periodic->CancelElement(EUmbraWeaponDamageType::Poison); Periodic->CancelElement(EUmbraWeaponDamageType::Fire); }
    return true;
}

bool UUmbraEnemyStatusComponent::StartPoisonFireChain(const FUmbraDamageRequest& Damage,UAbilitySystemComponent* Source)
{
    const float Radius=GetPoisonFireEffectiveRadius();
    if (!FMath::IsFinite(Radius) || Radius<=0 || !FMath::IsFinite(PoisonFirePushSpeed) || PoisonFirePushSpeed<0
        || !FMath::IsFinite(PoisonFireLaunchSpeed) || PoisonFireLaunchSpeed<0
        || !FMath::IsFinite(PoisonFireChainDelay) || PoisonFireChainDelay<=0) return false;
    auto Chain=MakeShared<FUmbraPoisonFireChain>();
    Chain->Damage=Damage; Chain->Damage.SkillDefinition=nullptr;
    Chain->Rules.Reset(Damage.Config.Typed.Rules); Chain->Source=Source; Chain->World=GetWorld();
    Chain->Radius=Radius; Chain->Delay=PoisonFireChainDelay; Chain->Speed=PoisonFirePushSpeed;
    Chain->LaunchSpeed=PoisonFireLaunchSpeed;
    if (const auto* Attacker=Source->GetAvatarActor())
    {
        Chain->Facing=(GetOwner()->GetActorLocation()-Attacker->GetActorLocation()).GetSafeNormal2D();
        if (Chain->Facing.IsNearlyZero()) Chain->Facing=Attacker->GetActorForwardVector().GetSafeNormal2D();
    }
    if (!ReservePoisonFireChainNode(Chain)) return false;
    ResolvePoisonFireChainNode(Chain,this);
    return true;
}

void UUmbraEnemyStatusComponent::ResolvePoisonFireChainNode(TSharedRef<FUmbraPoisonFireChain> Chain,TWeakObjectPtr<UUmbraEnemyStatusComponent> Node)
{
    auto* World=Chain->World.Get(); auto* Source=Chain->Source.Get(); auto* Status=Node.Get();
    if (!World || !Source || !Status || !IsValid(Status->GetOwner()) || World->bIsTearingDown) return;
    // The next blast follows its carrier's current center, including horizontal recoil.
    const FVector Origin=Status->GetOwner()->GetActorLocation();
    Status->MulticastPoisonFirePresentation(Origin,Chain->Radius);
    TArray<TWeakObjectPtr<AUmbraEnemyCharacter>> Victims;
    TArray<TWeakObjectPtr<UUmbraEnemyStatusComponent>> NextNodes;
    for (TActorIterator<AUmbraEnemyCharacter> It(World);It;++It)
    {
        auto* Target=It->GetUmbraAbilitySystemComponent();
        if (!Target || Target==Source || It->IsDead() || FVector::DistSquared(It->GetActorLocation(),Origin)>FMath::Square(Chain->Radius)) continue;
        Victims.Add(*It);
        if (Chain->Ignited.Contains(*It)) continue;
        const auto Query=FGameplayEffectQuery::MakeQuery_MatchAnyOwningTags(FGameplayTagContainer(UmbraGameplayTags::State_Poisoned));
        if (!Target->GetActiveEffects(Query).IsEmpty())
            if (auto* Next=It->FindComponentByClass<UUmbraEnemyStatusComponent>(); Next && Next->ReservePoisonFireChainNode(Chain)) NextNodes.Add(Next);
    }
    for (auto WeakVictim : Victims)
    {
        auto* Victim=WeakVictim.Get(); if (!Victim || Victim->IsDead()) continue;
        auto* Target=Victim->GetUmbraAbilitySystemComponent();
        const float Before=Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
        UmbraDamage::Apply(Source,Target,Chain->Damage);
        if (Victim->IsDead() || Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())>=Before || Chain->Speed<=0) continue;
        if (auto* Control=Victim->FindComponentByClass<UUmbraEnemyControlComponent>())
        {
            FVector Direction=(Victim->GetActorLocation()-Origin).GetSafeNormal2D();
            if (Direction.IsNearlyZero()) Direction=Chain->Facing;
            Control->ReceiveExplosionLaunch(Direction*Chain->Speed+FVector(0,0,Chain->LaunchSpeed));
        }
    }
    // Timers are world-owned and capture weak actors. No chain survives world teardown;
    // destroyed carriers are skipped, while an intact dying carrier can finish its queued blast.
    for (auto Next : NextNodes)
    {
        FTimerHandle Handle;
        World->GetTimerManager().SetTimer(Handle,[Chain,Next]() { ResolvePoisonFireChainNode(Chain,Next); },Chain->Delay,false);
    }
    UE_LOG(LogUmbra,Log,TEXT("PoisonFireChain center=%s radius=%.2f victims=%d next=%d ignited=%d base=%.2f"),
        *GetNameSafe(Status->GetOwner()),Chain->Radius,Victims.Num(),NextNodes.Num(),Chain->Ignited.Num(),Chain->Damage.Config.Typed.Channels[0].BaseDamage);
}
