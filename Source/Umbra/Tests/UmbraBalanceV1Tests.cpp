#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "Engine/World.h"
#include "Engine/CurveTable.h"
#include "Items/UmbraItemGeneration.h"
#include "Loot/UmbraLootTable.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Skills/UmbraSkillDamage.h"
#include "Skills/UmbraSweepDefinition.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraBalanceV1Test, "Umbra.Balance.V1",
 EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraBalanceV1Test::RunTest(const FString&)
{
 auto* Growth=LoadObject<UCurveTable>(nullptr,TEXT("/Game/Balance/V1/CT_CharacterGrowth.CT_CharacterGrowth"));
 auto* Table=LoadObject<UUmbraLootTable>(nullptr,TEXT("/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype.DA_Loot_Prototype"));
 auto* Skill=LoadObject<UUmbraSweepDefinition>(nullptr,TEXT("/Game/Skills/Greystone/DA_BreachSlash.DA_BreachSlash"));
 if(!TestNotNull(TEXT("Character curve asset"),Growth)||!TestNotNull(TEXT("Normal loot"),Table)||!TestNotNull(TEXT("Skill"),Skill))return false;
 FString Error; if(!TestTrue(*Error,Table->ValidateTypeGroups(Error))) { AddError(Error); return false; }
 auto* World=UWorld::CreateWorld(EWorldType::Game,false);
 auto* Player=World->SpawnActor<AUmbraPlayerState>();
 auto* ASC=Player->GetUmbraAbilitySystemComponent(); ASC->InitAbilityActorInfo(Player,Player);
 ASC->AddAttributeSetSubobject(Player->GetAttributeSet());
 auto* Progress=Player->GetProgressionComponent(); Progress->CharacterGrowth=Growth; Progress->MaxLevel=30; Progress->InitializeGrowth();
 TestEqual(TEXT("Level one XP"),Progress->GetRequiredExperience(),120);
 TestEqual(TEXT("Level one skill point"),Progress->SkillPoints,99);
 TestEqual(TEXT("Base HP"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()),690.f);
 TestTrue(TEXT("Level reward accepted"),Progress->GrantExperience(120));
 TestEqual(TEXT("Level two"),Progress->Level,2);
 TestTrue(TEXT("LoL level two life growth"),FMath::IsNearlyEqual(ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()),760.56f,.01f));
 TestEqual(TEXT("Primary reward"),Progress->PrimaryPoints,102);
 Progress->AllocatePrimary(EUmbraPrimaryAttribute::Strength,3);
 TestEqual(TEXT("Allocate without reroll"),ASC->GetNumericAttribute(UUmbraAttributeSet::GetStrengthAttribute()),13.f);
 TestEqual(TEXT("Points consumed"),Progress->PrimaryPoints,99);
 TestTrue(TEXT("Multi-level reward"),Progress->GrantExperience(1000000));
 TestEqual(TEXT("Level capped"),Progress->Level,30);
 TestTrue(TEXT("Extended level thirty life growth"),FMath::IsNearlyEqual(ASC->GetNumericAttribute(UUmbraAttributeSet::GetMaxHealthAttribute()),4128.82f,.01f));
 TestEqual(TEXT("Unspent primary total"),Progress->PrimaryPoints,183);
 TestEqual(TEXT("Skill total"),Progress->SkillPoints,128);
 TestEqual(TEXT("Cap overflow"),Progress->Experience,0);
 int32 EquipmentCount=0, Failures=0;
 for(int32 Seed=1;Seed<=1000;++Seed)
 {
  FRandomStream Random(Seed); TArray<UUmbraItemDefinition*> Items; Table->Select(Player,Random,Items);
  for(auto* Item:Items)
  {
   if (Item->ItemCategory==EUmbraItemCategory::Material) continue;
   ++EquipmentCount; FUmbraGenerationContext Context; Context.SourceLevel=(Seed%30)+1;
   FUmbraItemInstance Instance;
   if(!UmbraItemGeneration::Generate(Player,Item,Context,Seed,FGuid::NewGuid(),Instance,Error)){++Failures;AddError(Error);continue;}
   const int32 Count=FMath::Min(int32(Instance.Rarity)+1,4);
   TestEqual(TEXT("Rarity count"),Instance.RolledAffixes.Num(),Count);
   FUmbraItemInstanceRecord Record; FUmbraItemInstance Restored;
   TestTrue(TEXT("Persist payload"),FUmbraItemInstanceRecord::Capture(Instance,Record)&&Record.Restore(Item,Restored));
   TestEqual(TEXT("Persist identity"),Restored.InstanceId,Instance.InstanceId);
   for(int32 I=0;I<Instance.RolledAffixes.Num();++I) TestEqual(TEXT("Persist roll"),Restored.RolledAffixes[I].Value,Instance.RolledAffixes[I].Value);
  }
 }
 TestTrue(TEXT("Normal 10% drop smoke"),EquipmentCount>50&&EquipmentCount<150);
 TestEqual(TEXT("Generation failures"),Failures,0);
 TestEqual(TEXT("Wave rank one base"),Skill->BaseHitDamage.Minimum.GetValueAtLevel(1),30.f);
 TestTrue(TEXT("Wave rank five AD"),FMath::IsNearlyEqual(Skill->BaseHitDamage.PowerCoefficient.GetValueAtLevel(5),1.6f));
 AddInfo(FString::Printf(TEXT("1000 normal deaths: %d equipment, %d failures"),EquipmentCount,Failures));
 World->DestroyWorld(false);
 return !HasAnyErrors();
}
#endif
