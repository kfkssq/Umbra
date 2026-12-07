#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "Blueprint/WidgetTree.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/VerticalBox.h"
#include "Components/WidgetSwitcher.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "UI/Equipment/UmbraEquipmentMenu.h"
#include "UI/Equipment/UmbraEquipmentSlotWidget.h"
#include "UI/Preview/UmbraCharacterPreviewComponent.h"
#include "UI/UmbraCharacterMenu.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraEquipmentSlotTest, "Umbra.UI.Equipment.SlotContract",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraEquipmentSlotTest::RunTest(const FString& Parameters)
{
	UUmbraEquipmentSlotWidget* Slot = NewObject<UUmbraEquipmentSlotWidget>();
	TestEqual(TEXT("Empty initially"), Slot->GetVisualState(), EUmbraEquipmentSlotState::Empty);
	FUmbraEquipmentItemDisplay Display;
	// Any concrete UObject is sufficient: the widget must not interpret item gameplay data.
	Display.Item = NewObject<UTexture2D>();
	Slot->SetItem(Display);
	TestEqual(TEXT("Item makes equipped"), Slot->GetVisualState(), EUmbraEquipmentSlotState::Equipped);
	Slot->SetHovered(true);
	TestEqual(TEXT("Hover preserves item"), Slot->HasItem(), true);
	TestEqual(TEXT("Hover state"), Slot->GetVisualState(), EUmbraEquipmentSlotState::Hovered);
	Slot->SetSelected(true);
	TestEqual(TEXT("Selection wins hover"), Slot->GetVisualState(), EUmbraEquipmentSlotState::Selected);
	Slot->SetLocked(true);
	Slot->SetSelected(true);
	TestEqual(TEXT("Locked wins selection"), Slot->GetVisualState(), EUmbraEquipmentSlotState::Locked);
	Slot->SetLocked(false);
	Slot->SetHovered(false);
	TestEqual(TEXT("Lock cleared stale selection"), Slot->GetVisualState(), EUmbraEquipmentSlotState::Equipped);
	Slot->ClearItem();
	TestFalse(TEXT("Clear removes reference"), Slot->HasItem());
	Slot->SetItem(FUmbraEquipmentItemDisplay());
	TestEqual(TEXT("Null item is empty"), Slot->GetVisualState(), EUmbraEquipmentSlotState::Empty);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraEquipmentBindingsTest, "Umbra.UI.Equipment.SlotBindings",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraEquipmentBindingsTest::RunTest(const FString& Parameters)
{
	UUmbraEquipmentMenu* Menu = NewObject<UUmbraEquipmentMenu>();
	Menu->WidgetTree = NewObject<UWidgetTree>(Menu);
	UVerticalBox* Root = Menu->WidgetTree->ConstructWidget<UVerticalBox>();
	Menu->WidgetTree->RootWidget = Root;
	TArray<UUmbraEquipmentSlotWidget*> Slots;
	for (int32 Index = 0; Index < 10; ++Index)
	{
		UUmbraEquipmentSlotWidget* Slot = Menu->WidgetTree->ConstructWidget<UUmbraEquipmentSlotWidget>();
		Slot->SetSlotType((Index == 4 ? EUmbraEquipmentSlot::Amulet2 : static_cast<EUmbraEquipmentSlot>(Index)));
		Root->AddChild(Slot);
		Slots.Add(Slot);
	}
	Menu->RebuildSlotBindings();
	Menu->RebuildSlotBindings();
	TestEqual(TEXT("Offhand resolved by enum"), Menu->GetEquipmentSlot(EUmbraEquipmentSlot::OffHand), Slots[9]);
	Slots[0]->RequestSelection();
	Slots[1]->RequestSelection();
	TestEqual(TEXT("Only newest selection remains"), Slots[0]->GetVisualState(), EUmbraEquipmentSlotState::Empty);
	TestEqual(TEXT("Selected slot"), Slots[1]->GetVisualState(), EUmbraEquipmentSlotState::Selected);
	Slots[0]->SetLocked(true);
	Slots[0]->RequestSelection();
	TestEqual(TEXT("Locked click does not steal selection"), Slots[1]->GetVisualState(), EUmbraEquipmentSlotState::Selected);
	AddExpectedError(TEXT("duplicate SlotType"), EAutomationExpectedErrorFlags::Contains, 1);
	AddExpectedError(TEXT("8/10 unique slots"), EAutomationExpectedErrorFlags::Contains, 1);
	Slots[9]->SetSlotType(EUmbraEquipmentSlot::Head);
	TestNull(TEXT("Duplicate never silently overwrites"), Menu->GetEquipmentSlot(EUmbraEquipmentSlot::Head));
	TestNull(TEXT("Old key removed after type change"), Menu->GetEquipmentSlot(EUmbraEquipmentSlot::OffHand));
	Slots[9]->SetSlotType(EUmbraEquipmentSlot::OffHand);
	TestEqual(TEXT("Corrected mapping recovers"), Menu->GetEquipmentSlot(EUmbraEquipmentSlot::Head), Slots[0]);
	return true;
}



IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraEquipmentPageTest, "Umbra.UI.Equipment.PageVisibility",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FUmbraEquipmentPageTest::RunTest(const FString& Parameters)
{
	UUmbraCharacterMenu* Menu = NewObject<UUmbraCharacterMenu>();
	Menu->WidgetTree = NewObject<UWidgetTree>(Menu);
	UWidgetSwitcher* Switcher = Menu->WidgetTree->ConstructWidget<UWidgetSwitcher>();
	Menu->WidgetTree->RootWidget = Switcher;
	UVerticalBox* OtherPage = Menu->WidgetTree->ConstructWidget<UVerticalBox>();
	UUmbraEquipmentMenu* Equipment = Menu->WidgetTree->ConstructWidget<UUmbraEquipmentMenu>();
	Switcher->AddChild(OtherPage);
	Switcher->AddChild(Equipment);
	// Exercise the real cached Slate path: FieldNotify precedes its active-index update.
	const TSharedRef<SWidget> SlateSwitcher = Switcher->TakeWidget();
	Switcher->SetActiveWidgetIndex(0);
	Menu->SetMenuOpen(true);
	TestFalse(TEXT("Other tab keeps preview inactive"), Equipment->IsPageActive());
	Switcher->SetActiveWidgetIndex(1);
	TestTrue(TEXT("Switcher notification activates equipment"), Equipment->IsPageActive());
	Switcher->SetActiveWidgetIndex(0);
	TestFalse(TEXT("Switching away stops preview"), Equipment->IsPageActive());
	Switcher->SetActiveWidgetIndex(1);
	Menu->SetMenuOpen(false);
	TestFalse(TEXT("Menu close stops active page"), Equipment->IsPageActive());
	Menu->SetMenuOpen(true);
	TestTrue(TEXT("Reopen restores active page"), Equipment->IsPageActive());
	Equipment->SetVisibility(ESlateVisibility::Collapsed);
	TestFalse(TEXT("Explicit page collapse also stops preview"), Equipment->IsPageActive());
	Menu->SetMenuOpen(false);
	return true;
}

#endif
