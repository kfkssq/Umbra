#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Equipment/UmbraSchoolRules.h"
#include "Items/UmbraItemGeneration.h"
#include "Items/UmbraItemTooltipData.h"
#include "Loot/UmbraLootTable.h"
#include "Engine/World.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSchoolBudgetTest, "Umbra.Equipment.SchoolBudgets",
 EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSchoolBudgetTest::RunTest(const FString&)
{
 auto* Rules=NewObject<UUmbraSchoolRules>(); Rules->bUseBudgetGroups=true;
 FUmbraSchoolBudgetReference Ref; Ref.BudgetGroup=TEXT("ElementA"); Ref.AffixTierId=TEXT("T1"); Ref.ReferenceValue=.06f;
 Rules->BudgetReferences.Add(Ref);
 FUmbraItemInstance Item; Item.InstanceId=FGuid::NewGuid();
 FUmbraRolledAffix Roll; Roll.Kind=EUmbraAffixKind::Damage; Roll.AffixId=TEXT("FireA"); Roll.SchoolBudgetGroup=Ref.BudgetGroup;
 Roll.AffixTierId=Ref.AffixTierId; Roll.DamageBonus.Types={EUmbraWeaponDamageType::Fire};
 for(int32 I=0;I<3;++I) { Roll.Value=.02f*(I+1); Roll.SelectedTier=I; Item.RolledAffixes={Roll};
  TestTrue(TEXT("Common denominator preserves roll quality"),FMath::IsNearlyEqual(Rules->Resolve(Item).Score,double(I+1)/3.,1.e-6)); }
 FString Error; TestTrue(TEXT("Valid budgets"),Rules->ValidateBudgets(Error));
 Rules->BudgetReferences.Add(Ref); TestFalse(TEXT("Duplicate rejected"),Rules->ValidateBudgets(Error));
 TestFalse(TEXT("Ambiguous key unresolved"),Rules->Resolve(Item).bHasSchool); Rules->BudgetReferences.Pop();
 Rules->BudgetReferences[0].ReferenceValue=0; TestFalse(TEXT("Zero rejected"),Rules->ValidateBudgets(Error));
 Rules->BudgetReferences[0]=Ref; Rules->BudgetReferences[0].bResistance=true;
 TestFalse(TEXT("Wrong units unresolved"),Rules->Resolve(Item).bHasSchool);
 Rules->BudgetReferences[0]=Ref; Item.RolledAffixes[0].AffixTierId=TEXT("Missing");
 TestFalse(TEXT("Missing tier unresolved"),Rules->Resolve(Item).bHasSchool);
 Item.RolledAffixes[0].AffixTierId=Ref.AffixTierId; Item.RolledAffixes[0].SchoolBudgetGroup=TEXT("Missing");
 TestFalse(TEXT("Missing group unresolved"),Rules->Resolve(Item).bHasSchool);
 Item.RolledAffixes[0].SchoolBudgetGroup=NAME_None; Rules->LegacyAffixBudgetGroups.Add(Roll.AffixId,Ref.BudgetGroup);
 const auto Guid=Item.InstanceId; const float Value=Item.RolledAffixes[0].Value;
 TestTrue(TEXT("Explicit old identity mapping resolves"),Rules->Resolve(Item).bHasSchool);
 Item.Definition=NewObject<UUmbraItemDefinition>(); Item.Definition->ItemCategory=EUmbraItemCategory::Armor;
 Item.Definition->AllowedSlots={EUmbraEquipmentSlot::OffHand};
 TestTrue(TEXT("Nonweapon offhand uses rolled affixes"),Rules->Resolve(Item).bHasSchool);
 Item.Definition->ItemCategory=EUmbraItemCategory::Weapon;
 TestFalse(TEXT("Weapon without elemental points never uses affix fallback"),Rules->Resolve(Item).bHasSchool);
 TestEqual(TEXT("No GUID change"),Item.InstanceId,Guid); TestEqual(TEXT("No reroll"),Item.RolledAffixes[0].Value,Value);
 return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSchoolDropAudit, "Umbra.Items.SchoolDropAudit",
 EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraSchoolDropAudit::RunTest(const FString&)
{
 auto* Table=LoadObject<UUmbraLootTable>(nullptr,TEXT("/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype.DA_Loot_Prototype"));
 auto* Rules=LoadObject<UUmbraSchoolRules>(nullptr,TEXT("/Game/Items/Rules/DA_SchoolRules_Prototype.DA_SchoolRules_Prototype"));
 if(!TestNotNull(TEXT("Production table"),Table)||!TestNotNull(TEXT("Production rules"),Rules))return false;
 auto* Legacy=DuplicateObject<UUmbraSchoolRules>(Rules,GetTransientPackage()); Legacy->bUseBudgetGroups=false;
 auto* World=UWorld::CreateWorld(EWorldType::Game,false); auto* Owner=World->SpawnActor<AActor>();
 TMap<FString,int32> Counts; TMap<FString,FString> Sources; int32 Failures=0,Recovered=0,Flipped=0;
 TArray<TSharedPtr<FJsonValue>> Samples;
 // Separate deterministic streams for table choice and item rolls; identical before/after seed schedule.
 for(int32 I=0;I<6000;++I)
 {
  FRandomStream Random(17001+I); TArray<UUmbraItemDefinition*> Definitions; Table->Select(Owner,Random,Definitions);
  for(int32 J=0;J<Definitions.Num();++J)
  {
   auto* Def=Definitions[J]; FUmbraGenerationContext Context; Context.SourceLevel=(I%2)?10:1;
   FUmbraItemInstance Item; FString Error;
   if(!UmbraItemGeneration::Generate(Owner,Def,Context,31001+I*17+J,FGuid(1,I+1,J+1,42),Item,Error))
   {++Failures; Counts.FindOrAdd(TEXT("Failure/")+Error)++;continue;}
   const auto New=Rules->Resolve(Item),Old=Legacy->Resolve(Item);
   if(Def->DefinitionId.ToString().StartsWith(TEXT("SchoolPilot.")))
    TestTrue(TEXT("Production dual-hand weapon tooltip accepts definition"),UUmbraItemTooltipDataBuilder::FromDefinition(Def).bValid);
   Recovered+=Old.UnresolvedCandidates>0&&!Old.bHasSchool&&New.bHasSchool;
   Flipped+=Old.bHasSchool&&New.bHasSchool&&Old.Element!=New.Element;
   for(auto Slot:Def->GetAllowedEquipmentSlots())
   {
    if(!IsUmbraEquipmentSlotActive(Slot)||IsUmbraRelicSlot(Slot))continue;
    const FString SlotName=StaticEnum<EUmbraEquipmentSlot>()->GetNameStringByValue(int64(Slot));
    const FString Element=New.bHasSchool?StaticEnum<EUmbraWeaponDamageType>()->GetNameStringByValue(int64(New.Element)):TEXT("None");
    for(const FString& Key:{SlotName,SlotName+TEXT("/Quality")+FString::FromInt(int32(Item.Rarity)),SlotName+TEXT("/Level")+FString::FromInt(Item.ItemLevel)})
    {Counts.FindOrAdd(Key+TEXT("/Total"))++;Counts.FindOrAdd(Key+TEXT("/")+Element)++;if(New.bResistanceFallback)Counts.FindOrAdd(Key+TEXT("/ResistanceFallback"))++;if(New.bTied)Counts.FindOrAdd(Key+TEXT("/Tie"))++;}
    if(New.bHasSchool)Sources.FindOrAdd(SlotName+TEXT("/")+Element)=Def->GetPathName();
   }
   auto Row=MakeShared<FJsonObject>(); Row->SetStringField(TEXT("definition"),Def->GetPathName());Row->SetStringField(TEXT("guid"),Item.InstanceId.ToString());
   Row->SetNumberField(TEXT("seed"),Item.GenerationSeed);Row->SetNumberField(TEXT("level"),Item.ItemLevel);Row->SetNumberField(TEXT("rarity"),int32(Item.Rarity));
   FString Payload; FUmbraItemInstance::StaticStruct()->ExportText(Payload,&Item,nullptr,nullptr,PPF_None,nullptr);
   Row->SetStringField(TEXT("payload"),Payload);Samples.Add(MakeShared<FJsonValueObject>(Row));
  }
 }
 auto Root=MakeShared<FJsonObject>(),Distribution=MakeShared<FJsonObject>(),Reach=MakeShared<FJsonObject>();
 for(const auto& Pair:Counts)Distribution->SetNumberField(Pair.Key,Pair.Value);
 for(const auto& Pair:Sources)Reach->SetStringField(Pair.Key,Pair.Value);
 Root->SetObjectField(TEXT("distribution"),Distribution);Root->SetObjectField(TEXT("reachability"),Reach);
 Root->SetNumberField(TEXT("failures"),Failures);Root->SetNumberField(TEXT("oldMissingNowResolved"),Recovered);Root->SetNumberField(TEXT("bothResolvedFlipped"),Flipped);
 if(Rules->bUseBudgetGroups)
 {
  FString BeforeText; TSharedPtr<FJsonObject> Before;
  int32 Count=0,Changed=0,NewlyResolved=0,Lost=0;
  if(FFileHelper::LoadFileToString(BeforeText,*(FPaths::ProjectSavedDir()/TEXT("SchoolDrops/before.json")))
   &&FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(BeforeText),Before))
   for(const auto& Sample:Before->GetArrayField(TEXT("samples")))
   {
    FUmbraItemInstance Saved; const FString Payload=Sample->AsObject()->GetStringField(TEXT("payload"));
    if(!FUmbraItemInstance::StaticStruct()->ImportText(*Payload,&Saved,nullptr,PPF_None,GWarn,TEXT("SchoolMigration"))) {AddError(TEXT("Cannot restore baseline sample"));continue;}
    const auto Old=Legacy->Resolve(Saved),New=Rules->Resolve(Saved); ++Count;
    Changed+=Old.bHasSchool&&New.bHasSchool&&Old.Element!=New.Element;
    NewlyResolved+=Old.UnresolvedCandidates>0&&!Old.bHasSchool&&New.bHasSchool;
    Lost+=Old.bHasSchool&&!New.bHasSchool;
    FString AfterPayload; FUmbraItemInstance::StaticStruct()->ExportText(AfterPayload,&Saved,nullptr,nullptr,PPF_None,nullptr);
    TestEqual(TEXT("Migration queries preserve exact instance payload"),AfterPayload,Payload);
   }
  Root->SetNumberField(TEXT("oldInstanceCount"),Count);Root->SetNumberField(TEXT("oldInstanceFlips"),Changed);
  Root->SetNumberField(TEXT("oldInstanceRecovered"),NewlyResolved);Root->SetNumberField(TEXT("oldInstanceLost"),Lost);
 }
 Root->SetArrayField(TEXT("samples"),Samples); FString Json;FJsonSerializer::Serialize(Root,TJsonWriterFactory<>::Create(&Json));
 const FString Name=Rules->bUseBudgetGroups?TEXT("after"):TEXT("before");
 IFileManager::Get().MakeDirectory(*(FPaths::ProjectSavedDir()/TEXT("SchoolDrops")),true);
 TestTrue(TEXT("Report saved"),FFileHelper::SaveStringToFile(Json,*(FPaths::ProjectSavedDir()/TEXT("SchoolDrops")/(Name+TEXT(".json")))));
 TestEqual(TEXT("No generation failures"),Failures,0); World->DestroyWorld(false); return true;
}
#endif
