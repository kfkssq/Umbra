#include "UmbraSkillEditorLibrary.h"
#include "UI/UmbraProgressBar.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "K2Node_CallFunction.h"
#include "K2Node_VariableGet.h"
#include "Components/PanelWidget.h"
#include "Components/Image.h"
#include "Components/Border.h"
#include "Components/SizeBox.h"
#include "Components/SizeBoxSlot.h"
#include "Components/OverlaySlot.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/TextBlock.h"
#include "Brushes/SlateNoResource.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "UObject/UnrealType.h"

namespace UmbraStaticUI
{
FProgressBarStyle Style;
const FLinearColor Red(.30f,.012f,.023f,1), Gold(.34f,.25f,.07f,1), Violet(.19f,.11f,.26f,1);
void Apply(UProgressBar* Bar)
{
    Bar->SetWidgetStyle(Style);
    Bar->SetBorderPadding(FVector2D::ZeroVector);
    Bar->SetBarFillStyle(EProgressBarFillStyle::Scale);
    Bar->SetIsMarquee(false);
}
void Remove(UWidgetBlueprint* BP, UWidget* Widget)
{
    if (!Widget) return;
    if (auto* Panel=Cast<UPanelWidget>(Widget))
        for (auto* Child:Panel->GetAllChildren()) Remove(BP,Child);
    BP->WidgetVariableNameToGuidMap.Remove(Widget->GetFName());
    BP->WidgetTree->RemoveWidget(Widget);
    Widget->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
}
void AddStrip(UWidgetBlueprint* BP,UVerticalBox* Stack,UProgressBar* Bar,FName SizeName,float Height)
{
    Bar->RemoveFromParent();
    auto* Size=BP->WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(),SizeName);
    Size->SetHeightOverride(Height);
    auto* Inner=CastChecked<USizeBoxSlot>(Size->AddChild(Bar));
    Inner->SetPadding(FMargin(0));Inner->SetHorizontalAlignment(HAlign_Fill);Inner->SetVerticalAlignment(VAlign_Fill);
    auto* Slot=Stack->AddChildToVerticalBox(Size);Slot->SetPadding(FMargin(0));Slot->SetHorizontalAlignment(HAlign_Fill);
}
}

bool UUmbraSkillEditorLibrary::ConfigureStaticProgressUI()
{
    using namespace UmbraStaticUI;
    auto* Source=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/widgets/templates/progressbar/W_Progressbar_Small_1"));
    auto* SourceBar=Source?Cast<UProgressBar>(Source->WidgetTree->FindWidget(TEXT("ProgressBar_1"))):nullptr;
    if (!SourceBar) return false;
    Style=SourceBar->GetWidgetStyle();
    // Use the pack's neutral fill interior; its outer pixels contain a baked dark rim.
    Style.FillImage.DrawAs=ESlateBrushDrawType::Image;
    Style.FillImage.Margin=FMargin(0);
    Style.FillImage.SetUVRegion(FBox2f(FVector2f(.375f,.375f),FVector2f(.625f,.625f)));
    Style.FillImage.TintColor=FSlateColor(FLinearColor::White);
    Style.BackgroundImage=FSlateNoResource();Style.MarqueeImage=FSlateNoResource();
    Style.EnableFillAnimation=false;
    auto& Registry=FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
    Registry.SearchAllAssets(true);
    TArray<FAssetData> Assets;Registry.GetAssetsByPath(TEXT("/Game/UI"),Assets,true);
    for (const auto& Asset:Assets)
    {
        // Only approved enemy surfaces are eligible. Never scan/mutate player HUD styles.
        if (Asset.PackageName!=TEXT("/Game/UI/Enemy/WBP_EnemyHealthBar_01") &&
            Asset.PackageName!=TEXT("/Game/UI/HUD/WBP_EnemyTargetPanel")) continue;
        if (Asset.AssetClassPath!=UWidgetBlueprint::StaticClass()->GetClassPathName()) continue;
        auto* BP=Cast<UWidgetBlueprint>(Asset.GetAsset());
        if (!BP || !BP->WidgetTree) continue;
        TArray<UWidget*> Widgets;BP->WidgetTree->GetAllWidgets(Widgets);
        TSet<FName> Replaced;bool bChanged=false;
        for (auto* Widget:Widgets)
        {
            if (auto* Bar=Cast<UProgressBar>(Widget)) { Apply(Bar);bChanged=true;continue; }
            auto* MaterialProperty=FindFProperty<FObjectPropertyBase>(Widget->GetClass(),TEXT("ProgressBarMaterial"));
            if (!MaterialProperty) continue;
            auto* Parent=Widget->GetParent();if (!Parent) return false;
            const int32 Index=Parent->GetChildIndex(Widget);
            const FName Name=Widget->GetFName();
            const FString Material=GetNameSafe(MaterialProperty->GetObjectPropertyValue_InContainer(Widget));
            Widget->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
            auto* Bar=BP->WidgetTree->ConstructWidget<UUmbraProgressBar>(UUmbraProgressBar::StaticClass(),Name);
            Parent->ReplaceChildAt(Index,Bar);Widget->Slot=nullptr;
            Apply(Bar);Bar->SetPercent(1);
            Bar->SetFillColorAndOpacity(BP->GetName()==TEXT("WBP_PlayerExperienceBar")?Violet:Material.Contains(TEXT("Yellow"))?Gold:Material.Contains(TEXT("Blue"))?FLinearColor(.025f,.22f,.7f,1):Red);
            Bar->SetVisibility(Widget->GetVisibility());
            Replaced.Add(Name);bChanged=true;
        }
        if (!bChanged) continue;
        TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);
        for (auto* Graph:Graphs) for (UEdGraphNode* Node:Graph->Nodes)
        {
            if (auto* Get=Cast<UK2Node_VariableGet>(Node);Get&&Replaced.Contains(Get->GetVarName()))
                for (auto* Pin:Get->Pins) if(Pin->Direction==EGPD_Output) Pin->PinType.PinSubCategoryObject=UUmbraProgressBar::StaticClass();
            if (auto* Call=Cast<UK2Node_CallFunction>(Node);Call&&Call->FunctionReference.GetMemberName()==TEXT("SetProgressValue"))
            {
                auto* Self=Call->FindPin(TEXT("self"));
                bool bTarget=false;
                if(Self) for(auto* Link:Self->LinkedTo)
                    if(auto* Get=Cast<UK2Node_VariableGet>(Link->GetOwningNode())) bTarget|=Replaced.Contains(Get->GetVarName());
                if(bTarget)
                {
                    Call->FunctionReference.SetExternalMember(GET_FUNCTION_NAME_CHECKED(UUmbraProgressBar,SetProgressValue),UUmbraProgressBar::StaticClass());
                    Self->PinType.PinSubCategoryObject=UUmbraProgressBar::StaticClass();
                    Call->ReconstructNode();
                }
            }
        }
        const bool bHead=BP->GetName()==TEXT("WBP_EnemyHealthBar_01");
        auto* T=BP->WidgetTree.Get();
        auto* Health=Cast<UProgressBar>(T->FindWidget(bHead?TEXT("W_ProgressBar_Red"):TEXT("W_ProgressBar_Parent")));
        auto* Physical=Cast<UProgressBar>(T->FindWidget(TEXT("PhysicalResilienceBar")));
        auto* Magic=Cast<UProgressBar>(T->FindWidget(TEXT("MagicalToleranceBar")));
        if(!Health||!Physical||!Magic)return false;
        Health->RemoveFromParent();Physical->RemoveFromParent();Magic->RemoveFromParent();
        Health->SetFillColorAndOpacity(Red);Physical->SetFillColorAndOpacity(Gold);Magic->SetFillColorAndOpacity(Violet);
        auto* Host=bHead?Cast<USizeBox>(T->RootWidget):Cast<USizeBox>(T->FindWidget(TEXT("SizeBox_2")));
        if(!Host)return false;
        Remove(BP,Host->GetContent());
        // Older target layouts placed defense rows outside the health container.
        Remove(BP,T->FindWidget(TEXT("DefenseSideBySide")));
        Remove(BP,T->FindWidget(TEXT("PhysicalStripSize")));
        Remove(BP,T->FindWidget(TEXT("MagicalStripSize")));
        if(bHead)Host->SetWidthOverride(144);
        Host->SetHeightOverride(bHead?12:28);
        const float Edge=bHead?1.f:2.f;
        auto* Frame=T->ConstructWidget<UBorder>(UBorder::StaticClass(),TEXT("EnemyVitalsFrame"));
        // Transparent interior: only the iron outline persists when a bar is empty.
        FSlateRoundedBoxBrush Brush(FLinearColor::Transparent,Edge,FLinearColor(.075f,.08f,.085f,1),Edge);
        Frame->SetBrush(Brush);Frame->SetPadding(FMargin(Edge));
        Frame->SetHorizontalAlignment(HAlign_Fill);Frame->SetVerticalAlignment(VAlign_Fill);
        auto* HostSlot=CastChecked<USizeBoxSlot>(Host->AddChild(Frame));HostSlot->SetPadding(FMargin(0));
        auto* Stack=T->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(),TEXT("EnemyVitalsStack"));
        Frame->AddChild(Stack);
        AddStrip(BP,Stack,Health,TEXT("HealthStripSize"),bHead?6:14.4f);
        AddStrip(BP,Stack,Physical,TEXT("PhysicalStripSize"),bHead?2:4.8f);
        AddStrip(BP,Stack,Magic,TEXT("MagicalStripSize"),bHead?2:4.8f);
        BP->ForEachSourceWidget([BP](UWidget* W){if(!BP->WidgetVariableNameToGuidMap.Contains(W->GetFName()))BP->OnVariableAdded(W->GetFName());});
        FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
        if(!SaveAuthoredWidget(BP))return false;
    }
    return true;
}



// Explicit repair only; the enemy configuration above never calls this function.
namespace
{
bool RestoreOriginalPlayerBar(const TCHAR* BlueprintPath, const TCHAR* MaterialPath)
{
    auto* BP=LoadObject<UWidgetBlueprint>(nullptr,BlueprintPath);
    auto* Original=LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/Asset/fantasy_gui_4/widgets/templates/progressbar/red/W_ProgressBar_Red"));
    auto* OriginalMaterial=LoadObject<UObject>(nullptr,MaterialPath);
    if(!BP||!Original||!Original->GeneratedClass||!OriginalMaterial)return false;
    auto* T=BP->WidgetTree.Get();const FName Name(TEXT("W_ProgressBar_Red"));
    auto* Old=T->FindWidget(Name);if(!Old)return false;
    UClass* Class=Original->GeneratedClass.Get();
    if(Old->IsA(Class))
    {
        // Restoring an already-dynamic bar must still update its authored palette.
        auto* Material=FindFProperty<FObjectPropertyBase>(Class,TEXT("ProgressBarMaterial"));
        if(!Material)return false;
        Material->SetObjectPropertyValue_InContainer(Old,OriginalMaterial);
        return UUmbraSkillEditorLibrary::SaveAuthoredWidget(BP);
    }
    auto* Parent=Old->GetParent();if(!Parent)return false;
    const int32 Index=Parent->GetChildIndex(Old);
    const auto Visibility=Old->GetVisibility();
    Old->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
    auto* Restored=T->ConstructWidget<UUserWidget>(Class,Name);
    Parent->ReplaceChildAt(Index,Restored);Old->Slot=nullptr;Restored->SetVisibility(Visibility);
    auto* Material=FindFProperty<FObjectPropertyBase>(Class,TEXT("ProgressBarMaterial"));
    auto* Padding=FindFProperty<FStructProperty>(Class,TEXT("ProgressBar_Padding"));
    if(!Material||!Padding||Padding->Struct!=TBaseStructure<FMargin>::Get())return false;
    Material->SetObjectPropertyValue_InContainer(Restored,OriginalMaterial);
    const FMargin Zero(0);Padding->CopyCompleteValue(Padding->ContainerPtrToValuePtr<void>(Restored),&Zero);
    auto* Function=Class->FindFunctionByName(TEXT("SetProgressValue"));if(!Function)return false;
    TArray<UEdGraph*> Graphs;BP->GetAllGraphs(Graphs);
    for(auto* Graph:Graphs)for(UEdGraphNode* Node:Graph->Nodes)
    {
        if(auto* Get=Cast<UK2Node_VariableGet>(Node);Get&&Get->GetVarName()==Name)
            for(auto* Pin:Get->Pins)if(Pin->Direction==EGPD_Output)Pin->PinType.PinSubCategoryObject=Class;
        if(auto* Call=Cast<UK2Node_CallFunction>(Node);Call&&Call->FunctionReference.GetMemberName()==TEXT("SetProgressValue"))
        {
            auto* Self=Call->FindPin(TEXT("self"));bool bTarget=false;
            if(Self)for(auto* Link:Self->LinkedTo)
                if(auto* Get=Cast<UK2Node_VariableGet>(Link->GetOwningNode()))bTarget|=Get->GetVarName()==Name;
            if(bTarget)
            {
                Call->FunctionReference.SetExternalMember(TEXT("SetProgressValue"),Function->GetOuterUClass());
                Self->PinType.PinSubCategoryObject=Function->GetOuterUClass();Call->ReconstructNode();
            }
        }
    }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    return UUmbraSkillEditorLibrary::SaveAuthoredWidget(BP);
}

}
bool UUmbraSkillEditorLibrary::RestoreHeroHealthBarStyle()
{
    return RestoreOriginalPlayerBar(TEXT("/Game/UI/HUD/WBP_PlayerHealthBar"),
        TEXT("/Game/Asset/fantasy_gui_4/materials/progressbar/Mat_GUI_ProgressBar_Green"));
}
bool UUmbraSkillEditorLibrary::RestoreHeroResourceBarStyle()
{
    return RestoreOriginalPlayerBar(TEXT("/Game/UI/HUD/WBP_PlayerResourceBar"),
        TEXT("/Game/Asset/fantasy_gui_4/materials/progressbar/Mat_GUI_ProgressBar_Blue"));
}
bool UUmbraSkillEditorLibrary::RestoreHeroExperienceBarStyle()
{
    return RestoreOriginalPlayerBar(TEXT("/Game/UI/HUD/WBP_PlayerExperienceBar"),
        TEXT("/Game/UI/HUD/Materials/MI_ExperienceBar_Preview"));
}
