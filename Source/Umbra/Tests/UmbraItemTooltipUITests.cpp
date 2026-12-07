#if WITH_DEV_AUTOMATION_TESTS
#include "Tests/UmbraItemTooltipUITestTypes.h"
#include "Misc/AutomationTest.h"
#include "Blueprint/GameViewportSubsystem.h"
#include "Components/SizeBox.h"
#include "Widgets/SWidget.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "Engine/Texture2D.h"
#include "Curves/CurveFloat.h"
#include "GameFramework/PlayerController.h"
#include "Player/UmbraPlayerState.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Equipment/UmbraEquipmentEffect.h"
#include "Stats/UmbraDerivedStatsComponent.h"
#include "UI/Items/SUmbraTooltipViewport.h"
#include "Input/HittestGrid.h"
#include "Rendering/DrawElements.h"
#include "Types/PaintArgs.h"
#include "Widgets/SWindow.h"



IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraTooltipDesignerTest, "Umbra.UI.Items.TooltipDesignerPreview",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraTooltipDesignerTest::RunTest(const FString& Parameters)
{
	const auto MakePreview = []()
	{
		auto* Widget = NewObject<UUmbraItemTooltipTestWidget>();
		Widget->WidgetTree = NewObject<UWidgetTree>(Widget);
		Widget->Configure();
		return Widget;
	};
	auto* Designer = MakePreview();
	Designer->SetDesignerFlags(EWidgetDesignFlags::Designing);
	const TCHAR* Names[] = {TEXT("ItemName"), TEXT("RarityText"), TEXT("TotalDamageText")};
	const TCHAR* Values[] = {TEXT("Title"), TEXT("Legendary"), TEXT("285")};
	for (int32 Index = 0; Index < 3; ++Index)
		CastChecked<UTextBlock>(Designer->WidgetTree->FindWidget(Names[Index]))->SetText(FText::FromString(Values[Index]));
	auto* Rows = CastChecked<UVerticalBox>(Designer->WidgetTree->FindWidget(TEXT("StatRows")));
	auto* Placeholder = NewObject<UTextBlock>(Designer);
	Placeholder->SetText(FText::FromString(TEXT("Layout only")));
	Rows->AddChild(Placeholder);
	const auto DesignedSectionVisibility = Designer->WidgetTree->FindWidget(TEXT("DamageSection"))->GetVisibility();
	Designer->PreConstructForTest();
	Designer->PreConstructForTest();
	TestEqual(TEXT("Designer visible without data"), Designer->GetVisibility(), ESlateVisibility::HitTestInvisible);
	TestFalse(TEXT("Preview never becomes real data"), Designer->GetTooltipData().bValid);
	TestFalse(TEXT("Preview does not invent GUID"), Designer->GetTooltipData().InstanceId.IsValid());
	for (int32 Index = 0; Index < 3; ++Index)
		TestEqual(TEXT("Designer authored text preserved"), CastChecked<UTextBlock>(Designer->WidgetTree->FindWidget(Names[Index]))->GetText().ToString(), FString(Values[Index]));
	TestEqual(TEXT("Designer rows preserved"), Rows->GetChildrenCount(), 1);
	TestEqual(TEXT("Designer section visibility preserved"), Designer->WidgetTree->FindWidget(TEXT("DamageSection"))->GetVisibility(), DesignedSectionVisibility);
	// A fresh runtime instance must never treat designer placeholders as actual item data.
	auto* Runtime = MakePreview();
	auto* Name = CastChecked<UTextBlock>(Runtime->WidgetTree->FindWidget(TEXT("ItemName")));
	Name->SetText(FText::FromString(TEXT("Title")));
	Runtime->PreConstructForTest();
	TestTrue(TEXT("Runtime clears placeholder"), Name->GetText().IsEmpty());
	TestEqual(TEXT("Runtime invalid still collapsed"), Runtime->GetVisibility(), ESlateVisibility::Collapsed);
	auto* Item = NewObject<UUmbraItemDefinition>();
	Item->DisplayName = FText::FromString(TEXT("Real item"));
	Runtime->SetTooltipData(UUmbraItemTooltipDataBuilder::FromDefinition(Item));
	TestEqual(TEXT("Runtime uses supplied data"), Name->GetText().ToString(), Item->DisplayName.ToString());
	Runtime->ClearTooltipData();
	TestTrue(TEXT("Runtime Clear still empties text"), Name->GetText().IsEmpty());
	TestEqual(TEXT("Runtime Clear still collapses"), Runtime->GetVisibility(), ESlateVisibility::Collapsed);
	return true;
}



IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraTooltipWidgetReadOnlyTest, "Umbra.UI.Items.TooltipReadOnly",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraTooltipWidgetReadOnlyTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	auto* PC = World->SpawnActor<APlayerController>();
	PC->SetPlayer(NewObject<ULocalPlayer>(GEngine));
	auto* Owner = World->SpawnActor<AUmbraPlayerState>();
	auto* ASC = Owner->GetUmbraAbilitySystemComponent();
	if (!ASC->HasBeenInitialized()) ASC->InitializeComponent();
	ASC->InitAbilityActorInfo(Owner, Owner); Owner->InitializeAttributes();
	auto* Equipment = Owner->GetEquipmentComponent();
	auto* Inventory = Owner->GetInventoryComponent();
	Owner->FindComponentByClass<UUmbraDerivedStatsComponent>()->bUseWeaponDerivedPower = true;
	Equipment->bEnableEquipment = true;
	Owner->InitializeAttributes();
	auto* Item = NewObject<UUmbraItemDefinition>(Owner);
	Item->AllowedSlots = {EUmbraEquipmentSlot::Head}; Item->ItemCategory = EUmbraItemCategory::Armor;
	Item->Armor = 10.f; Item->Requirements.Strength = 999.f;
	const FGuid Id = FGuid::NewGuid();
	Inventory->AddItem(Item, Id);
	const auto InvBefore = Inventory->GetSnapshot();
	const int32 Slot = InvBefore.Items.FindByPredicate([Id](const auto& I) { return I.InstanceId == Id; })->SlotIndex;
	const auto Data = UUmbraItemTooltipDataBuilder::FromInventory(InvBefore, Slot, Id, Item, Equipment, true, EUmbraEquipmentSlot::Head);
	TestEqual(TEXT("Inventory builder carries category"), Data.ItemCategory, EUmbraItemCategory::Armor);
	TestEqual(TEXT("Insufficient primary status built"), Data.RequirementState, EUmbraTooltipRequirementState::PrimaryPenalty);
	TestEqual(TEXT("Requirement row is unmet"), Data.RequirementRows[0].Style, EUmbraTooltipRowStyle::Unmet);
	const auto Effects = ASC->GetActiveEffects(FGameplayEffectQuery());
	const auto Attributes = UUmbraEquipmentEffect::Attributes();
	TArray<float> Values;
	for (const auto& Attribute : Attributes) Values.Add(ASC->GetNumericAttribute(Attribute));
	const int32 Revision = Equipment->GetSnapshot().Revision;
	auto* Tooltip = CreateWidget<UUmbraItemTooltipTestWidget>(PC);
	Tooltip->Configure();
	const TSharedRef<SWidget> TooltipSlate = Tooltip->TakeWidget();
	for (int32 Index = 0; Index < 3; ++Index) { Tooltip->SetTooltipData(Data); Tooltip->ClearTooltipData(); }
	TestTrue(TEXT("No GE side effects"), ASC->GetActiveEffects(FGameplayEffectQuery()) == Effects);
	TestEqual(TEXT("No equipment refresh/mutation"), Equipment->GetSnapshot().Revision, Revision);
	TestEqual(TEXT("No inventory mutation"), Inventory->GetSnapshot().Items.Num(), InvBefore.Items.Num());
	TestEqual(TEXT("Original inventory GUID preserved"), Inventory->GetSnapshot().Items[Slot].InstanceId, Id);
	for (int32 Index = 0; Index < Attributes.Num(); ++Index) TestEqual(TEXT("All equipment GAS attributes unchanged"), ASC->GetNumericAttribute(Attributes[Index]), Values[Index]);
	Owner->EquipFromInventory(EUmbraEquipmentSlot::Head, Id);
	const auto Worn = UUmbraItemTooltipDataBuilder::FromEquipment(Equipment->GetSnapshot(), EUmbraEquipmentSlot::Head, Id, Item, Equipment);
	TestTrue(TEXT("Equipment builder valid"), Worn.bValid);
	TestEqual(TEXT("Equipment localized type"), Worn.ItemType.ToString(), FString(TEXT("装备")));
	Tooltip->SetTooltipData(Worn);
	TestTrue(TEXT("Legacy penalty text no longer occupies requirement section"), CastChecked<UTextBlock>(Tooltip->WidgetTree->FindWidget(TEXT("PenaltyText")))->GetText().IsEmpty());
	auto* Notices = CastChecked<UVerticalBox>(Tooltip->WidgetTree->FindWidget(TEXT("SpecialEffectRows")));
	TestEqual(TEXT("Equipment penalties never occupy special effects"), Notices->GetChildrenCount(), 0);
	TestEqual(TEXT("No empty special effect section"), Tooltip->WidgetTree->FindWidget(TEXT("SpecialEffectsSection"))->GetVisibility(), ESlateVisibility::Collapsed);
	Tooltip->DestructForTest();
	World->DestroyWorld(false);
	GEngine->DestroyWorldContext(World);
	return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraTooltipViewportFitTest, "Umbra.UI.Items.TooltipViewportFit",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraTooltipViewportFitTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	auto* PC = World->SpawnActor<APlayerController>();
	PC->SetPlayer(NewObject<ULocalPlayer>(GEngine));
	auto* Tip = CreateWidget<UUmbraItemTooltipTestWidget>(PC);
	Tip->Configure();
	auto* Frame = Tip->WidgetTree->ConstructWidget<USizeBox>();
	Frame->AddChild(Tip->WidgetTree->RootWidget);
	Tip->WidgetTree->RootWidget = Frame;
	auto* Item = NewObject<UUmbraItemDefinition>();
	Item->DisplayName = FText::FromString(TEXT("Viewport regression"));
	Tip->SetTooltipData(UUmbraItemTooltipDataBuilder::FromDefinition(Item));
	TSharedPtr<SWidget> Slate = Tip->TakeWidget();
	const FVector2D Contents[] = { {440, 1500}, {1800, 500}, {1800, 1600}, {300, 200} };
	const FVector2D Viewports[] = { {1348, 950}, {2014, 970}, {640, 360}, {1920, 1080} };
	for (const FVector2D& Content : Contents)
	{
		Frame->SetWidthOverride(Content.X);
		Frame->SetHeightOverride(Content.Y);
		for (const FVector2D& Viewport : Viewports)
		{
			const FVector2D Anchors[] = { {0, 0}, Viewport, {-100, -100}, Viewport * 0.5 };
			for (const FVector2D& Anchor : Anchors)
			{
				Tip->ApplyViewportPosition(Anchor, Viewport);
				const FMargin Rect = UGameViewportSubsystem::Get()->GetWidgetSlot(Tip).Offsets;
				TestTrue(TEXT("Complete tooltip fits inside all four viewport edges"),
					Rect.Left >= 11.99 && Rect.Top >= 11.99
					&& Rect.Left + Rect.Right <= Viewport.X - 11.99
					&& Rect.Top + Rect.Bottom <= Viewport.Y - 11.99);
				TestTrue(TEXT("Uniform scale preserves authored proportions"),
					FMath::IsNearlyEqual(double(Rect.Right / Rect.Bottom), Content.X / Content.Y, 0.001));
				TestTrue(TEXT("Fit never enlarges content"), Rect.Right <= Content.X + 0.01 && Rect.Bottom <= Content.Y + 0.01);
				TestEqual(TEXT("Layout does not discard item content"), Tip->GetTooltipData().DisplayName.ToString(), Item->DisplayName.ToString());
			}
		}
	}
	Tip->HideTooltip();
	TestFalse(TEXT("Hiding stops viewport tracking"), Tip->bPresented);
	Slate.Reset();
	World->DestroyWorld(false);
	GEngine->DestroyWorldContext(World);
	return true;
}


IMPLEMENT_SIMPLE_AUTOMATION_TEST(FUmbraTooltipCompactContractTest, "Umbra.UI.Items.TooltipCompactContract",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FUmbraTooltipCompactContractTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	auto* PC = World->SpawnActor<APlayerController>();
	PC->SetPlayer(NewObject<ULocalPlayer>(GEngine));
	auto* Class = LoadClass<UUmbraItemTooltip>(nullptr, TEXT("/Game/UI/Tooltip/WBP_ItemTooltip.WBP_ItemTooltip_C"));
	if (TestNotNull(TEXT("User-edited WBP loads"), Class))
	{
		auto* Tip = CreateWidget<UUmbraItemTooltip>(PC, Class);
		Tip->TakeWidget();
		auto* Defense = Cast<UVerticalBox>(Tip->GetWidgetFromName(TEXT("DefenseRows")));
		auto* DefenseSection = Tip->GetWidgetFromName(TEXT("DefenseSection"));
		auto* Damage = Tip->GetWidgetFromName(TEXT("DamageSection"));
		auto* Level = Cast<UTextBlock>(Tip->GetWidgetFromName(TEXT("ItemLevelText")));
		auto* Requirements = Tip->GetWidgetFromName(TEXT("RequirementsSection"));
		if (TestNotNull(TEXT("DefenseRows must be VerticalBox"), Defense) && TestNotNull(TEXT("DefenseSection binding"), DefenseSection)
			&& TestNotNull(TEXT("DamageSection binding"), Damage) && TestNotNull(TEXT("ItemLevelText binding"), Level)
			&& TestNotNull(TEXT("RequirementsSection binding"), Requirements))
		{
			const FSlateColor DefaultLevelColor = Level->GetColorAndOpacity();
			auto* Item = NewObject<UUmbraItemDefinition>();
			Item->Armor = 5.f; Item->MagicResistance = 3.f; Item->ItemLevel = 12;
			Item->Requirements.Strength = 8.f;
			auto Data = UUmbraItemTooltipDataBuilder::FromDefinition(Item);
			Data.Requirements.bKnown = true; Data.Requirements.bLevelKnown = true; Data.Requirements.bLevelMet = false;
			Data.Requirements.CurrentPrimaries = {5.f, 10.f, 10.f, 10.f};
			Data.Requirements.PrimaryMet = {false, true, true, true};
			Data.RequirementState = EUmbraTooltipRequirementState::LevelTooLow;
			UmbraTooltipFormatting::BuildDisplayText(Data);
			Tip->SetTooltipData(Data);
			TestEqual(TEXT("Two defense rows in saved WBP"), Defense->GetChildrenCount(), 2);
			TestEqual(TEXT("Defense section visible"), DefenseSection->GetVisibility(), ESlateVisibility::HitTestInvisible);
			TestEqual(TEXT("Base damage section hidden for armor"), Damage->GetVisibility(), ESlateVisibility::Collapsed);
			TestEqual(TEXT("Only primary requirement, no level row"), Data.RequirementRows.Num(), 1);
			TestEqual(TEXT("Compact unmet text"), Data.RequirementRows[0].Text.ToString(), FString(TEXT("力量 8 不满足")));
			TestEqual(TEXT("Low level marker"), Level->GetText().ToString(), FString(TEXT("物品等级 12 ×")));
			TestEqual(TEXT("Low level red"), Level->GetColorAndOpacity().GetSpecifiedColor(), FLinearColor(0.95f, 0.3f, 0.25f));
			Data.Requirements.bLevelMet = true; Data.Requirements.PrimaryMet[0] = true;
			Data.RequirementState = EUmbraTooltipRequirementState::Met;
			UmbraTooltipFormatting::BuildDisplayText(Data); Tip->SetTooltipData(Data);
			TestEqual(TEXT("Compact met text"), Data.RequirementRows[0].Text.ToString(), FString(TEXT("力量 8")));
			TestEqual(TEXT("Level marker cleared"), Level->GetText().ToString(), FString(TEXT("物品等级 12")));
			TestTrue(TEXT("Level designer color restored"), Level->GetColorAndOpacity() == DefaultLevelColor);
			Item->Armor = 0.f; Item->MagicResistance = 0.f; Item->Requirements.Strength = 0.f;
			Tip->SetTooltipData(UUmbraItemTooltipDataBuilder::FromDefinition(Item));
			TestEqual(TEXT("No empty requirements section"), Requirements->GetVisibility(), ESlateVisibility::Collapsed);
			TestEqual(TEXT("Defense rows cleared on reuse"), Defense->GetChildrenCount(), 0);
			TestEqual(TEXT("Empty defense section collapsed"), DefenseSection->GetVisibility(), ESlateVisibility::Collapsed);
		}
	}
	World->DestroyWorld(false); GEngine->DestroyWorldContext(World);
	return true;
}
#endif
