#include "Skills/UmbraSkillBranches.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Player/UmbraProgressionComponent.h"
#include "AbilitySystemComponent.h"

bool FUmbraSkillBranchTuning::IsValid() const
{
    if(!FMath::IsFinite(BowRapidSpeed)||BowRapidSpeed<1.f||BowRapidSpeed>3.f
        ||!FMath::IsFinite(BowBounceRange)||BowBounceRange<1.f||BowBounceRange>1500.f
        ||!FMath::IsFinite(BowBounceDamage)||BowBounceDamage<=0.f||BowBounceDamage>1.f
        ||!FMath::IsFinite(BowSplitAngle)||BowSplitAngle<5.f||BowSplitAngle>80.f
        ||!FMath::IsFinite(BowSplitDamage)||BowSplitDamage<=0.f||BowSplitDamage>1.f
        ||!FMath::IsFinite(BowGiantScale)||BowGiantScale<1.f||BowGiantScale>3.f
        ||!FMath::IsFinite(BowGiantRadiusScale)||BowGiantRadiusScale<1.f||BowGiantRadiusScale>3.f)return false;
    for (float V : {WaveSpeedPerRank,WaveRangePerRank,WaveWidthPerRank,OrbitSpeedPerRank,OrbitSecondsPerRank,OrbitDamagePerRank})
        if (!FMath::IsFinite(V) || V<0.f || V>10.f) return false;
    return FMath::IsFinite(SpreadDegrees)&&SpreadDegrees>=0.f&&SpreadDegrees<=45.f
        && FMath::IsFinite(SpreadDamage)&&SpreadDamage>0.f&&SpreadDamage<=1.f
        && FMath::IsFinite(PierceSecondDamage)&&PierceSecondDamage>0.f&&PierceSecondDamage<=1.f
        && FMath::IsFinite(PierceThirdDamage)&&PierceThirdDamage>0.f&&PierceThirdDamage<=PierceSecondDamage
        && FMath::IsFinite(GiantVisualScale)&&GiantVisualScale>=1.f&&GiantVisualScale<=3.f
        && FMath::IsFinite(GiantHitRadiusScale)&&GiantHitRadiusScale>=1.f&&GiantHitRadiusScale<=3.f;
}
bool UmbraSkillBranches::IsWave(const UUmbraSweepDefinition* D)
{ return D&&D->bEnableBranches&&D->Execution==EUmbraSkillExecution::Projectile&&D->bTargetedDirection; }
bool UmbraSkillBranches::Supports(const UUmbraSweepDefinition* D)
{ return IsBow(D)||IsWave(D)||(D&&D->bEnableBranches&&D->Execution==EUmbraSkillExecution::SwordStorm&&D->bOrbitSword); }
bool UmbraSkillBranches::IsBow(const UUmbraSweepDefinition* D)
{return D&&D->bEnableBranches&&(D->Execution==EUmbraSkillExecution::RapidFire||D->Execution==EUmbraSkillExecution::PenetratingShot);}
bool UmbraSkillBranches::SupportsNode(const UUmbraSweepDefinition* D,int32 N)
{return Supports(D)&&N>=1&&N<=5&&(!IsBow(D)||N>=4);}
FUmbraSkillBranchSnapshot UmbraSkillBranches::Resolve(const UUmbraSweepDefinition* D,const FUmbraSkillBranchState& S)
{
    FUmbraSkillBranchSnapshot R;
    if (!Supports(D)||!D->BranchTuning.IsValid()) return R;
    const auto& T=D->BranchTuning;
    R.Mutation=S.Mutation==4||S.Mutation==5?S.Mutation:0;
    if (IsBow(D))
    {
        if(D->Execution==EUmbraSkillExecution::RapidFire)
        {
            if(R.Mutation==4){R.BounceRange=T.BowBounceRange;R.SecondaryArrowDamage=T.BowBounceDamage;}
            if(R.Mutation==5)R.BowCadence=T.BowRapidSpeed;
        }
        else
        {
            if(R.Mutation==4){R.SpreadDegrees=T.BowSplitAngle;R.SecondaryArrowDamage=T.BowSplitDamage;}
            if(R.Mutation==5){R.VisualScale=T.BowGiantScale;R.HitRadiusScale=T.BowGiantRadiusScale;}
        }
    }
    else if (IsWave(D))
    {
        R.Speed+=FMath::Clamp(S.First,0,3)*T.WaveSpeedPerRank;
        R.Range+=FMath::Clamp(S.Second,0,3)*T.WaveRangePerRank;
        R.Width+=FMath::Clamp(S.Third,0,3)*T.WaveWidthPerRank;
        R.SpreadDegrees=T.SpreadDegrees;
        R.Damage=R.Mutation==4?T.SpreadDamage:1.f;
        R.PierceSecondDamage=T.PierceSecondDamage;R.PierceThirdDamage=T.PierceThirdDamage;
    }
    else
    {
        R.Speed+=FMath::Clamp(S.First,0,3)*T.OrbitSpeedPerRank;
        R.ExtraSeconds=FMath::Clamp(S.Second,0,3)*T.OrbitSecondsPerRank;
        R.Damage+=FMath::Clamp(S.Third,0,3)*T.OrbitDamagePerRank;
        R.VisualScale=R.Mutation==5?T.GiantVisualScale:1.f;
        R.HitRadiusScale=R.Mutation==5?T.GiantHitRadiusScale:1.f;
    }
    return R;
}
FUmbraSkillBranchSnapshot UmbraSkillBranches::Capture(const UUmbraSweepDefinition* D,const UAbilitySystemComponent* ASC)
{
    const auto* P=ASC&&ASC->GetOwnerActor()?ASC->GetOwnerActor()->FindComponentByClass<UUmbraProgressionComponent>():nullptr;
    return Resolve(D,P&&D?P->GetSkillBranches(D->SkillId):FUmbraSkillBranchState{});
}
FText UmbraSkillBranches::NodeName(const UUmbraSweepDefinition* D,int32 N)
{
    if(IsBow(D))return FText::FromString(D->Execution==EUmbraSkillExecution::RapidFire
        ? (N==4?TEXT("弹射"):N==5?TEXT("加速"):TEXT("快射"))
        : (N==4?TEXT("分裂"):N==5?TEXT("巨箭"):TEXT("穿射")));
    const TCHAR* Wave[]={TEXT("斩切波"),TEXT("疾波"),TEXT("延锋"),TEXT("宽刃"),TEXT("三锋剑气"),TEXT("贯穿剑气")};
    const TCHAR* Orbit[]={TEXT("环绕剑"),TEXT("迅旋"),TEXT("恒持"),TEXT("锋锐"),TEXT("多剑环绕"),TEXT("巨型环绕剑")};
    return FText::FromString((IsWave(D)?Wave:Orbit)[FMath::Clamp(N,0,5)]);
}
FText UmbraSkillBranches::Describe(const UUmbraSweepDefinition* D,int32 N,int32 Rank)
{
    if(!SupportsNode(D,N))return FText::GetEmpty();
    if(IsBow(D))
    {
        const auto& B=D->BranchTuning;
        FString Effect;
        if(D->Execution==EUmbraSkillExecution::RapidFire)
            Effect=N==4?FString::Printf(TEXT("每支箭命中后弹射1次，寻找%.1f米内另一敌人，造成%.0f%%伤害。不能穿墙，不重复命中原目标。"),B.BowBounceRange/100.f,B.BowBounceDamage*100.f)
                :FString::Printf(TEXT("射击动作与出箭节奏加快至%.2f倍。箭数、伤害和冷却不变。"),B.BowRapidSpeed);
        else
            Effect=N==4?FString::Printf(TEXT("主箭每次接触新敌人，向两侧各分裂1箭，造成%.0f%%伤害。分裂箭不再分裂；同一主箭及其分裂箭对每个敌人最多命中1次。"),B.BowSplitDamage*100.f)
                :FString::Printf(TEXT("箭体放大至%.2f倍，碰撞半径放大至%.2f倍，强化长尾与命中表现。伤害不变。"),B.BowGiantScale,B.BowGiantRadiusScale);
        return FText::FromString((Rank>0?FString(TEXT("已解锁\n")):FString(TEXT("未解锁 · 消耗1点\n")))+Effect+TEXT("\n\n与另一变异互斥，可重置后切换。"));
    }
    const auto& T=D->BranchTuning;
    const int32 Max=N<=3?3:1;Rank=FMath::Clamp(Rank,0,Max);
    const auto Value=[&](int32 R)
    {
        FUmbraSkillBranchState S;if(N==1)S.First=R;else if(N==2)S.Second=R;else if(N==3)S.Third=R;else S.Mutation=R?N:0;
        const auto V=Resolve(D,S);
        if(IsWave(D))
        {
            if(N==1)return FString::Printf(TEXT("剑气速度 %.1f 米/秒"),D->ProjectileInitialSpeed*V.Speed/100.f);
            if(N==2)return FString::Printf(TEXT("剑气射程 %.1f 米"),D->TargetLineLength*V.Range/100.f);
            if(N==3)return FString::Printf(TEXT("剑气宽度 %.2f 米"),D->TargetLineHalfWidth*2.f*V.Width/100.f);
            if(N==4)return FString::Printf(TEXT("%d道剑气 · 每道 %.0f%% 伤害"),R?3:1,R?T.SpreadDamage*100.f:100.f);
            return R?FString::Printf(TEXT("最多3人 · 100%% / %.0f%% / %.0f%%"),T.PierceSecondDamage*100.f,T.PierceThirdDamage*100.f):FString(TEXT("命中首排后消散"));
        }
        if(N==1)return FString::Printf(TEXT("环绕一周 %.2f 秒"),D->OrbitPeriod/V.Speed);
        if(N==2)return FString::Printf(TEXT("持续 %.1f 秒"),D->OrbitDuration+V.ExtraSeconds);
        if(N==3)return FString::Printf(TEXT("伤害加成 +%.0f%%"),(V.Damage-1.f)*100.f);
        if(N==4)return FString::Printf(TEXT("%d把环绕剑"),R?3:1);
        return FString::Printf(TEXT("剑身 %.1f 倍 · 命中半径 %.0f 厘米"),V.VisualScale,D->OrbitHitRadius*V.HitRadiusScale);
    };
    FString Text=FString::Printf(TEXT("当前（%d/%d）\n%s\n\n"),Rank,Max,*Value(Rank));
    Text+=Rank<Max?FString::Printf(TEXT("下一级（%d/%d）\n%s"),Rank+1,Max,*Value(Rank+1)):TEXT("已满级");
    if(IsWave(D)&&N==4)Text+=TEXT("\n\n同一敌人只受一次伤害。与贯穿互斥。");
    if(IsWave(D)&&N==5)Text+=TEXT("\n\n不能穿墙。与三锋互斥。");
    if(!IsWave(D)&&N==1)Text+=TEXT("\n\n旋转越快，命中越频繁。");
    if(!IsWave(D)&&N==4)Text+=TEXT("\n\n每把剑扫过敌人时命中。与巨型剑互斥。");
    if(!IsWave(D)&&N==5)Text+=TEXT("\n\n轨道半径不变。与多剑互斥。");
    return FText::FromString(Text);
}
bool UmbraSkillBranches::ContainsWaveTarget(const UUmbraSweepDefinition* D,const FUmbraSkillBranchSnapshot& S,const FVector& O,const FVector& F,const FVector& T)
{
    if(!D)return false;
    const FVector Delta=T-O;const float Along=FVector::DotProduct(Delta,F);
    return Along>=0.f&&Along<=D->TargetLineLength*S.Range&&FMath::Abs(FVector::DotProduct(Delta,FVector(-F.Y,F.X,0)))<=D->TargetLineHalfWidth*S.Width
        && !Delta.ContainsNaN() && FMath::Abs(Delta.Z)<=D->HeightTolerance;
}
