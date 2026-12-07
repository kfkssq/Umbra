#include "Items/UmbraUpgradeRules.h"

UUmbraUpgradeRules::UUmbraUpgradeRules()
{
    for (int32 Row : {10100,10101,10102,10103,10104,10105,10106,10107,10140})
        Materials.Add(TSoftObjectPtr<UUmbraItemDefinition>(FSoftObjectPath(FString::Printf(
            TEXT("/Game/Items/NativeAccessoriesV1/Items/DA_Item_EquipParamGoods_%d.DA_Item_EquipParamGoods_%d"),Row,Row))));
}
float UUmbraUpgradeRules::Multiplier(int32 Level) const
{
    return FMath::IsFinite(IncreasePerLevel) && IncreasePerLevel >= 0.f
        ? 1.f + IncreasePerLevel * FMath::Clamp(Level,0,MaximumLevel) : 1.f;
}
bool UUmbraUpgradeRules::Eligible(const FUmbraItemInstance& Item)
{
    return Item.IsValid() && Item.Definition->bEquippingEnabled && !Item.Definition->GetAllowedEquipmentSlots().IsEmpty()
        && Item.Definition->ItemCategory != EUmbraItemCategory::Currency && Item.Definition->ItemCategory != EUmbraItemCategory::Material;
}
bool UUmbraUpgradeRules::Scales(EUmbraEquipmentAffixStat Stat)
{
    // These bounded reductions need a separate design; preserve their rolled values for this release.
    return Stat != EUmbraEquipmentAffixStat::CooldownReduction && Stat != EUmbraEquipmentAffixStat::ResourceCostReduction;
}
float UUmbraUpgradeRules::ScaleDamage(const FUmbraDamageBonus& Bonus, float Value, float Factor)
{
    // X stores a factor, so only its increment above the identity grows.
    return Bonus.Bucket == EUmbraDamageBucket::Multiplicative ? 1.f + (Value-1.f)*Factor : Value*Factor;
}
float UUmbraUpgradeRules::ScaleRoll(const FUmbraAffixIdentity& Affix, float Value, float Factor)
{
    if (Affix.Kind == EUmbraAffixKind::Damage) return ScaleDamage(Affix.DamageBonus,Value,Factor);
    return Affix.Kind == EUmbraAffixKind::Attribute && !Scales(Affix.Attribute) ? Value : Value*Factor;
}
FUmbraUpgradeQuote UUmbraUpgradeRules::Quote(const FUmbraInventorySnapshot& Inventory, FGuid Id)
{
    FUmbraUpgradeQuote Q; Q.InstanceId=Id; Q.Revision=Inventory.Revision;
    const auto* Entry=Inventory.Items.FindByPredicate([&](const auto& E){return E.InstanceId==Id;});
    if(!Inventory.bReady || !Entry || !Eligible(Entry->GetInstance()))return Q;
    const auto Item=Entry->GetInstance(); Q.TargetLevel=Item.UpgradeLevel+1;
    if(Item.UpgradeLevel>=MaximumLevel){Q.Result=EUmbraUpgradeResult::MaximumLevel;return Q;}
    const auto* Rules=GetDefault<UUmbraUpgradeRules>();
    const int32 Grade=Q.TargetLevel==MaximumLevel?8:(Q.TargetLevel-1)/3;
    Q.Result=EUmbraUpgradeResult::InvalidConfiguration;
    if(!FMath::IsFinite(Rules->IncreasePerLevel)||Rules->IncreasePerLevel<=0 || !Rules->Materials.IsValidIndex(Grade)
        || Rules->StoneQuantities.Num()!=3 || Rules->GoldPerTargetLevel<=0)return Q;
    Q.Material=Rules->Materials[Grade].LoadSynchronous();
    if(!Q.Material || Q.Material->ItemCategory!=EUmbraItemCategory::Material || !Q.Material->bStackableMaterial)return Q;
    Q.MaterialRequired=Grade==8?Rules->FinalStoneQuantity:Rules->StoneQuantities[(Q.TargetLevel-1)%3];
    const int64 Gold=int64(Rules->GoldPerTargetLevel)*Q.TargetLevel*((FMath::Clamp(Item.GetItemLevel(),1,30)-1)/10+1);
    if(Q.MaterialRequired<=0 || Gold<=0 || Gold>MAX_int32)return Q;
    Q.GoldRequired=int32(Gold);
    for(const auto& E:Inventory.Items)
    {
        const auto I=E.GetInstance(); if(!I.IsValid())continue;
        if(I.Definition==Q.Material)Q.MaterialOwned+=I.Quantity;
        if(I.Definition->DefinitionId==TEXT("Currency.Gold"))Q.GoldOwned+=I.Quantity;
    }
    Q.Result=Q.MaterialOwned>=Q.MaterialRequired && Q.GoldOwned>=Q.GoldRequired?EUmbraUpgradeResult::Ready:EUmbraUpgradeResult::InsufficientMaterials;
    return Q;
}
EUmbraUpgradeResult UUmbraUpgradeRules::Commit(UUmbraInventoryComponent* Inventory, FGuid Id, int32 Revision)
{
    if(!Inventory || Inventory->CheckMutation()!=EUmbraInventoryResult::Success)return EUmbraUpgradeResult::InvalidContext;
    if(Inventory->Snapshot.Revision!=Revision)return EUmbraUpgradeResult::Stale;
    const auto Q=Quote(Inventory->Snapshot,Id);
    if(Q.Result!=EUmbraUpgradeResult::Ready)return Q.Result;
    auto Next=Inventory->Snapshot;
    auto* Entry=Next.Items.FindByPredicate([&](const auto& E){return E.InstanceId==Id;});
    auto Item=Entry->GetInstance();Item.UpgradeLevel=Q.TargetLevel;
    if(!Item.IsValid())return EUmbraUpgradeResult::InvalidItem;
    Entry->SetInstance(Item);
    int64 Stone=Q.MaterialRequired,Gold=Q.GoldRequired;
    TSet<FGuid> Consumed;
    for(int32 I=Next.Items.Num()-1;I>=0;--I)
    {
        auto Payload=Next.Items[I].GetInstance();
        int64* Need=Payload.Definition==Q.Material?&Stone:Payload.Definition->DefinitionId==TEXT("Currency.Gold")?&Gold:nullptr;
        if(!Need || *Need==0)continue;
        const int32 Count=int32(FMath::Min<int64>(*Need,Payload.Quantity));*Need-=Count;Payload.Quantity-=Count;
        if(Payload.Quantity==0){Consumed.Add(Payload.InstanceId);Next.Items.RemoveAt(I);}
        else Next.Items[I].SetInstance(Payload);
    }
    if(Stone || Gold)return EUmbraUpgradeResult::InsufficientMaterials;
    // Commit once; retained identities cannot restore consumed stacks or an old +N payload.
    Inventory->Snapshot=MoveTemp(Next);
    Inventory->AbsorbedInstances.Append(Consumed);
    for(const auto& E:Inventory->Snapshot.Items)Inventory->KnownInstances.Add(E.InstanceId,E.GetInstance());
    Inventory->Publish();
    return EUmbraUpgradeResult::Success;
}
FText UUmbraUpgradeRules::Message(EUmbraUpgradeResult Result)
{
    switch(Result){
    case EUmbraUpgradeResult::Ready:return FText::FromString(TEXT("可强化"));
    case EUmbraUpgradeResult::Success:return FText::FromString(TEXT("强化完成"));
    case EUmbraUpgradeResult::MaximumLevel:return FText::FromString(TEXT("已达最高等级"));
    case EUmbraUpgradeResult::InsufficientMaterials:return FText::FromString(TEXT("消耗不足"));
    case EUmbraUpgradeResult::Stale:return FText::FromString(TEXT("物品已变化，请重试"));
    case EUmbraUpgradeResult::InvalidContext:return FText::FromString(TEXT("请靠近铁匠重新打开"));
    case EUmbraUpgradeResult::InvalidConfiguration:return FText::FromString(TEXT("强化暂不可用"));
    default:return FText::FromString(TEXT("请放入背包中的装备"));}
}
