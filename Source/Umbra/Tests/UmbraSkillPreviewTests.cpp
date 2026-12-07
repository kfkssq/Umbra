#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Skills/UmbraSkillPreview.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSweepAbility.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Engine/World.h"
#include "Engine/CurveTable.h"
#include "UI/UmbraSkillDescription.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSkillPreviewTest,"Umbra.UI.SkillDescription.SourceEndpoints",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraSkillPreviewTest::RunTest(const FString& Parameters)
{
    const FText NumericInput=FText::FromString(TEXT("持续0.25秒，提升15%；已有<v type=\"2\" tip=\"等级3\">20%</>。"));
    const FText NumericRich=UUmbraSkillDescription::FormatNumericText(NumericInput);
    TestTrue(TEXT("Decimal value uses underline run"),NumericRich.ToString().Contains(TEXT(">0.25</>")));
    TestTrue(TEXT("Percentage includes percent sign"),NumericRich.ToString().Contains(TEXT(">15%</>")));
    TestTrue(TEXT("Existing colored term and metadata are preserved"),NumericRich.ToString().Contains(TEXT("<v type=\"2\" tip=\"等级3\">20%</>")));
    TestTrue(TEXT("Formatting is idempotent"),NumericRich.EqualTo(UUmbraSkillDescription::FormatNumericText(NumericRich)));
    auto* World=UWorld::CreateWorld(EWorldType::Game,false);
    auto* PS=World->SpawnActor<AUmbraPlayerState>();auto* ASC=PS->GetUmbraAbilitySystemComponent();
    ASC->InitializeComponent();ASC->InitAbilityActorInfo(PS,PS);PS->InitializeAttributes();
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetAttackPowerAttribute(),100.f);
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetAbilityPowerAttribute(),40.f);
    auto* D=NewObject<UUmbraSweepDefinition>();D->bUseLevelDamage=true;
    D->BaseHitDamage.Minimum=FScalableFloat(20.f);D->BaseHitDamage.Maximum=FScalableFloat(30.f);D->BaseHitDamage.PowerCoefficient=FScalableFloat(.5f);
    FUmbraSkillSlot SkillSlot;SkillSlot.Definition=D;SkillSlot.InputTag=UmbraGameplayTags::Input_Skill_Three;
    FGameplayAbilitySpec Spec(UUmbraSweepAbility::StaticClass(),1,INDEX_NONE,D);
    Spec.GetDynamicSpecSourceTags().AddTag(SkillSlot.InputTag);const auto Handle=ASC->GiveAbility(Spec);
    const float Health=ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute());
    const auto Effects=ASC->GetActiveEffects(FGameplayEffectQuery()).Num();
    TArray<FUmbraSkillPreviewChannel> Channels;
    TestTrue(TEXT("Granted level formula"),UmbraSkillPreview::Read(SkillSlot,ASC,Channels));
    if(Channels.Num()==1){TestEqual(TEXT("Minimum with AD"),Channels[0].Minimum,70.);TestEqual(TEXT("Maximum with AD"),Channels[0].Maximum,80.);}
    else AddError(TEXT("Expected one physical channel"));
    const FString CompactTree = UUmbraSkillDescription::BuildDescription(SkillSlot,ASC,false,true).ToString();
    TestFalse(TEXT("Collapsed tree omits sources"),CompactTree.Contains(TEXT("来源：")));
    TestTrue(TEXT("Collapsed tree retains next level"),CompactTree.Contains(TEXT("下一级：")));
    TestTrue(TEXT("Detailed tree retains sources"),UUmbraSkillDescription::BuildDescription(SkillSlot,ASC,true,true).ToString().Contains(TEXT("来源：")));
    const FString Tooltip = UUmbraSkillDescription::BuildDescription(SkillSlot,ASC,false,false).ToString();
    TestTrue(TEXT("Tooltip retains current source damage"),Tooltip.Contains(TEXT("70–80")));
    TestFalse(TEXT("Plain tooltip contains no rich markup"),Tooltip.Contains(TEXT("<v")));
    TestFalse(TEXT("Compact tooltip omits source breakdown"),Tooltip.Contains(TEXT("来源：")));
    TestFalse(TEXT("Compact tooltip omits next level"),Tooltip.Contains(TEXT("下一级")));
    TestFalse(TEXT("Tooltip omits removed settlement sentence"),Tooltip.Contains(TEXT("以上为来源伤害")));
    auto* Focus=NewObject<UUmbraSweepDefinition>();Focus->Execution=EUmbraSkillExecution::BattleFocus;
    Focus->bUseSchoolBuffGrowth=true;Focus->FocusCriticalGrowth=FScalableFloat(.2f);Focus->FocusAttackSpeedGrowth=FScalableFloat(.15f);
    FUmbraSkillSlot FocusSlot;FocusSlot.Definition=Focus;
    const FString FocusRich=UUmbraSkillDescription::BuildDescription(FocusSlot,nullptr,false,true).ToString();
    TestTrue(TEXT("Percent sign is underlined with critical value"),FocusRich.Contains(TEXT(">20%</>")));
    TestTrue(TEXT("Percent sign is underlined with speed value"),FocusRich.Contains(TEXT(">15%</>")));
    const FString FocusPlain=UUmbraSkillDescription::BuildDescription(FocusSlot,nullptr,false,false).ToString();
    TestTrue(TEXT("Tooltip uses percentage increase"),FocusPlain.Contains(TEXT("暴击率提高 20%；攻击速度提高 15%")));
    TestFalse(TEXT("No percentage point wording"),FocusRich.Contains(TEXT("百分点")));
    ASC->SetNumericAttributeBase(UUmbraAttributeSet::GetAttackPowerAttribute(),200.f);
    TestTrue(TEXT("Updated GAS attribute"),UmbraSkillPreview::Read(SkillSlot,ASC,Channels));
    if(Channels.Num()==1)TestEqual(TEXT("Changed source endpoint"),Channels[0].Minimum,120.);
    TestTrue(TEXT("Tooltip follows GAS changes"),UUmbraSkillDescription::BuildDescription(SkillSlot,ASC,false,false).ToString().Contains(TEXT("120–130")));
    TestFalse(TEXT("No invented growth for constant tuning"),UmbraSkillPreview::ReadNextLevel(SkillSlot,ASC,Channels));
    auto* Table=NewObject<UCurveTable>();auto& Curve=Table->AddRichCurve(TEXT("Base"));Curve.AddKey(1.f,20.f);Curve.AddKey(2.f,40.f);
    D->BaseHitDamage.Minimum=FScalableFloat(1.f);D->BaseHitDamage.Minimum.Curve.CurveTable=Table;D->BaseHitDamage.Minimum.Curve.RowName=TEXT("Base");
    D->BaseHitDamage.Maximum=D->BaseHitDamage.Minimum;
    TestTrue(TEXT("Authored next-level endpoint"),UmbraSkillPreview::ReadNextLevel(SkillSlot,ASC,Channels));
    if(Channels.Num()==1)TestEqual(TEXT("Next-level curve plus unchanged AD"),Channels[0].Minimum,140.);
    TestEqual(TEXT("Preview does not upgrade spec"),ASC->FindAbilitySpecFromHandle(Handle)->Level,1);
    FUmbraSkillDamageSnapshot Cast;TestTrue(TEXT("Actual capture at level two"),UmbraSkillDamage::Capture(D,ASC,SkillSlot.InputTag,2.f,Cast));
    FUmbraTypedDamageConfig Sample;TestTrue(TEXT("Actual sampled config"),Cast.Sample(Sample));
    if(Channels.Num()==1&&Sample.Channels.Num()==1)TestEqual(TEXT("Preview matches cast source endpoint"),Channels[0].Minimum,double(Sample.Channels[0].BaseDamage)+200.*Sample.Channels[0].AttackPowerCoefficient);
    ASC->FindAbilitySpecFromHandle(Handle)->Level=2;
    TestFalse(TEXT("Never extrapolate beyond authored curve"),UmbraSkillPreview::ReadNextLevel(SkillSlot,ASC,Channels));
    ASC->FindAbilitySpecFromHandle(Handle)->Level=1;
    D->BaseHitDamage.Minimum.Curve.RowName=TEXT("Missing");
    TestFalse(TEXT("Missing row rejected"),UmbraSkillPreview::ReadNextLevel(SkillSlot,ASC,Channels));
    D->BaseHitDamage.Minimum.Curve.RowName=TEXT("Base");
    D->bUseLevelDamage=false;D->Damage.Typed.Model=EUmbraDamageModel::ExplicitChannels;
    FUmbraAttackDamageChannel Fire;Fire.Type=EUmbraWeaponDamageType::Fire;Fire.BaseDamage=10;Fire.AbilityPowerCoefficient=.5f;D->Damage.Typed.Channels={Fire};
    TestTrue(TEXT("Explicit magical channel"),UmbraSkillPreview::Read(SkillSlot,ASC,Channels));
    if(Channels.Num()==1)TestEqual(TEXT("AP endpoint"),Channels[0].Minimum,30.);
    D->Damage.Typed.Channels[0].AbilityPowerCoefficient=-.01f;
    TestFalse(TEXT("Invalid negative coefficient is not a plausible preview"),UmbraSkillPreview::Read(SkillSlot,ASC,Channels));
    TestTrue(TEXT("Invalid preview clears partial output"),Channels.IsEmpty());
    D->Damage.Typed.Channels[0].AbilityPowerCoefficient=.5f;
    D->Execution=EUmbraSkillExecution::StoneRecovery;D->bRecoveryLava=true;
    D->RecoveryLavaDuration=4.f;D->RecoveryBurnInterval=.5f;
    D->bUseLavaTotalGrowth=true;D->LavaTotalBase=FScalableFloat(80.f);D->LavaTotalAPCoefficient=FScalableFloat(.5f);
    TestTrue(TEXT("Same element from separate sources is valid"),UmbraSkillPreview::Read(SkillSlot,ASC,Channels));
    TestEqual(TEXT("Hit and independent lava retained"),Channels.Num(),2);
    const FString PeriodicTooltip = UUmbraSkillDescription::BuildDescription(SkillSlot,ASC,false,false).ToString();
    TestTrue(TEXT("Tooltip retains independent lava"),PeriodicTooltip.Contains(TEXT("独立熔岩")));
    TestTrue(TEXT("Tooltip retains total duration"),PeriodicTooltip.Contains(TEXT("4 秒")));
    TestTrue(TEXT("Tooltip retains tick interval"),PeriodicTooltip.Contains(TEXT("间隔 0.5 秒")));
    const auto Tick=UmbraSkillDamage::ResolveLava(D,1.f,.5f);
    TestEqual(TEXT("Lava tick unchanged base"),Tick.BaseDamage,10.f);
    TestEqual(TEXT("Lava tick unchanged AP"),Tick.AbilityPowerCoefficient,.0625f);
    if(Channels.Num()==2)
    {
        TestEqual(TEXT("Independent lava identity"),Channels[1].SourceId,FName(TEXT("Lava")));
        TestEqual(TEXT("Lava preview matches eight runtime ticks"),Channels[1].Minimum,8.*(Tick.BaseDamage+40.*Tick.AbilityPowerCoefficient));
        TestEqual(TEXT("Explicit base contribution"),Channels[0].BaseMinimum,10.);
        TestEqual(TEXT("Explicit AP contribution"),Channels[0].AbilityContribution,20.);
    }
    TestEqual(TEXT("Preview never damages"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()),Health);
    TestEqual(TEXT("Preview never applies effects"),ASC->GetActiveEffects(FGameplayEffectQuery()).Num(),Effects);
    ASC->ClearAbility(Handle);TestFalse(TEXT("No invented level for ungranted skill"),UmbraSkillPreview::Read(SkillSlot,ASC,Channels));
    World->DestroyWorld(false);return true;
}
#endif
