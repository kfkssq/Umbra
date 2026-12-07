#if WITH_DEV_AUTOMATION_TESTS && !UE_BUILD_TEST
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
#include "Inventory/UmbraTradeRules.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraTradeSettlementTest, "Umbra.Trade.AtomicBarter", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraTradeSettlementTest::RunTest(const FString&)
{
    auto* World = UWorld::CreateWorld(EWorldType::Game, false);
    auto* Owner = World->SpawnActor<AActor>(); auto* Seller = World->SpawnActor<AActor>();
    auto* Player = NewObject<UUmbraInventoryComponent>(Owner); Player->InitialCapacity = 2; Player->RegisterComponent();
    auto* Merchant = NewObject<UUmbraInventoryComponent>(Seller); Merchant->InitialCapacity = 3; Merchant->RegisterComponent();
    auto* Gold = NewObject<UUmbraItemDefinition>(Owner); Gold->DefinitionId = TEXT("Currency.Gold"); Gold->ItemCategory = EUmbraItemCategory::Currency; Gold->bEquippingEnabled = false;
    auto* Weapon = NewObject<UUmbraItemDefinition>(Owner); Weapon->ItemCategory = EUmbraItemCategory::Weapon; Weapon->ItemLevel = 5;
    const auto Grant = [&](UUmbraInventoryComponent* Bag, UUmbraItemDefinition* Def, int32 Quantity)
    {
        FUmbraItemInstance I; FUmbraItemInstance::Create(Bag->GetOwner(), Def, FGuid::NewGuid(), I); I.Quantity = Quantity;
        TestTrue(TEXT("Fixture grant"), Bag->AddInstance(I) == EUmbraInventoryResult::Success); return I;
    };
    const auto Coins = Grant(Player, Gold, 1000); Grant(Merchant, Gold, 2000); const auto Sword = Grant(Merchant, Weapon, 1);
    TArray<FUmbraTradeLine> Left, Right; FUmbraTradeLine L; L.InstanceId = Sword.InstanceId; Right.Add(L);
    TestTrue(TEXT("Buyer balance"), UUmbraTradeRules::Balance(Player->GetSnapshot(), Merchant->GetSnapshot(), Left, Right) == EUmbraTradeResult::Success);
    TestEqual(TEXT("Exact gold difference"), int64(Left[0].Quantity), Sword.GetGoldValue());
    const auto BeforePlayer = Player->GetSnapshot(); const auto BeforeMerchant = Merchant->GetSnapshot();
    TestTrue(TEXT("Buy succeeds"), UUmbraTradeRules::Commit(Player, Merchant, BeforePlayer.Revision, BeforeMerchant.Revision, Left, Right) == EUmbraTradeResult::Success);
    TestTrue(TEXT("Original sword identity preserved"), Player->GetSnapshot().Items.ContainsByPredicate([&](const auto& E){return E.InstanceId == Sword.InstanceId;}));
    int64 GoldTotal = 0; for (auto* Bag : {Player, Merchant}) for (const auto& E : Bag->GetSnapshot().Items) if (UUmbraTradeRules::IsGold(E.GetInstance())) GoldTotal += E.GetInstance().Quantity;
    TestEqual(TEXT("Gold conserved"), GoldTotal, int64(3000));
    TestTrue(TEXT("Replay rejected"), UUmbraTradeRules::Commit(Player, Merchant, BeforePlayer.Revision, BeforeMerchant.Revision, Left, Right) == EUmbraTradeResult::Stale);
    Left = Right; Right.Reset();
    TestTrue(TEXT("Seller balance"), UUmbraTradeRules::Balance(Player->GetSnapshot(), Merchant->GetSnapshot(), Left, Right) == EUmbraTradeResult::Success);
    TestTrue(TEXT("Sell back succeeds"), UUmbraTradeRules::Commit(Player, Merchant, Player->GetSnapshot().Revision, Merchant->GetSnapshot().Revision, Left, Right) == EUmbraTradeResult::Success);
    Grant(Player, Weapon, 1); // Capacity full: gold remains after buying, so incoming sword cannot fit.
    Left.Reset(); Right.Reset(); Right.Add(L);
    UUmbraTradeRules::Balance(Player->GetSnapshot(), Merchant->GetSnapshot(), Left, Right);
    const auto FullPlayer = Player->GetSnapshot(); const auto FullMerchant = Merchant->GetSnapshot();
    TestTrue(TEXT("Full destination rejects entire exchange"), UUmbraTradeRules::Commit(Player, Merchant, FullPlayer.Revision, FullMerchant.Revision, Left, Right) == EUmbraTradeResult::Full);
    TestEqual(TEXT("Failure leaves player revision"), Player->GetSnapshot().Revision, FullPlayer.Revision);
    TestEqual(TEXT("Failure leaves merchant revision"), Merchant->GetSnapshot().Revision, FullMerchant.Revision);
    Left[0].Quantity -= 1;
    TestTrue(TEXT("Underpayment rejected"), UUmbraTradeRules::Commit(Player, Merchant, FullPlayer.Revision, FullMerchant.Revision, Left, Right) == EUmbraTradeResult::Unbalanced);
    Left[0].Quantity = -1;
    TestTrue(TEXT("Negative quantity rejected"), UUmbraTradeRules::Commit(Player, Merchant, FullPlayer.Revision, FullMerchant.Revision, Left, Right) == EUmbraTradeResult::InvalidOffer);
    Left.Reset(); Right.Add(L); int64 Total = 0;
    TestFalse(TEXT("Duplicate line rejected"), UUmbraTradeRules::Value(FullMerchant, Right, Total));
    auto Poor = FullPlayer; for (auto& E : Poor.Items) if (UUmbraTradeRules::IsGold(E.GetInstance())) E.Instance.Quantity = 1;
    Right.SetNum(1);
    TestTrue(TEXT("Insufficient gold rejected"), UUmbraTradeRules::Balance(Poor, FullMerchant, Left, Right) == EUmbraTradeResult::InsufficientGold);
    TestTrue(TEXT("Failed balance leaves offer unchanged"), Left.IsEmpty());
    World->DestroyWorld(false); return true;
}
#endif
