#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/Button.h"
#include "Components/ButtonSlot.h"
#include "Components/ScaleBox.h"
#include "Components/ScaleBoxSlot.h"
#include "Components/SizeBox.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Engine/Texture2D.h"
#include "Misc/PackageName.h"
#include "UObject/SavePackage.h"

bool UUmbraSkillEditorLibrary::CompactMerchantDialogue()
{
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Dialogue/WBP_MerchantDialogue"));
    auto* Merchant=LoadObject<UTexture2D>(nullptr,TEXT("/Game/UI/Dialogue/Portraits/T_GideonDialogue"));
    auto* Player=LoadObject<UTexture2D>(nullptr,TEXT("/Game/UI/Dialogue/Portraits/T_PlayerDialogue"));
    if(!BP||!Merchant||!Player)return false;
    auto* T=BP->WidgetTree.Get();auto* Panel=Cast<UCanvasPanel>(T->FindWidget(TEXT("DialoguePanel")));
    if(!Panel)return false;
    BP->Modify();T->Modify();
    const auto Place=[T](const TCHAR* Name,float X,float Y,float W,float H)
    {
        auto* Widget=T->FindWidget(Name);if(!Widget)return;
        Widget->Modify();
        if(auto* Slot=Cast<UCanvasPanelSlot>(Widget->Slot)){Slot->SetPosition({X,Y});Slot->SetSize({W,H});}
    };
    Place(TEXT("DialoguePanel"),180,600,1080,270);
    Place(TEXT("DialoguePanelFill"),0,0,1080,270);Place(TEXT("DialoguePanelFrame"),0,0,1080,270);
    T->FindWidget(TEXT("DialoguePanelFill"))->SetVisibility(ESlateVisibility::Collapsed);
    CastChecked<UImage>(T->FindWidget(TEXT("DialoguePanelFrame")))->SetColorAndOpacity(FLinearColor::White);
    // Render the nine-slice frame at twice the size, then scale it down: thinner edges,
    // same outer rectangle. Text, portraits and hit targets remain outside this ScaleBox.
    auto* FrameScale=Cast<UScaleBox>(T->FindWidget(TEXT("DialogueFrameScale")));
    if(!FrameScale)
    {
        auto* Frame=T->FindWidget(TEXT("DialoguePanelFrame"));
        Frame->RemoveFromParent();
        FrameScale=T->ConstructWidget<UScaleBox>(UScaleBox::StaticClass(),TEXT("DialogueFrameScale"));
        auto* FrameSize=T->ConstructWidget<USizeBox>(USizeBox::StaticClass(),TEXT("DialogueFrameSourceSize"));
        FrameSize->AddChild(Frame);
        auto* ScaleSlot=CastChecked<UScaleBoxSlot>(FrameScale->AddChild(FrameSize));
        ScaleSlot->SetHorizontalAlignment(HAlign_Center);
        ScaleSlot->SetVerticalAlignment(VAlign_Center);
        Panel->AddChildToCanvas(FrameScale)->SetZOrder(-1);
    }
    FrameScale->SetStretch(EStretch::UserSpecified);
    FrameScale->SetUserSpecifiedScale(.5f);
    FrameScale->SetVisibility(ESlateVisibility::HitTestInvisible);
    auto* FrameSize=CastChecked<USizeBox>(FrameScale->GetContent());
    FrameSize->SetWidthOverride(2160.f);FrameSize->SetHeightOverride(540.f);
    Place(TEXT("DialogueFrameScale"),0,0,1080,270);
    // Reuse the original brown vendor frame without the previous dark tint.
    Place(TEXT("DialoguePanelHeading"),118,17,900,28);
    auto* Heading=CastChecked<UTextBlock>(T->FindWidget(TEXT("DialoguePanelHeading")));
    auto Font=Heading->GetFont();Font.Size=19;Heading->SetFont(Font);Heading->SetToolTipText(FText::GetEmpty());
    Heading->SetText(FText::FromString(TEXT("行商")));
    Place(TEXT("DialogueBodyScroll"),118,44,916,78);
    auto* Body=CastChecked<UTextBlock>(T->FindWidget(TEXT("DialogueBody")));
    Font.Size=16;Body->SetFont(Font);
    Body->SetText(FText::FromString(TEXT("旅人，想看看货物吗？无论是旅途中的珍藏，还是趁手的兵器，\n只要价钱公道，我这里总有你需要的东西。")));
    Place(TEXT("ResponseDivider"),118,120,916,1);
    for(const TCHAR* Name:{TEXT("MerchantRole"),TEXT("MerchantLocation"),TEXT("MerchantEmblem"),TEXT("PortraitDivider"),TEXT("ConversationContext"),TEXT("PortraitBackground")})
        if(auto* W=T->FindWidget(Name))W->SetVisibility(ESlateVisibility::Collapsed);
    Place(TEXT("MerchantPortrait"),27,22,72,84);Place(TEXT("PortraitFrame"),19,14,88,100);
    auto* MP=CastChecked<UImage>(T->FindWidget(TEXT("MerchantPortrait")));MP->SetBrushFromTexture(Merchant);
    auto* FrameTexture=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/textures/borders/fg4_borders_tooltip"));
    CastChecked<UImage>(T->FindWidget(TEXT("PortraitFrame")))->SetBrushFromTexture(FrameTexture);
    const auto Image=[T,Panel](const TCHAR* Name,UTexture2D* Texture,float X,float Y,float W,float H)
    {
        auto* I=Cast<UImage>(T->FindWidget(Name));if(!I)I=T->ConstructWidget<UImage>(UImage::StaticClass(),Name);
        I->SetBrushFromTexture(Texture);I->SetVisibility(ESlateVisibility::HitTestInvisible);
        auto* S=Cast<UCanvasPanelSlot>(I->Slot);if(!S)S=Panel->AddChildToCanvas(I);
        S->SetPosition({X,Y});S->SetSize({W,H});
    };
    Image(TEXT("PlayerPortrait"),Player,27,148,72,84);
    Image(TEXT("PlayerPortraitFrame"),FrameTexture,19,140,88,100);
    for(const TCHAR* Name:{TEXT("PortraitFrame"),TEXT("PlayerPortraitFrame")})
    {
        auto* Frame=CastChecked<UImage>(T->FindWidget(Name));
        auto Brush=Frame->GetBrush();Brush.DrawAs=ESlateBrushDrawType::Box;Brush.Margin=FMargin(.2f);
        Frame->SetBrush(Brush);Frame->SetColorAndOpacity(FLinearColor::White);
        CastChecked<UCanvasPanelSlot>(Frame->Slot)->SetZOrder(0);
    }
    for(const TCHAR* Name:{TEXT("MerchantPortrait"),TEXT("PlayerPortrait")})
        CastChecked<UCanvasPanelSlot>(T->FindWidget(Name)->Slot)->SetZOrder(1);
    const TCHAR* Names[]={TEXT("TradeResponseButton"),TEXT("RumourResponseButton"),TEXT("UpgradeResponseButton"),TEXT("LeaveResponseButton")};
    for(int I=0;I<4;++I)
    {
        Place(Names[I],118,133+I*29,916,28);
        auto* B=CastChecked<UButton>(T->FindWidget(Names[I]));auto Style=B->GetStyle();
        const auto Brush=[](float Alpha){FSlateBrush R;R.DrawAs=ESlateBrushDrawType::Image;R.TintColor=FSlateColor(FLinearColor(.45f,.28f,.08f,Alpha));return R;};
        Style.Normal=Brush(0);Style.Hovered=Brush(.22f);Style.Pressed=Brush(.35f);
        Style.NormalPadding=FMargin(0);Style.PressedPadding=FMargin(0);B->SetStyle(Style);B->SetToolTipText(FText::GetEmpty());
        auto* Text=CastChecked<UTextBlock>(B->GetContent());Font.Size=17;Text->SetFont(Font);
        CastChecked<UButtonSlot>(Text->Slot)->SetPadding(FMargin(2,0));
    }
    // The current shop is the presentation source of truth, including portrait UV crops.
    if(auto* Shop=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop")))
    {
        const auto Copy=[&](const TCHAR* Target,const TCHAR* Source)
        {
            auto* From=CastChecked<UImage>(Shop->WidgetTree->FindWidget(Source));
            auto* To=CastChecked<UImage>(T->FindWidget(Target));
            To->SetBrush(From->GetBrush());To->SetColorAndOpacity(From->GetColorAndOpacity());
        };
        Copy(TEXT("DialoguePanelFrame"),TEXT("PlayerHeader"));
        for(const TCHAR* Name:{TEXT("MerchantPortrait"),TEXT("PlayerPortrait")})
        {
            Copy(Name,Name);
            const auto SourceSize=CastChecked<UCanvasPanelSlot>(Shop->WidgetTree->FindWidget(Name)->Slot)->GetSize();
            const float Width=84.f*SourceSize.X/SourceSize.Y;
            const bool MerchantSide=FString(Name)==TEXT("MerchantPortrait");
            Place(Name,63.f-Width*.5f,MerchantSide?22:148,Width,84);
            Place(MerchantSide?TEXT("PortraitFrame"):TEXT("PlayerPortraitFrame"),55.f-Width*.5f,MerchantSide?14:140,Width+16,100);
        }
    }
    // Purge orphan GUIDs left by the earlier decorative footer removal.
    BP->WidgetVariableNameToGuidMap.Empty();
    BP->ForEachSourceWidget([BP](UWidget* W){BP->OnVariableAdded(W->GetFName());});
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);
    if(BP->Status==BS_Error)return false;
    BP->MarkPackageDirty();FSavePackageArgs Args;Args.TopLevelFlags=RF_Public|RF_Standalone;
    return UPackage::SavePackage(BP->GetPackage(),BP,*FPackageName::LongPackageNameToFilename(BP->GetPackage()->GetName(),FPackageName::GetAssetPackageExtension()),Args);
}
