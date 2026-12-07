#include "Stats/UmbraStatTestingComponent.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Abilities/UmbraBasicAttackAbility.h"
#include "AbilitySystem/Damage/UmbraDamageBonusComponent.h"
#include "GameplayEffect.h"
#include "Engine/World.h"

namespace
{
bool Buckets(const AUmbraPlayerState* P)
{
    const auto* A=P?P->GetPrimaryAttackAbilityDefaults():nullptr;
    return A && A->GetConfiguredDamage().Typed.Model!=EUmbraDamageModel::Legacy && A->GetConfiguredDamage().Typed.bUseDamageBuckets;
}
FGameplayAttribute TestAttribute(EUmbraCombatStat S,const AUmbraPlayerState* P)
{
    if(S==EUmbraCombatStat::AttackPower)return UUmbraAttributeSet::GetAttackPowerBonusAttribute();
    if(S==EUmbraCombatStat::AbilityPower)return UUmbraAttributeSet::GetAbilityPowerBonusAttribute();
    if(S==EUmbraCombatStat::CriticalDamage && !Buckets(P))return UUmbraAttributeSet::GetCriticalDamageMultiplierAttribute();
    if(S>=EUmbraCombatStat::CriticalDamage && S<=EUmbraCombatStat::ShadowDamage)return {};
    return UmbraCombatStats::AttributeFor(S);
}
}
bool UUmbraStatTestingComponent::IsAvailable(const AUmbraPlayerState* P)
{
#if WITH_EDITOR
    return P && P->GetWorld() && P->GetWorld()->IsGameWorld() && P->GetNetMode()==NM_Standalone && P->HasAuthority();
#else
    return false;
#endif
}
UUmbraStatTestingComponent* UUmbraStatTestingComponent::FindOrAdd(AUmbraPlayerState* P)
{
    if(!IsAvailable(P))return nullptr;
    if(auto* C=P->FindComponentByClass<UUmbraStatTestingComponent>())return C;
    auto* C=NewObject<UUmbraStatTestingComponent>(P);P->AddInstanceComponent(C);C->RegisterComponent();return C;
}
float UUmbraStatTestingComponent::Step(EUmbraCombatStat S)
{
    switch(S)
    {
    case EUmbraCombatStat::None:case EUmbraCombatStat::BaseWeaponDamage:case EUmbraCombatStat::EquipLoad:case EUmbraCombatStat::MaxEquipLoad:return 0;
    case EUmbraCombatStat::MaxHealth:return 50;
    case EUmbraCombatStat::MaxResource:case EUmbraCombatStat::Armor:case EUmbraCombatStat::MagicResist:case EUmbraCombatStat::AbilityHaste:return 5;
    case EUmbraCombatStat::Thorn:return 1;
    case EUmbraCombatStat::ResourceRegeneration:case EUmbraCombatStat::HealthRegeneration:return .5f;
    case EUmbraCombatStat::MoveSpeed:return 25;
    case EUmbraCombatStat::CriticalChance:case EUmbraCombatStat::DodgeChance:case EUmbraCombatStat::BlockChance:case EUmbraCombatStat::LuckyHitChance:return .01f;
    default:return S>=EUmbraCombatStat::SlashingResistance&&S<=EUmbraCombatStat::ShadowResistance?.01f:.05f;
    }
}
FText UUmbraStatTestingComponent::Hint(EUmbraCombatStat S)
{
    FString Text;
    if(S==EUmbraCombatStat::BaseWeaponDamage)Text=TEXT("由武器派生，使用装备测试。");
    else if(S==EUmbraCombatStat::EquipLoad||S==EUmbraCombatStat::MaxEquipLoad)Text=TEXT("由装备与容量规则计算；当前未接入负重移动惩罚。");
    else if(S==EUmbraCombatStat::AttackPower||S==EUmbraCombatStat::AbilityPower)Text=TEXT("测试加成每次 5 个百分点；基础值为 0 时仍为 0。影响读取攻击力/法强系数的伤害；纯武器通道不自动放大。");
    else if(S==EUmbraCombatStat::AttackSpeed)Text=TEXT("每次调整底层攻速倍率 0.05，面板换算为次/秒。");
    else if(S>=EUmbraCombatStat::CriticalDamage&&S<=EUmbraCombatStat::ShadowDamage)Text=TEXT("每次增加 5 个百分点的对应伤害加成；减号撤回测试加成。暴击倍率按普攻规则显示参考值。");
    else if(S==EUmbraCombatStat::MoveSpeed)Text=TEXT("每次调整基础移速 25 cm/s，实际移动还受移速加成影响。");
    else if(Step(S)<.1f)Text=FString::Printf(TEXT("每次调整 %g 个百分点。"),Step(S)*100);
    else Text=FString::Printf(TEXT("每次调整 %g 点%s。"),Step(S),(S==EUmbraCombatStat::HealthRegeneration||S==EUmbraCombatStat::ResourceRegeneration)?TEXT("/秒"):TEXT(""));
    if(Step(S)>0)Text+=TEXT(" Shift 点击为十倍；仅本次运行生效。");
    return FText::FromString(Text);
}
float UUmbraStatTestingComponent::NextAmount(EUmbraCombatStat S,int32 Steps) const
{
    const auto* P=Cast<AUmbraPlayerState>(GetOwner());
    const auto* ASC=P?P->GetUmbraAbilitySystemComponent():nullptr;
    const float Old=Amounts.FindRef(S), Delta=Step(S)*FMath::Clamp(Steps,-10,10);
    if(!ASC)return Old;
    const auto A=TestAttribute(S,P);
    if(!A.IsValid())return FMath::Clamp(Old+Delta,0.f,100.f);
    const float Current=ASC->GetNumericAttribute(A);
    float Min=0,Max=1000000;
    if(S==EUmbraCombatStat::MaxHealth||S==EUmbraCombatStat::CriticalDamage)Min=1;
    if(S==EUmbraCombatStat::AttackSpeed){Min=UUmbraAttributeSet::MinAttackSpeedMultiplier;Max=UUmbraAttributeSet::MaxAttackSpeedMultiplier;}
    if(S==EUmbraCombatStat::CriticalChance||S==EUmbraCombatStat::DodgeChance||S==EUmbraCombatStat::BlockChance||S==EUmbraCombatStat::BlockReduction||S==EUmbraCombatStat::LuckyHitChance)Max=1;
    if(S>=EUmbraCombatStat::SlashingResistance&&S<=EUmbraCombatStat::ShadowResistance)
    {
        const auto* Attack=P->GetPrimaryAttackAbilityDefaults();
        const auto* Rules=Attack?Attack->GetConfiguredDamage().Typed.Rules.Get():nullptr;
        if(Rules&&Rules->bUsePercentageResistance)Max=Rules->MaximumTypeResistance;
    }
    // Bound the increment against the live value; never bake equipment into the base.
    return Old+(Delta>0?FMath::Clamp(Delta,0.f,FMath::Max(0.f,Max-Current)):FMath::Clamp(Delta,FMath::Min(0.f,Min-Current),0.f));
}
bool UUmbraStatTestingComponent::CanAdjust(EUmbraCombatStat S,int32 Direction) const
{
    return IsAvailable(Cast<AUmbraPlayerState>(GetOwner()))&&Step(S)>0&&!FMath::IsNearlyEqual(NextAmount(S,Direction),Amounts.FindRef(S));
}
bool UUmbraStatTestingComponent::Adjust(EUmbraCombatStat S,int32 Steps)
{
    auto* P=Cast<AUmbraPlayerState>(GetOwner());
    if(!IsAvailable(P)||Step(S)<=0||Steps==0)return false;
    auto* ASC=P->GetUmbraAbilitySystemComponent();
    if(!ASC||!ASC->IsActorInfoReady())return false;
    const float Amount=NextAmount(S,Steps),Old=Amounts.FindRef(S);
    if(FMath::IsNearlyEqual(Amount,Old))return false;
    const auto Attribute=TestAttribute(S,P);
    // Each click is one reversible GE delta. No remove/reapply window can clip a health cap.
    if(Attribute.IsValid())
    {
        auto* GE=NewObject<UGameplayEffect>(this);GE->DurationPolicy=EGameplayEffectDurationType::Infinite;
        auto& M=GE->Modifiers.AddDefaulted_GetRef();M.Attribute=Attribute;M.ModifierOp=EGameplayModOp::Additive;M.ModifierMagnitude=FScalableFloat(Amount-Old);
        const auto Handle=ASC->ApplyGameplayEffectToSelf(GE,1,ASC->MakeEffectContext());
        if(!Handle.IsValid())return false;
        // Independent click handles retain exact reversibility even after equipment changes.
        AttributeHandles.Add(Handle);
    }
    else
    {
        const auto Previous=Handles.FindRef(S);
        if(Amount>UE_SMALL_NUMBER)
        {
            auto* GE=NewObject<UGameplayEffect>(this);GE->DurationPolicy=EGameplayEffectDurationType::Infinite;
            auto& B=GE->FindOrAddComponent<UUmbraDamageBonusComponent>().Bonuses.AddDefaulted_GetRef();
            B.Magnitude=FScalableFloat(Amount);B.bRequiresCritical=S==EUmbraCombatStat::CriticalDamage;B.bRequiresVulnerable=S==EUmbraCombatStat::VulnerableDamage;
            if(S>=EUmbraCombatStat::SlashingDamage&&S<=EUmbraCombatStat::ShadowDamage)B.Types.Add(EUmbraWeaponDamageType(int32(S)-int32(EUmbraCombatStat::SlashingDamage)));
            const auto Handle=ASC->ApplyGameplayEffectToSelf(GE,1,ASC->MakeEffectContext());
            if(!Handle.IsValid())return false;Handles.Add(S,Handle);
        }
        else Handles.Remove(S);
        if(Previous.IsValid())ASC->RemoveActiveGameplayEffect(Previous);
    }
    Amounts.Add(S,Amount);OnChanged.Broadcast();return true;
}
void UUmbraStatTestingComponent::ResetTests()
{
    auto* P=Cast<AUmbraPlayerState>(GetOwner());if(!IsAvailable(P))return;
    auto* ASC=P->GetUmbraAbilitySystemComponent();
    // Remove negative changes first, so cancelling opposing test deltas cannot transiently reduce caps.
    for(int32 Pass=0;Pass<2;++Pass)for(const auto H:AttributeHandles)
        if(const auto* E=ASC->GetActiveGameplayEffect(H))
            if((E->Spec.GetModifierMagnitude(0)<0)==(Pass==0))ASC->RemoveActiveGameplayEffect(H);
    for(const auto& Pair:Handles)ASC->RemoveActiveGameplayEffect(Pair.Value);
    AttributeHandles.Reset();Handles.Reset();Amounts.Reset();OnChanged.Broadcast();
}
