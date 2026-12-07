#include "UmbraPlayerController.h"
#include "Interaction/UmbraServiceActor.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Blueprint/UserWidget.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Framework/Application/SlateApplication.h"
#include "Layout/WidgetPath.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "UI/UmbraCharacterMenu.h"
#include "UI/UmbraTradeMenu.h"
#include "UI/UmbraForgeMenu.h"
#include "UI/UmbraPortrait.h"
#include "Player/UmbraPlayerState.h"

AUmbraServiceActor* AUmbraPlayerController::GetServiceUnderCursor() const
{
    if (!IsLocalPlayerController() || !GetPawn() || IsCharacterMenuOpen()
        || (SkillTargeting && SkillTargeting->IsTargeting()) || IsPointerOverAttributeDebugPanel()
        || GetWorldItemLabelUnderCursor()) return nullptr;
    if (FSlateApplication::IsInitialized())
    {
        auto& Slate = FSlateApplication::Get();
        const FWidgetPath Path = Slate.LocateWindowUnderMouse(Slate.GetCursorPos(), Slate.GetInteractiveTopLevelWindows());
        for (int32 Index = 0; Index < Path.Widgets.Num(); ++Index)
            if (Path.Widgets[Index].Widget->GetTypeAsString() == TEXT("SObjectWidget")) return nullptr;
    }
    FHitResult Hit;
    return GetCameraAwareCursorHit(Hit) ? Cast<AUmbraServiceActor>(Hit.GetActor()) : nullptr;
}

void AUmbraPlayerController::UpdateServiceInteraction()
{
    auto* Hover = GetServiceUnderCursor();
    if (HoveredService.Get() != Hover)
    {
        if (auto* Old = HoveredService.Get()) Old->SetServiceHighlighted(false);
        HoveredService = Hover;
        if (Hover) Hover->SetServiceHighlighted(true);
    }
    if (ServiceScreen && (!ActiveService.IsValid() || !CanPickupItems()
        || !ActiveService->IsInInteractionRange(GetPawn()))) CloseServiceScreen();
    if (auto* Pending = PendingService.Get())
    {
        if (!CanPickupItems() || GetWorld()->GetTimeSeconds() > ServiceApproachDeadline) { CancelAutoMove(); return; }
        if (Pending->IsInInteractionRange(GetPawn()))
        {
            CancelAutoMove();
            BeginServiceInteraction(Pending);
        }
    }
}

void AUmbraPlayerController::BeginServiceInteraction(AUmbraServiceActor* Service)
{
    if (!IsLocalPlayerController() || !IsValid(Service) || IsCharacterMenuOpen()
        || !CanPickupItems() || (SkillTargeting && SkillTargeting->IsTargeting())) return;
    ClearPrimaryAttackIntent();
    CancelAutoMove();
    ResetPrimaryActionState();
    if (!Service->IsInInteractionRange(GetPawn()))
    {
        // Stop outside its blocking mesh, rather than navigating into the object.
        const FVector Away = (GetPawn()->GetActorLocation()-Service->GetActorLocation()).GetSafeNormal2D();
        if (StartAutoMoveToLocation(Service->GetActorLocation()+Away*Service->InteractionRange*.6f))
        {
            PendingService = Service;
            ServiceApproachDeadline = GetWorld()->GetTimeSeconds()+15.;
        }
        return;
    }
    ActiveService = Service;
    ShowServiceScreen(Service->ServiceWidgetClass);
    Service->PlayServiceVoice(Service->GreetingVoice);
    Service->BP_ServiceOpened(this);
}

void AUmbraPlayerController::ShowServiceScreen(TSubclassOf<UUserWidget> WidgetClass)
{
    if (!WidgetClass) return;
    UUserWidget* NewScreen = CreateWidget<UUserWidget>(this, WidgetClass);
    if (!NewScreen) return;
    if (auto* Menu = Cast<UUmbraCharacterMenu>(ServiceScreen)) Menu->SetMenuOpen(false);
    if (ServiceScreen) ServiceScreen->RemoveFromParent();
    ServiceScreen = NewScreen;
    const bool bHideCombatHUD = ServiceScreen->GetWidgetFromName(TEXT("DialogueBody")) != nullptr
        || (ActiveService.IsValid() && WidgetClass == ActiveService->TradeWidgetClass);
    UpdateDialogueHUDVisibility(bHideCombatHUD);
    if (auto* Service = ActiveService.Get())
        Service->SetConversationActive(ServiceScreen->GetWidgetFromName(TEXT("DialogueBody")) ? GetPawn() : nullptr);
    ServiceScreen->AddToViewport(50);
    if (const auto* PS=GetPlayerState<AUmbraPlayerState>(); PS && PS->CharacterPortrait)
        if (auto* Portrait=Cast<UImage>(ServiceScreen->GetWidgetFromName(TEXT("PlayerPortrait")))) UUmbraPortrait::ApplyTexture(Portrait,PS->CharacterPortrait,PS);
    if (auto* Trade = Cast<UUmbraTradeMenu>(ServiceScreen)) Trade->InitializeMerchant(ActiveService.Get());
    if (auto* Forge = Cast<UUmbraForgeMenu>(ServiceScreen)) Forge->InitializeForge(ActiveService.Get());
    // Embedded equipment/inventory use the same effective-page lifecycle as CharacterMenu.
    if (auto* Menu = Cast<UUmbraCharacterMenu>(ServiceScreen)) Menu->SetMenuOpen(true);
    ServiceScreen->SetIsFocusable(true);
    if (auto* Heading = Cast<UTextBlock>(ServiceScreen->GetWidgetFromName(TEXT("DialoguePanelHeading"))); Heading && ActiveService.IsValid())
        Heading->SetText(ActiveService->DisplayName);
    if (auto* B = Cast<UButton>(ServiceScreen->GetWidgetFromName(TEXT("LeaveResponseButton")))) B->OnClicked.AddUniqueDynamic(this, &ThisClass::CloseServiceScreen);
    if (auto* B = Cast<UButton>(ServiceScreen->GetWidgetFromName(TEXT("TradeResponseButton")))) B->OnClicked.AddUniqueDynamic(this, &ThisClass::OpenServiceTrade);
    if (auto* B = Cast<UButton>(ServiceScreen->GetWidgetFromName(TEXT("UpgradeResponseButton")))) B->OnClicked.AddUniqueDynamic(this, &ThisClass::OpenServiceForge);
    if (auto* B = Cast<UButton>(ServiceScreen->GetWidgetFromName(TEXT("RumourResponseButton")))) B->OnClicked.AddUniqueDynamic(this, &ThisClass::PlayServiceRumour);
    // The finished UI remains authored in its own blueprint; bindings are per-instance only.
    StopPointerActionsForDebugUI();
    if (const auto* PlayerCharacter = Cast<AUmbraPlayerCharacter>(GetPawn()))
        if (auto* ASC = Cast<UUmbraAbilitySystemComponent>(PlayerCharacter->GetAbilitySystemComponent())) ASC->ClearAbilityInput();
    FInputModeGameAndUI Mode;
    Mode.SetWidgetToFocus(ServiceScreen->TakeWidget());
    Mode.SetHideCursorDuringCapture(false);
    SetInputMode(Mode);
    UpdatePointerFeedback();
}

void AUmbraPlayerController::CloseServiceScreen()
{
    auto* Service = ActiveService.Get();
    if (auto* Menu = Cast<UUmbraCharacterMenu>(ServiceScreen)) Menu->SetMenuOpen(false);
    if (ServiceScreen) ServiceScreen->RemoveFromParent();
    ServiceScreen = nullptr;
    UpdateDialogueHUDVisibility(false);
    ActiveService.Reset();
    PendingService.Reset();
    if (Service)
    {
        Service->SetConversationActive(nullptr);
        Service->PlayServiceVoice(Service->FarewellVoice);
        Service->BP_ServiceClosed(this);
    }
    if (IsLocalPlayerController())
    {
        FInputModeGameAndUI Mode;
        Mode.SetHideCursorDuringCapture(false);
        SetInputMode(Mode);
        UWidgetBlueprintLibrary::SetFocusToGameViewport();
    }
}

void AUmbraPlayerController::UpdateDialogueHUDVisibility(bool bDialogueOpen)
{
    // Dialogue and trade share the saved visibility, including direct transitions between them.
    const auto Update = [bDialogueOpen](UUserWidget* Widget, TOptional<ESlateVisibility>& Previous)
    {
        if (IsValid(Widget))
        {
            if (bDialogueOpen)
            {
                if (!Previous.IsSet()) Previous = Widget->GetVisibility();
                Widget->SetVisibility(ESlateVisibility::Collapsed);
            }
            else if (Previous.IsSet()) Widget->SetVisibility(Previous.GetValue());
        }
        if (!bDialogueOpen) Previous.Reset();
    };
    Update(CombatHUD, CombatHUDVisibilityBeforeDialogue);
    Update(SkillBar, SkillBarVisibilityBeforeDialogue);
}

void AUmbraPlayerController::OpenServiceTrade()
{
    if (auto* Service = ActiveService.Get()) { Service->PlayServiceVoice(Service->ResponseVoice); ShowServiceScreen(Service->TradeWidgetClass); }
}
void AUmbraPlayerController::OpenServiceForge()
{
    if (auto* Service = ActiveService.Get()) { Service->PlayServiceVoice(Service->ResponseVoice); ShowServiceScreen(Service->ForgeWidgetClass); }
}
void AUmbraPlayerController::PlayServiceRumour()
{
    if (auto* Service = ActiveService.Get()) Service->PlayServiceVoice(Service->ResponseVoice);
    if (ServiceScreen)
        if (auto* Body = Cast<UTextBlock>(ServiceScreen->GetWidgetFromName(TEXT("DialogueBody"))))
            Body->SetText(NSLOCTEXT("Service", "Rumour", "外面的道路并不太平。出发前检查装备吧，旁边的铁砧可以查看武器强化。"));
}

void AUmbraPlayerController::RequestMerchantStock(AUmbraServiceActor* Merchant, FGuid Session)
{ ServerMerchantStock(Merchant, Session); }
void AUmbraPlayerController::SubmitMerchantTrade(AUmbraServiceActor* Merchant, FGuid Session, int32 PlayerRevision, int32 MerchantRevision,
    const TArray<FUmbraTradeLine>& PlayerOffer, const TArray<FUmbraTradeLine>& MerchantOffer)
{ ServerMerchantTrade(Merchant, Session, PlayerRevision, MerchantRevision, PlayerOffer, MerchantOffer); }
void AUmbraPlayerController::ServerMerchantStock_Implementation(AUmbraServiceActor* Merchant, FGuid Session)
{
    auto* PS = GetPlayerState<AUmbraPlayerState>();
    const bool Valid = Session.IsValid() && PS && PS->GetOwner() == this && IsValid(Merchant) && Merchant->TradeWidgetClass
        && Merchant->MerchantInventory && CanPickupItems() && Merchant->IsInInteractionRange(GetPawn());
    ClientMerchantStock(Session, Valid ? EUmbraTradeResult::InvalidOffer : EUmbraTradeResult::InvalidContext,
        Valid ? PS->GetInventoryComponent()->GetSnapshot() : FUmbraInventorySnapshot(),
        Valid ? Merchant->MerchantInventory->GetSnapshot() : FUmbraInventorySnapshot());
}
void AUmbraPlayerController::ServerMerchantTrade_Implementation(AUmbraServiceActor* Merchant, FGuid Session, int32 PlayerRevision, int32 MerchantRevision,
    const TArray<FUmbraTradeLine>& PlayerOffer, const TArray<FUmbraTradeLine>& MerchantOffer)
{
    auto* PS = GetPlayerState<AUmbraPlayerState>();
    const bool Valid = Session.IsValid() && PS && PS->GetOwner() == this && IsValid(Merchant) && Merchant->TradeWidgetClass
        && Merchant->MerchantInventory && CanPickupItems() && Merchant->IsInInteractionRange(GetPawn());
    auto Result = EUmbraTradeResult::InvalidContext;
    if (Valid) Result = UUmbraTradeRules::Commit(PS->GetInventoryComponent(), Merchant->MerchantInventory, PlayerRevision, MerchantRevision, PlayerOffer, MerchantOffer);
    ClientMerchantStock(Session, Result, Valid ? PS->GetInventoryComponent()->GetSnapshot() : FUmbraInventorySnapshot(),
        Valid ? Merchant->MerchantInventory->GetSnapshot() : FUmbraInventorySnapshot());
}
void AUmbraPlayerController::ClientMerchantStock_Implementation(FGuid Session, EUmbraTradeResult Result, FUmbraInventorySnapshot PlayerSnapshot, FUmbraInventorySnapshot MerchantSnapshot)
{
    if (auto* Trade = Cast<UUmbraTradeMenu>(ServiceScreen)) Trade->ReceiveStock(Session, Result, PlayerSnapshot, MerchantSnapshot);
}

void AUmbraPlayerController::SubmitForgeUpgrade(AUmbraServiceActor* Forge, FGuid Session, FGuid Item, int32 Revision)
{ ServerForgeUpgrade(Forge,Session,Item,Revision); }
void AUmbraPlayerController::ServerForgeUpgrade_Implementation(AUmbraServiceActor* Forge, FGuid Session, FGuid Item, int32 Revision)
{
    auto* PS=GetPlayerState<AUmbraPlayerState>();
    const bool Valid=Session.IsValid() && PS && PS->GetOwner()==this && IsValid(Forge) && CanPickupItems()
        && Forge->IsInInteractionRange(GetPawn())
        && ((Forge->ForgeWidgetClass && Forge->ForgeWidgetClass->IsChildOf(UUmbraForgeMenu::StaticClass()))
            || (Forge->ServiceWidgetClass && Forge->ServiceWidgetClass->IsChildOf(UUmbraForgeMenu::StaticClass())));
    ClientForgeUpgrade(Session,Valid?UUmbraUpgradeRules::Commit(PS->GetInventoryComponent(),Item,Revision):EUmbraUpgradeResult::InvalidContext);
}
void AUmbraPlayerController::ClientForgeUpgrade_Implementation(FGuid Session, EUmbraUpgradeResult Result)
{
    if(auto* Forge=Cast<UUmbraForgeMenu>(ServiceScreen))Forge->ReceiveUpgrade(Session,Result);
}
