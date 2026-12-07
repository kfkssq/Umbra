#include "UI/UmbraForgeAffixRow.h"
#include "Components/TextBlock.h"

void UUmbraForgeAffixRow::SetChange(const FUmbraForgeAffixChange& Data)
{
    AffixLabel->SetText(Data.Label);
    AffixLabel->SetToolTipText(Data.Label);
    BeforeValue->SetToolTipText(Data.Before);
    AfterValue->SetToolTipText(Data.After);
    BeforeValue->SetText(Data.Before.IsEmpty()?FText::FromString(TEXT("—")):Data.Before);
    AfterValue->SetText(Data.Change==EUmbraForgeChangeKind::Pending?NSLOCTEXT("Forge","Pending","待预览"):
        Data.After.IsEmpty()?FText::FromString(TEXT("—")):Data.After);
    FLinearColor Color=NeutralColor; FString Marker=TEXT("→");
    switch(Data.Change)
    {
    case EUmbraForgeChangeKind::Improved: Color=ImprovedColor;Marker=TEXT("↑");break;
    case EUmbraForgeChangeKind::Reduced: Color=ReducedColor;Marker=TEXT("↓");break;
    case EUmbraForgeChangeKind::Added: Color=ImprovedColor;Marker=TEXT("＋");break;
    case EUmbraForgeChangeKind::Removed: Color=ReducedColor;Marker=TEXT("－");break;
    case EUmbraForgeChangeKind::Replaced: Color=ChangedColor;Marker=TEXT("→");break;
    case EUmbraForgeChangeKind::Unchanged: Marker=TEXT("＝");break;
    default:break;
    }
    ChangeMarker->SetText(FText::FromString(Marker));ChangeMarker->SetColorAndOpacity(Color);
    AfterValue->SetColorAndOpacity(Color);BeforeValue->SetColorAndOpacity(NeutralColor);
}
