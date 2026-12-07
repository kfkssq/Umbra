#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "UI/Combat/UmbraCombatStatEntry.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "UObject/UnrealType.h"

bool UUmbraSkillEditorLibrary::AddLuckyHitRow(UBlueprint* Blueprint)
{
    auto* BP = Cast<UWidgetBlueprint>(Blueprint);
    if (!BP || !BP->WidgetTree) return false;
    auto* Parent = Cast<UVerticalBox>(BP->WidgetTree->FindWidget(TEXT("UtilityRows")));
    if (!Parent) return false;
    UUmbraCombatStatEntry* Template = nullptr;
    for (auto* Child : Parent->GetAllChildren()) if ((Template = Cast<UUmbraCombatStatEntry>(Child))) break;
    if (!Template) return false;
    BP->Modify(); BP->WidgetTree->Modify(); Parent->Modify();
    auto* Row = Cast<UUmbraCombatStatEntry>(BP->WidgetTree->FindWidget(TEXT("LuckyHitChance")));
    if (!Row)
    {
        Row = DuplicateObject<UUmbraCombatStatEntry>(Template, BP->WidgetTree, TEXT("LuckyHitChance"));
        auto* Slot = Parent->AddChildToVerticalBox(Row);
        if (const auto* Old = Cast<UVerticalBoxSlot>(Template->Slot))
        { Slot->SetPadding(Old->GetPadding()); Slot->SetSize(Old->GetSize()); Slot->SetHorizontalAlignment(Old->GetHorizontalAlignment()); }
    }
    Row->Modify(); Row->CombatStat = EUmbraCombatStat::LuckyHitChance;
    const auto Text = [Row](FName Name, const TCHAR* Value)
    {
        if (auto* Property = FindFProperty<FTextProperty>(Row->GetClass(), Name))
            Property->SetPropertyValue_InContainer(Row, FText::FromString(Value));
    };
    Text(TEXT("StatName"), TEXT("幸运一击几率")); Text(TEXT("TestValue"), TEXT("0%"));
    Text(TEXT("Description"), TEXT("直伤扣除生命或护盾后独立判定幸运事件；每目标每次命中一次，不额外增伤，DOT和反伤不触发。"));
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP); return true;
}
