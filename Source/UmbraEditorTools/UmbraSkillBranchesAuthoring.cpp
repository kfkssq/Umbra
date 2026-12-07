#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Framework/Application/SlateApplication.h"
#include "Layout/WidgetPath.h"
#include "Styling/CoreStyle.h"
#include "Engine/Texture2D.h"
#include "Animation/WidgetAnimation.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/ButtonSlot.h"
#include "Components/PanelWidget.h"
#include "UI/UmbraSkillTreeView.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Misc/PackageName.h"
#include "UObject/SavePackage.h"

bool UUmbraSkillEditorLibrary::ConfigureGreystoneBranches()
{
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillTree"));
    if(!BP||!BP->WidgetTree)return false;
    auto* Tree=BP->WidgetTree.Get();
    auto* FontSource=Cast<UTextBlock>(Tree->FindWidget(TEXT("SelectedSkillDescription")));
    auto* ButtonSource=Cast<UButton>(Tree->FindWidget(TEXT("LearnSkillButton")));
    auto* Left=Cast<UCanvasPanel>(Tree->FindWidget(TEXT("LeftColumn")));
    auto* Middle=Cast<UCanvasPanel>(Tree->FindWidget(TEXT("MiddleColumn")));
    if(!FontSource||!ButtonSource||!Left||!Middle)return false;
    ButtonSource->SetToolTipText(FText::GetEmpty());
    const FVector2D Centers[]={{500,250},{210,105},{500,105},{790,105},{300,405},{700,405}};
    auto* Round=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/buttons/fg4_slotBrownRound1"));
    auto* Square=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/buttons/fg4_slotBrown"));
    if(!Round||!Square)return false;
    for(const TCHAR* Name:{TEXT("SchoolSourceHeading"),TEXT("SchoolSourceName")})
        if(auto* Text=Cast<UTextBlock>(Tree->FindWidget(Name)))Text->SetJustification(ETextJustify::Center);
    // Apply roomy typography to every base-level badge, including the six skill shortcuts.
    Tree->ForEachWidget([&](UWidget* W)
    {
        if(auto* Text=Cast<UTextBlock>(W))
        {
            const FString Name=Text->GetName();
            if(Name.StartsWith(TEXT("ShortcutLevel"))||(Name.StartsWith(TEXT("NodeCaption_"))&&Name.EndsWith(TEXT("_0")))||Name==TEXT("SelectedSkillLevel"))
            {
                auto Font=Text->GetFont();Font.Size=20;Text->SetFont(Font);Text->SetAutoWrapText(false);Text->SetJustification(ETextJustify::Center);
                if(auto* Frame=Tree->FindWidget(FName(*(Name+TEXT("Frame")))))
                    if(auto* FS=Cast<UCanvasPanelSlot>(Frame->Slot)){auto Size=FS->GetSize();Size.Y=46;Size.X=FMath::Max(Size.X,60.);FS->SetSize(Size);if(Name.StartsWith(TEXT("ShortcutLevel"))){auto P=FS->GetPosition();P.Y=118;FS->SetPosition(P);}}
            }
        }
        if(auto* Button=Cast<UButton>(W);Button&&!Cast<UUmbraSkillTreeNode>(W))
            if(auto* Text=Cast<UTextBlock>(Button->GetContent()))
            {
                auto Font=Text->GetFont();Font.Size=20;Text->SetFont(Font);Text->SetAutoWrapText(false);Text->SetJustification(ETextJustify::Center);
                if(auto* Slot=Cast<UButtonSlot>(Text->Slot)){Slot->SetPadding(FMargin(12,6));Slot->SetHorizontalAlignment(HAlign_Center);Slot->SetVerticalAlignment(VAlign_Center);}
                auto Style=Button->GetStyle();Style.NormalPadding=FMargin(4);Style.PressedPadding=FMargin(4,5,4,3);Button->SetStyle(Style);
            }
    });
    for(int32 I=0;I<2;++I)
    {
        auto* D=LoadObject<UUmbraSweepDefinition>(nullptr,I==0?TEXT("/Game/Skills/Greystone/DA_BreachSlash"):TEXT("/Game/Skills/Greystone/DA_SwordStorm"));
        if(!D||!D->bEnableBranches)return false;
        auto* Page=Cast<UCanvasPanel>(Tree->FindWidget(FName(*FString::Printf(TEXT("SkillPage%d"),I))));if(!Page)return false;
        for(int32 K=0;K<6;++K)
        {
            auto* Node=Cast<UUmbraSkillTreeNode>(Tree->FindWidget(FName(*FString::Printf(TEXT("SkillNode_%d_%d"),I,K))));
            auto* Caption=Cast<UTextBlock>(Tree->FindWidget(FName(*FString::Printf(TEXT("NodeCaption_%d_%d"),I,K))));
            if(!Node||!Caption)return false;
            const float Size=K==0?112.f:K<=3?92.f:96.f;
            auto* Slot=CastChecked<UCanvasPanelSlot>(Node->Slot);Slot->SetPosition(Centers[K]-FVector2D(Size*.5));Slot->SetSize(FVector2D(Size));
            Node->SetRenderTransformAngle(0);Node->SetVisibility(ESlateVisibility::Visible);
            auto Style=Node->GetStyle();
            for(auto* Brush:{&Style.Normal,&Style.Hovered,&Style.Pressed,&Style.Disabled}){Brush->SetResourceObject(K>=1&&K<=3?Round:Square);Brush->DrawAs=ESlateBrushDrawType::Image;}
            Style.NormalPadding=FMargin(4);Style.PressedPadding=FMargin(4);Node->SetStyle(Style);
            Slot->SetZOrder(5);
            Node->SetToolTipText(FText::GetEmpty());
            if(K==0)
            {
                if(auto* CS=Cast<UCanvasPanelSlot>(Caption->Slot))CS->SetZOrder(9);
                Caption->SetRenderOpacity(1.f);Caption->SetVisibility(ESlateVisibility::HitTestInvisible);
            }
            if(K==0)
                if(auto* Frame=Tree->FindWidget(FName(*FString::Printf(TEXT("NodeCaption_%d_0Frame"),I))))
                    if(auto* FS=Cast<UCanvasPanelSlot>(Frame->Slot)){FS->SetPosition(Centers[0]+FVector2D(26,30));FS->SetSize({60,46});FS->SetZOrder(7);}
            if(K>0)
            {
                const FString Name=FString::Printf(TEXT("BranchIcon_%d_%d"),I,K);
                auto* Icon=Cast<UImage>(Tree->FindWidget(FName(*Name)));
                if(!Icon)Icon=Tree->ConstructWidget<UImage>(UImage::StaticClass(),FName(*Name));
                Node->ClearChildren();Icon->RemoveFromParent();
                const TCHAR* IconPath=K==1?TEXT("/Game/Asset/Icons/8statsicons/quick-slash"):
                    K==2?(I==0?TEXT("/Game/Asset/Icons/8statsicons/target-arrows"):TEXT("/Game/Asset/Icons/8statsicons/stopwatch")):
                    TEXT("/Game/Asset/Icons/8statsicons/broadsword");
                Icon->SetBrushFromTexture(K>=4?D->Icon.Get():LoadObject<UTexture2D>(nullptr,IconPath));
                Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
                auto* IconSlot=CastChecked<UButtonSlot>(Node->AddChild(Icon));IconSlot->SetPadding(FMargin(12));
                IconSlot->SetHorizontalAlignment(HAlign_Fill);IconSlot->SetVerticalAlignment(VAlign_Fill);
                Caption->SetText(UmbraSkillBranches::NodeName(D,K));
                auto* CS=CastChecked<UCanvasPanelSlot>(Caption->Slot);CS->SetPosition(Centers[K]+FVector2D(-135,K<=3?-84:58));CS->SetSize({270,46});CS->SetZOrder(7);
                Caption->SetAutoWrapText(false);Caption->SetJustification(ETextJustify::Center);auto Font=Caption->GetFont();Font.Size=24;Caption->SetFont(Font);
                Caption->SetColorAndOpacity(FSlateColor(FLinearColor(.025f,.012f,.004f)));
            }
        }
        for(int32 E=0;E<5;++E)
        {
            auto* Edge=Cast<UImage>(Tree->FindWidget(FName(*FString::Printf(TEXT("BranchEdge_%d_%d"),I,E))));if(!Edge)return false;
            const FVector2D Direction=(Centers[E+1]-Centers[0]).GetSafeNormal();
            const FVector2D A=Centers[0]+Direction*62,B=Centers[E+1]-Direction*52,Delta=B-A;
            auto* ES=CastChecked<UCanvasPanelSlot>(Edge->Slot);ES->SetPosition((A+B)*.5-FVector2D(Delta.Size()*.5,2));ES->SetSize({Delta.Size(),4});ES->SetZOrder(1);
            FSlateBrush Brush=*FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));Edge->SetBrush(Brush);
            Edge->SetRenderTransformPivot({.5,.5});Edge->SetRenderTransformAngle(FMath::RadiansToDegrees(FMath::Atan2(Delta.Y,Delta.X)));Edge->SetVisibility(ESlateVisibility::HitTestInvisible);
            Edge->SetColorAndOpacity(FLinearColor(.07f,.025f,.008f));
        }
        const FString Name=FString::Printf(TEXT("MutationChoiceLabel%d"),I);
        auto* Label=Cast<UTextBlock>(Tree->FindWidget(FName(*Name)));
        if(!Label){Label=Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*Name));Page->AddChildToCanvas(Label);}
        auto Font=FontSource->GetFont();Font.Size=22;Label->SetFont(Font);Label->SetText(FText::FromString(TEXT("变异 · 二选一")));
        Label->SetJustification(ETextJustify::Center);Label->SetColorAndOpacity(FontSource->GetColorAndOpacity());Label->SetVisibility(ESlateVisibility::HitTestInvisible);
        auto* LS=CastChecked<UCanvasPanelSlot>(Label->Slot);LS->SetPosition({350,345});LS->SetSize({300,40});LS->SetZOrder(6);
        Label->SetColorAndOpacity(FSlateColor(FLinearColor(.04f,.018f,.005f)));
    }
    if(!Tree->FindWidget(TEXT("ResetBranchesButton")))
    {
        auto* Reset=Tree->ConstructWidget<UButton>(UButton::StaticClass(),TEXT("ResetBranchesButton"));Reset->SetStyle(ButtonSource->GetStyle());
        auto* Slot=Middle->AddChildToCanvas(Reset);Slot->SetPosition({24,558});Slot->SetSize({220,54});
        auto* Label=Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("ResetBranchesLabel"));
        auto Font=FontSource->GetFont();Font.Size=22;Label->SetFont(Font);Label->SetText(FText::FromString(TEXT("重置")));Label->SetColorAndOpacity(FontSource->GetColorAndOpacity());
        Reset->AddChild(Label);Reset->SetToolTipText(FText::FromString(TEXT("退还增益与变异点数，保留基础技能等级。")));
    }
    auto* Reset=Tree->FindWidget(TEXT("ResetBranchesButton"));
    if(Reset->GetParent()!=Middle){Reset->RemoveFromParent();Middle->AddChildToCanvas(Reset);}
    if(auto* Text=Cast<UTextBlock>(Tree->FindWidget(TEXT("ResetBranchesLabel"))))
    {Text->SetText(FText::FromString(TEXT("重置")));auto Font=Text->GetFont();Font.Size=20;Text->SetFont(Font);if(auto* S=Cast<UButtonSlot>(Text->Slot)){S->SetHorizontalAlignment(HAlign_Center);S->SetVerticalAlignment(VAlign_Center);S->SetPadding(FMargin(8,6));}}
    if(auto* Hint=Tree->FindWidget(TEXT("BranchInteractionHint")))Hint->SetVisibility(ESlateVisibility::Collapsed);
    TSet<FName> Names;
    BP->ForEachSourceWidget([&](UWidget* W){Names.Add(W->GetFName());if(!BP->WidgetVariableNameToGuidMap.Contains(W->GetFName()))BP->OnVariableAdded(W->GetFName());});
    for(auto Animation:BP->Animations)if(Animation)Names.Add(Animation->GetFName());
    for(auto It=BP->WidgetVariableNameToGuidMap.CreateIterator();It;++It)if(!Names.Contains(It.Key()))It.RemoveCurrent();
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);
    if(BP->Status==BS_Error)return false;
    BP->MarkPackageDirty();FSavePackageArgs Args;Args.TopLevelFlags=RF_Public|RF_Standalone;
    return UPackage::SavePackage(BP->GetPackage(),BP,*FPackageName::LongPackageNameToFilename(BP->GetPackage()->GetName(),FPackageName::GetAssetPackageExtension()),Args);
}

bool UUmbraSkillEditorLibrary::ClickSkillNodeForTest(UWidget* Node,bool bRightButton)
{
    if(!Node||!Node->GetWorld()||Node->GetWorld()->WorldType!=EWorldType::PIE)return false;
    FWidgetPath Path;auto& App=FSlateApplication::Get();
    if(!App.GeneratePathToWidgetUnchecked(Node->TakeWidget(),Path))return false;
    // Generated navigation paths omit virtual pointer entries required by UE 5.8 event routing.
    TArray<FWidgetAndPointer> PointerWidgets;
    for(int32 I=0;I<Path.Widgets.Num();++I)PointerWidgets.Emplace(Path.Widgets[I],TOptional<FVirtualPointerPosition>());
    Path=FWidgetPath(MakeArrayView(PointerWidgets));
    const FVector2D Center=Node->GetCachedGeometry().GetAbsolutePosition()+Node->GetCachedGeometry().GetAbsoluteSize()*.5;
    const FPointerEvent Move(FSlateApplication::CursorPointerIndex,Center,App.GetCursorPos(),TSet<FKey>{},FKey(),0.f,FModifierKeysState());
    App.RoutePointerMoveEvent(Path,Move,false);
    const FKey Key=bRightButton?EKeys::RightMouseButton:EKeys::LeftMouseButton;
    const FPointerEvent Down(FSlateApplication::CursorPointerIndex,Center,Center,TSet<FKey>{Key},Key,0.f,FModifierKeysState());
    const bool Handled=App.RoutePointerDownEvent(Path,Down).IsEventHandled();
    const FPointerEvent Up(FSlateApplication::CursorPointerIndex,Center,Center,TSet<FKey>{},Key,0.f,FModifierKeysState());
    App.RoutePointerUpEvent(Path,Up);return Handled;
}
