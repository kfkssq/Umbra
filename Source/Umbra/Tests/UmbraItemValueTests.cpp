#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Items/UmbraItemInstance.h"
#include "Items/UmbraItemValue.h"
#include "Items/UmbraItemClassification.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraItemValueTest,"Umbra.Items.ValueAndCategories",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraItemValueTest::RunTest(const FString&)
{
    auto* Rules=NewObject<UUmbraItemValueRules>();
    auto* Definition=NewObject<UUmbraItemDefinition>();
    FUmbraItemInstance I; I.Definition=Definition;I.SchemaVersion=1;
    const int64 Base=Rules->Evaluate(I);
    I.ItemLevel=10; const int64 Level=Rules->Evaluate(I);TestTrue(TEXT("Level increases value"),Level>Base);
    I.Rarity=EUmbraItemRarity::Rare;const int64 Rarity=Rules->Evaluate(I);TestTrue(TEXT("Quality increases value"),Rarity>Level);
    auto& Roll=I.RolledAffixes.AddDefaulted_GetRef();Roll.Kind=EUmbraAffixKind::Primary;Roll.Value=5;
    const int64 Weak=Rules->Evaluate(I);TestTrue(TEXT("Affix adds value"),Weak>Rarity);
    Roll.Value=20;const int64 Strong=Rules->Evaluate(I);TestTrue(TEXT("Actual magnitude including stronger tiers increases value"),Strong>Weak);
    I.UpgradeLevel=3;const int64 Upgraded=Rules->Evaluate(I);TestTrue(TEXT("Upgrade count increases value"),Upgraded>Strong);
    I.Quantity=99;TestEqual(TEXT("Appraisal is per unit"),Rules->Evaluate(I),Upgraded);
    TestEqual(TEXT("Appraisal preserves roll"),I.RolledAffixes[0].Value,20.f);
    Definition->DefinitionId=TEXT("Currency.Gold");Definition->ItemCategory=EUmbraItemCategory::Currency;
    TestEqual(TEXT("Gold always one per coin"),Rules->Evaluate(I),int64(1));
    TestEqual(TEXT("Gold under other"),UmbraItemClassification::DisplayCategory(*Definition),EUmbraItemCategory::Misc);
    Definition->ItemCategory=EUmbraItemCategory::Material;TestEqual(TEXT("Stone under materials"),UmbraItemClassification::DisplayCategory(*Definition),EUmbraItemCategory::Material);
    Definition->ItemCategory=EUmbraItemCategory::Unknown;
    for(auto Slot:{EUmbraEquipmentSlot::Head,EUmbraEquipmentSlot::Chest,EUmbraEquipmentSlot::Hands,EUmbraEquipmentSlot::Legs})
    {Definition->AllowedSlots={Slot};TestEqual(TEXT("Four armor slots"),UmbraItemClassification::DisplayCategory(*Definition),EUmbraItemCategory::Armor);}
    for(auto Slot:{EUmbraEquipmentSlot::MainHand,EUmbraEquipmentSlot::OffHand})
    {Definition->AllowedSlots={Slot};TestEqual(TEXT("Both hands are weapons"),UmbraItemClassification::DisplayCategory(*Definition),EUmbraItemCategory::Weapon);}
    Definition->ItemCategory=EUmbraItemCategory::Accessory;TestEqual(TEXT("Relics are accessories"),UmbraItemClassification::DisplayCategory(*Definition),EUmbraItemCategory::Accessory);
    I.Definition=nullptr;TestEqual(TEXT("Absent definition has no value"),Rules->Evaluate(I),int64(0));
    return true;
}
#endif
