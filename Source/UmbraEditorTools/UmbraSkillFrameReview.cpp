#include "UmbraSkillFrameReview.h"
#include "UmbraSkillEditorLibrary.h"
#include "AssetToolsModule.h"
#include "IAssetTools.h"
#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/Image.h"
#include "Components/ProgressBar.h"
#include "Components/TextBlock.h"
#include "Components/SizeBox.h"
#include "Components/ScaleBox.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Engine/Font.h"

namespace UmbraFrameReview
{
constexpr const TCHAR* Folder=TEXT("/Game/UI/Review/SkillFrame");
UWidget* Find(UUserWidget* W,const FString& Path){return UUmbraSkillEditorLibrary::FindPresentationWidget(W,Path);}
UCanvasPanelSlot* Place(UCanvasPanel* C,UWidget* W,float X,float Y,float Width,float Height,int32 Z=0)
{
    auto* S=C->AddChildToCanvas(W); S->SetPosition({X,Y}); S->SetSize({Width,Height}); S->SetZOrder(Z); return S;
}
}

void UUmbraSkillFrameReview::NativePreConstruct()
{
    // Deliberately bypass the production slot presenter, including its GAS refresh timer.
    UUserWidget::NativePreConstruct(); RefreshReview();
}
void UUmbraSkillFrameReview::NativeConstruct(){UUserWidget::NativeConstruct();RefreshReview();}
void UUmbraSkillFrameReview::NativeOnMouseEnter(const FGeometry& Geometry,const FPointerEvent& Event){UUserWidget::NativeOnMouseEnter(Geometry,Event);}
void UUmbraSkillFrameReview::NativeOnMouseLeave(const FPointerEvent& Event){UUserWidget::NativeOnMouseLeave(Event);}
void UUmbraSkillFrameReview::NativeTick(const FGeometry& Geometry,float DeltaTime)
{
    UUserWidget::NativeTick(Geometry,DeltaTime);
    AnimationSeconds+=DeltaTime;
    if(bAnimateReview)ReviewSeconds=FMath::Min(11.f,ReviewSeconds+DeltaTime);
    RefreshReview();
}
void UUmbraSkillFrameReview::SetReviewTime(float Seconds)
{
    ReviewSeconds=FMath::Clamp(Seconds,0.f,11.f);AnimationSeconds=ReviewSeconds;RefreshReview();
}
void UUmbraSkillFrameReview::EndReviewEffect(){bEffectEnded=true;RefreshReview();}
void UUmbraSkillFrameReview::RefreshReview()
{
    using namespace UmbraFrameReview;
    const bool Toggle=ReviewMode==2&&!bEffectEnded;
    const bool Timed=(ReviewMode==1||ReviewMode==4)&&!bEffectEnded;
    const float Effect=Toggle?1.f:Timed?FMath::Clamp(1.f-ReviewSeconds/6.f,0.f,1.f):0.f;
    const bool HasCooldown=ReviewMode==3||ReviewMode==4||ReviewMode==5;
    const float Remaining=HasCooldown?FMath::Max(0.f,10.f-ReviewSeconds):0.f;
    if(auto* Icon=Cast<UImage>(Find(this,IconWidgetPath)))
    {
        Icon->SetColorAndOpacity(FLinearColor::White);
        if(auto* MID=Icon->GetDynamicMaterial())MID->SetTextureParameterValue(IconTextureParameter,PreviewIcon);
        else Icon->SetBrushFromTexture(PreviewIcon);
        Icon->SetRenderOpacity(ReviewMode>=5?.58f:1.f);
        Icon->SetVisibility(ESlateVisibility::HitTestInvisible);
    }
    if(auto* Key=Cast<UTextBlock>(Find(this,KeyWidgetPath)))Key->SetText(FText::FromString(TEXT("4")));
    if(auto* Cost=Cast<UTextBlock>(Find(this,CostWidgetPath)))Cost->SetVisibility(ESlateVisibility::Collapsed);
    if(auto* Old=GetWidgetFromName(TEXT("Pb_Cooldown")))Old->SetVisibility(ESlateVisibility::Collapsed);
    if(auto* Old=GetWidgetFromName(TEXT("Img_Cooldown")))Old->SetVisibility(ESlateVisibility::Collapsed);
    if(auto* Old=GetWidgetFromName(TEXT("Txt_Cooldown")))Old->SetVisibility(ESlateVisibility::Collapsed);
    if(auto* Mask=Cast<UImage>(GetWidgetFromName(TEXT("ReviewCooldown"))))
    {
        Mask->SetVisibility(Remaining>0?ESlateVisibility::HitTestInvisible:ESlateVisibility::Hidden);
        if(auto* MID=Mask->GetDynamicMaterial())MID->SetScalarParameterValue(TEXT("Remaining"),Remaining/10.f);
    }
    if(auto* Edge=Cast<UImage>(GetWidgetFromName(TEXT("ReviewActiveEdge"))))
    {
        const float Completion=HasCooldown&&ReviewMode!=5&&ReviewSeconds>=10.f&&ReviewSeconds<10.45f
            ? FMath::Sin(PI*(ReviewSeconds-10.f)/.45f):0.f;
        Edge->SetVisibility(Effect>0||Completion>0?ESlateVisibility::HitTestInvisible:ESlateVisibility::Hidden);
        const float Flash=Toggle?.18f+.82f*FMath::Square(.5f+.5f*FMath::Cos(2.f*PI*(bAnimateToggle?AnimationSeconds:ReviewSeconds)/1.2f)):1.f;
        if(auto* MID=Edge->GetDynamicMaterial())
        {
            MID->SetScalarParameterValue(TEXT("Remaining"),Effect>0?Effect:1.f);
            MID->SetScalarParameterValue(TEXT("Intensity"),Effect>0?Flash:Completion);
        }
    }
    if(auto* Text=Cast<UTextBlock>(GetWidgetFromName(TEXT("ReviewCooldownText"))))
    {
        Text->SetVisibility(Remaining>0?ESlateVisibility::HitTestInvisible:ESlateVisibility::Hidden);
        const FString Value=Remaining<1.f?FString::Printf(TEXT("%.1f"),FMath::Max(.1f,FMath::CeilToFloat(Remaining*10.f-.0001f)/10.f))
            :FString::FromInt(FMath::CeilToInt(Remaining));
        Text->SetText(FText::FromString(Value));
    }
    if(auto* Text=Cast<UTextBlock>(GetWidgetFromName(TEXT("ReviewUnavailable"))))
    {
        Text->SetVisibility(ReviewMode>=5?ESlateVisibility::HitTestInvisible:ESlateVisibility::Hidden);
        Text->SetText(FText::FromString(ReviewMode==5?TEXT("×"):TEXT("!")));
    }
}

bool UUmbraSkillFrameReviewLibrary::AuthorReview(UMaterialInterface* CooldownMaterial,UMaterialInterface* EdgeMaterial)
{
    using namespace UmbraFrameReview;
    if(!CooldownMaterial||!EdgeMaterial||!CooldownMaterial->GetPathName().StartsWith(Folder)||!EdgeMaterial->GetPathName().StartsWith(Folder))return false;
    auto* Source=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Skills/WBP_SkillSlot"));
    auto* Guard=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Greystone/DA_Guard"));
    auto* Font=LoadObject<UFont>(nullptr,TEXT("/Game/Asset/Font/SourceHanSerifSC-Regular_Font"));
    if(!Source||!Guard||!Font)return false;
    const FString SlotPath=FString(Folder)+TEXT("/WBP_SkillSlot_Review");
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,*SlotPath);
    if(!BP)BP=Cast<UWidgetBlueprint>(FModuleManager::LoadModuleChecked<FAssetToolsModule>(TEXT("AssetTools")).Get().DuplicateAsset(TEXT("WBP_SkillSlot_Review"),Folder,Source));
    if(!BP||!BP->GetPathName().StartsWith(Folder))return false;
    BP->ParentClass=UUmbraSkillFrameReview::StaticClass();
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    auto* Tree=BP->WidgetTree.Get();auto* Old=Tree->FindWidget(TEXT("Pb_Cooldown"));
    auto* Position=Old?Cast<UCanvasPanelSlot>(Old->Slot):nullptr;
    auto* Parent=Old?Cast<UCanvasPanel>(Old->GetParent()):nullptr;
    if(!Position||!Parent)return false;
    const auto AddImage=[&](const TCHAR* Name,UMaterialInterface* Material,int32 Z)
    {
        auto* I=Cast<UImage>(Tree->FindWidget(Name));
        if(!I){I=Tree->ConstructWidget<UImage>(UImage::StaticClass(),Name);Parent->AddChildToCanvas(I);}
        auto* S=CastChecked<UCanvasPanelSlot>(I->Slot);S->SetLayout(Position->GetLayout());S->SetZOrder(Z);
        I->SetBrushFromMaterial(Material);I->SetVisibility(ESlateVisibility::HitTestInvisible);
    };
    AddImage(TEXT("ReviewCooldown"),CooldownMaterial,2);
    AddImage(TEXT("ReviewActiveEdge"),EdgeMaterial,3);
    const auto AddText=[&](const TCHAR* Name,FVector2D Pos,FVector2D Size,int32 FontSize)
    {
        auto* T=Cast<UTextBlock>(Tree->FindWidget(Name));
        if(!T){T=Tree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),Name);Parent->AddChildToCanvas(T);}
        auto* S=CastChecked<UCanvasPanelSlot>(T->Slot);S->SetAnchors(FAnchors(.5f,.5f));S->SetAlignment({.5f,.5f});S->SetPosition(Pos);S->SetSize(Size);S->SetZOrder(4);
        FSlateFontInfo Info(Font,FontSize);Info.OutlineSettings.OutlineSize=1;Info.OutlineSettings.OutlineColor=FLinearColor(.015f,.012f,.01f,1);
        T->SetFont(Info);T->SetJustification(ETextJustify::Center);T->SetColorAndOpacity(FSlateColor(FLinearColor(.92f,.85f,.70f,1)));
        T->SetVisibility(ESlateVisibility::HitTestInvisible);
    };
    AddText(TEXT("ReviewCooldownText"),{0,0},{96,48},34);
    AddText(TEXT("ReviewUnavailable"),{34,-34},{20,28},20);
    if(!UUmbraSkillEditorLibrary::SaveAuthoredWidget(BP))return false;
    auto* Defaults=CastChecked<UUmbraSkillFrameReview>(BP->GeneratedClass->GetDefaultObject());
    Defaults->PreviewIcon=Guard->Icon;Defaults->PreviewKeyLabel=FText::FromString(TEXT("4"));Defaults->SkillTooltipClass=nullptr;
    if(!UUmbraSkillEditorLibrary::SaveAuthoredWidget(BP))return false;

    const FString BoardPath=FString(Folder)+TEXT("/WBP_SkillFrameReview");
    auto* Board=LoadObject<UWidgetBlueprint>(nullptr,*BoardPath);
    if(!Board)Board=Cast<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUserWidget::StaticClass(),CreatePackage(*BoardPath),TEXT("WBP_SkillFrameReview"),BPTYPE_Normal,UWidgetBlueprint::StaticClass(),UWidgetBlueprintGeneratedClass::StaticClass()));
    if(!Board)return false;
    // Only this disposable review board is rebuilt. The copied slot's original hierarchy stays intact.
    if(Board->WidgetTree)Board->WidgetTree->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    Board->WidgetTree=NewObject<UWidgetTree>(Board,TEXT("WidgetTree"),RF_Transactional);
    auto* BT=Board->WidgetTree.Get();auto* Canvas=BT->ConstructWidget<UCanvasPanel>();BT->RootWidget=Canvas;
    auto* Background=BT->ConstructWidget<UImage>();Background->SetColorAndOpacity(FLinearColor(.008f,.009f,.012f,1));UmbraFrameReview::Place(Canvas,Background,0,0,1100,700);
    const auto Label=[&](const FString& Name,const FString& Value,float X,float Y,float W,int32 Size)
    {
        auto* T=BT->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),FName(*Name));T->SetText(FText::FromString(Value));T->SetFont(FSlateFontInfo(Font,Size));T->SetColorAndOpacity(FSlateColor(FLinearColor(.8f,.73f,.6f,1)));UmbraFrameReview::Place(Canvas,T,X,Y,W,40);
    };
    Label(TEXT("Title"),TEXT("技能框兼容预览"),32,22,720,26);
    Label(TEXT("Subtitle"),TEXT("独立测试副本 · 演示效果6秒 / 冷却10秒 · 未接入正式HUD"),32,62,1030,16);
    const TCHAR* Names[]={TEXT("原框副本"),TEXT("持续开启 · 闪动"),TEXT("限时生效"),TEXT("冷却中"),TEXT("生效 + 冷却"),TEXT("受控 + 冷却"),TEXT("资源不足")};
    const int32 Modes[]={0,2,1,3,4,5,6};
    for(int32 Row=0;Row<2;++Row)for(int32 I=0;I<7;++I)
    {
        auto* Slot=BT->ConstructWidget<UUmbraSkillFrameReview>(BP->GeneratedClass.Get(),FName(*FString::Printf(TEXT("Review_%d_%d"),Row,I)));
        Slot->ReviewMode=Modes[I];Slot->PreviewIcon=Guard->Icon;Slot->ReviewSeconds=2.f;
        auto* Size=BT->ConstructWidget<USizeBox>();Size->SetWidthOverride(120);Size->SetHeightOverride(170);Size->AddChild(Slot);
        auto* Scale=BT->ConstructWidget<UScaleBox>();Scale->SetStretch(EStretch::ScaleToFit);Scale->AddChild(Size);
        UmbraFrameReview::Place(Canvas,Scale,36+I*150+(Row?28:0),Row?440:135,Row?64:120,Row?91:170);
        if(!Row)Label(FString::Printf(TEXT("Caption%d"),I),Names[I],32+I*150,350,148,15);
    }
    Label(TEXT("SmallCaption"),TEXT("64设计单位 · 随HUD DPI缩放"),32,398,800,17);
    Label(TEXT("Legend"),TEXT("外沿：生效时间　　内遮罩与数字：冷却　　持续开启：整圈周期闪动"),32,600,1040,18);
    Label(TEXT("Scope"),TEXT("按4的原键位框保留；演示不改变真实技能状态或CD。"),32,645,1040,15);
    return UUmbraSkillEditorLibrary::SaveAuthoredWidget(Board);
}

UUserWidget* UUmbraSkillFrameReviewLibrary::ShowReview(APlayerController* Player)
{
    if(!Player)return nullptr;
    auto* Class=LoadClass<UUserWidget>(nullptr,TEXT("/Game/UI/Review/SkillFrame/WBP_SkillFrameReview.WBP_SkillFrameReview_C"));
    auto* Board=Class?CreateWidget<UUserWidget>(Player,Class):nullptr;
    if(Board){Board->SetDesiredSizeInViewport({1100,700});Board->AddToViewport(9000);Board->SetPositionInViewport({32,32},false);}return Board;
}
void UUmbraSkillFrameReviewLibrary::SetBoardTime(UUserWidget* Board,float Seconds,bool bAnimate)
{
    if(!Board||!Board->GetClass()->GetPathName().StartsWith(UmbraFrameReview::Folder))return;
    Board->WidgetTree->ForEachWidget([&](UWidget* W){if(auto* S=Cast<UUmbraSkillFrameReview>(W)){S->bAnimateReview=bAnimate;S->bAnimateToggle=bAnimate;S->SetReviewTime(Seconds);}});
}
