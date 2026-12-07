#include "UI/UmbraTradeMenu.h"
#include "UI/UmbraPortrait.h"
#include "Audio/UmbraAudioFunctionLibrary.h"
#include "UI/Inventory/UmbraInventoryMenu.h"
#include "UI/Inventory/UmbraInventorySlot.h"
#include "UI/Items/UmbraItemTooltip.h"
#include "Interaction/UmbraServiceActor.h"
#include "UmbraPlayerController.h"
#include "Player/UmbraPlayerState.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/UniformGridPanel.h"
#include "Components/Image.h"

void UUmbraTradeMenu::NativeConstruct()
{
    Super::NativeConstruct();
    if (!bCachedPlayerPortraitBrush) if (auto* Image=Cast<UImage>(GetWidgetFromName(TEXT("PlayerPortrait"))))
    { AuthoredPlayerPortraitBrush=Image->GetBrush(); bCachedPlayerPortraitBrush=true; }
    SetStatus(LastResult);
    if (auto* B = Cast<UButton>(GetWidgetFromName(TEXT("BarterButton")))) B->OnClicked.AddUniqueDynamic(this, &ThisClass::BalanceOffers);
    if (auto* B = Cast<UButton>(GetWidgetFromName(TEXT("ConfirmTradeButton")))) B->OnClicked.AddUniqueDynamic(this, &ThisClass::ConfirmTrade);
}
void UUmbraTradeMenu::NativeDestruct()
{
    SessionId.Invalidate(); bPending = true; bAwaitingTradeResult = false;
    if (BoundPlayerInventory) BoundPlayerInventory->OnInventoryChanged.RemoveAll(this);
    for (const TCHAR* Name : {TEXT("BarterButton"), TEXT("ConfirmTradeButton")})
        if (auto* B = Cast<UButton>(GetWidgetFromName(Name))) B->OnClicked.RemoveAll(this);
    if (Tooltip) { Tooltip->HideTooltip(); Tooltip->RemoveFromParent(); Tooltip = nullptr; }
    PlayerOffer.Reset(); MerchantOffer.Reset();
    Super::NativeDestruct();
}
void UUmbraTradeMenu::InitializeMerchant(AUmbraServiceActor* Merchant)
{
    if (BoundPlayerInventory) BoundPlayerInventory->OnInventoryChanged.RemoveAll(this);
    if (Tooltip) Tooltip->HideTooltip();
    PlayerOffer.Reset(); MerchantOffer.Reset();
    bAwaitingTradeResult=false;
    Service = Merchant; SessionId = FGuid::NewGuid(); bPending = true;
    auto* PS = GetOwningPlayerState<AUmbraPlayerState>();
    if (auto* Image=Cast<UImage>(GetWidgetFromName(TEXT("PlayerPortrait"))))
    {
        if (PS && PS->CharacterPortrait) UUmbraPortrait::ApplyTexture(Image,PS->CharacterPortrait,PS);
        else if (bCachedPlayerPortraitBrush) Image->SetBrush(AuthoredPlayerPortraitBrush);
    }
    if (auto* Name=Cast<UTextBlock>(GetWidgetFromName(TEXT("PlayerName"))))
        if (PS && !PS->CharacterDisplayName.IsEmpty()) Name->SetText(PS->CharacterDisplayName);
    if (auto* Heading=Cast<UTextBlock>(GetWidgetFromName(TEXT("DialoguePanelHeading"))))
        if (Merchant) Heading->SetText(Merchant->DisplayName);
    BoundPlayerInventory = PS ? PS->GetInventoryComponent() : nullptr;
    if (BoundPlayerInventory) BoundPlayerInventory->OnInventoryChanged.AddUniqueDynamic(this, &ThisClass::PlayerChanged);
    if (auto* PC = Cast<AUmbraPlayerController>(GetOwningPlayer())) PC->RequestMerchantStock(Service, SessionId);
}
bool UUmbraTradeMenu::CanInteract() const
{
    const auto* PC = Cast<AUmbraPlayerController>(GetOwningPlayer());
    return !bPending && IsInViewport() && PC && PC->GetServiceScreen() == this && Service
        && Service->IsInInteractionRange(PC->GetPawn()) && PlayerStock.bReady && MerchantStock.bReady;
}
void UUmbraTradeMenu::ReceiveStock(FGuid Session, EUmbraTradeResult Result, const FUmbraInventorySnapshot& Player, const FUmbraInventorySnapshot& Merchant)
{
    if (Session != SessionId || !SessionId.IsValid()) return;
    const bool bTradeResponse = bAwaitingTradeResult;
    bAwaitingTradeResult = false;
    bPending = false; PlayerStock = Player; MerchantStock = Merchant;
    PlayerOffer.Reset(); MerchantOffer.Reset(); Refresh(); SetStatus(Result);
    // Only a submitted trade result produces audio; opening/refreshing stock is silent.
    if (bTradeResponse) UUmbraAudioFunctionLibrary::PlayUI(GetOwningPlayer(), Result == EUmbraTradeResult::Success ? EUmbraAudioEvent::PickupSuccess : EUmbraAudioEvent::OperationFailed, {});
}
void UUmbraTradeMenu::PlayerChanged(const FUmbraInventorySnapshot& Snapshot)
{
    if (bPending || bRefreshingTrade || Snapshot.Revision == PlayerStock.Revision) return;
    PlayerStock = Snapshot; PlayerOffer.Reset(); MerchantOffer.Reset(); Refresh(); SetStatus(EUmbraTradeResult::Stale);
}
void UUmbraTradeMenu::SetStatus(EUmbraTradeResult Result)
{
    LastResult = Result;
    if (auto* T = Cast<UTextBlock>(GetWidgetFromName(TEXT("TradeStatus"))))
    { T->SetText(FText::GetEmpty()); T->SetVisibility(ESlateVisibility::Collapsed); }
}
int64 UUmbraTradeMenu::GetOfferValue(bool bMerchant) const
{
    int64 Total = 0; UUmbraTradeRules::Value(bMerchant ? MerchantStock : PlayerStock, bMerchant ? MerchantOffer : PlayerOffer, Total); return Total;
}
bool UUmbraTradeMenu::SetOffer(bool bMerchant, FGuid Id, int32 Quantity)
{
    if (!CanInteract() || Quantity < 0) return false;
    const auto& Stock = bMerchant ? MerchantStock : PlayerStock;
    auto& Lines = bMerchant ? MerchantOffer : PlayerOffer;
    const auto* Entry = Stock.Items.FindByPredicate([&](const auto& E){return E.InstanceId == Id;});
    if (!Entry || Quantity > Entry->GetInstance().Quantity) return false;
    auto* Existing = Lines.FindByPredicate([&](const auto& L){return L.InstanceId == Id;});
    if (!Quantity) Lines.RemoveAll([&](const auto& L){return L.InstanceId == Id;});
    else if (Existing) Existing->Quantity = Quantity;
    else
    {
        if (Lines.Num() >= 18) { SetStatus(EUmbraTradeResult::Full); return false; }
        FUmbraTradeLine Line; Line.InstanceId = Id; Line.Quantity = Quantity; Lines.Add(Line);
    }
    Refresh(); SetStatus(GetOfferValue(false) == GetOfferValue(true) && GetOfferValue(false) > 0 ? EUmbraTradeResult::Ready : EUmbraTradeResult::Unbalanced);
    return true;
}
void UUmbraTradeMenu::BalanceOffers()
{
    if (!CanInteract()) return;
    const auto Result = UUmbraTradeRules::Balance(PlayerStock, MerchantStock, PlayerOffer, MerchantOffer);
    Refresh();
    if (Result != EUmbraTradeResult::Success) SetStatus(Result);
    else SetStatus(GetOfferValue(false) > 0 ? EUmbraTradeResult::Ready : EUmbraTradeResult::InvalidOffer);
    UUmbraAudioFunctionLibrary::PlayUI(GetOwningPlayer(), LastResult == EUmbraTradeResult::Ready ? EUmbraAudioEvent::GoldPickup : EUmbraAudioEvent::OperationFailed, {});
}
void UUmbraTradeMenu::ConfirmTrade()
{
    if (!CanInteract()) return;
    if (GetOfferValue(false) <= 0 || GetOfferValue(false) != GetOfferValue(true))
    { SetStatus(EUmbraTradeResult::Unbalanced); UUmbraAudioFunctionLibrary::PlayUI(GetOwningPlayer(), EUmbraAudioEvent::OperationFailed, {}); return; }
    bPending = true; bAwaitingTradeResult = true; SetStatus(EUmbraTradeResult::Pending); Refresh();
    if (auto* PC = Cast<AUmbraPlayerController>(GetOwningPlayer())) PC->SubmitMerchantTrade(Service, SessionId, PlayerStock.Revision, MerchantStock.Revision, PlayerOffer, MerchantOffer);
}
void UUmbraTradeMenu::Refresh()
{
    if (bRefreshingTrade) return;
    TGuardValue<bool> Guard(bRefreshingTrade, true);
    if (Tooltip) Tooltip->HideTooltip();
    for (int32 Side = 0; Side < 2; ++Side)
    {
        const auto& Stock = Side ? MerchantStock : PlayerStock;
        const auto& Lines = Side ? MerchantOffer : PlayerOffer;
        auto Available = Stock;
        for (const auto& Line : Lines)
            for (auto& E : Available.Items) if (E.InstanceId == Line.InstanceId) { auto Item = E.GetInstance(); Item.Quantity -= Line.Quantity; E.SetInstance(Item); }
        Available.Items.RemoveAll([](const auto& E){return E.GetInstance().Quantity <= 0;});
        auto* Bag = Cast<UUmbraInventoryMenu>(GetWidgetFromName(Side ? TEXT("MerchantInventory") : TEXT("PlayerInventory")));
        if (Bag)
        {
            Bag->SetExternalSnapshot(Available);
            for (int32 I = 0; I < Bag->GetGeneratedSlotCount(); ++I)
            {
                auto* Cell = Bag->GetInventorySlot(I); Cell->TradeMenu = this; Cell->bTradeMerchant = Side != 0; Cell->bTradeOffer = false;
                Cell->OnTooltipHoverChanged.RemoveAll(this); Cell->OnTooltipHoverChanged.AddUObject(this, &ThisClass::HandleHover);
            }
        }
        if (auto* Grid = Cast<UUniformGridPanel>(GetWidgetFromName(Side ? TEXT("MerchantOfferGrid") : TEXT("PlayerOfferGrid"))))
            for (int32 I = 0; I < Grid->GetChildrenCount(); ++I)
                if (auto* Cell = Cast<UUmbraInventorySlot>(Grid->GetChildAt(I)))
                {
                    Cell->TradeMenu = this; Cell->bTradeMerchant = Side != 0; Cell->bTradeOffer = true;
                    Cell->ClearItem(); Cell->SetVisibility(ESlateVisibility::Visible);
                    if (Lines.IsValidIndex(I))
                        if (const auto* Entry = Stock.Items.FindByPredicate([&](const auto& E){return E.InstanceId == Lines[I].InstanceId;}))
                        { auto Item = Entry->GetInstance(); Item.Quantity = Lines[I].Quantity; Cell->SetItemInstance(Item); }
                    Cell->OnTooltipHoverChanged.RemoveAll(this); Cell->OnTooltipHoverChanged.AddUObject(this, &ThisClass::HandleHover);
                }
        if (auto* T = Cast<UTextBlock>(GetWidgetFromName(Side ? TEXT("MerchantOfferValue") : TEXT("PlayerOfferValue")))) T->SetText(FText::AsNumber(GetOfferValue(Side != 0)));
    }
    if (auto* B = Cast<UButton>(GetWidgetFromName(TEXT("ConfirmTradeButton")))) B->SetIsEnabled(CanInteract() && GetOfferValue(false) > 0 && GetOfferValue(false) == GetOfferValue(true));
    if (auto* B = Cast<UButton>(GetWidgetFromName(TEXT("BarterButton")))) B->SetIsEnabled(CanInteract());
}
void UUmbraTradeMenu::ToggleCell(UUmbraInventorySlot* Cell)
{
    if (!Cell || Cell->TradeMenu.Get() != this || !Cell->HasItem()) return;
    const auto Id = Cell->GetItemDisplay().InstanceId;
    const auto& Stock = Cell->bTradeMerchant ? MerchantStock : PlayerStock;
    const auto* Entry = Stock.Items.FindByPredicate([&](const auto& E){return E.InstanceId == Id;});
    if (Entry) SetOffer(Cell->bTradeMerchant, Id, Cell->bTradeOffer ? 0 : Entry->GetInstance().Quantity);
}
bool UUmbraTradeMenu::MoveCell(UUmbraInventorySlot* Source, UUmbraInventorySlot* Target)
{
    if (!CanInteract() || !Source || !Target || Source->TradeMenu.Get() != this || Target->TradeMenu.Get() != this
        || Source->bTradeMerchant != Target->bTradeMerchant || Source->bTradeOffer == Target->bTradeOffer || !Source->HasItem()) return false;
    ToggleCell(Source); return true;
}
void UUmbraTradeMenu::HandleHover(UUmbraInventorySlot* Cell, bool bHovered)
{
    if (bRefreshingTrade) return;
    if (Tooltip) Tooltip->HideTooltip();
    if (!bHovered || !CanInteract() || !Cell || !Cell->HasItem() || !ItemTooltipClass) return;
    auto Snapshot = Cell->bTradeMerchant ? MerchantStock : PlayerStock;
    const auto Display = Cell->GetItemDisplay();
    auto* Entry = Snapshot.Items.FindByPredicate([&](const auto& E){return E.InstanceId == Display.InstanceId;});
    auto* PS = GetOwningPlayerState<AUmbraPlayerState>();
    if (!Entry || !PS) return;
    auto Item = Entry->GetInstance(); Item.Quantity = Display.Quantity; Entry->SetInstance(Item);
    const auto Data = UUmbraItemTooltipDataBuilder::FromInventory(Snapshot, Entry->SlotIndex, Entry->InstanceId, Entry->Definition, PS->GetEquipmentComponent(), false, EUmbraEquipmentSlot::Head);
    if (!Data.bValid) return;
    if (!Tooltip) Tooltip = CreateWidget<UUmbraItemTooltip>(this, ItemTooltipClass);
    if (Tooltip) { Tooltip->SetTooltipData(Data); Tooltip->PresentBeside(Cell); }
}
UUmbraTradeDragOperation* UUmbraTradeDragOperation::Begin(UUmbraInventorySlot* Cell)
{
    if (!Cell || !Cell->TradeMenu.IsValid() || !Cell->TradeMenu->CanInteract() || !Cell->HasItem()) return nullptr;
    auto* Drag = NewObject<UUmbraTradeDragOperation>(); Drag->Source = Cell; Drag->Identity = Cell->GetItemDisplay().InstanceId;
    auto* Icon = NewObject<UImage>(Drag); auto Brush = Cell->GetItemDisplay().Icon; Brush.ImageSize = FVector2D(56); Icon->SetBrush(Brush);
    Drag->DefaultDragVisual = Icon; Drag->Pivot = EDragPivot::CenterCenter; return Drag;
}
bool UUmbraTradeDragOperation::Drop(UUmbraInventorySlot* Target)
{
    if (bConsumed) return false;
    bConsumed = true;
    auto* Cell = Source.Get();
    return Cell && Cell->GetItemDisplay().InstanceId == Identity && Cell->TradeMenu.IsValid() && Cell->TradeMenu->MoveCell(Cell, Target);
}
