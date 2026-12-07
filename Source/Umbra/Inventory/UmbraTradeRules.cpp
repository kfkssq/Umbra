#include "Inventory/UmbraTradeRules.h"
#include "GameFramework/Actor.h"

bool UUmbraTradeRules::IsGold(const FUmbraItemInstance& Item)
{ return Item.Definition && Item.Definition->DefinitionId == TEXT("Currency.Gold"); }

bool UUmbraTradeRules::Value(const FUmbraInventorySnapshot& Stock, const TArray<FUmbraTradeLine>& Lines, int64& Total)
{
    Total = 0;
    if (!Stock.bReady || Lines.Num() > 18) return false;
    TSet<FGuid> Seen;
    for (const auto& Line : Lines)
    {
        const auto* Entry = Stock.Items.FindByPredicate([&](const auto& E){ return E.InstanceId == Line.InstanceId; });
        if (!Entry || Seen.Contains(Line.InstanceId) || Line.Quantity <= 0) return false;
        const auto Item = Entry->GetInstance();
        if (!Item.IsValid() || Line.Quantity > Item.Quantity) return false;
        Seen.Add(Line.InstanceId);
        const int64 Unit = IsGold(Item) ? 1 : Item.GetGoldValue();
        if (Unit <= 0 || Unit > (MAX_int64 - Total) / Line.Quantity) return false;
        Total += Unit * Line.Quantity;
    }
    return true;
}

EUmbraTradeResult UUmbraTradeRules::Balance(const FUmbraInventorySnapshot& Player, const FUmbraInventorySnapshot& Merchant,
    TArray<FUmbraTradeLine>& PlayerOffer, TArray<FUmbraTradeLine>& MerchantOffer)
{
    auto Left = PlayerOffer; auto Right = MerchantOffer;
    const auto RemoveGold = [](const FUmbraInventorySnapshot& Stock, TArray<FUmbraTradeLine>& Lines)
    {
        Lines.RemoveAll([&](const auto& L){ const auto* E = Stock.Items.FindByPredicate([&](const auto& I){return I.InstanceId == L.InstanceId;}); return E && IsGold(E->GetInstance()); });
    };
    RemoveGold(Player, Left); RemoveGold(Merchant, Right);
    int64 A, B;
    if (!Value(Player, Left, A) || !Value(Merchant, Right, B)) return EUmbraTradeResult::InvalidOffer;
    auto& Pay = A < B ? Left : Right;
    const auto& Stock = A < B ? Player : Merchant;
    int64 Need = A < B ? B - A : A - B;
    for (const auto& Entry : Stock.Items)
        if (Need > 0 && IsGold(Entry.GetInstance()))
        {
            FUmbraTradeLine Line; Line.InstanceId = Entry.InstanceId; Line.Quantity = int32(FMath::Min<int64>(Need, Entry.GetInstance().Quantity));
            Pay.Add(Line); Need -= Line.Quantity;
        }
    if (Need > 0) return EUmbraTradeResult::InsufficientGold;
    if (Pay.Num() > 18) return EUmbraTradeResult::Full;
    PlayerOffer = MoveTemp(Left); MerchantOffer = MoveTemp(Right);
    return EUmbraTradeResult::Success;
}

EUmbraTradeResult UUmbraTradeRules::Commit(UUmbraInventoryComponent* Player, UUmbraInventoryComponent* Merchant,
    int32 PlayerRevision, int32 MerchantRevision, const TArray<FUmbraTradeLine>& PlayerOffer, const TArray<FUmbraTradeLine>& MerchantOffer)
{
    if (!Player || !Merchant || Player == Merchant || Player->CheckMutation() != EUmbraInventoryResult::Success
        || Merchant->CheckMutation() != EUmbraInventoryResult::Success) return EUmbraTradeResult::InvalidContext;
    if (Player->Snapshot.Revision != PlayerRevision || Merchant->Snapshot.Revision != MerchantRevision) return EUmbraTradeResult::Stale;
    int64 A, B;
    if (!Value(Player->Snapshot, PlayerOffer, A) || !Value(Merchant->Snapshot, MerchantOffer, B) || A <= 0 || B <= 0) return EUmbraTradeResult::InvalidOffer;
    if (A != B) return EUmbraTradeResult::Unbalanced;
    auto Left = Player->Snapshot; auto Right = Merchant->Snapshot;
    TArray<FUmbraItemInstance> ToMerchant, ToPlayer;
    const auto Extract = [](FUmbraInventorySnapshot& Stock, const TArray<FUmbraTradeLine>& Lines, TArray<FUmbraItemInstance>& Out)
    {
        for (const auto& Line : Lines)
        {
            const int32 I = Stock.Items.IndexOfByPredicate([&](const auto& E){return E.InstanceId == Line.InstanceId;});
            auto Item = Stock.Items[I].GetInstance();
            if (Item.Quantity == Line.Quantity) Stock.Items.RemoveAt(I);
            else
            {
                auto Remaining = Item; Remaining.Quantity -= Line.Quantity; Stock.Items[I].SetInstance(Remaining);
                Item.InstanceId = FGuid::NewGuid(); Item.Quantity = Line.Quantity;
            }
            Out.Add(Item);
        }
    };
    Extract(Left, PlayerOffer, ToMerchant); Extract(Right, MerchantOffer, ToPlayer);
    TSet<FGuid> LeftAbsorbed, RightAbsorbed;
    const auto Insert = [](FUmbraInventorySnapshot& Stock, const TArray<FUmbraItemInstance>& Items, TSet<FGuid>& Absorbed)
    {
        for (const auto& Item : Items)
        {
            if (Stock.Items.ContainsByPredicate([&](const auto& E){return E.InstanceId == Item.InstanceId;})) return false;
            auto* Stack = Stock.Items.FindByPredicate([&](const auto& E){return E.GetInstance().CanStackWith(Item);});
            if (Stack)
            {
                auto Combined = Stack->GetInstance();
                if (int64(Combined.Quantity) + Item.Quantity > MAX_int32) return false;
                Combined.Quantity += Item.Quantity; Stack->SetInstance(Combined); Absorbed.Add(Item.InstanceId);
            }
            else
            {
                if (Stock.Items.Num() >= Stock.Capacity) return false;
                int32 Free = 0; while (Stock.Items.ContainsByPredicate([&](const auto& E){return E.SlotIndex == Free;})) ++Free;
                auto& Entry = Stock.Items.AddDefaulted_GetRef(); Entry.SlotIndex = Free; Entry.SetInstance(Item);
            }
        }
        return true;
    };
    if (!Insert(Left, ToPlayer, LeftAbsorbed) || !Insert(Right, ToMerchant, RightAbsorbed)) return EUmbraTradeResult::Full;
    // Both staged snapshots must fit before either inventory changes. Block reentrant mutations across both notifications.
    Player->Snapshot = MoveTemp(Left); Merchant->Snapshot = MoveTemp(Right);
    for (auto* Stock : {Player, Merchant})
        for (const auto& E : Stock->Snapshot.Items) Stock->KnownInstances.Add(E.InstanceId, E.GetInstance());
    Player->AbsorbedInstances.Append(LeftAbsorbed); Merchant->AbsorbedInstances.Append(RightAbsorbed);
    TGuardValue<bool> PlayerLock(Player->bPublishing, true), MerchantLock(Merchant->bPublishing, true);
    Player->Publish(); Merchant->Publish();
    return EUmbraTradeResult::Success;
}

FText UUmbraTradeRules::Message(EUmbraTradeResult Result)
{
    switch (Result) {
    case EUmbraTradeResult::Ready: return FText::FromString(TEXT("双方价值已平衡，可以确认交易"));
    case EUmbraTradeResult::Success: return FText::FromString(TEXT("交易完成"));
    case EUmbraTradeResult::Pending: return FText::FromString(TEXT("正在确认交易…"));
    case EUmbraTradeResult::Unbalanced: return FText::FromString(TEXT("双方价值不等，请点击天平补齐金币"));
    case EUmbraTradeResult::InsufficientGold: return FText::FromString(TEXT("付款方金币不足，无法平衡报价"));
    case EUmbraTradeResult::Full: return FText::FromString(TEXT("背包或议价区空间不足"));
    case EUmbraTradeResult::Stale: return FText::FromString(TEXT("库存已变化，请重新报价"));
    case EUmbraTradeResult::InvalidContext: return FText::FromString(TEXT("无法交易，请靠近行商重新打开商店"));
    default: return FText::FromString(TEXT("请将双方物品拖入议价区"));
    }
}
