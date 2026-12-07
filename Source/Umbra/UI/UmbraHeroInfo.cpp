#include "UI/UmbraHeroInfo.h"
#include "UI/UmbraPortrait.h"
#include "Player/UmbraPlayerState.h"
#include "Player/UmbraProgressionComponent.h"
#include "Components/TextBlock.h"
#include "Components/ProgressBar.h"
#include "Components/Image.h"
#include "Engine/World.h"
#include "TimerManager.h"

void UUmbraHeroInfo::NativeConstruct()
{
    Super::NativeConstruct();
    if (!bCachedPortraitBrush) if (auto* Image=Cast<UImage>(GetWidgetFromName(TEXT("CharacterPortrait"))))
    { AuthoredPortraitBrush=Image->GetBrush(); bCachedPortraitBrush=true; }
    RefreshIdentity();
    if(GetWorld()) GetWorld()->GetTimerManager().SetTimer(IdentityTimer,this,&ThisClass::RefreshIdentity,.2f,true);
}
void UUmbraHeroInfo::NativeDestruct()
{
    if(GetWorld()) GetWorld()->GetTimerManager().ClearTimer(IdentityTimer);
    Super::NativeDestruct();
}
void UUmbraHeroInfo::RefreshIdentity()
{
    const auto* State=GetOwningPlayerState<AUmbraPlayerState>();
    if (auto* Image=Cast<UImage>(GetWidgetFromName(TEXT("CharacterPortrait"))))
    {
        if (State && State->CharacterPortrait) UUmbraPortrait::ApplyTexture(Image,State->CharacterPortrait,State);
        else if (bCachedPortraitBrush) Image->SetBrush(AuthoredPortraitBrush);
    }
    const auto* Progress=State?State->GetProgressionComponent():nullptr;
    const FText Empty=FText::FromString(TEXT("—"));
    CharacterNameText->SetText(!State ? Empty : !State->CharacterDisplayName.IsEmpty()
        ? State->CharacterDisplayName : FText::FromString(State->GetPlayerName()));
    CharacterClassText->SetText(State && !State->CharacterClassName.IsEmpty() ? State->CharacterClassName : NSLOCTEXT("HeroInfo","NoClass","未选择职业"));
    CharacterLevelText->SetText(FText::Format(NSLOCTEXT("HeroInfo","Level","等级 {0}"),Progress?FText::AsNumber(Progress->Level):Empty));
    const int32 Required=Progress?Progress->GetRequiredExperience():0;
    CharacterExperienceText->SetText(!Progress ? Empty : Required<=0 ? NSLOCTEXT("HeroInfo","MaxLevel","已达最高等级")
        : FText::Format(NSLOCTEXT("HeroInfo","Experience","经验  {0} / {1}"),FText::AsNumber(Progress->Experience),FText::AsNumber(Required)));
    if (CharacterExperienceBar) CharacterExperienceBar->SetPercent(!Progress?0.f:Required>0?FMath::Clamp(float(Progress->Experience)/Required,0.f,1.f):1.f);
}
