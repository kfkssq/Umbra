#include "Player/UmbraSurvivalComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraSurvivalVisual.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Components/CapsuleComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSweepAbility.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "GameFramework/Character.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraDataInterfaceSkeletalMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"
#include "TimerManager.h"

namespace
{
    void BoundParticleLifetime(UWorld* World,UNiagaraComponent* FX,float Seconds)
    {
        if(!FX)return;
        FTimerHandle Timer;TWeakObjectPtr<UNiagaraComponent> Weak=FX;
        World->GetTimerManager().SetTimer(Timer,[Weak](){if(Weak.IsValid())Weak->DestroyComponent();},Seconds,false);
    }
    void BindCharacterMesh(UNiagaraComponent* FX,ACharacter* Character)
    {
        if(!FX || !FX->GetAsset())return;
        TArray<FNiagaraVariable> Parameters;FX->GetAsset()->GetExposedParameters().GetParameters(Parameters);
        for(const auto& P:Parameters)
            if(P.GetType().GetClass() && P.GetType().GetClass()->IsChildOf(UNiagaraDataInterfaceSkeletalMesh::StaticClass()))
                UNiagaraFunctionLibrary::OverrideSystemUserVariableSkeletalMeshComponent(FX,P.GetName().ToString(),Character->GetMesh());
    }
}

UUmbraSurvivalComponent::UUmbraSurvivalComponent() { SetIsReplicatedByDefault(true); }
void UUmbraSurvivalComponent::BeginPlay()
{
    Super::BeginPlay();
    if(GetOwner()->HasAuthority()) PotionCharges=FMath::Clamp(PotionCapacity,1,20);
}
bool UUmbraSurvivalComponent::CanDrink() const
{
    const auto* PS=Cast<AUmbraPlayerState>(GetOwner());
    const auto* ASC=PS ? PS->GetUmbraAbilitySystemComponent() : nullptr;
    return ASC && PS->GetPawn() && !bDrinking && PotionCharges>0
        && !ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)
        && ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())>0.f
        && ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute());
}
bool UUmbraSurvivalComponent::Drink()
{
    if(!GetOwner()->HasAuthority() || !CanDrink()) return false;
    auto* PS=CastChecked<AUmbraPlayerState>(GetOwner());auto* ASC=PS->GetUmbraAbilitySystemComponent();
    const float Amount=ASC->ScaleActiveHealing(ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute())*FMath::Clamp(PotionHealFraction,.01f,1.f));
    if(!FMath::IsFinite(Amount) || Amount<=0.f) return false;
    auto Spec=ASC->MakeOutgoingSpec(UUmbraSkillHealEffect::StaticClass(),1.f,ASC->MakeEffectContext());
    if(!Spec.IsValid()) return false;
    TGuardValue<bool> Guard(bDrinking,true);
    const float Before=ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    --PotionCharges; // Reserve before GAS delegates can synchronously re-enter.
    Spec.Data->SetSetByCallerMagnitude(TEXT("SkillHeal"),Amount);
    ASC->ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
    if(ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<=Before) { ++PotionCharges;return false; }
    EnsureRefillTimer();MulticastPotion(PS->GetPawn(),true);return true;
}
void UUmbraSurvivalComponent::EnsureRefillTimer()
{
    if(PotionCharges<PotionCapacity && !GetWorld()->GetTimerManager().IsTimerActive(RefillTimer))
        GetWorld()->GetTimerManager().SetTimer(RefillTimer,this,&ThisClass::Refill,FMath::Max(1.f,PotionRefillSeconds),true);
}
void UUmbraSurvivalComponent::Refill()
{
    auto* PS=Cast<AUmbraPlayerState>(GetOwner());
    if(!PS || !PS->GetPawn() || PS->GetUmbraAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<=0.f) return;
    PotionCharges=FMath::Min(PotionCharges+1,PotionCapacity);
    if(PotionCharges>=PotionCapacity)GetWorld()->GetTimerManager().ClearTimer(RefillTimer);
}
bool UUmbraSurvivalComponent::CollectPotion()
{
    auto* PS=Cast<AUmbraPlayerState>(GetOwner());
    if(!PS || !PS->HasAuthority() || !PS->GetPawn() || bDrinking || PotionCharges>=PotionCapacity
        || PS->GetUmbraAbilitySystemComponent()->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<=0.f) return false;
    ++PotionCharges;
    if(PotionCharges>=PotionCapacity)GetWorld()->GetTimerManager().ClearTimer(RefillTimer);
    MulticastPotion(PS->GetPawn(),false);return true;
}
void UUmbraSurvivalComponent::MulticastPotion_Implementation(APawn* Pawn,bool bDrink)
{
    if(!Pawn || GetNetMode()==NM_DedicatedServer)return;
    if(USoundBase* Sound=bDrink?DrinkSound:PickupSound)UGameplayStatics::PlaySoundAtLocation(this,Sound,Pawn->GetActorLocation(),bDrink?.6f:.45f);
    const auto Class=bDrink?DrinkVisualClass:PickupVisualClass;
    if(Class)
    {
        auto* Visual=GetWorld()->SpawnActor<AUmbraSurvivalVisual>(Class,Pawn->GetActorLocation()-FVector(0,0,48),FRotator::ZeroRotator);
        if(Visual)Visual->AttachToComponent(Pawn->GetRootComponent(),FAttachmentTransformRules::KeepWorldTransform);
    }
}
void UUmbraSurvivalComponent::SpawnDashDust()
{
    if(!VisualCharacter.IsValid() || !DustVisualClass)return;
    const auto* C=VisualCharacter.Get();
    GetWorld()->SpawnActor<AUmbraSurvivalVisual>(DustVisualClass,C->GetActorLocation()-FVector(0,0,C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-6.f),C->GetActorRotation());
}
void UUmbraSurvivalComponent::MulticastDash_Implementation(ACharacter* Character,bool bStart,bool bFire,float Duration,bool bInterrupted)
{
    GetWorld()->GetTimerManager().ClearTimer(DustTimer);
    if(DashFX){DashFX->Deactivate();BoundParticleLifetime(GetWorld(),DashFX,3.f);DashFX=nullptr;}
    if(!Character)return;
    if(auto* Anim=Character->GetMesh()->GetAnimInstance();Anim && DashMontage)
    {
        if(bStart)Anim->Montage_Play(DashMontage,bUseAuthoredDashTiming?1.f:DashMontage->GetPlayLength()/FMath::Max(.1f,Duration));
        else if(bInterrupted || !bUseAuthoredDashTiming)Anim->Montage_Stop(.08f,DashMontage);
    }
    if(GetNetMode()==NM_DedicatedServer)return;
    VisualCharacter=Character;SpawnDashDust();
    if(bStart)GetWorld()->GetTimerManager().SetTimer(DustTimer,this,&ThisClass::SpawnDashDust,.075f,true);
    else VisualCharacter.Reset();
    if(USoundBase* Sound=bStart?DashSound:DashLandingSound)UGameplayStatics::PlaySoundAtLocation(this,Sound,Character->GetActorLocation(),.45f);
    if(!bFire)return;
    if(bStart && FireBlinkEffect)
    {
        auto* FX=UNiagaraFunctionLibrary::SpawnSystemAtLocation(this,FireBlinkEffect,Character->GetActorLocation()-FVector(0,0,35),Character->GetActorRotation(),FVector(FireEffectScale),true,false);
        if(FX){BindCharacterMesh(FX,Character);FX->Activate();BoundParticleLifetime(GetWorld(),FX,3.f);}
    }
    if(bStart && FireDashEffect)
    {
        // The imported effect uses capsule space; mesh space adds the character's -90 degree yaw and foot offset.
        DashFX=UNiagaraFunctionLibrary::SpawnSystemAttached(FireDashEffect,Character->GetRootComponent(),NAME_None,FVector::ZeroVector,FRotator::ZeroRotator,EAttachLocation::KeepRelativeOffset,true,false);
        if(DashFX){DashFX->SetRelativeScale3D(FVector(FireEffectScale));BindCharacterMesh(DashFX,Character);DashFX->Activate();BoundParticleLifetime(GetWorld(),DashFX,4.f);}
    }
    if(bStart && FireDashSound)UGameplayStatics::PlaySoundAtLocation(this,FireDashSound,Character->GetActorLocation());
}
void UUmbraSurvivalComponent::EndPlay(const EEndPlayReason::Type Reason)
{
    GetWorld()->GetTimerManager().ClearTimer(RefillTimer);
    GetWorld()->GetTimerManager().ClearTimer(DustTimer);
    if(DashFX)DashFX->DestroyComponent();
    Super::EndPlay(Reason);
}
void UUmbraSurvivalComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{ Super::GetLifetimeReplicatedProps(OutLifetimeProps);DOREPLIFETIME_CONDITION(UUmbraSurvivalComponent,PotionCharges,COND_OwnerOnly); }
