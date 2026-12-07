#include "UI/UmbraSkillDescription.h"
#include "Player/UmbraSurvivalComponent.h"
#include "AbilitySystemComponent.h"
#include "Engine/CurveTable.h"
#include "UI/UmbraSchoolStyle.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSkillPreview.h"
#include "Items/UmbraItemTooltipData.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Images/SImage.h"
#include "Styling/CoreStyle.h"

namespace
{
    FString Escape(FString S) { return S.Replace(TEXT("&"),TEXT("&amp;")).Replace(TEXT("<"),TEXT("&lt;")).Replace(TEXT(">"),TEXT("&gt;")).Replace(TEXT("\""),TEXT("&quot;")); }
    FString Number(double V) { FNumberFormattingOptions F; F.MaximumFractionalDigits=1; return FText::AsNumber(V,&F).ToString(); }
    FString Term(const FString& Value,const FString& Tip,int32 Type=-1,const TCHAR* Icon=TEXT(""))
    { return FString::Printf(TEXT("<v type=\"%d\" tip=\"%s\" icon=\"%s\">%s</>"),Type,*Escape(Tip),Icon,*Escape(Value)); }

    class FSkillDecorator final : public FRichTextDecorator
    {
    public:
        explicit FSkillDecorator(URichTextBlock* W):FRichTextDecorator(W){}
        virtual bool Supports(const FTextRunParseResults& R,const FString&) const override { return R.Name==TEXT("v"); }
    protected:
        virtual TSharedPtr<SWidget> CreateDecoratorWidget(const FTextRunInfo& R,const FTextBlockStyle& Style) const override
        {
            const int32 Type=FCString::Atoi(*R.MetaData.FindRef(TEXT("type")));
            FLinearColor Color=Type>=0&&Type<=8 ? GetDefault<UUmbraSchoolStyle>()->Color(EUmbraWeaponDamageType(Type)) : FLinearColor(.83f,.68f,.4f);
            const FString Icon=R.MetaData.FindRef(TEXT("icon"));
            if(Icon==TEXT("ad"))Color=FLinearColor(1.f,.48f,.16f);
            if(Icon==TEXT("ap"))Color=FLinearColor(.68f,.43f,.92f);
            if(Type==9)Color=FLinearColor(.48f,.66f,.40f);
            auto Row=SNew(SHorizontalBox).ToolTipText(FText::FromString(R.MetaData.FindRef(TEXT("tip"))));
            if(const auto* W=Cast<UUmbraSkillDescription>(Owner);W&&!Icon.IsEmpty())
            {
                const auto* Brush=Icon==TEXT("ad")?&W->AttackPowerIcon:&W->AbilityPowerIcon;
                if(Brush->GetResourceObject())Row->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0,0,4,0)
                    [SNew(SBox).WidthOverride(Style.Font.Size).HeightOverride(Style.Font.Size)[SNew(SImage).Image(Brush)]];
            }
            Row->AddSlot().AutoWidth()[SNew(SVerticalBox)
                +SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Text(R.Content).Font(Style.Font).ColorAndOpacity(Color)]
                +SVerticalBox::Slot().AutoHeight()[SNew(SBox).HeightOverride(1)[SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush")).ColorAndOpacity(Color)]]];
            return Row;
        }
    };
}

TSharedPtr<ITextDecorator> UUmbraSkillDescriptionDecorator::CreateDecorator(URichTextBlock* InOwner)
{ return MakeShared<FSkillDecorator>(InOwner); }

FText UUmbraSkillDescription::FormatNumericText(const FText& Text)
{
    const FString Input=Text.ToString();FString Output;int32 Depth=0;
    for(int32 I=0;I<Input.Len();)
    {
        if(Input[I]==TEXT('<'))
        {
            const int32 Start=I;while(I<Input.Len()&&Input[I]!=TEXT('>'))++I;
            if(I<Input.Len())++I;
            const FString Tag=Input.Mid(Start,I-Start);Output+=Tag;
            if(Tag.StartsWith(TEXT("</")))Depth=FMath::Max(0,Depth-1);
            else if(!Tag.EndsWith(TEXT("/>")))++Depth;
            continue;
        }
        if(Depth==0&&FChar::IsDigit(Input[I]))
        {
            const int32 Start=I++;
            while(I<Input.Len())
            {
                if(FChar::IsDigit(Input[I])){++I;continue;}
                if(I+1<Input.Len()&&FChar::IsDigit(Input[I+1])&&(Input[I]==TEXT('.')||Input[I]==TEXT(',')||Input[I]==TEXT('/')||Input[I]==TEXT('–'))){++I;continue;}
                break;
            }
            if(I<Input.Len()&&Input[I]==TEXT('%'))++I;
            Output+=::Term(Input.Mid(Start,I-Start),TEXT(""));
        }
        else Output+=Input[I++];
    }
    return FText::FromString(Output);
}

void UUmbraSkillDescription::ShowSkill(const FUmbraSkillSlot& SkillSlot,UAbilitySystemComponent* Source,bool bDetailed)
{
    SetText(BuildDescription(SkillSlot, Source, bDetailed, true));
}

FText UUmbraSkillDescription::BuildDescription(const FUmbraSkillSlot& SkillSlot,UAbilitySystemComponent* Source,bool bDetailed,bool bRichText)
{
    const auto Term = [bRichText](const FString& Label, const FString& Tip, int32 Type=-1, const TCHAR* Icon=TEXT(""))
    { return bRichText ? ::Term(Label, Tip, Type, Icon) : Label; };
    const auto Value = [&Term](float V, const TCHAR* Tip) { return Term(Number(V), Tip); };
    const auto Percent = [&Term](float Fraction, const TCHAR* Tip) { return Term(Number(Fraction*100.f)+TEXT("%"), Tip); };
    const auto Present=[bRichText](const FString& ValueText){return bRichText?FormatNumericText(FText::FromString(ValueText)):FText::FromString(ValueText);};
    const auto* D=SkillSlot.Definition.Get();
    if(!D)return FText::FromString(TEXT("技能数据不可用"));
    if(D->Execution==EUmbraSkillExecution::HealingPotion)
    {
        const auto* Survival=Source && Source->GetOwnerActor()?Source->GetOwnerActor()->FindComponentByClass<UUmbraSurvivalComponent>():nullptr;
        if(!Survival)return bRichText?FormatNumericText(D->Description):D->Description;
        return Present(FString::Printf(TEXT("消耗1瓶药水，立即恢复%.0f%%最大生命值，受治疗加成影响。\n容量%d瓶；每%.0f秒补充1瓶。拾取地面药水补充1瓶。\n满血时不消耗；死亡时不可使用。"),Survival->PotionHealFraction*100.f,Survival->PotionCapacity,Survival->PotionRefillSeconds));
    }
    if(D->Execution==EUmbraSkillExecution::BlinkDash)
        return Present(FString::Printf(TEXT("向移动方向或鼠标方向冲刺最多%.1f米，用时%.2f秒。\n不能穿墙或越过悬崖，不提供无敌或解控。\n读取最先装备且仍在身上的饰品学派，移动饰品槽位不改变顺序。\n初版仅火系拥有专属闪烁特效，不造成伤害。"),D->DashDistance/100.f,D->DashDuration));
    float Rank = 1.f;
    if (Source) for (const auto& Spec : Source->GetActivatableAbilities()) if (Spec.SourceObject.Get() == D && Spec.GetDynamicSpecSourceTags().HasTagExact(SkillSlot.InputTag)) { Rank = FMath::Max(1, Spec.Level); break; }
    FUmbraSkillDamageSnapshot School;
    UmbraSkillDamage::Capture(D,Source,SkillSlot.InputTag,Rank,School);
    FString S;
    if (D->IsCoreBowSkill()) S+=FString::Printf(TEXT("核心技能 · 每轮消耗%s资源 · 施放速度受攻速影响。\n"),*Number(UmbraSkills::ReadResourceCost(D,Source)));
    switch(D->Execution)
    {
    case EUmbraSkillExecution::RapidFire: S+=FString::Printf(TEXT("连续射出%d支箭，每箭伤害如下；移动中止后续箭，已发出的箭继续飞行。"),D->ArrowCount);break;
    case EUmbraSkillExecution::PenetratingShot: S+=TEXT("短暂拉弓后射出贯穿箭，每个敌人最多命中一次，障碍会阻挡箭矢。");break;
    case EUmbraSkillExecution::ArrowRain: S+=TEXT("向指定地面发射一轮箭雨，每个敌人结算一次伤害；发射后移动不取消落箭。");break;
    case EUmbraSkillExecution::Projectile: S+=TEXT("向目标方向释放剑气，击中敌人时造成伤害。");break;
    case EUmbraSkillExecution::LinearWave: S+=TEXT("沿目标方向释放冲击波，对路径内的敌人造成伤害。");break;
    case EUmbraSkillExecution::SwordStorm:
        S+=D->bChannelWhileHeld?TEXT("持续引导环绕剑刃，对范围内的敌人造成伤害。"):TEXT("召唤环绕剑刃，持续 ")+Number(D->OrbitDuration)+TEXT(" 秒，对范围内的敌人造成伤害。");break;
    case EUmbraSkillExecution::LeapSlam: S+=TEXT("跃向目标位置，落地后对范围内的敌人造成伤害。");break;
    case EUmbraSkillExecution::Guard:
        if(D->bUseSchoolBuffGrowth)
        {
            S+=TEXT("获得 ")+Number(D->GuardBase.GetValueAtLevel(Rank))+TEXT(" + ")+Percent(D->GuardHealthFraction.GetValueAtLevel(Rank),TEXT("当前技能等级对应的属性系数。"))+TEXT(" 最大生命值的护盾；护甲增加最大生命值的 ")+Percent(D->GuardArmorHealthFraction.GetValueAtLevel(Rank),TEXT("当前技能等级对应的属性系数。"))+TEXT("，持续 ")+Number(D->GuardDuration)+TEXT(" 秒。护盾吸收伤害，溢出部分扣除生命；护盾消失时，附带增益一并结束。重复施放刷新效果，不叠加。");
            if(School.bHasEnchantment)S+=TEXT("获得 ")+Percent(D->GuardElementResistance.GetValueAtLevel(Rank),TEXT("对应元素抗性加值，直接加到当前抗性；最终抗性由 GAS 限制。"))+TEXT(" 的")+UmbraTooltipFormatting::DamageName(School.Element).ToString()+TEXT("抗性。");
            break;
        }
        if (D->bUseGuardGrowth)
        {
            S += TEXT("基础护盾：") + Value(D->GuardBase.GetValueAtLevel(Rank), TEXT("技能等级曲线的基础护盾。"))
                + TEXT(" + ") + Percent(D->GuardAPCoefficient.GetValueAtLevel(Rank),TEXT("最终法强系数。"))+TEXT(" 法强 + ")
                + Percent(D->GuardMaxHealthCoefficient,TEXT("自身最大生命值系数。"))+TEXT(" 最大生命值。护甲提高 ")+Value(D->GuardArmor,TEXT("护甲加值。"))+TEXT("，物理抗性提高 ")+Percent(D->GuardPhysicalResistance,TEXT("物理抗性加值，直接加到当前抗性；最终抗性由 GAS 限制。"))+TEXT("，持续 ")+Value(D->GuardDuration,TEXT("秒。"))+TEXT(" 秒；护盾生成加成另外生效一次。");
            break;
        }
        S+=TEXT("获得相当于最大生命值 ")+Percent(D->GuardShieldFraction,TEXT("基础护盾比例；最终护盾由现有 GAS 护盾机制结算。"))+TEXT(" 的基础护盾，护甲提高 ")
            +Value(D->GuardArmor,TEXT("技能定义的护甲加值。"))+TEXT("，物理抗性提高 ")+Percent(D->GuardPhysicalResistance,TEXT("物理抗性加值，直接加到当前抗性；最终抗性由 GAS 限制。"))
            +TEXT("，持续 ")+Value(D->GuardDuration,TEXT("技能持续时间，单位：秒。"))+TEXT(" 秒。");break;
    case EUmbraSkillExecution::StoneRecovery:
        S+=TEXT("腾空后砸向目标位置，对落点附近的敌人造成伤害，并恢复自身 ")+Percent(D->HealMaxHealthFraction,TEXT("基础恢复比例；最终治疗由现有 GAS 治疗机制结算。"))+TEXT(" 最大生命值。");break;
    case EUmbraSkillExecution::BattleFocus:
        if(D->bUseSchoolBuffGrowth)
        {
            S+=TEXT("暴击率提高 ")+Percent(D->FocusCriticalGrowth.GetValueAtLevel(Rank),TEXT("暴击概率加值，直接加到当前暴击率；最终概率由 GAS 限制。"))+TEXT("；攻击速度提高 ")+Percent(D->FocusAttackSpeedGrowth.GetValueAtLevel(Rank),TEXT("独立攻速增益：当前攻击速度乘以（1 + 此比例），刷新不叠加。"))+TEXT("，持续 ")+Number(D->FocusDuration)+TEXT(" 秒，刷新不叠加。");
            if(School.bHasEnchantment)S+=TEXT("普通近战攻击每次命中附加 ")+Value(D->FocusEnchantmentBase.GetValueAtLevel(Rank),TEXT("本等级的附魔基础伤害。"))+TEXT(" + ")+Percent(D->FocusEnchantmentAP.GetValueAtLevel(Rank),TEXT("当前技能等级对应的属性系数。"))+TEXT(" 法强的")+UmbraTooltipFormatting::DamageName(School.Element).ToString()+TEXT("伤害。");
            break;
        }
        S+=TEXT("暴击率提高 ")+Percent(D->FocusCriticalChance,TEXT("暴击概率加值，直接加到当前暴击率；最终概率由 GAS 限制。"))
            +TEXT("，持续 ")+Value(D->FocusDuration,TEXT("战意持续时间，单位：秒。"))+TEXT(" 秒。");break;
    default:S+=TEXT("挥动武器，对前方范围内的敌人造成伤害。");break;
    }
    if(D->bCastWhileMoving)S+=TEXT("可在移动中施放。");
    TArray<FUmbraSkillPreviewChannel> Channels;
    if(UmbraSkillPreview::Read(SkillSlot,Source,Channels))
    {
        bool bAny=false;
        for(const auto& C:Channels)
        {
            if(C.Maximum<=0 && C.SourceId!=TEXT("Enchantment") && C.SourceId!=TEXT("Lava"))continue;
            bAny=true;
            const FString Range=Number(C.Minimum)+(C.Minimum==C.Maximum?TEXT(""):TEXT("–")+Number(C.Maximum));
            const FString Tip=TEXT("当前已授予技能与 GAS 属性对应的来源基础区间。非暴击；未计 A/X 增伤、易伤、目标抗性、防御或格挡。不是最终扣血。")
                +FString(C.bPeriodic?TEXT("持续来源显示整个周期的合计基础伤害，不是每跳伤害。"):TEXT("按一次伤害命中显示；不汇总多段或多目标。"));
            const FString Name=UmbraTooltipFormatting::DamageName(C.Type).ToString();
            if(C.SourceId==TEXT("Lava"))
                S+=TEXT("落地留下持续 ")+Number(C.Duration)+TEXT(" 秒的独立熔岩，结算间隔 ")+Number(C.Interval)+TEXT(" 秒，完整持续期间合计造成 ");
            else if(C.bPeriodic) S+=TEXT("附加持续伤害，完整周期合计造成 ");
            else S+=C.SourceId==TEXT("Enchantment")?TEXT("每次命中额外造成 "):TEXT("每次命中造成 ");
            S+=Term(Range,Tip,int32(C.Type))+TEXT(" 点")+Name+TEXT("伤害");
            if(C.bPeriodic && C.SourceId!=TEXT("Lava"))S+=TEXT("，持续 ")+Number(C.Duration)+TEXT(" 秒，间隔 ")+Number(C.Interval)+TEXT(" 秒");
            S+=TEXT("。");
        }
        if(!bAny&&D->Execution!=EUmbraSkillExecution::Guard&&D->Execution!=EUmbraSkillExecution::BattleFocus)S+=TEXT("基础伤害为 0。");
    }
    else S+=TEXT("伤害预览暂不可用。");
    if(D->BurningDuration>0 && (!D->bSchoolGatedFire || (School.bHasEnchantment && School.Element==EUmbraWeaponDamageType::Fire)))S+=TEXT("命中附加")+Term(TEXT("燃烧"),TEXT("命中后触发的燃烧状态；该状态本身不附加额外 DOT 伤害。"),int32(EUmbraWeaponDamageType::Fire))
        +TEXT(" ")+Value(D->BurningDuration,TEXT("技能定义的燃烧状态持续时间。"))+TEXT(" 秒；该状态本身不造成额外持续伤害。");
    if(bDetailed && bRichText)
    {
        if(!Channels.IsEmpty())
        {
            S+=TEXT("\n伤害来源：");
            for(const auto& C:Channels)
            {
                const FString Label=C.SourceId==TEXT("Lava")?TEXT("熔岩总伤害"):C.SourceId==TEXT("Enchantment")?TEXT("学派附魔"):UmbraTooltipFormatting::DamageName(C.Type).ToString()+TEXT("伤害");
                S+=TEXT("\n")+Label+TEXT("：");
                FString Formula;
                if(C.BaseMaximum!=0 || (C.ADCoefficient==0 && C.APCoefficient==0))
                    Formula=Number(C.BaseMinimum)+(C.BaseMinimum==C.BaseMaximum?TEXT(""):TEXT("–")+Number(C.BaseMaximum));
                const auto Add=[&](const FString& Part){if(!Formula.IsEmpty())Formula+=TEXT("＋");Formula+=Part;};
                if(C.WeaponContribution!=0)Add(Number(C.WeaponContribution)+TEXT(" 武器补正"));
                if(C.ADCoefficient>0)Add(Percent(C.ADCoefficient,TEXT("攻击力系数，已计入正文伤害。"))+TEXT(" 攻击力"));
                if(C.APCoefficient>0)Add(Percent(C.APCoefficient,TEXT("法强系数，已计入正文伤害。"))+TEXT(" 法强"));
                S+=Formula;
                if(C.SourceId==TEXT("Lava"))S+=TEXT("\n熔岩独立于落地命中，无法暴击；停留完整持续时间时承受全部伤害。");
            }
            if(D->Execution==EUmbraSkillExecution::StoneRecovery)S+=TEXT("\n基础治疗：")+Percent(D->HealMaxHealthFraction,TEXT("基础恢复比例。"))+TEXT(" 最大生命值");
        }
        if(D->bUseSchoolBuffGrowth && D->Execution==EUmbraSkillExecution::Guard)
        {
            S+=TEXT("\n效果来源：\n基础护盾：")+Number(D->GuardBase.GetValueAtLevel(Rank))+TEXT("＋")+Percent(D->GuardHealthFraction.GetValueAtLevel(Rank),TEXT("最大生命值系数。"))+TEXT(" 最大生命值");
            S+=TEXT("\n护甲增益：")+Percent(D->GuardArmorHealthFraction.GetValueAtLevel(Rank),TEXT("最大生命值系数。"))+TEXT(" 最大生命值");
            if(School.bHasEnchantment)S+=TEXT("\n学派抗性：")+UmbraTooltipFormatting::DamageName(School.Element).ToString()+TEXT("抗性增加 ")+Number(D->GuardElementResistance.GetValueAtLevel(Rank)*100.f)+TEXT(" 个百分点");
            S+=TEXT("\n护盾生成加成：作用于基础护盾");
        }
        if(D->bUseSchoolBuffGrowth && D->Execution==EUmbraSkillExecution::BattleFocus)
        {
            S+=TEXT("\n效果来源：\n暴击率：在当前暴击率上增加 ")+Number(D->FocusCriticalGrowth.GetValueAtLevel(Rank)*100.f)+TEXT(" 个百分点");
            S+=TEXT("\n攻击速度：当前攻击速度 × ")+Percent(1.f+D->FocusAttackSpeedGrowth.GetValueAtLevel(Rank),TEXT("独立攻速乘区。"));
            if(School.bHasEnchantment)S+=TEXT("\n普攻学派附魔：")+Value(D->FocusEnchantmentBase.GetValueAtLevel(Rank),TEXT("本等级的附魔基础伤害。"))+TEXT(" + ")+Percent(D->FocusEnchantmentAP.GetValueAtLevel(Rank),TEXT("命中时读取法强。"))+TEXT(" 法强\n附魔仅作用于普通近战命中，斩切波模式不额外触发这项附伤。");
        }
    }
    if(bRichText)
    {
        TArray<FUmbraSkillPreviewChannel> Next;
        S+=TEXT("\n下一级：");
        // Buff values use their authored curves too; never extrapolate past the configured ranks.
        const auto BuffChange = [&](const TCHAR* Label, const FScalableFloat& V, bool bPercent)
        {
            if(Rank>=5.f || V.RegistryType.IsValid() || !V.Curve.CurveTable || V.Curve.RowName.IsNone())return false;
            const auto* Curve=V.Curve.CurveTable->FindCurve(V.Curve.RowName,TEXT("SkillDescription"),false);
            if(!Curve || Curve->GetNumKeys()<2)return false;
            float First,Last;Curve->GetTimeRange(First,Last);
            if(Rank<First || Rank+1.f>Last)return false;
            const float Current=V.GetValueAtLevel(Rank), After=V.GetValueAtLevel(Rank+1.f);
            if(!FMath::IsFinite(Current) || !FMath::IsFinite(After))return false;
            const FString Suffix=bPercent?TEXT("%"):TEXT("");
            S+=TEXT("\n")+Term(FString(Label)+TEXT("：")+Number(Current*(bPercent?100.f:1.f))+Suffix+TEXT(" → ")+Number(After*(bPercent?100.f:1.f))+Suffix,
                TEXT("当前等级 → 下一等级的技能配置值，保持当前装备；不执行升级。"),After>Current?9:-1);
            return true;
        };
        bool bBuffPreview=false;
        if(D->bUseSchoolBuffGrowth && D->Execution==EUmbraSkillExecution::BattleFocus)
        {
            bBuffPreview|=BuffChange(TEXT("暴击率增益"),D->FocusCriticalGrowth,true);
            bBuffPreview|=BuffChange(TEXT("攻击速度增益"),D->FocusAttackSpeedGrowth,true);
            if(School.bHasEnchantment)
            {
                bBuffPreview|=BuffChange(TEXT("普攻附魔基础值"),D->FocusEnchantmentBase,false);
                bBuffPreview|=BuffChange(TEXT("普攻附魔法强系数"),D->FocusEnchantmentAP,true);
            }
        }
        if(D->bUseSchoolBuffGrowth && D->Execution==EUmbraSkillExecution::Guard)
        {
            bBuffPreview|=BuffChange(TEXT("护盾基础值"),D->GuardBase,false);
            bBuffPreview|=BuffChange(TEXT("护盾生命系数"),D->GuardHealthFraction,true);
            bBuffPreview|=BuffChange(TEXT("护甲生命系数"),D->GuardArmorHealthFraction,true);
            if(School.bHasEnchantment)bBuffPreview|=BuffChange(TEXT("元素抗性增益"),D->GuardElementResistance,true);
        }
        if(UmbraSkillPreview::ReadNextLevel(SkillSlot,Source,Next) && !Next.IsEmpty())
        {
            for(const auto& C:Next)
            {
                const auto* Before=Channels.FindByPredicate([&](const auto& V){return V.Type==C.Type && V.SourceId==C.SourceId;});
                if(!Before)continue;
                const FString Name=C.SourceId==TEXT("Lava")?TEXT("熔岩"):C.SourceId==TEXT("Enchantment")?TEXT("附魔"):UmbraTooltipFormatting::DamageName(C.Type).ToString();
                const auto Change=[&](const FString& Label,const FString& Current,const FString& After,bool Improved)
                {S+=TEXT("\n")+Term(Label+TEXT("：")+Current+TEXT(" → ")+After,TEXT("当前等级 → 下一等级，保持当前装备与属性。"),Improved?9:int32(C.Type));};
                const auto Range=[](double Min,double Max){return Number(Min)+(Min==Max?TEXT(""):TEXT("–")+Number(Max));};
                if(bDetailed || C.SourceId==TEXT("Enchantment") || C.SourceId==TEXT("Lava"))
                {
                    if(C.BaseMaximum!=0 || Before->BaseMaximum!=0)Change(Name+TEXT("基础值"),Range(Before->BaseMinimum,Before->BaseMaximum),Range(C.BaseMinimum,C.BaseMaximum),C.BaseMaximum>Before->BaseMaximum);
                    if(C.ADCoefficient>0 || Before->ADCoefficient>0)Change(TEXT("攻击力系数"),Number(Before->ADCoefficient*100.f)+TEXT("%"),Number(C.ADCoefficient*100.f)+TEXT("%"),C.ADCoefficient>Before->ADCoefficient);
                    if(C.APCoefficient>0 || Before->APCoefficient>0)Change(Name+TEXT("法强系数"),Number(Before->APCoefficient*100.f)+TEXT("%"),Number(C.APCoefficient*100.f)+TEXT("%"),C.APCoefficient>Before->APCoefficient);
                }
                else Change(Name+(C.bPeriodic?TEXT("总伤害"):TEXT("伤害")),Range(Before->Minimum,Before->Maximum),Range(C.Minimum,C.Maximum),C.Maximum>Before->Maximum);
                if(C.bPeriodic && C.Duration!=Before->Duration)Change(TEXT("持续时间"),Number(Before->Duration)+TEXT("秒"),Number(C.Duration)+TEXT("秒"),C.Duration>Before->Duration);
                if(C.bPeriodic && C.Interval!=Before->Interval)Change(TEXT("结算间隔"),Number(Before->Interval)+TEXT("秒"),Number(C.Interval)+TEXT("秒"),C.Interval<Before->Interval);
            }
        }
        else if(!bBuffPreview)S+=TEXT(" —");
        if(bDetailed&&!D->bUseLevelDamage&&D->Damage.Typed.Model==EUmbraDamageModel::WeaponChannels)
            S+=TEXT("；武器伤害倍率 ")+Value(D->Damage.Typed.WeaponMultiplier,TEXT("作用于现有派生武器伤害通道一次，已计入上方数值。"));
        // Static prototype descriptions can contain obsolete numbers; live values above are authoritative.
    }
    return Present(S);
}
