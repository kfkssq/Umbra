#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Items/UmbraItemGeneration.h"
#include "Equipment/UmbraSchoolRules.h"
#include "Loot/UmbraLootTable.h"
#include "Engine/World.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "GameplayTagsManager.h"

namespace
{
bool QualityAllowed(int32 Source, EUmbraItemRarity Rarity)
{
 const int32 R=int32(Rarity);
 return Source==0 ? R<=2 : Source==1 || Source==-1 ? R<=3 : Source==2 ? R==3||R==4 : R==4||R==5;
}
int32 QualityCount(EUmbraItemRarity Rarity) { return FMath::Min(int32(Rarity)+1,4); }
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSixQualityRules,"Umbra.Items.SixRarity.Rules",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraSixQualityRules::RunTest(const FString&)
{
 auto* Live=LoadObject<UUmbraItemGenerationProfile>(nullptr,TEXT("/Game/Balance/V1/DA_Generation_Equipment"));
 if(!TestNotNull(TEXT("Live six-quality profile"),Live))return false;
 auto* P=DuplicateObject<UUmbraItemGenerationProfile>(Live,GetTransientPackage());
 auto* Item=NewObject<UUmbraItemDefinition>(); Item->DefinitionId=TEXT("SixQuality.Test");
 Item->ItemCategory=EUmbraItemCategory::Armor; Item->AllowedSlots={EUmbraEquipmentSlot::Chest};Item->GenerationProfile=P;
 auto* World=UWorld::CreateWorld(EWorldType::Game,false);auto* Owner=World->SpawnActor<AActor>();
 FString Error;TSet<int32> Seen;
 TestTrue(TEXT("Live Balance does not override source quality"),P->bUseSourceRarityRules && P->Balance);
 for(int32 Source=-1;Source<=3;++Source)
 {
  Item->SourceRarity=Source;
  for(int32 Seed=1;Seed<=256;++Seed)
  {
   FUmbraGenerationContext Context;Context.SourceLevel=1;
   FUmbraItemInstance A,B;const FGuid Id(1,Source+2,Seed,4);
   if(!TestTrue(*Error,UmbraItemGeneration::Generate(Owner,Item,Context,Seed,Id,A,Error))) {AddError(Error);break;}
   TestTrue(TEXT("Source quality gate"),QualityAllowed(Source,A.Rarity));
   TestEqual(TEXT("Quality affix count"),A.RolledAffixes.Num(),QualityCount(A.Rarity));Seen.Add(int32(A.Rarity));
   Context.SourceTags.AddTag(FGameplayTag::RequestGameplayTag(TEXT("Loot.Source.Boss")));
   TestTrue(TEXT("Boss generation"),UmbraItemGeneration::Generate(Owner,Item,Context,Seed,Id,B,Error));
   TestTrue(TEXT("Boss does not replace source quality"),FUmbraItemInstance::StaticStruct()->CompareScriptStruct(&A,&B,0));
  }
 }
 TestEqual(TEXT("All six qualities reached"),Seen.Num(),6);
 FUmbraItemInstance OldCommon,RestoredCommon;FUmbraItemInstanceRecord OldRecord;
 OldCommon.Definition=Item;OldCommon.DefinitionId=Item->DefinitionId;OldCommon.InstanceId=FGuid::NewGuid();
 OldCommon.SchemaVersion=1;OldCommon.GenerationRulesVersion=1003;
 TestTrue(TEXT("Legacy zero-affix Common remains transferable"),FUmbraItemInstanceRecord::Capture(OldCommon,OldRecord)&&OldRecord.Restore(Item,RestoredCommon));
 TestTrue(TEXT("Legacy complete payload preserved"),FUmbraItemInstance::StaticStruct()->CompareScriptStruct(&OldCommon,&RestoredCommon,0));
 Item->SourceRarity=-1;const auto Fallback=P->UnclassifiedRarities;P->UnclassifiedRarities.Reset();
 TestFalse(TEXT("Unknown source requires explicit fallback"),UmbraItemGeneration::Validate(Item,Error));P->UnclassifiedRarities=Fallback;
 const auto Rows=P->Rarities;P->Rarities.Pop();TestFalse(TEXT("Missing sixth quality rejected"),UmbraItemGeneration::Validate(Item,Error));
 P->Rarities=Rows;P->Rarities[5]=P->Rarities[0];TestFalse(TEXT("Duplicate quality rejected"),UmbraItemGeneration::Validate(Item,Error));P->Rarities=Rows;
 Item->SourceRarity=2;P->SourceTwoLegendaryChance=1.1f;TestFalse(TEXT("Invalid promotion rejected"),UmbraItemGeneration::Validate(Item,Error));P->SourceTwoLegendaryChance=.25f;
 // Reordering authored tiers must not reinterpret their identities.
 auto* Pool=DuplicateObject<UUmbraAffixPool>(P->Pool,GetTransientPackage());P->Pool=Pool;
 auto* Affix=DuplicateObject<UUmbraAffixDefinition>(Pool->Entries[0].Affix,GetTransientPackage());Pool->Entries[0].Affix=Affix;
 Pool->Entries.SetNum(1);Item->SourceRarity=0;
 for(auto& Row:P->Rarities)Row.Weight=Row.Rarity==EUmbraItemRarity::Common?1.f:0.f;
 FUmbraGenerationContext Context;Context.SourceLevel=30;FUmbraItemInstance Before,After;
 const FGuid Id(1,2,3,4);UmbraItemGeneration::Generate(Owner,Item,Context,42,Id,Before,Error);
 Affix->Tiers.Swap(0,5);TestTrue(TEXT("Tier reorder generation"),UmbraItemGeneration::Generate(Owner,Item,Context,42,Id,After,Error));
 TestTrue(TEXT("Tier identity preserved"),FUmbraItemInstance::StaticStruct()->CompareScriptStruct(&Before,&After,0));
 Affix->Tiers[0].TierId=TEXT("Unknown");TestFalse(TEXT("Missing T6 rejected"),UmbraItemGeneration::Validate(Item,Error));
 World->DestroyWorld(false);return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraSixQualityAssets,"Umbra.Items.SixRarity.Assets",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FUmbraSixQualityAssets::RunTest(const FString&)
{
 auto* World=UWorld::CreateWorld(EWorldType::Game,false);auto* Owner=World->SpawnActor<AActor>();
 auto* School=LoadObject<UUmbraSchoolRules>(nullptr,TEXT("/Game/Items/Rules/DA_SchoolRules_Prototype"));
 TMap<FString,int32> Counts;TMap<FString,FString> Reach;TSet<UUmbraItemDefinition*> Templates;
 int32 Failures=0;FString Error;TSet<int32> Qualities;
 const TCHAR* Paths[]={TEXT("/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype"),TEXT("/Game/Balance/V1/DA_Loot_Elite"),TEXT("/Game/Balance/V1/DA_Loot_Boss")};
 for(int32 Source=0;Source<3;++Source)
 {
  auto* Table=LoadObject<UUmbraLootTable>(nullptr,Paths[Source]);
  if(!TestNotNull(TEXT("Live table"),Table)||!TestTrue(TEXT("Table valid"),Table->ValidateTypeGroups(Error))) {AddError(Error);continue;}
  for(const auto& Category:Table->Categories)if(Category.Weight>0)
   for(const auto& Group:Category.Types)if(Group.Weight>0)
    for(const auto& Entry:Group.Templates)if(Entry.Weight>0)Templates.Add(Entry.ItemDefinition);
  for(int32 I=0;I<(Source==0?6000:750);++I)
  {
   FRandomStream Random(17001+I);TArray<UUmbraItemDefinition*> Items;Table->Select(Owner,Random,Items);
   for(int32 J=0;J<Items.Num();++J)
   {
    auto* Def=Items[J];if(Def->ItemCategory==EUmbraItemCategory::Material)continue;
    FUmbraGenerationContext Context;const int32 Levels[]={1,10,11,20,21,30};Context.SourceLevel=Source==0?((I%2)?10:1):Levels[I%6];Context.SourceTags=Table->GenerationSourceTags;
    FUmbraItemInstance Item;
    if(!UmbraItemGeneration::Generate(Owner,Def,Context,31001+I*17+J,FGuid(1,Source+1,I+1,J+1),Item,Error)) {++Failures;Counts.FindOrAdd(TEXT("Failure/")+Error)++;continue;}
    Qualities.Add(int32(Item.Rarity));TestTrue(TEXT("Live source quality"),QualityAllowed(Def->SourceRarity,Item.Rarity));
    TestEqual(TEXT("Full affix count"),Item.RolledAffixes.Num(),QualityCount(Item.Rarity));
    const FString Prefix=FString::Printf(TEXT("Table%d/Level%d/Quality%d"),Source,Context.SourceLevel,int32(Item.Rarity));Counts.FindOrAdd(Prefix)++;
    Reach.FindOrAdd(FString::Printf(TEXT("Quality%d"),int32(Item.Rarity)))=Def->GetPathName();
    const auto Result=School->Resolve(Item);
    for(auto Slot:Def->GetAllowedEquipmentSlots())
    {
     const FString SlotName=StaticEnum<EUmbraEquipmentSlot>()->GetNameStringByValue(int64(Slot));
     const FString Key=FString::Printf(TEXT("Table%d/%s/Quality%d"),Source,*SlotName,int32(Item.Rarity));
     Counts.FindOrAdd(Key+TEXT("/Total"))++;
     Counts.FindOrAdd(Key+TEXT("/")+(Result.bHasSchool?StaticEnum<EUmbraWeaponDamageType>()->GetNameStringByValue(int64(Result.Element)):TEXT("None")))++;
     if(Result.bResistanceFallback)Counts.FindOrAdd(Key+TEXT("/ResistanceWinner"))++;
     if(Result.bTied)Counts.FindOrAdd(Key+TEXT("/Tie"))++;
    }
    FUmbraItemInstanceRecord Record;FUmbraItemInstance Restored;
    TestTrue(TEXT("Record roundtrip"),FUmbraItemInstanceRecord::Capture(Item,Record)&&Record.Restore(Def,Restored));
    TestTrue(TEXT("Complete payload preserved"),FUmbraItemInstance::StaticStruct()->CompareScriptStruct(&Item,&Restored,0));
   }
  }
 }
 // Force each allowed quality only for coverage, never report these as natural drops.
 int32 Coverage=0;
 for(auto* Def:Templates)
 {
  auto* Copy=DuplicateObject<UUmbraItemDefinition>(Def,GetTransientPackage());
  auto* P=DuplicateObject<UUmbraItemGenerationProfile>(Def->GenerationProfile,GetTransientPackage());Copy->GenerationProfile=P;
  TestTrue(TEXT("Production profile migrated"),P->bUseSourceRarityRules);
  for(int32 Q=0;Q<6;++Q)if(QualityAllowed(Def->SourceRarity,EUmbraItemRarity(Q)))
   for(int32 Level:{1,30})
   {
    for(auto& Row:P->Rarities)Row.Weight=int32(Row.Rarity)==Q?1.f:0.f;
    if(Def->SourceRarity==2)P->SourceTwoLegendaryChance=Q==4?1.f:0.f;
    FUmbraGenerationContext Context;Context.SourceLevel=Level;FUmbraItemInstance Item;
    if(!UmbraItemGeneration::Generate(Owner,Copy,Context,100+Q,FGuid::NewGuid(),Item,Error)) {++Failures;AddError(Def->GetPathName()+TEXT(": ")+Error);continue;}
    TestEqual(TEXT("Forced coverage quality"),int32(Item.Rarity),Q);++Coverage;
   }
 }
 // Baseline contains actual pre-migration payloads, including zero-affix Common items.
 FString Text;TSharedPtr<FJsonObject> Baseline;int32 Preserved=0,ZeroCommon=0;
 const FString BaselinePath=FPaths::ProjectSavedDir()/TEXT("SixRarity/before.json");
 if(FFileHelper::LoadFileToString(Text,*BaselinePath))
  if(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text),Baseline))
   for(const auto& Sample:Baseline->GetArrayField(TEXT("samples")))
   {
    const FString Payload=Sample->AsObject()->GetStringField(TEXT("payload"));FUmbraItemInstance Old,Restored;FUmbraItemInstanceRecord Record;
    if(!FUmbraItemInstance::StaticStruct()->ImportText(*Payload,&Old,nullptr,PPF_None,GWarn,TEXT("SixQualityMigration"))) {AddError(TEXT("Baseline import failed"));continue;}
    TestTrue(TEXT("Old payload remains valid"),Old.IsValid());
    TestTrue(TEXT("Old record restores"),FUmbraItemInstanceRecord::Capture(Old,Record)&&Record.Restore(Old.Definition,Restored));
    TestTrue(TEXT("Old GUID quality and rolls unchanged"),FUmbraItemInstance::StaticStruct()->CompareScriptStruct(&Old,&Restored,0));
    ++Preserved;if(Old.Rarity==EUmbraItemRarity::Common && Old.RolledAffixes.IsEmpty() && Old.Definition->ItemCategory!=EUmbraItemCategory::Material)++ZeroCommon;
   }
 TestEqual(TEXT("Six live qualities sampled"),Qualities.Num(),6);TestEqual(TEXT("No generation failures"),Failures,0);
 auto Report=MakeShared<FJsonObject>(),Distribution=MakeShared<FJsonObject>(),Sources=MakeShared<FJsonObject>();
 for(const auto& Pair:Counts)Distribution->SetNumberField(Pair.Key,Pair.Value);
 for(const auto& Pair:Reach)Sources->SetStringField(Pair.Key,Pair.Value);
 Report->SetObjectField(TEXT("distribution"),Distribution);Report->SetObjectField(TEXT("reachability"),Sources);
 Report->SetNumberField(TEXT("templates"),Templates.Num());Report->SetNumberField(TEXT("coverageCases"),Coverage);Report->SetNumberField(TEXT("failures"),Failures);
 Report->SetNumberField(TEXT("oldInstancesPreserved"),Preserved);Report->SetNumberField(TEXT("oldZeroAffixCommonPreserved"),ZeroCommon);
 FString Json;FJsonSerializer::Serialize(Report,TJsonWriterFactory<>::Create(&Json));
 FFileHelper::SaveStringToFile(Json,*(FPaths::ProjectSavedDir()/TEXT("SixRarity/after.json")));
 World->DestroyWorld(false);return !HasAnyErrors();
}
#endif
