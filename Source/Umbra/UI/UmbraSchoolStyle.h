#pragma once
#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "Items/UmbraWeaponProfile.h"
#include "UI/UmbraSchoolBanner.h"
#include "UmbraSchoolStyle.generated.h"

/** Shared presentation palette. Never changes school selection or combat values. */
UCLASS(Config=Game, DefaultConfig, meta=(DisplayName="Umbra Element Colors"))
class UMBRA_API UUmbraSchoolStyle : public UDeveloperSettings
{
	GENERATED_BODY()
public:
	UPROPERTY(Config, EditAnywhere, Category="Elements") FLinearColor Fire = FLinearColor(FColor::FromHex(TEXT("FF693FFF")));
	UPROPERTY(Config, EditAnywhere, Category="Elements") FLinearColor Lightning = FLinearColor(FColor::FromHex(TEXT("CDB7F0FF")));
	UPROPERTY(Config, EditAnywhere, Category="Elements") FLinearColor Cold = FLinearColor(FColor::FromHex(TEXT("72DFFFFF")));
	UPROPERTY(Config, EditAnywhere, Category="Elements") FLinearColor Radiant = FLinearColor(FColor::FromHex(TEXT("FFF1BDFF")));
	UPROPERTY(Config, EditAnywhere, Category="Elements") FLinearColor Poison = FLinearColor(FColor::FromHex(TEXT("85DF60FF")));
	UPROPERTY(Config, EditAnywhere, Category="Elements") FLinearColor Shadow = FLinearColor(FColor::FromHex(TEXT("BC83F3FF")));
	FLinearColor Color(EUmbraWeaponDamageType Element) const
	{
		switch(Element) {
		case EUmbraWeaponDamageType::Fire: return Fire;
		case EUmbraWeaponDamageType::Lightning:
            if(const auto* Styles=LoadObject<UUmbraSchoolBannerStyles>(nullptr,TEXT("/Game/UI/Skills/DA_SchoolBannerStyles.DA_SchoolBannerStyles")))
                if(const auto* Style=Styles->Schools.Find(Element))return Style->EmblemColor;
            return Lightning;
		case EUmbraWeaponDamageType::Cold: return Cold;
		case EUmbraWeaponDamageType::Radiant: return Radiant;
		case EUmbraWeaponDamageType::Poison: return Poison;
		case EUmbraWeaponDamageType::Shadow: return Shadow;
		default: return FLinearColor::White; }
	}
};
