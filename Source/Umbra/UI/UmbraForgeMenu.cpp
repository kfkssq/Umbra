#include "UI/UmbraForgeMenu.h"
#include "UmbraPlayerController.h"
#include "Interaction/UmbraServiceActor.h"
#include "Components/Button.h"
#include "Components/CanvasPanel.h"
#include "Components/TextBlock.h"
#include "Components/WidgetSwitcher.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "Blueprint/WidgetTree.h"
#include "Components/SizeBox.h"
#include "Components/OverlaySlot.h"
#include "Components/Image.h"
#include "Components/ScrollBox.h"
#include "UI/Inventory/UmbraInventoryMenu.h"
#include "UI/Inventory/UmbraInventorySlot.h"
#include "Items/UmbraItemTooltipData.h"
#include "UI/Items/UmbraTooltipKeyValueEntry.h"

void UUmbraForgeMenu::NativePreConstruct()
{
    Super::NativePreConstruct();
    // Change only this embedded instance's layout, never the shared equipment asset or its scale.
    if (ForgeEquipment && ForgeEquipment->WidgetTree)
    {
        // The forge owns its frame style; preserve the shared character asset and portrait contents.
        if(WidgetTree->FindWidget(TEXT("ForgeEquipmentFrame")))
            if(auto* Frame=ForgeEquipment->WidgetTree->FindWidget(TEXT("Image_40"))) Frame->SetVisibility(ESlateVisibility::Collapsed);
        if(auto* Root=Cast<USizeBox>(ForgeEquipment->WidgetTree->RootWidget)) Root->SetHeightOverride(EquipmentLayoutHeight);
        if(auto* Portrait=Cast<USizeBox>(ForgeEquipment->WidgetTree->FindWidget(TEXT("SizeBox_60"))))
        {
            Portrait->SetHeightOverride(1500);
            if(auto* PortraitSlot=Cast<UOverlaySlot>(Portrait->Slot)) PortraitSlot->SetVerticalAlignment(VAlign_Center);
        }
    }
}

void UUmbraForgeMenu::NativeConstruct()
{
    Super::NativeConstruct();
    MasterworkingButton->OnClicked.AddUniqueDynamic(this,&ThisClass::ShowMasterworking);
    TemperingButton->OnClicked.AddUniqueDynamic(this,&ThisClass::ShowTempering);
    AttributesButton->OnClicked.AddUniqueDynamic(this,&ThisClass::ToggleDetails);
    CloseAttributesButton->OnClicked.AddUniqueDynamic(this,&ThisClass::CloseDetails);
    if(auto* Button=Cast<UButton>(GetWidgetFromName(TEXT("UpgradeButton"))))Button->OnClicked.AddUniqueDynamic(this,&ThisClass::UpgradeSelected);
    SelectPage(0);CloseDetails();RefreshIdentity();
    // Like the existing progression HUD, tolerate late/replaced PlayerState and name replication.
    GetWorld()->GetTimerManager().SetTimer(IdentityTimer,this,&ThisClass::RefreshIdentity,.25f,true);
}
void UUmbraForgeMenu::NativeDestruct()
{
    GetWorld()->GetTimerManager().ClearTimer(IdentityTimer);
    if(auto* Button=Cast<UButton>(GetWidgetFromName(TEXT("UpgradeButton"))))Button->OnClicked.RemoveDynamic(this,&ThisClass::UpgradeSelected);
    MasterworkingButton->OnClicked.RemoveDynamic(this,&ThisClass::ShowMasterworking);
    TemperingButton->OnClicked.RemoveDynamic(this,&ThisClass::ShowTempering);
    AttributesButton->OnClicked.RemoveDynamic(this,&ThisClass::ToggleDetails);
    CloseAttributesButton->OnClicked.RemoveDynamic(this,&ThisClass::CloseDetails);
    Super::NativeDestruct();
}
void UUmbraForgeMenu::RefreshIdentity()
{
    const auto* PS=GetOwningPlayerState<AUmbraPlayerState>();
    const auto* Progression=PS?PS->GetProgressionComponent():nullptr;
    ForgeCharacterName->SetText(!CharacterNameOverride.IsEmpty()?CharacterNameOverride:
        PS&&!PS->GetPlayerName().IsEmpty()?FText::FromString(PS->GetPlayerName()):NSLOCTEXT("Forge","Traveller","旅者"));
    ForgeCharacterLevel->SetText(FText::Format(NSLOCTEXT("Forge","Level","等级 {0}"),Progression?FText::AsNumber(Progression->Level):FText::FromString(TEXT("—"))));
    RefreshSelectedItem();
}

void UUmbraForgeMenu::SetRows(bool bTempering,const TArray<FUmbraForgeAffixChange>& Rows)
{
    auto* List=bTempering?TemperAffixList.Get():MasterworkAffixList.Get();
    if(!List||!AffixRowClass)return;
    List->ClearChildren();
    for(const auto& Data:Rows)
    {
        auto* Row=CreateWidget<UUmbraForgeAffixRow>(GetOwningPlayer(),AffixRowClass);
        List->AddChild(Row);Row->SetChange(Data);
    }
}

void UUmbraForgeMenu::RefreshSelectedItem()
{
    if(!ForgeBackpack)return;
    const auto* Cell=ForgeBackpack->GetInventorySlot(ForgeBackpack->GetSelectedSlotIndex());
    const auto* PS=GetOwningPlayerState<AUmbraPlayerState>();
    const auto* Inventory=PS?PS->GetInventoryComponent():nullptr;
    FUmbraItemTooltipData Data; FUmbraEquipmentItemDisplay Display;
    if(Cell && Inventory && Cell->IsFromInventorySnapshot())
    {
        Display=Cell->GetItemDisplay();
        Data=UUmbraItemTooltipDataBuilder::FromInventory(Inventory->GetSnapshot(),Cell->GetSlotIndex(),
            Display.InstanceId,Cast<UUmbraItemDefinition>(Display.Item),PS->GetEquipmentComponent(),false,EUmbraEquipmentSlot::MainHand);
    }
    const bool bValid=Data.bValid && Data.ItemDefinition && Data.ItemDefinition->bEquippingEnabled && !Data.ItemDefinition->GetAllowedEquipmentSlots().IsEmpty();
    if(!bValid){Data=FUmbraItemTooltipData();Display=FUmbraEquipmentItemDisplay();}
    FString Fingerprint=bValid?Data.InstanceId.ToString()+Data.DisplayName.ToString()+Data.TotalDamageText.ToString():TEXT("empty");
    for(const auto& Entry:Data.AffixEntries)Fingerprint+=Entry.DisplayName.ToString()+Entry.ValueText.ToString();
    if(Fingerprint==SelectedFingerprint){if(Inventory)RefreshUpgrade(Inventory->GetSnapshot());return;}
    SelectedFingerprint=Fingerprint;SelectedInstance=Data.InstanceId;
    TArray<FUmbraForgeAffixChange> Rows;
    for(const auto& Entry:Data.AffixEntries)
    {FUmbraForgeAffixChange Row;Row.Label=Entry.DisplayName;Row.Before=Entry.ValueText;Rows.Add(Row);}
    if(Rows.IsEmpty())
    {FUmbraForgeAffixChange Row;Row.Label=bValid?NSLOCTEXT("Forge","NoAffixes","无可显示词缀"):NSLOCTEXT("Forge","EmptyAffixes","词缀");Rows.Add(Row);}
    for(int Mode=0;Mode<2;++Mode)
    {
        const FString Prefix=Mode?TEXT("Temper"):TEXT("Masterwork");
        auto* Background=Cast<UImage>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("ItemFrameInventoryBackground")))));
        auto* Frame=Cast<UImage>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("ItemFrame")))));
        auto* Icon=Cast<UImage>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("ItemIcon")))));
        auto& Visual=Mode?TemperVisual:MasterworkVisual;
        Visual.CaptureDefaults(Background,Frame);Visual.Apply(Display,Icon,Background,Frame);
        if(auto* Title=Cast<UTextBlock>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("ItemTitle"))))))
            Title->SetText(bValid?Data.DisplayName:Mode?NSLOCTEXT("Forge","TemperItem","待回火物品"):NSLOCTEXT("Forge","MasterworkItem","待强化物品"));
        if(auto* Status=Cast<UTextBlock>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("ComparisonStatus"))))))
            Status->SetText(bValid?NSLOCTEXT("Forge","CurrentAffixes","当前词缀 · 待预览"):NSLOCTEXT("Forge","NoItem","尚未放入物品"));
        if(auto* Heading=Cast<UTextBlock>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("AfterHeading"))))))
            Heading->SetText(Mode?NSLOCTEXT("Forge","AfterTemper","回火后"):NSLOCTEXT("Forge","AfterMasterwork","精铸后"));
        SetRows(Mode!=0,Rows);
    }
    if(Inventory)RefreshUpgrade(Inventory->GetSnapshot());
}

bool UUmbraForgeMenu::ShowAffixComparison(bool bTempering,FGuid ExpectedInstance,
    const TArray<FUmbraForgeAffixChange>& Changes,FText Status,bool bResult)
{
    RefreshSelectedItem();
    if(!ExpectedInstance.IsValid()||ExpectedInstance!=SelectedInstance)return false;
    SetRows(bTempering,Changes);
    const FString Prefix=bTempering?TEXT("Temper"):TEXT("Masterwork");
    if(auto* Text=Cast<UTextBlock>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("ComparisonStatus"))))))Text->SetText(Status);
    if(auto* Text=Cast<UTextBlock>(WidgetTree->FindWidget(FName(*(Prefix+TEXT("AfterHeading"))))))
        Text->SetText(bResult?NSLOCTEXT("Forge","ActualResult","本次结果"):NSLOCTEXT("Forge","PreviewResult","结果预览"));
    return true;
}
void UUmbraForgeMenu::SelectPage(int32 Index)
{
    ForgePageSwitcher->SetActiveWidgetIndex(Index);
    MasterworkingButton->SetColorAndOpacity(Index==0?FLinearColor(1,.8f,.45f):FLinearColor::White);
    TemperingButton->SetColorAndOpacity(Index==1?FLinearColor(1,.8f,.45f):FLinearColor::White);
}
void UUmbraForgeMenu::ShowMasterworking(){SelectPage(0);}
void UUmbraForgeMenu::ShowTempering(){SelectPage(1);}
void UUmbraForgeMenu::ToggleDetails()
{
    SecondaryAttributesDrawer->SetVisibility(SecondaryAttributesDrawer->GetVisibility()==ESlateVisibility::Collapsed?ESlateVisibility::SelfHitTestInvisible:ESlateVisibility::Collapsed);
}
void UUmbraForgeMenu::CloseDetails(){SecondaryAttributesDrawer->SetVisibility(ESlateVisibility::Collapsed);}

void UUmbraForgeMenu::InitializeForge(AUmbraServiceActor* Service)
{
    ForgeService=Service;ForgeSession=FGuid::NewGuid();bUpgradePending=false;RefreshSelectedItem();
}
void UUmbraForgeMenu::UpgradeSelected()
{
    if(bUpgradePending || CurrentQuote.Result!=EUmbraUpgradeResult::Ready)return;
    if(auto* PC=Cast<AUmbraPlayerController>(GetOwningPlayer()))
    {
        bUpgradePending=true;
        if(auto* Button=Cast<UButton>(GetWidgetFromName(TEXT("UpgradeButton"))))Button->SetIsEnabled(false);
        PC->SubmitForgeUpgrade(ForgeService.Get(),ForgeSession,CurrentQuote.InstanceId,CurrentQuote.Revision);
    }
}
void UUmbraForgeMenu::ReceiveUpgrade(FGuid Session, EUmbraUpgradeResult Result)
{
    if(Session!=ForgeSession)return;
    bUpgradePending=false;SelectedFingerprint.Empty();RefreshSelectedItem();
    if(Result!=EUmbraUpgradeResult::Success)
        if(auto* Rank=Cast<UTextBlock>(GetWidgetFromName(TEXT("UpgradeRankPreview"))))Rank->SetText(UUmbraUpgradeRules::Message(Result));
}
void UUmbraForgeMenu::RefreshUpgrade(const FUmbraInventorySnapshot& Snapshot)
{
    CurrentQuote=UUmbraUpgradeRules::Quote(Snapshot,SelectedInstance);
    const auto& Q=CurrentQuote;
    for(const TCHAR* Name:{TEXT("MasterworkPrimaryDamage"),TEXT("MasterworkPrimaryArmor"),TEXT("MasterworkPrimaryResistance")})
        if(auto* Row=GetWidgetFromName(FName(*(FString(Name)+TEXT("Table")))))Row->SetVisibility(ESlateVisibility::Collapsed);
    if(auto* Button=Cast<UButton>(GetWidgetFromName(TEXT("UpgradeButton"))))Button->SetIsEnabled(!bUpgradePending && ForgeService.IsValid() && Q.Result==EUmbraUpgradeResult::Ready);
    if(auto* Status=Cast<UTextBlock>(GetWidgetFromName(TEXT("MasterworkComparisonStatus"))))
    {
        Status->SetVisibility(ESlateVisibility::HitTestInvisible);
        Status->SetText(bUpgradePending?FText::FromString(TEXT("强化中…")):UUmbraUpgradeRules::Message(Q.Result));
    }
    const auto SetText=[&](const TCHAR* Name,const FText& Text){if(auto* W=Cast<UTextBlock>(GetWidgetFromName(Name)))W->SetText(Text);};
    SetText(TEXT("MasterworkCostQuantity0"),Q.Material?FText::AsNumber(Q.MaterialRequired):FText::FromString(TEXT("—")));
    SetText(TEXT("MasterworkCostQuantity3"),Q.GoldRequired?FText::AsNumber(Q.GoldRequired):FText::FromString(TEXT("—")));
    if(auto* Gold=GetWidgetFromName(TEXT("MasterworkCostSlot3")))Gold->SetToolTipText(FText::Format(FText::FromString(TEXT("金币：{0} / {1}")),FText::AsNumber(Q.GoldOwned),FText::AsNumber(Q.GoldRequired)));
    if(auto* Icon=Cast<UImage>(GetWidgetFromName(TEXT("MasterworkMaterialIcon"))))
    { Icon->SetBrushFromTexture(Q.Material?Q.Material->Icon.Get():nullptr);Icon->SetVisibility(Q.Material?ESlateVisibility::Visible:ESlateVisibility::Hidden);Icon->SetToolTipText(Q.Material?FText::Format(FText::FromString(TEXT("{0}：{1} / {2}")),Q.Material->DisplayName,FText::AsNumber(Q.MaterialOwned),FText::AsNumber(Q.MaterialRequired)):FText::GetEmpty()); }
    const auto* Entry=Snapshot.Items.FindByPredicate([&](const auto& E){return E.InstanceId==SelectedInstance;});
    if(!Entry || !UUmbraUpgradeRules::Eligible(Entry->GetInstance())){SetText(TEXT("UpgradeRankPreview"),FText::FromString(TEXT("—")));return;}
    auto After=Snapshot;
    auto* Next=After.Items.FindByPredicate([&](const auto& E){return E.InstanceId==SelectedInstance;});
    auto Item=Entry->GetInstance();const int32 Old=Item.UpgradeLevel;
    Item.UpgradeLevel=FMath::Min(Old+1,UUmbraUpgradeRules::MaximumLevel);Next->SetInstance(Item);
    const auto BeforeData=UUmbraItemTooltipDataBuilder::FromInventory(Snapshot,Entry->SlotIndex,SelectedInstance,Item.Definition,nullptr,false,EUmbraEquipmentSlot::MainHand);
    const auto AfterData=UUmbraItemTooltipDataBuilder::FromInventory(After,Entry->SlotIndex,SelectedInstance,Item.Definition,nullptr,false,EUmbraEquipmentSlot::MainHand);
    // Tooltip data owns formatting; the authored table owns layout and icons.
    const auto SetPrimary=[&](const TCHAR* Name,const FText& Label,const FText& Before,const FText& AfterValue,FName Attribute)
    {
        const FString Prefix=Name;
        if(auto* Row=GetWidgetFromName(FName(*(Prefix+TEXT("Table")))))
        {
            Row->SetVisibility(ESlateVisibility::HitTestInvisible);
            SetText(*(Prefix+TEXT("Label")),Label);
            SetText(*(Prefix+TEXT("Before")),Before);
            SetText(*(Prefix+TEXT("After")),AfterValue);
            if(auto* Value=Cast<UTextBlock>(GetWidgetFromName(FName(*(Prefix+TEXT("After"))))))
                if(auto* Current=Cast<UTextBlock>(GetWidgetFromName(FName(*(Prefix+TEXT("Before"))))))
                    Value->SetColorAndOpacity(Before.EqualTo(AfterValue)?Current->GetColorAndOpacity():FSlateColor(FLinearColor(.35f,.8f,.4f)));
            if(auto* Status=GetWidgetFromName(TEXT("MasterworkComparisonStatus")))Status->SetVisibility(ESlateVisibility::Collapsed);
        }
    };
    if(Item.Definition->Weapon)SetPrimary(TEXT("MasterworkPrimaryDamage"),FText::FromString(TEXT("伤害")),BeforeData.TotalDamageText,AfterData.TotalDamageText,NAME_None);
    else for(const auto& Defense:BeforeData.DefenseEntries)
    {
        const auto* NextDefense=AfterData.DefenseEntries.FindByPredicate([&](const auto& D){return D.AttributeId==Defense.AttributeId;});
        if(NextDefense && (Defense.AttributeId==TEXT("Armor") || Defense.AttributeId==TEXT("MagicResistance")))
            SetPrimary(Defense.AttributeId==TEXT("Armor")?TEXT("MasterworkPrimaryArmor"):TEXT("MasterworkPrimaryResistance"),Defense.LabelText,Defense.ValueText,NextDefense->ValueText,Defense.AttributeId);
    }
    FString Rank=FString::Printf(TEXT("+%d → +%d / 25"),Old,Item.UpgradeLevel);
    if(Q.Result!=EUmbraUpgradeResult::Ready)Rank+=TEXT(" · ")+UUmbraUpgradeRules::Message(Q.Result).ToString();
    SetText(TEXT("UpgradeRankPreview"),FText::FromString(Rank));
    TArray<FUmbraForgeAffixChange> Rows;
    for(int32 I=0;I<BeforeData.AffixEntries.Num() && I<AfterData.AffixEntries.Num();++I)
    {
        FUmbraForgeAffixChange Row;Row.Label=BeforeData.AffixEntries[I].DisplayName;Row.Before=BeforeData.AffixEntries[I].ValueText;Row.After=AfterData.AffixEntries[I].ValueText;
        Row.Change=Row.Before.EqualTo(Row.After)?EUmbraForgeChangeKind::Unchanged:EUmbraForgeChangeKind::Improved;Rows.Add(Row);
    }
    SetRows(false,Rows);
}
