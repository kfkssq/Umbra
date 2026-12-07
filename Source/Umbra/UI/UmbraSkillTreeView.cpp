#include "UI/UmbraSkillTreeView.h"
#include "Skills/UmbraSkillDamage.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/ScrollBox.h"
#include "Components/WidgetSwitcher.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Input/Reply.h"
#include "InputCoreTypes.h"
#include "UI/UmbraSchoolBanner.h"
#include "UI/UmbraSchoolStyle.h"
#include "Components/PanelWidget.h"
#include "Equipment/UmbraEquipmentComponent.h"
#include "Player/UmbraPlayerState.h"
#include "Items/UmbraItemTooltipData.h"
#include "UI/UmbraSkillDescription.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Player/UmbraProgressionComponent.h"

void UUmbraSkillTreeNode::BindView(UUmbraSkillTreeView* View)
{
    OwnerView=View;
    OnClicked.AddUniqueDynamic(this,&ThisClass::ActivateNode);
    OnHovered.AddUniqueDynamic(this,&ThisClass::PreviewNode);
}
void UUmbraSkillTreeNode::ActivateNode()
{
    if(auto* View=OwnerView.Get())
    {
        View->SelectNode(SkillIndex,NodeKind);
        if(bShortcut)View->FocusSkill(SkillIndex);
        else View->UpgradeSelectedSkill();
    }
}
void UUmbraSkillTreeNode::PreviewNode()
{ if(auto* View=OwnerView.Get())if(!bShortcut)View->SelectNode(SkillIndex,NodeKind); }
void UUmbraSkillTreeView::RefundSelectedNode()
{
    if(auto* PS=GetOwningPlayerState<AUmbraPlayerState>();PS&&PS->InitialSkillSlots.IsValidIndex(SelectedSkill))
        if(const auto* D=PS->InitialSkillSlots[SelectedSkill].Definition.Get())
        {PS->GetProgressionComponent()->RefundSkillNode(D->SkillId,SelectedNodeKind);RefreshDescription();}
}
void UUmbraSkillTreeView::NativeConstruct()
{
    Super::NativeConstruct();
    RefreshPlayerContext();
}
void UUmbraSkillTreeView::RefreshPlayerContext()
{
    if(BannerEquipment.IsValid())BannerEquipment->OnEquipmentChanged.RemoveDynamic(this,&ThisClass::OnBannerEquipmentChanged);
    BannerEquipment.Reset();
    if(DescriptionDerived.IsValid())DescriptionDerived->OnDerivedStatsChanged.RemoveDynamic(this,&ThisClass::OnDescriptionDerivedChanged);
    DescriptionDerived.Reset();
    if(DescriptionASC.IsValid())for(const auto& Entry:DescriptionHandles)DescriptionASC->GetGameplayAttributeValueChangeDelegate(Entry.Key).Remove(Entry.Value);
    DescriptionHandles.Reset();DescriptionASC.Reset();
    // Restore only branch visibility overridden by the previous character.
    for (const auto& Entry : AuthoredBranchVisibility) if (Entry.Key.IsValid()) Entry.Key->SetVisibility(Entry.Value);
    if (AuthoredBranchVisibility.IsEmpty()) WidgetTree->ForEachWidget([this](UWidget* W)
    {
        const FString Name=W->GetName();
        if (Name.StartsWith(TEXT("MutationChoiceLabel")) || Name.StartsWith(TEXT("NodeCaption_")) || Name.StartsWith(TEXT("BranchEdge_")))
            AuthoredBranchVisibility.Add(W,W->GetVisibility());
    });
    if(auto* Reset=Cast<UButton>(WidgetTree->FindWidget(TEXT("ResetBranchesButton"))))Reset->OnClicked.AddUniqueDynamic(this,&ThisClass::ResetSelectedBranches);
    if (auto* Learn = Cast<UButton>(WidgetTree->FindWidget(TEXT("LearnSkillButton"))))
    { Learn->SetIsEnabled(true); Learn->OnClicked.AddUniqueDynamic(this, &ThisClass::UpgradeSelectedSkill); }
    if(auto* PS=GetOwningPlayerState<AUmbraPlayerState>())
    {
        BannerEquipment=PS->FindComponentByClass<UUmbraEquipmentComponent>();
        if(BannerEquipment.IsValid())BannerEquipment->OnEquipmentChanged.AddUniqueDynamic(this,&ThisClass::OnBannerEquipmentChanged);
        DescriptionDerived=PS->FindComponentByClass<UUmbraDerivedStatsComponent>();
        if(DescriptionDerived.IsValid())DescriptionDerived->OnDerivedStatsChanged.AddUniqueDynamic(this,&ThisClass::OnDescriptionDerivedChanged);
        DescriptionASC=PS->GetUmbraAbilitySystemComponent();
        if(DescriptionASC.IsValid())
            for(const auto Attribute:{UUmbraAttributeSet::GetAttackPowerAttribute(),UUmbraAttributeSet::GetAbilityPowerAttribute(),
                UUmbraAttributeSet::GetCooldownReductionAttribute(),UUmbraAttributeSet::GetResourceCostReductionAttribute()})
                DescriptionHandles.Add(Attribute,DescriptionASC->GetGameplayAttributeValueChangeDelegate(Attribute).AddUObject(this,&ThisClass::OnDescriptionAttributeChanged));
    }
    if(DescriptionModeButton)DescriptionModeButton->OnClicked.AddUniqueDynamic(this,&ThisClass::ToggleDescriptionMode);
    Nodes.Reset();
    WidgetTree->ForEachWidget([](UWidget* W){if(W->GetName().StartsWith(TEXT("RogueMutationEdge_")))W->SetVisibility(ESlateVisibility::Collapsed);});
    WidgetTree->ForEachWidget([this](UWidget* W)
    {
        if(auto* N=Cast<UUmbraSkillTreeNode>(W))
        {
            if (const auto* PS=GetOwningPlayerState<AUmbraPlayerState>())
            {
                const auto* Authored=N->Definition.Get();
                N->Definition=PS->InitialSkillSlots.IsValidIndex(N->SkillIndex) ? PS->InitialSkillSlots[N->SkillIndex].Definition : nullptr;
                N->SetVisibility(N->Definition ? ESlateVisibility::Visible : ESlateVisibility::Collapsed);
                if (N->NodeKind==0 && Authored!=N->Definition)
                {
                    TFunction<void(UWidget*)> RefreshArt=[&](UWidget* Child)
                    {
                        if (auto* Icon=Cast<UImage>(Child)) Icon->SetBrushFromTexture(N->Definition ? N->Definition->Icon : nullptr);
                        if (auto* Text=Cast<UTextBlock>(Child)) Text->SetText(N->Definition ? N->Definition->DisplayName : FText::GetEmpty());
                        if (auto* Panel=Cast<UPanelWidget>(Child)) for (auto* Item:Panel->GetAllChildren()) RefreshArt(Item);
                    };
                    RefreshArt(N->GetContent());
                }
            }
            if(N->SkillIndex<2&&N->NodeKind>0&&!UmbraSkillBranches::Supports(N->Definition))
            {
                N->SetVisibility(ESlateVisibility::Collapsed);
                if(auto* Label=WidgetTree->FindWidget(FName(*FString::Printf(TEXT("MutationChoiceLabel%d"),N->SkillIndex))))Label->SetVisibility(ESlateVisibility::Collapsed);
                if(auto* Caption=WidgetTree->FindWidget(FName(*FString::Printf(TEXT("NodeCaption_%d_%d"),N->SkillIndex,N->NodeKind))))Caption->SetVisibility(ESlateVisibility::Collapsed);
                for(int32 I=0;I<6;++I)if(auto* Edge=WidgetTree->FindWidget(FName(*FString::Printf(TEXT("BranchEdge_%d_%d"),N->SkillIndex,I))))Edge->SetVisibility(ESlateVisibility::Collapsed);
            }
            if(UmbraSkillBranches::IsBow(N->Definition)&&N->NodeKind>0)
            {
                const bool Visible=UmbraSkillBranches::SupportsNode(N->Definition,N->NodeKind);
                N->SetVisibility(Visible?ESlateVisibility::Visible:ESlateVisibility::Collapsed);
                if(auto* Caption=WidgetTree->FindWidget(FName(*FString::Printf(TEXT("NodeCaption_%d_%d"),N->SkillIndex,N->NodeKind))))
                    Caption->SetVisibility(Visible?ESlateVisibility::HitTestInvisible:ESlateVisibility::Collapsed);
                for(int32 E=0;E<6;++E)if(auto* Edge=WidgetTree->FindWidget(FName(*FString::Printf(TEXT("BranchEdge_%d_%d"),N->SkillIndex,E))))Edge->SetVisibility(ESlateVisibility::Collapsed);
            }
            if(N->NodeKind>=4&&UmbraSkillBranches::Supports(N->Definition))
                if(auto* Icon=Cast<UImage>(N->GetContent()))Icon->SetBrushFromTexture(N->Definition->Icon);
            Nodes.Add(N);N->BindView(this);
        }
    });
    // Rogue has only two approved mutations, directly connected to the base skill.
    // Keep authored node positions/background; generated links do not alter the WBP asset.
    for(auto Node:Nodes)if(Node.IsValid()&&!Node->bShortcut&&Node->NodeKind>=4&&UmbraSkillBranches::IsBow(Node->Definition))
    {
        auto* Root=WidgetTree->FindWidget(FName(*FString::Printf(TEXT("SkillNode_%d_0"),Node->SkillIndex)));
        auto* Parent=Cast<UCanvasPanel>(Node->GetParent());auto* A=Root?Cast<UCanvasPanelSlot>(Root->Slot):nullptr;
        auto* B=Cast<UCanvasPanelSlot>(Node->Slot);if(!Parent||!A||!B)continue;
        const FName Name(*FString::Printf(TEXT("RogueMutationEdge_%d_%d"),Node->SkillIndex,Node->NodeKind));
        auto* Edge=Cast<UImage>(WidgetTree->FindWidget(Name));
        if(!Edge){Edge=WidgetTree->ConstructWidget<UImage>(UImage::StaticClass(),Name);Parent->AddChildToCanvas(Edge);}
        if(auto* AuthoredEdge=Cast<UImage>(WidgetTree->FindWidget(FName(*FString::Printf(TEXT("BranchEdge_%d_0"),Node->SkillIndex)))))Edge->SetBrush(AuthoredEdge->GetBrush());
        const FVector2D Start=A->GetPosition()+A->GetSize()*.5f,End=B->GetPosition()+B->GetSize()*.5f,Delta=End-Start;
        auto* EdgeSlot=CastChecked<UCanvasPanelSlot>(Edge->Slot);EdgeSlot->SetPosition(Start);EdgeSlot->SetSize({Delta.Size(),3.f});EdgeSlot->SetZOrder(1);
        Edge->SetRenderTransformPivot({0,.5f});Edge->SetRenderTransformAngle(FMath::RadiansToDegrees(FMath::Atan2(Delta.Y,Delta.X)));
        Edge->SetColorAndOpacity(FLinearColor(.07f,.025f,.008f));Edge->SetVisibility(ESlateVisibility::HitTestInvisible);
    }
    if(OverviewButton)OverviewButton->OnClicked.AddUniqueDynamic(this,&ThisClass::ResetView);
    ResetViewButton->OnClicked.AddUniqueDynamic(this,&ThisClass::ResetView);
    LastViewportSize=FVector2D::ZeroVector;
    ResetView();SelectNode(0,0);
}
void UUmbraSkillTreeView::NativeDestruct()
{
    if(auto* Reset=Cast<UButton>(WidgetTree->FindWidget(TEXT("ResetBranchesButton"))))Reset->OnClicked.RemoveDynamic(this,&ThisClass::ResetSelectedBranches);
    if (auto* Learn = Cast<UButton>(WidgetTree->FindWidget(TEXT("LearnSkillButton")))) Learn->OnClicked.RemoveDynamic(this, &ThisClass::UpgradeSelectedSkill);
    bPanning=false;
    if(BannerEquipment.IsValid())BannerEquipment->OnEquipmentChanged.RemoveDynamic(this,&ThisClass::OnBannerEquipmentChanged);
    BannerEquipment.Reset();
    if(DescriptionDerived.IsValid())DescriptionDerived->OnDerivedStatsChanged.RemoveDynamic(this,&ThisClass::OnDescriptionDerivedChanged);
    DescriptionDerived.Reset();
    if(DescriptionASC.IsValid())for(const auto& Entry:DescriptionHandles)DescriptionASC->GetGameplayAttributeValueChangeDelegate(Entry.Key).Remove(Entry.Value);
    DescriptionHandles.Reset();DescriptionASC.Reset();
    if(DescriptionModeButton)DescriptionModeButton->OnClicked.RemoveDynamic(this,&ThisClass::ToggleDescriptionMode);
    for(auto N:Nodes)if(N.IsValid())N->BindView(nullptr);
    Nodes.Reset();
    if(OverviewButton)OverviewButton->OnClicked.RemoveDynamic(this,&ThisClass::ResetView);
    ResetViewButton->OnClicked.RemoveDynamic(this,&ThisClass::ResetView);
    Super::NativeDestruct();
}
void UUmbraSkillTreeView::UpgradeSelectedSkill()
{
    if (auto* PS = GetOwningPlayerState<AUmbraPlayerState>())
        for (auto Node : Nodes)
            if (Node.IsValid() && Node->SkillIndex == SelectedSkill && Node->NodeKind == 0 && Node->Definition)
            {
                if(SelectedNodeKind==0)PS->GetProgressionComponent()->UpgradeSkill(Node->Definition->SkillId);
                else PS->GetProgressionComponent()->UpgradeBranch(Node->Definition->SkillId,SelectedNodeKind);
                RefreshDescription();return;
            }
}
void UUmbraSkillTreeView::ResetSelectedBranches()
{
    if(auto* PS=GetOwningPlayerState<AUmbraPlayerState>();PS&&PS->InitialSkillSlots.IsValidIndex(SelectedSkill))
        if(const auto* D=PS->InitialSkillSlots[SelectedSkill].Definition.Get())
        {PS->GetProgressionComponent()->ResetSkillBranches(D->SkillId);RefreshDescription();}
}
FVector2D UUmbraSkillTreeView::ViewportSize() const
{
    auto Size=TreeViewport->GetCachedGeometry().GetLocalSize();
    if(Size.X<1||Size.Y<1)if(auto* S=Cast<UCanvasPanelSlot>(TreeViewport->Slot))Size=S->GetSize();
    return Size;
}
FVector2D UUmbraSkillTreeView::BoardSize() const
{
    if(auto* S=Cast<UCanvasPanelSlot>(BranchPlaceholderCanvas->Slot))return S->GetSize();
    return FVector2D(2200,1800);
}
void UUmbraSkillTreeView::ApplyTransform()
{
    const auto V=ViewportSize(),B=BoardSize()*ViewZoom;
    // Keep a visible board edge reachable, including after resizing the containing menu.
    for(int I=0;I<2;++I)
        ViewPan[I]=B[I]<=V[I]?(V[I]-B[I])*.5f:FMath::Clamp(ViewPan[I],V[I]-B[I]-40.,40.);
    BranchPlaceholderCanvas->SetRenderTransformPivot(FVector2D::ZeroVector);
    BranchPlaceholderCanvas->SetRenderScale(FVector2D(ViewZoom));
    BranchPlaceholderCanvas->SetRenderTranslation(ViewPan);
    ZoomLabel->SetText(FText::FromString(FString::Printf(TEXT("%d%%"),FMath::RoundToInt(ViewZoom*100))));
}
void UUmbraSkillTreeView::ResetView()
{
    if(!TreeViewport||!BranchPlaceholderCanvas)return;
    bOverview=true;
    auto V=ViewportSize(),B=BoardSize();
    // Fit may be smaller than MinZoom so every authored cluster stays visible in overview.
    ViewZoom=FMath::Max(.05f,FMath::Min(V.X/B.X,V.Y/B.Y)*.96f);
    ViewPan=(V-B*ViewZoom)*.5f;ApplyTransform();
}
void UUmbraSkillTreeView::ZoomAt(float Zoom,FVector2D Anchor)
{
    bOverview=false;
    const float Next=FMath::Clamp(Zoom,FMath::Max(.05f,MinZoom),FMath::Max(MinZoom,MaxZoom));
    ViewPan=Anchor-(Anchor-ViewPan)*(Next/FMath::Max(.01f,ViewZoom));ViewZoom=Next;ApplyTransform();
}
void UUmbraSkillTreeView::PanCanvas(FVector2D Delta)
{ bOverview=false;ViewPan+=Delta;ApplyTransform(); }
void UUmbraSkillTreeView::FocusSkill(int32 Index)
{
    if(SkillPageSwitcher)
    {
        if(Index<0||Index>=SkillPageSwitcher->GetNumWidgets())return;
        SelectNode(Index,0);
        ResetView();
        return;
    }
    for(auto N:Nodes)if(N.IsValid()&&!N->bShortcut&&N->SkillIndex==Index&&N->NodeKind==0)
    {
        auto* NodeSlot=Cast<UCanvasPanelSlot>(N->Slot);if(!NodeSlot)return;
        bOverview=false;ViewZoom=FMath::Clamp(FocusZoom,MinZoom,MaxZoom);
        ViewPan=ViewportSize()*.5f-(NodeSlot->GetPosition()+NodeSlot->GetSize()*.5f)*ViewZoom;
        ApplyTransform();return;
    }
}
void UUmbraSkillTreeView::SelectNode(int32 Index,int32 Kind)
{
    UUmbraSkillTreeNode* Found=nullptr;
    for(auto N:Nodes)if(N.IsValid()&&!N->bShortcut&&N->SkillIndex==Index&&N->NodeKind==Kind){Found=N.Get();break;}
    if(!Found||!Found->Definition)return;
    const bool bSelectionChanged=SelectedSkill!=Index || SelectedNodeKind!=Kind;
    SelectedSkill=Index;SelectedNodeKind=Kind;
    RefreshSchoolBanner();
    if(SkillPageSwitcher)SkillPageSwitcher->SetActiveWidgetIndex(Index);
    auto* D=Found->Definition.Get();
    if(SelectedSkillIcon)SelectedSkillIcon->SetBrushFromTexture(D->Icon);
    const TCHAR* NodeNames[]={TEXT(""),TEXT("强化"),TEXT("变体 A"),TEXT("变体 B"),TEXT("扩展 A"),TEXT("扩展 B")};
    if(SelectedSkillName)SelectedSkillName->SetText(Kind==0 ? D->DisplayName : FText::FromString(NodeNames[FMath::Clamp(Kind,0,5)]));
    const TCHAR* Types[]={TEXT("现有技能"),TEXT("强化待配置"),TEXT("变体 A · 待配置"),TEXT("变体 B · 待配置"),TEXT("后续扩展 A · 待配置"),TEXT("后续扩展 B · 待配置")};
    if(SelectedNodeType)SelectedNodeType->SetText(FText::Format(NSLOCTEXT("UmbraSkillTree","Cost","冷却 {0} 秒    消耗 {1}"),
        FText::AsNumber(UmbraSkills::AreCooldownsEnabled()?D->CooldownSeconds:0.f),FText::AsNumber(D->ResourceCost)));
    SelectedSkillDescription->SetText(Kind==0?D->Description:FText::FromString(Types[FMath::Clamp(Kind,0,5)]));
    RefreshDescription();
    if(bSelectionChanged)
        if(auto* Scroll=Cast<UScrollBox>(WidgetTree->FindWidget(TEXT("SkillDescriptionScroll"))))Scroll->SetScrollOffset(0.f);
    if(auto* Action=Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("UpgradeActionLabel"))))
        Action->SetText(FText::FromString(Kind==0?TEXT("升级技能"):Kind<=3?TEXT("升级增益"):TEXT("解锁变异")));
    for(auto N:Nodes)if(N.IsValid())
    {
        const bool bSelected=N->SkillIndex==Index&&(N->bShortcut||N->NodeKind==Kind);
        N->SetBackgroundColor(bSelected ? FLinearColor(1.f,.84f,.56f) : FLinearColor(.50f,.46f,.38f));
        N->SetRenderOpacity(bSelected || N->NodeKind==0 ? 1.f : .72f);
    }
    WidgetTree->ForEachWidget([Index](UWidget* W)
    {
        if(auto* Image=Cast<UImage>(W);Image&&Image->GetName().StartsWith(TEXT("BranchEdge_")))
            // Ownership colors are refreshed from progression in NativeTick.
            Image->SetColorAndOpacity(FLinearColor(.07f,.025f,.008f));
    });
}
void UUmbraSkillTreeView::OnBannerEquipmentChanged(const FUmbraEquipmentSnapshot& Snapshot)
{
    RefreshSchoolBanner();
    RefreshDescription();
}
void UUmbraSkillTreeView::ToggleDescriptionMode()
{
    bDetailedDescription=!bDetailedDescription;RefreshDescription();
    if(auto* Scroll=Cast<UScrollBox>(WidgetTree->FindWidget(TEXT("SkillDescriptionScroll"))))Scroll->SetScrollOffset(0.f);
}
void UUmbraSkillTreeView::OnDescriptionDerivedChanged(const FUmbraDerivedStatsSnapshot& Snapshot)
{ RefreshDescription(); }
void UUmbraSkillTreeView::OnDescriptionAttributeChanged(const FOnAttributeChangeData& Data)
{ RefreshDescription(); }
void UUmbraSkillTreeView::RefreshDescription()
{
    if(!SkillRichDescription)return;
    if(auto* PS=GetOwningPlayerState<AUmbraPlayerState>();PS && PS->InitialSkillSlots.IsValidIndex(SelectedSkill))
        if(const auto* D=PS->InitialSkillSlots[SelectedSkill].Definition.Get();D && SelectedNodeType)
        {
            const auto* ASC=PS->GetUmbraAbilitySystemComponent();
            const float Cooldown=UmbraSkills::AreCooldownsEnabled()?ASC->GetHastedCooldown(D->CooldownSeconds):0.f;
            const float Cost=D->ResourceCost*(1.f-FMath::Clamp(ASC->GetNumericAttribute(UUmbraAttributeSet::GetResourceCostReductionAttribute()),0.f,.40f));
            FNumberFormattingOptions Format;Format.MaximumFractionalDigits=1;
            SelectedNodeType->SetText(FText::Format(NSLOCTEXT("UmbraSkillTree","Cost","冷却 {0} 秒    消耗 {1}"),
                FText::AsNumber(Cooldown,&Format),FText::AsNumber(Cost,&Format)));
        }
    if(auto* Label=Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("DescriptionModeLabel"))))
        Label->SetText(FText::FromString(bDetailedDescription?TEXT("普通描述"):TEXT("详细描述")));
    if(DescriptionModeButton)DescriptionModeButton->SetVisibility(SelectedNodeKind==0?ESlateVisibility::Visible:ESlateVisibility::Collapsed);
    if(SelectedNodeKind!=0)
    {
        if(auto* PS=GetOwningPlayerState<AUmbraPlayerState>();PS&&PS->InitialSkillSlots.IsValidIndex(SelectedSkill))
            if(const auto* D=PS->InitialSkillSlots[SelectedSkill].Definition.Get();UmbraSkillBranches::Supports(D))
            {
                if(SelectedSkillName)SelectedSkillName->SetText(UmbraSkillBranches::NodeName(D,SelectedNodeKind));
                if(SelectedNodeType)SelectedNodeType->SetText(FText::FromString(SelectedNodeKind<=3?TEXT("增益 · 最多3级"):TEXT("变异 · 二选一")));
                SelectedSkillDescription->SetText(UmbraSkillBranches::Describe(D,SelectedNodeKind,PS->GetProgressionComponent()->GetSkillBranches(D->SkillId).Rank(SelectedNodeKind)));
            }
        SkillRichDescription->SetText(UUmbraSkillDescription::FormatNumericText(SelectedSkillDescription->GetText()));
        if(SkillMetadata)SkillMetadata->SetText(UUmbraSkillDescription::FormatNumericText(SelectedNodeType->GetText()));return;
    }
    if(auto* PS=GetOwningPlayerState<AUmbraPlayerState>();PS&&PS->InitialSkillSlots.IsValidIndex(SelectedSkill))
        SkillRichDescription->ShowSkill(PS->InitialSkillSlots[SelectedSkill],PS->GetUmbraAbilitySystemComponent(),bDetailedDescription);
    else SkillRichDescription->SetText(UUmbraSkillDescription::FormatNumericText(SelectedSkillDescription->GetText()));
    if(SkillMetadata)SkillMetadata->SetText(UUmbraSkillDescription::FormatNumericText(SelectedNodeType->GetText()));
}
void UUmbraSkillTreeView::RefreshSchoolBanner()
{
    if(!SchoolBanner)return;
    FUmbraSchoolResult School;
    FText SourceName=FText::FromString(TEXT("—"));
    const auto* PS=GetOwningPlayerState<AUmbraPlayerState>();
    if(PS && PS->InitialSkillSlots.IsValidIndex(SelectedSkill))
    {
        const auto& SkillSlot=PS->InitialSkillSlots[SelectedSkill];
        EUmbraEquipmentSlot EquipmentSlot;
        // Same read-only eligibility and equipment-slot mapping as the existing skill HUD.
        if(SkillSlot.Definition && SkillSlot.ResolveEquipmentSlot(EquipmentSlot))
        {
            School=BannerEquipment.IsValid() ? BannerEquipment->ReadSchool(EquipmentSlot) : FUmbraSchoolResult{};
            if(School.bHasSchool && BannerEquipment.IsValid())
                for(const auto& Equipped:BannerEquipment->GetSnapshot().Items)
                    if(Equipped.Slot==EquipmentSlot && Equipped.Definition){SourceName=Equipped.Definition->DisplayName;break;}
        }
        const bool bEquipmentSchool = School.bHasSchool;
        School = UmbraSkillDamage::ResolveSchool(SkillSlot.Definition, School);
        if (!bEquipmentSchool && School.bHasSchool) SourceName = NSLOCTEXT("UmbraSkillTree", "InitialSchool", "初始学派");
    }
    SchoolBanner->SetSchool(School);
    if(PS && PS->InitialSkillSlots.IsValidIndex(SelectedSkill))
        if(const auto* D=PS->InitialSkillSlots[SelectedSkill].Definition.Get())
            if(auto* Header=Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("HeaderSkillName"))))
                Header->SetText(School.bHasSchool ? FText::Format(NSLOCTEXT("UmbraSkillTree","SkillAndSchool","{0} · {1}"),D->DisplayName,UmbraTooltipFormatting::DamageName(School.Element)) : D->DisplayName);
    for(const TCHAR* Name:{TEXT("HeaderLevel"),TEXT("HeaderLevelFrame"),TEXT("HeaderLevelFrameFill")})
        if(auto* Widget=WidgetTree->FindWidget(Name))Widget->SetVisibility(ESlateVisibility::Collapsed);
    const auto SchoolFor=[&](int32 Index)
    {
        FUmbraSchoolResult Result;
        if(PS && PS->InitialSkillSlots.IsValidIndex(Index))
        {
            const auto& Slot=PS->InitialSkillSlots[Index]; EUmbraEquipmentSlot EquipSlot;
            if(Slot.Definition && Slot.ResolveEquipmentSlot(EquipSlot))
                Result=BannerEquipment.IsValid() ? BannerEquipment->ReadSchool(EquipSlot) : FUmbraSchoolResult{};
            Result=UmbraSkillDamage::ResolveSchool(Slot.Definition,Result);
        }
        return Result;
    };
    const auto TintFor=[&](int32 Index){const auto S=SchoolFor(Index);return S.bHasSchool?GetDefault<UUmbraSchoolStyle>()->Color(S.Element):FLinearColor::White;};
    if(SelectedSkillIcon)SelectedSkillIcon->SetColorAndOpacity(TintFor(SelectedSkill));
    // Tint only skill artwork, leaving frames and locked branch symbols readable.
    for(auto Node:Nodes)if(Node.IsValid() && Node->NodeKind==0)
    {
        TFunction<void(UWidget*)> Tint=[&](UWidget* W)
        {
            if(auto* Image=Cast<UImage>(W))Image->SetColorAndOpacity(TintFor(Node->SkillIndex));
            if(auto* Panel=Cast<UPanelWidget>(W))for(auto* Child:Panel->GetAllChildren())Tint(Child);
        };
        Tint(Node->GetContent());
    }
    if(auto* Icon=Cast<UImage>(WidgetTree->FindWidget(TEXT("SchoolResonanceIcon"))))
    {
        const auto* Style=School.bHasSchool && SchoolBanner->Styles?SchoolBanner->Styles->Schools.Find(School.Element):nullptr;
        Icon->SetBrushFromTexture(Style?Style->Emblem.Get():nullptr);
        Icon->SetColorAndOpacity(TintFor(SelectedSkill));
        Icon->SetVisibility(Style?ESlateVisibility::HitTestInvisible:ESlateVisibility::Hidden);
    }
    const auto Text=[this](const TCHAR* Name,const FText& Value)
    {if(auto* W=Cast<UTextBlock>(WidgetTree->FindWidget(Name)))W->SetText(Value);};
    Text(TEXT("SchoolName"),School.bHasSchool ? FText::Format(NSLOCTEXT("UmbraSkillTree","SchoolName","{0}学派"),UmbraTooltipFormatting::DamageName(School.Element)) : NSLOCTEXT("UmbraSkillTree","Neutral","未附魔"));
    Text(TEXT("SchoolStatus"),School.bHasSchool ? NSLOCTEXT("UmbraSkillTree","Assigned","当前学派") : NSLOCTEXT("UmbraSkillTree","Unassigned","无元素学派"));
    Text(TEXT("SchoolSourceName"),SourceName);
    Text(TEXT("SchoolEffect"),FText::FromString(School.bHasSchool?TEXT("元素共鸣："):TEXT("元素共鸣：—")));
}
void UUmbraSkillTreeView::NativeTick(const FGeometry& Geometry,float Delta)
{
    Super::NativeTick(Geometry,Delta);
    if (auto* PS = GetOwningPlayerState<AUmbraPlayerState>())
    {
        const auto* Progress = PS->GetProgressionComponent();
        if (auto* Points = Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("AvailablePoints")))) Points->SetText(FText::AsNumber(Progress->SkillPoints));
        int32 Rank = 0;
        for(auto Node:Nodes) if(Node.IsValid() && Node->NodeKind==0 && Node->Definition)
        {
            int32 NodeRank=0;
            for(const auto& Spec:PS->GetUmbraAbilitySystemComponent()->GetActivatableAbilities())
                if(Spec.SourceObject.Get()==Node->Definition) { NodeRank=Spec.Level; break; }
            const FString Name=Node->bShortcut ? FString::Printf(TEXT("ShortcutLevel%d"),Node->SkillIndex) : FString::Printf(TEXT("NodeCaption_%d_0"),Node->SkillIndex);
            if(auto* Label=Cast<UTextBlock>(WidgetTree->FindWidget(FName(*Name))))
            {
                Label->SetText(FText::AsNumber(NodeRank));
                Label->SetJustification(ETextJustify::Center);
                Label->SetAutoWrapText(false);
                auto Font=Label->GetFont();Font.Size=20;Label->SetFont(Font);
                if(auto* Frame=WidgetTree->FindWidget(FName(*(Name+TEXT("Frame")))))
                    if(auto* FrameSlot=Cast<UCanvasPanelSlot>(Frame->Slot))
                        if(auto* LabelSlot=Cast<UCanvasPanelSlot>(Label->Slot))
                        {
                            LabelSlot->SetPosition(FrameSlot->GetPosition()+FVector2D(4,6));
                            LabelSlot->SetSize(FrameSlot->GetSize()-FVector2D(8,12));
                        }
            }
        }
        for (auto Node : Nodes) if (Node.IsValid() && Node->SkillIndex == SelectedSkill && Node->NodeKind == 0)
            for (const auto& Spec : PS->GetUmbraAbilitySystemComponent()->GetActivatableAbilities()) if (Spec.SourceObject.Get() == Node->Definition) Rank = Spec.Level;
        if(LastDescriptionRank!=Rank){LastDescriptionRank=Rank;RefreshDescription();}
        const auto* D=PS->InitialSkillSlots.IsValidIndex(SelectedSkill)?PS->InitialSkillSlots[SelectedSkill].Definition.Get():nullptr;
        const auto Branch=Progress->GetSkillBranches(D?D->SkillId:NAME_None);
        const int32 Signature=Branch.First+4*Branch.Second+16*Branch.Third+64*Branch.Mutation+512*SelectedNodeKind+4096*SelectedSkill;
        if(Signature!=LastBranchSignature){LastBranchSignature=Signature;RefreshDescription();}
        const bool IsBranch=SelectedNodeKind>0&&UmbraSkillBranches::Supports(D);
        const bool Ready=SelectedNodeKind==0?Progress->SkillPoints>0&&Rank<5:IsBranch&&Progress->CanUpgradeBranch(D->SkillId,SelectedNodeKind);
        if(auto* Label=Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("SelectedSkillLevel"))))
            Label->SetText(FText::FromString(FString::Printf(TEXT("%d / %d"),IsBranch?Branch.Rank(SelectedNodeKind):Rank,IsBranch?(SelectedNodeKind<=3?3:1):5)));
        if(auto* Learn=Cast<UButton>(WidgetTree->FindWidget(TEXT("LearnSkillButton"))))Learn->SetIsEnabled(Ready);
        if(auto* Cost=Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("UpgradeCost"))))Cost->SetText(FText::AsNumber(1));
        if(auto* Cost=Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("UpgradeCostLabel"))))Cost->SetText(FText::FromString(TEXT("消耗 1 技能点")));
        if(auto* Status=Cast<UTextBlock>(WidgetTree->FindWidget(TEXT("UpgradeAvailability"))))
            Status->SetText(FText::FromString(IsBranch?(SelectedNodeKind>=4&&Branch.Mutation!=0&&Branch.Mutation!=SelectedNodeKind?TEXT("已选择另一变异"):FString::Printf(TEXT("%d / %d"),Branch.Rank(SelectedNodeKind),SelectedNodeKind<=3?3:1)):FString::Printf(TEXT("当前等级 %d / 5"),Rank)));
        if(auto* Reset=Cast<UButton>(WidgetTree->FindWidget(TEXT("ResetBranchesButton"))))
        {Reset->SetVisibility(UmbraSkillBranches::Supports(D)?ESlateVisibility::Visible:ESlateVisibility::Collapsed);Reset->SetIsEnabled(Branch.Spent()>0);}
        for(auto Node:Nodes)if(Node.IsValid()&&!Node->bShortcut&&Node->NodeKind>0&&UmbraSkillBranches::Supports(Node->Definition))
        {
            const auto State=Progress->GetSkillBranches(Node->Definition->SkillId);
            const int32 N=Node->NodeKind,Value=State.Rank(N);
            if(auto* Caption=Cast<UTextBlock>(WidgetTree->FindWidget(FName(*FString::Printf(TEXT("NodeCaption_%d_%d"),Node->SkillIndex,N)))))
                Caption->SetText(FText::FromString(FString::Printf(TEXT("%s  %d/%d"),*UmbraSkillBranches::NodeName(Node->Definition,N).ToString(),Value,N<=3?3:1)));
            const bool Focus=Node->SkillIndex==SelectedSkill&&N==SelectedNodeKind;
            Node->SetBackgroundColor(Value>0?FLinearColor(1,.82f,.42f):Focus?FLinearColor(1,.92f,.72f):FLinearColor(.78f,.70f,.55f));
            if(auto* Edge=Cast<UImage>(WidgetTree->FindWidget(FName(*FString::Printf(TEXT("BranchEdge_%d_%d"),Node->SkillIndex,N-1)))))
                Edge->SetColorAndOpacity(Value>0?FLinearColor(.7f,.36f,.06f):FLinearColor(.07f,.025f,.008f));
            Node->SetRenderOpacity(N>=4&&State.Mutation!=0&&State.Mutation!=N?.4f:1.f);
        }
    }
    FitLayout(Geometry.GetLocalSize());
    auto V=ViewportSize();
    if(!V.Equals(LastViewportSize,.5f)){LastViewportSize=V;if(bOverview)ResetView();else ApplyTransform();}
}
void UUmbraSkillTreeView::FitLayout(FVector2D AllocatedSize)
{
    if(!WidgetTree||AllocatedSize.X<=0||AllocatedSize.Y<=0)return;
    if(WidgetTree->FindWidget(TEXT("ThreeColumnSkillLayout")))
    {
        const double Scale=FMath::Min(AllocatedSize.X/FMath::Max(1.,LayoutReferenceSize.X),AllocatedSize.Y/FMath::Max(1.,LayoutReferenceSize.Y));
        const FVector2D Logical=AllocatedSize/Scale;
        auto* Canvas=WidgetTree->FindWidget(TEXT("ScreenCanvas"));
        Canvas->SetRenderTransformPivot(FVector2D::ZeroVector);Canvas->SetRenderScale(FVector2D(Scale));
        // Extra space belongs to the columns, never to horizontally stretched glyphs.
        const double Extra=FMath::Max(0.,Logical.X-1695.),Left=300.+Extra*.5,Right=365.+Extra*.5,Body=Logical.Y-110.;
        const auto Rect=[&](const TCHAR* Name,double X,double Y,double W,double H)
        {if(auto* Widget=WidgetTree->FindWidget(Name))if(auto* Slot=Cast<UCanvasPanelSlot>(Widget->Slot)){Slot->SetPosition({X,Y});Slot->SetSize({W,H});}};
        Rect(TEXT("HeaderPanel"),0,0,Logical.X,110);Rect(TEXT("HeaderPanelFill"),0,0,Logical.X,110);
        Rect(TEXT("LeftColumn"),0,110,Left,Body);Rect(TEXT("LeftPanel"),0,0,Left,Body);
        Rect(TEXT("MiddleColumn"),Left,110,1030,Body);
        Rect(TEXT("RightColumn"),Left+1030,110,Right,Body);Rect(TEXT("DetailPanel"),0,0,Right,Body);Rect(TEXT("DetailPanelFill"),0,0,Right,Body);
        Rect(TEXT("ParchmentSkillPages"),0,0,1030,Body-170);
        Rect(TEXT("TreeViewport"),16,16,998,Body-202);
        Rect(TEXT("ShortcutPanel"),0,Body-170,1030,170);Rect(TEXT("ShortcutPanelFill"),0,Body-170,1030,170);
        Rect(TEXT("SkillTabs"),0,Body-170,1030,170);
        Rect(TEXT("SkillDescriptionScroll"),24,32,Right-48,Body-150);
        Rect(TEXT("LearnSkillButton"),24,Body-94,Right-48,64);
        if(WidgetTree->FindWidget(TEXT("SkillSpecializationLayout")))
        {
            Rect(TEXT("HeaderSkillName"),Left+230,30,565,48);
            Rect(TEXT("HeaderLevelFrame"),Left+640,35,155,42);Rect(TEXT("HeaderLevel"),Left+644,38,147,36);
            Rect(TEXT("AvailablePointsLabel"),Logical.X-320,37,190,40);
            Rect(TEXT("AvailablePointsFrameFill"),Logical.X-125,32,90,46);Rect(TEXT("AvailablePointsFrame"),Logical.X-125,32,90,46);Rect(TEXT("AvailablePoints"),Logical.X-121,35,82,40);
            Rect(TEXT("HeaderOrnamentLeft"),Left+40,49,165,12);Rect(TEXT("HeaderOrnamentRight"),Left+820,49,165,12);
            Rect(TEXT("SchoolBanner"),(Left-450)*.5,62,450,470);
            Rect(TEXT("ResetBranchesButton"),24,Body-232,220,54);

            for(const TCHAR* Name:{TEXT("SchoolHeading"),TEXT("SchoolName"),TEXT("SchoolStatus"),TEXT("SchoolEffect"),TEXT("SchoolSourceHeading"),TEXT("SchoolSourceName")})
                if(auto* W=WidgetTree->FindWidget(Name))if(auto* S=Cast<UCanvasPanelSlot>(W->Slot)){auto Size=S->GetSize();Size.X=Left-48;S->SetSize(Size);}
            Rect(TEXT("TreeViewport"),16,16,998,Body-260);
            Rect(TEXT("SkillViewTools"),610,Body-226,400,44);
            Rect(TEXT("SelectedSkillName"),112,26,Right-136,48);
            Rect(TEXT("SelectedNodeType"),24,128,Right-48,36);
            Rect(TEXT("SkillMetadata"),24,128,Right-48,36);
            Rect(TEXT("SchoolName"),24,Body-238,Left-48,44);
            Rect(TEXT("SchoolStatus"),24,Body-198,Left-48,36);
            Rect(TEXT("SchoolEffect"),24,Body-148,Left-48,36);
            Rect(TEXT("SchoolSourceHeading"),24,Body-96,Left-48,36);
            Rect(TEXT("SchoolSourceName"),24,Body-54,Left-48,42);
            for(const TCHAR* Name:{TEXT("SchoolEffect"),TEXT("SchoolSourceHeading"),TEXT("SchoolSourceName")})
                if(auto* Text=Cast<UTextBlock>(WidgetTree->FindWidget(Name))){Text->SetAutoWrapText(false);Text->SetJustification(ETextJustify::Center);}
            Rect(TEXT("SchoolResonanceIcon"),Left*.5+90,Body-144,30,30);
            Rect(TEXT("DetailSeparator"),24,177,Right-48,8);
            Rect(TEXT("SkillDescriptionScroll"),24,202,Right-48,Body-340);
            Rect(TEXT("UpgradeCostLabel"),24,Body-128,Right-48,34);
        }
        return;
    }
    if(!WidgetTree->FindWidget(TEXT("CompactSkillPanels")))return;
    if(auto* Canvas=WidgetTree->FindWidget(TEXT("ScreenCanvas")))
    {
        Canvas->SetRenderTransformPivot(FVector2D::ZeroVector);
        Canvas->SetRenderScale({AllocatedSize.X/FMath::Max(1.,LayoutReferenceSize.X),AllocatedSize.Y/FMath::Max(1.,LayoutReferenceSize.Y)});
    }
}
FReply UUmbraSkillTreeView::BeginPan(const FPointerEvent& E)
{
    if(!TreeViewport->GetCachedGeometry().IsUnderLocation(E.GetScreenSpacePosition()))return FReply::Unhandled();
    bPanning=true;DragKey=E.GetEffectingButton();
    LastPointer=TreeViewport->GetCachedGeometry().AbsoluteToLocal(E.GetScreenSpacePosition());
    return FReply::Handled().CaptureMouse(TakeWidget());
}
FReply UUmbraSkillTreeView::NativeOnPreviewMouseButtonDown(const FGeometry& G,const FPointerEvent& E)
{
    if(E.GetEffectingButton()==EKeys::RightMouseButton)
        for(auto N:Nodes)if(N.IsValid()&&!N->bShortcut&&N->SkillIndex==SelectedSkill&&N->GetVisibility()!=ESlateVisibility::Collapsed
            &&N->GetCachedGeometry().IsUnderLocation(E.GetScreenSpacePosition()))
        {SelectNode(N->SkillIndex,N->NodeKind);RefundSelectedNode();return FReply::Handled();}
    if(E.GetEffectingButton()==EKeys::MiddleMouseButton)return BeginPan(E);
    return Super::NativeOnPreviewMouseButtonDown(G,E);
}
FReply UUmbraSkillTreeView::NativeOnMouseButtonDown(const FGeometry& G,const FPointerEvent& E)
{ if(E.GetEffectingButton()==EKeys::LeftMouseButton)return BeginPan(E);return Super::NativeOnMouseButtonDown(G,E); }
FReply UUmbraSkillTreeView::NativeOnMouseButtonUp(const FGeometry& G,const FPointerEvent& E)
{ if(bPanning&&E.GetEffectingButton()==DragKey){bPanning=false;return FReply::Handled().ReleaseMouseCapture();}return Super::NativeOnMouseButtonUp(G,E); }
FReply UUmbraSkillTreeView::NativeOnMouseMove(const FGeometry& G,const FPointerEvent& E)
{
    if(bPanning)
    {
        auto P=TreeViewport->GetCachedGeometry().AbsoluteToLocal(E.GetScreenSpacePosition());
        PanCanvas(P-LastPointer);LastPointer=P;return FReply::Handled();
    }
    return Super::NativeOnMouseMove(G,E);
}
void UUmbraSkillTreeView::NativeOnMouseCaptureLost(const FCaptureLostEvent& E)
{ bPanning=false;Super::NativeOnMouseCaptureLost(E); }
FReply UUmbraSkillTreeView::NativeOnMouseWheel(const FGeometry& G,const FPointerEvent& E)
{
    const auto& VG=TreeViewport->GetCachedGeometry();
    if(!VG.IsUnderLocation(E.GetScreenSpacePosition()))return Super::NativeOnMouseWheel(G,E);
    ZoomAt(ViewZoom*FMath::Pow(1.f+FMath::Max(.01f,WheelZoomStep),E.GetWheelDelta()),VG.AbsoluteToLocal(E.GetScreenSpacePosition()));
    return FReply::Handled();
}
