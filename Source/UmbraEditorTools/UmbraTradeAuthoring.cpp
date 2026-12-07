#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Components/CanvasPanel.h"
#include "Components/TextBlock.h"
#include "Components/Button.h"
#include "UI/UmbraTradeMenu.h"
#include "UI/Items/UmbraItemTooltip.h"
#include "UI/Inventory/UmbraInventorySlot.h"
#include "Engine/World.h"

namespace UmbraServiceUI { bool Save(UWidgetBlueprint*); UCanvasPanelSlot* Place(UCanvasPanel*,UWidget*,float,float,float,float); }
bool UUmbraSkillEditorLibrary::DragTradeItem(UUmbraInventorySlot* Source, UUmbraInventorySlot* Target)
{
    if (!Source || !Target || !Source->GetWorld() || Source->GetWorld()->WorldType != EWorldType::PIE) return false;
    auto* Drag = UUmbraTradeDragOperation::Begin(Source);
    return Drag && Drag->Drop(Target);
}
bool UUmbraSkillEditorLibrary::ConfigureTradeUI()
{
    auto* BP = LoadObject<UWidgetBlueprint>(nullptr,TEXT("/Game/UI/Shop/WBP_Shop"));
    if (!BP) return false;
    BP->GetPackage()->FullyLoad(); ResetLoaders(BP->GetPackage()); BP->ParentClass = UUmbraTradeMenu::StaticClass();
    auto* T = BP->WidgetTree.Get();
    auto* Status = Cast<UTextBlock>(T->FindWidget(TEXT("TradeStatus")));
    if (!Status)
    {
        Status = T->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(),TEXT("TradeStatus"));
        auto Font = CastChecked<UTextBlock>(T->FindWidget(TEXT("DialoguePanelHeading")))->GetFont(); Font.Size = 22; Status->SetFont(Font);
        Status->SetAutoWrapText(true); Status->SetJustification(ETextJustify::Center);
        Status->SetColorAndOpacity(FSlateColor(FLinearColor(.86f,.78f,.60f)));
        Status->SetVisibility(ESlateVisibility::HitTestInvisible);
        UmbraServiceUI::Place(CastChecked<UCanvasPanel>(T->FindWidget(TEXT("ReferenceALayout"))),Status,270,120,620,60);
    }
    Status->SetText(FText::GetEmpty());
    Status->SetVisibility(ESlateVisibility::Collapsed);
    CastChecked<UButton>(T->FindWidget(TEXT("BarterButton")))->SetToolTipText(FText::FromString(TEXT("向价值较低的一方添加金币，使双方报价相等")));
    for (const TCHAR* Name : {TEXT("PlayerOfferValue"), TEXT("MerchantOfferValue")})
        T->FindWidget(Name)->SetToolTipText(FText::FromString(TEXT("本方报价总价值（物品与金币）")));
    if (!UmbraServiceUI::Save(BP)) return false;
    auto* Defaults = CastChecked<UUmbraTradeMenu>(BP->GeneratedClass->GetDefaultObject());
    Defaults->ItemTooltipClass = LoadClass<UUmbraItemTooltip>(nullptr,TEXT("/Game/UI/Tooltip/WBP_ItemTooltip.WBP_ItemTooltip_C"));
    return Defaults->ItemTooltipClass && UmbraServiceUI::Save(BP);
}
