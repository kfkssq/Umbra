#include "UI/UmbraSkillBar.h"
#include "Player/UmbraSurvivalComponent.h"
#include "Skills/UmbraSkillDamage.h"
#include "UI/UmbraSkillDescription.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "UI/UmbraSchoolStyle.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "GameFramework/PlayerController.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSweepDefinition.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "Components/Image.h"
#include "Components/TextBlock.h"
#include "Components/ProgressBar.h"
#include "Components/Border.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/Texture2D.h"
#include "TimerManager.h"
#include "Blueprint/WidgetLayoutLibrary.h"
#include "UI/UmbraSkillFramePresentation.h"
#include "Skills/UmbraOrbitSword.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
#include "Fonts/FontMeasure.h"
#include "Rendering/DrawElementTypes.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"

FUmbraSkillSlotView UUmbraSkillSlotWidget::ReadViewState() const
{
    FUmbraSkillSlotView View;
    const auto* PlayerState = GetOwningPlayerState<AUmbraPlayerState>();
    const auto* ASC = PlayerState ? PlayerState->GetUmbraAbilitySystemComponent() : nullptr;
    if (!ASC || !PlayerState->InitialSkillSlots.IsValidIndex(SlotIndex)) return View;
    const auto& SkillSlot = PlayerState->InitialSkillSlots[SlotIndex];
    if (!SkillSlot.Definition) return View;
    const auto& Definition = *SkillSlot.Definition;
    View.bRefinedFrame=bEnableRefinedFrame&&SlotIndex<8;
    if(View.bRefinedFrame)
    {
        ASC->ReadSkillEffectTime(&Definition,View.EffectRemaining,View.EffectDuration);
        if(Definition.bTogglePrimaryAttackMode)
            if(const auto* Targeting=GetOwningPlayer()?GetOwningPlayer()->FindComponentByClass<UUmbraSkillTargetingComponent>():nullptr)
                View.bEffectToggle=Targeting->IsPrimaryModeFor(&Definition);
        if(Definition.bOrbitSword)
            for(TActorIterator<AUmbraOrbitSword> It(GetWorld());It;++It)
                if(It->GetOwner()==ASC->GetAvatarActor()&&It->Matches(&Definition))
                {
                    float Remaining=0.f,Duration=0.f;
                    if(It->ReadEffectTime(Remaining,Duration)&&Remaining>View.EffectRemaining)
                    {View.EffectRemaining=Remaining;View.EffectDuration=Duration;}
                }
        if(ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead))
        {View.bEffectToggle=false;View.EffectRemaining=View.EffectDuration=0.f;}
    }
    View.Name = Definition.DisplayName;
    View.Description = Definition.Description;
    View.KeyLabel = SkillSlot.KeyLabel;
    View.Icon = Definition.Icon;
    View.ResourceCost = UmbraSkills::ReadResourceCost(&Definition,ASC);
    EUmbraEquipmentSlot EquipmentSlot;
    if (SkillSlot.ResolveEquipmentSlot(EquipmentSlot))
        if (const auto* Equipment = PlayerState->FindComponentByClass<UUmbraEquipmentComponent>()) View.School = Equipment->ReadSchool(EquipmentSlot);
    View.School = UmbraSkillDamage::ResolveSchool(&Definition, View.School);
    if(Definition.Execution==EUmbraSkillExecution::BlinkDash)
        View.School=PlayerState->GetEquipmentComponent()->ReadFirstAccessorySchool();
    for (const auto& Spec : ASC->GetActivatableAbilities())
    {
        if (Spec.SourceObject.Get() == SkillSlot.Definition && Spec.GetDynamicSpecSourceTags().HasTagExact(SkillSlot.InputTag))
        { View.bGranted = true; View.bActive = Spec.IsActive(); break; }
    }
    View.bAffordable = ASC->GetNumericAttribute(UUmbraAttributeSet::GetResourceAttribute()) >= View.ResourceCost;
    View.bBlocked = ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking);
    if(Definition.Execution==EUmbraSkillExecution::HealingPotion)
    {
        View.Charges=PlayerState->SurvivalComponent->PotionCharges;
        View.MaxCharges=PlayerState->SurvivalComponent->PotionCapacity;
        View.bAffordable=View.Charges>0;View.bBlocked=!PlayerState->SurvivalComponent->CanDrink();return View;
    }
    if (!UmbraSkills::AreCooldownsEnabled() && Definition.Execution!=EUmbraSkillExecution::BlinkDash) return View;
    const FGameplayTagContainer Tags(Definition.CooldownTag);
    for (const auto& Pair : ASC->GetActiveEffectsTimeRemainingAndDuration(FGameplayEffectQuery::MakeQuery_MatchAnyOwningTags(Tags)))
    {
        if (Pair.Key > View.CooldownRemaining)
        { View.CooldownRemaining = Pair.Key; View.CooldownDuration = Pair.Value; }
    }
    View.CooldownFraction = View.CooldownDuration > 0.f
        ? FMath::Clamp(View.CooldownRemaining / View.CooldownDuration, 0.f, 1.f) : 0.f;
    return View;
}

void UUmbraSkillSlotWidget::ResolvePresentationWidgets()
{
    const auto Resolve = [this](const FString& Path) -> UWidget*
    {
        TArray<FString> Parts;
        Path.ParseIntoArray(Parts, TEXT("."), true);
        UUserWidget* Owner = this;
        UWidget* Result = nullptr;
        for (int32 Index = 0; Index < Parts.Num(); ++Index)
        {
            if (!Owner) return nullptr;
            Result = Owner->GetWidgetFromName(*Parts[Index]);
            Owner = Cast<UUserWidget>(Result);
        }
        return Result;
    };
    if (!IconWidgetPath.IsEmpty()) Img_Icon = Cast<UImage>(Resolve(IconWidgetPath));
    if (Img_Icon && !bCapturedIconColor) { DefaultIconColor = Img_Icon->GetColorAndOpacity(); bCapturedIconColor = true; }
    if (!KeyWidgetPath.IsEmpty()) Txt_Key = Cast<UTextBlock>(Resolve(KeyWidgetPath));
    if (!CostWidgetPath.IsEmpty()) Txt_Cost = Cast<UTextBlock>(Resolve(CostWidgetPath));
    SkillContent = Resolve(ContentWidgetPath);
    // The vendor item template overlays decorative glass; skill icons keep their own frame and cooldown.
    if (UWidget* GlassOverlay = Resolve(TEXT("W_Item_Slot.Button_0")))
        GlassOverlay->SetVisibility(ESlateVisibility::Hidden);
    SkillFrame = Cast<UBorder>(Resolve(FrameWidgetPath));
    if (auto* Frame = SkillFrame.Get())
        if (FrameTexture) Frame->SetBrushFromTexture(FrameTexture);
}

void UUmbraSkillSlotWidget::NativePreConstruct()
{
    Super::NativePreConstruct();
    ResolvePresentationWidgets();
    if (IsDesignTime())
    {
        ViewState = FUmbraSkillSlotView();
        ViewState.Icon = PreviewIcon;
        ViewState.KeyLabel = PreviewKeyLabel;
        ViewState.ResourceCost = PreviewResourceCost;
        ViewState.bGranted = PreviewIcon != nullptr;
        ViewState.bAffordable = true;
        ViewState.CooldownFraction = FMath::Clamp(PreviewCooldownFraction,0.f,1.f);
        ViewState.CooldownDuration = 1.f;
        ViewState.CooldownRemaining = ViewState.CooldownFraction;
        ApplyViewState();
    }
}

void UUmbraSkillSlotWidget::NativeConstruct()
{
    Super::NativeConstruct();
    ResolvePresentationWidgets();
    SetIsFocusable(false);
    SetVisibility(ESlateVisibility::Visible);
    bObservedFrame=false;FrameReadyAt=-100.;
    RefreshSkill();
    // Samples replicated state at 20Hz; never keeps an independent countdown or a stale ASC.
    GetWorld()->GetTimerManager().SetTimer(RefreshTimer, this, &ThisClass::RefreshSkill, 0.05f, true);
}

void UUmbraSkillSlotWidget::NativeDestruct()
{
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(RefreshTimer);
    SetToolTip(nullptr);
    if (SkillTooltip) SkillTooltip->RemoveFromParent();
    SkillTooltip = nullptr;
    Super::NativeDestruct();
}

void UUmbraSkillSlotWidget::RefreshSkill()
{
    const auto PreviousView=ViewState;
    ViewState = ReadViewState();
    if(bObservedFrame&&ViewState.bRefinedFrame&&PreviousView.Icon==ViewState.Icon
        &&PreviousView.CooldownRemaining>0.f&&ViewState.CooldownRemaining<=0.f
        &&ViewState.bGranted&&ViewState.bAffordable&&!ViewState.bBlocked&&UmbraSkills::AreCooldownsEnabled())
        FrameReadyAt=GetWorld()->GetTimeSeconds();
    if(!ViewState.bRefinedFrame||ViewState.bBlocked||!ViewState.bAffordable||PreviousView.Icon!=ViewState.Icon)FrameReadyAt=-100.;
    bObservedFrame=true;
    if(bObservedUtility && ((ViewState.Charges>=0 && ViewState.Charges!=PreviousCharges)
        || (SlotIndex==7 && PreviousUtilityCooldown>0 && ViewState.CooldownRemaining<=0)))
    {
        UtilityPulseUntil=GetWorld()->GetTimeSeconds()+.3;
        bUtilityReplenished=ViewState.Charges>PreviousCharges || ViewState.Charges<0;
    }
    PreviousCharges=ViewState.Charges;PreviousUtilityCooldown=ViewState.CooldownRemaining;bObservedUtility=true;
    ApplyViewState();
    RefreshTooltip();
    OnSkillViewUpdated(ViewState);
}

void UUmbraSkillSlotWidget::ApplyViewState()
{
    // Observe the current roster member, including their empty skill slots. Never mutate
    // FrameTexture: switching back must restore the Designer-authored original brush.
    if (auto* Frame = SkillFrame.Get())
    {
        UTexture2D* Texture = FrameTexture;
        const auto* State = GetOwningPlayerState<AUmbraPlayerState>();
        if (!IsDesignTime() && RogueFrameTexture && State)
            for (const auto& SkillSlot : State->InitialSkillSlots)
                if (SkillSlot.Definition && SkillSlot.Definition->GetPathName().StartsWith(TEXT("/Game/Skills/Rogue/")))
                { Texture = RogueFrameTexture; break; }
        if (Texture && Frame->Background.GetResourceObject() != Texture)
            Frame->SetBrushFromTexture(Texture);
    }
    const bool bCooling = ViewState.CooldownRemaining > 0.f;
    const float UtilityPulse=GetWorld()?FMath::Clamp(float((UtilityPulseUntil-GetWorld()->GetTimeSeconds())/.3),0.f,1.f):0.f;
    if (Img_Icon)
    {
        FLinearColor Tint = ViewState.bGranted && ViewState.School.bHasSchool
            ? GetDefault<UUmbraSchoolStyle>()->Color(ViewState.School.Element) : DefaultIconColor;
        Tint.A = DefaultIconColor.A;
        Img_Icon->SetColorAndOpacity(Tint);
        auto* Material = !IconTextureParameter.IsNone() ? Img_Icon->GetDynamicMaterial() : nullptr;
        if (Material) Material->SetTextureParameterValue(IconTextureParameter, ViewState.Icon);
        else Img_Icon->SetBrushFromTexture(ViewState.Icon);
        Img_Icon->SetVisibility(ViewState.Icon ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
        Img_Icon->SetRenderOpacity(!ViewState.bGranted || !ViewState.bAffordable || ViewState.bBlocked ? 0.4f : 1.f);
        if(ViewState.Charges>=0 || SlotIndex==7)Img_Icon->SetRenderScale(FVector2D(1.f+.08f*UtilityPulse));
    }
    if (SkillContent) SkillContent->SetVisibility(ViewState.Icon ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
    if (Txt_Name) Txt_Name->SetText(ViewState.Name);
    const auto* Targeting=GetOwningPlayer() ? GetOwningPlayer()->FindComponentByClass<UUmbraSkillTargetingComponent>() : nullptr;
    const auto* ModeState=GetOwningPlayerState<AUmbraPlayerState>();
    const bool bWaveMode=Targeting && ModeState && ModeState->InitialSkillSlots.IsValidIndex(SlotIndex)
        && Targeting->IsPrimaryModeInput(ModeState->InitialSkillSlots[SlotIndex].InputTag);
    if (Txt_Key) { Txt_Key->SetText(ViewState.KeyLabel); Txt_Key->SetColorAndOpacity(FSlateColor(bWaveMode ? FLinearColor(1,.65f,.15f) : FLinearColor::White)); }
    if (Txt_Name && bWaveMode) Txt_Name->SetText(FText::Format(FText::FromString(TEXT("{0} · 开启")),ViewState.Name));
    if (Txt_Cost)
    {
        Txt_Cost->SetText(ViewState.Charges>=0 ? FText::FromString(FString::Printf(TEXT("%d/%d"),ViewState.Charges,ViewState.MaxCharges)) : FText::AsNumber(ViewState.ResourceCost));
        const bool bShowCost = ViewState.bGranted && (ViewState.Charges >= 0 || ViewState.ResourceCost > 0.f);
        Txt_Cost->SetVisibility(bShowCost ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
        if(ViewState.Charges>=0)Txt_Cost->SetColorAndOpacity(FSlateColor(ViewState.Charges==0 ? FLinearColor(1,.15f,.12f)
            : UtilityPulse>0 ? (bUtilityReplenished?FLinearColor(.65f,1,.6f):FLinearColor(1,.65f,.5f)) : FLinearColor::White));
    }
    if (Txt_Cooldown)
    {
        Txt_Cooldown->SetText(FText::FromString(FString::Printf(TEXT("%.1f"), ViewState.CooldownRemaining)));
        Txt_Cooldown->SetVisibility(bCooling&&!ViewState.bRefinedFrame ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
    }
    if (Pb_Cooldown)
    {
        Pb_Cooldown->SetPercent(ViewState.CooldownFraction);
        Pb_Cooldown->SetVisibility(bCooling&&!ViewState.bRefinedFrame ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Hidden);
    }
    if (Img_Cooldown) Img_Cooldown->SetVisibility(ESlateVisibility::Collapsed);
    if (Txt_Status) Txt_Status->SetText(FText::FromString(!ViewState.bGranted ? TEXT("未授予")
        : ViewState.bActive ? TEXT("施放中") : bCooling ? TEXT("冷却中")
        : !ViewState.bAffordable ? TEXT("资源不足") : ViewState.bBlocked ? TEXT("不可施放") : TEXT("就绪")));
}

void UUmbraSkillSlotWidget::NativeTick(const FGeometry& Geometry,float DeltaTime)
{
    Super::NativeTick(Geometry,DeltaTime);
    if(ViewState.bRefinedFrame)
        if(const auto Widget=GetCachedWidget())Widget->Invalidate(EInvalidateWidgetReason::Paint);
}

int32 UUmbraSkillSlotWidget::NativePaint(const FPaintArgs& Args,const FGeometry& Geometry,const FSlateRect& CullingRect,FSlateWindowElementList& Elements,int32 Layer,const FWidgetStyle& Style,bool bParentEnabled) const
{
    const int32 Base=Super::NativePaint(Args,Geometry,CullingRect,Elements,Layer,Style,bParentEnabled);
    const auto* Frame=GetWidgetFromName(TEXT("ContentBorder"));
    if(!ViewState.bRefinedFrame||!ViewState.bGranted||!Frame||!ViewState.Icon)return Base;
    const auto& FG=Frame->GetCachedGeometry();
    const FVector2f Size(FG.GetLocalSize());
    if(Size.X<=0||Size.Y<=0)return Base;
    const float Side=FMath::Min(Size.X,Size.Y);
    const auto Resource=FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush(TEXT("WhiteBrush")));
    // Both sectors share the same angular sweep; corners are included exactly, without chord cuts.
    const auto Sector=[&](float Fraction,float OuterInset,float InnerInset,FLinearColor Color,int32 Z,bool bFill=false)
    {
        const auto Path=UmbraSkillFrame::RemainingPerimeter(Fraction);
        if(Path.Num()<2)return;
        TArray<FSlateVertex> Vertices;TArray<SlateIndex> Indices;
        Color.A*=Style.GetColorAndOpacityTint().A;
        const auto Vertex=[&](FVector2f Point,float Inset)
        {
            const FVector2f Position=FVector2f(Inset,Inset)+Point*(Size-FVector2f(2*Inset,2*Inset));
            Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(FG.GetAccumulatedRenderTransform(),Position,FVector2f(.5f,.5f),Color.ToFColor(true)));
        };
        for(int32 I=0;I<Path.Num();++I)
        {
            Vertex(Path[I],OuterInset);
            if(bFill)Vertex(FVector2f(.5f,.5f),0);else Vertex(Path[I],InnerInset);
            if(I){const SlateIndex A=(I-1)*2;Indices.Append({A,SlateIndex(A+2),SlateIndex(A+1),SlateIndex(A+1),SlateIndex(A+2),SlateIndex(A+3)});}
        }
        FSlateDrawElement::MakeCustomVerts(Elements,Z,Resource,Vertices,Indices,nullptr,0,0);
    };
    if(ViewState.CooldownRemaining>0.f)
        Sector(ViewState.CooldownFraction,8.f,0.f,FLinearColor(.004f,.006f,.009f,.72f),Base+1,true);
    const double Now=GetWorld()?GetWorld()->GetTimeSeconds():0.;
    const float PulseAge=float(Now-FrameReadyAt);
    const float Pulse=PulseAge>=0.f&&PulseAge<.45f?FMath::Sin(PI*PulseAge/.45f):0.f;
    const float Fraction=ViewState.bEffectToggle?1.f:ViewState.EffectDuration>0.f
        ? FMath::Clamp(ViewState.EffectRemaining/ViewState.EffectDuration,0.f,1.f):0.f;
    if(Fraction>0.f||Pulse>0.f)
    {
        const float Alpha=Fraction>0.f?(ViewState.bEffectToggle?UmbraSkillFrame::ToggleBrightness(Now):1.f):Pulse;
        if (Img_Icon)
        {
            // Fit inside the existing gap, using the laid-out icon rather than assuming its padding.
            const FGeometry& IconGeometry = Img_Icon->GetCachedGeometry();
            const FVector2D IconMin = FG.AbsoluteToLocal(IconGeometry.LocalToAbsolute(FVector2D::ZeroVector));
            const FVector2D IconMax = FG.AbsoluteToLocal(IconGeometry.LocalToAbsolute(IconGeometry.GetLocalSize()));
            const float IconInset = FMath::Min(FMath::Min(float(IconMin.X),float(IconMin.Y)),
                FMath::Min(Size.X-float(IconMax.X),Size.Y-float(IconMax.Y)));
            const float FrameInnerInset = Side * (8.f / 120.f);
            constexpr float Clearance = .5f; // Local Slate units between state ring and both neighboring edges.
            const float Gap = IconInset - FrameInnerInset - 2.f * Clearance;
            const float Width = FMath::Min(Side*FMath::Clamp(ActiveFrameWidthFraction,.01f,.15f),Gap);
            if (!IconGeometry.GetLocalSize().IsNearlyZero() && Width > 0.f)
            {
                const float OuterInset = FrameInnerInset + Clearance + (Gap-Width)*.5f;
                FLinearColor Gold=ActiveFrameColor;Gold.A*=Alpha;
                Sector(Fraction>0?Fraction:1.f,OuterInset,OuterInset+Width,Gold,Base+3);
                FLinearColor Highlight=FLinearColor(1.f,.9f,.64f,Gold.A);
                Sector(Fraction>0?Fraction:1.f,OuterInset,OuterInset+FMath::Min(Width,FMath::Max(1.f,Side*.012f)),Highlight,Base+4);
            }
        }
    }
    if(ViewState.CooldownRemaining>0.f)
    {
        const FString Value=UmbraSkillFrame::CooldownText(ViewState.CooldownRemaining);
        FSlateFontInfo Font=Txt_Cooldown?Txt_Cooldown->GetFont():FCoreStyle::GetDefaultFontStyle("Regular",34);
        Font.Size=FMath::RoundToInt(Side*.34f);Font.OutlineSettings.OutlineSize=2;
        Font.OutlineSettings.OutlineColor=FLinearColor(.005f,.005f,.005f,1.f);
        const FVector2f TextSize(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Value,Font));
        FSlateDrawElement::MakeText(Elements,Base+5,FG.ToPaintGeometry(FVector2D(TextSize),FSlateLayoutTransform(FVector2D((Size-TextSize)*.5f))),Value,Font,ESlateDrawEffect::None,FLinearColor(.92f,.85f,.70f,Style.GetColorAndOpacityTint().A));
    }
    return Base+5;
}

void UUmbraSkillTooltip::SetSkillText(const FText& Name, const FText& Description)
{
    if (SkillName && !SkillName->GetText().EqualTo(Name)) SkillName->SetText(Name);
    if (DescriptionText && !DescriptionText->GetText().EqualTo(Description)) DescriptionText->SetText(Description);
    if(RichDescription)RichDescription->SetText(UUmbraSkillDescription::FormatNumericText(Description));
}

void UUmbraSkillTooltip::PresentAbove(UWidget* Anchor)
{
    if (!Anchor) return;
    const FGeometry Viewport = UWidgetLayoutLibrary::GetViewportWidgetGeometry(this);
    const FVector2D ViewSize = Viewport.GetLocalSize();
    const FGeometry& AnchorGeometry = Anchor->GetCachedGeometry();
    if (ViewSize.X <= 0 || ViewSize.Y <= 0 || AnchorGeometry.GetLocalSize().IsNearlyZero()) return;
    if (!IsInViewport()) AddToViewport(100000);
    SetVisibility(ESlateVisibility::HitTestInvisible);
    ForceLayoutPrepass();
    const FVector2D Size = GetDesiredSize();
    const FVector2D Top = Viewport.AbsoluteToLocal(AnchorGeometry.LocalToAbsolute(FVector2D(AnchorGeometry.GetLocalSize().X * .5, 0)));
    const FVector2D Bottom = Viewport.AbsoluteToLocal(AnchorGeometry.LocalToAbsolute(FVector2D(AnchorGeometry.GetLocalSize().X * .5, AnchorGeometry.GetLocalSize().Y)));
    constexpr double Gap = 8.0;
    constexpr double Margin = 8.0;
    double Y = Top.Y - Gap - Size.Y;
    if (Y < Margin) Y = Bottom.Y + Gap;
    const double X = FMath::Clamp(Top.X - Size.X * .5, Margin, FMath::Max(Margin, ViewSize.X - Size.X - Margin));
    Y = FMath::Clamp(Y, Margin, FMath::Max(Margin, ViewSize.Y - Size.Y - Margin));
    SetAlignmentInViewport(FVector2D::ZeroVector);
    SetDesiredSizeInViewport(Size);
    // Geometry is already in viewport Slate units; do not apply DPI conversion twice.
    SetPositionInViewport(FVector2D(X, Y), false);
}

void UUmbraSkillSlotWidget::NativeOnMouseEnter(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
    Super::NativeOnMouseEnter(InGeometry, InMouseEvent);
    RefreshSkill();
}

void UUmbraSkillSlotWidget::NativeOnMouseLeave(const FPointerEvent& InMouseEvent)
{
    Super::NativeOnMouseLeave(InMouseEvent);
    if (SkillTooltip) SkillTooltip->RemoveFromParent();
}

void UUmbraSkillSlotWidget::RefreshTooltip()
{
    // Empty/ungranted slots never keep a previous skill's tooltip. Cooldown/blocked skills remain inspectable.
    if (!ViewState.bGranted || ViewState.Name.IsEmpty() || !SkillTooltipClass)
    {
        if (SkillTooltip) { SkillTooltip->RemoveFromParent(); SkillTooltip = nullptr; }
        return;
    }
    if (!SkillTooltip)
    {
        SkillTooltip = CreateWidget<UUmbraSkillTooltip>(GetOwningPlayer(), SkillTooltipClass);
        if (!SkillTooltip) return;
        SkillTooltip->SetVisibility(ESlateVisibility::HitTestInvisible);
    }
    if (IsHovered())
    {
        // Read only the hovered slot's live preview, using the same source as the skill tree.
        auto* PS = GetOwningPlayerState<AUmbraPlayerState>();
        auto* ASC = PS ? PS->GetUmbraAbilitySystemComponent() : nullptr;
        if (!ASC || !PS->InitialSkillSlots.IsValidIndex(SlotIndex))
        {
            SkillTooltip->RemoveFromParent();
            return;
        }
        const auto& SkillSlot = PS->InitialSkillSlots[SlotIndex];
        const auto* D = SkillSlot.Definition.Get();
        if (!D) { SkillTooltip->RemoveFromParent(); return; }
        FNumberFormattingOptions Format; Format.MaximumFractionalDigits = 1;
        const float Cooldown = D->Execution==EUmbraSkillExecution::BlinkDash ? D->CooldownSeconds : (UmbraSkills::AreCooldownsEnabled() ? ASC->GetHastedCooldown(D->CooldownSeconds) : 0.f);
        const float Cost = UmbraSkills::ReadResourceCost(D,ASC);
        const FText Description = D->Execution==EUmbraSkillExecution::HealingPotion ? UUmbraSkillDescription::BuildDescription(SkillSlot,ASC,false,false) : FText::Format(NSLOCTEXT("UmbraSkillTooltip", "LiveDescription", "冷却 {0} 秒    消耗 {1}\n{2}"),
            FText::AsNumber(Cooldown, &Format), FText::AsNumber(Cost, &Format),
            UUmbraSkillDescription::BuildDescription(SkillSlot, ASC, false, false));
        SkillTooltip->SetSkillText(ViewState.Name, Description);
        SkillTooltip->PresentAbove(this);
    }
    else if (SkillTooltip->IsInViewport()) SkillTooltip->RemoveFromParent();
}
