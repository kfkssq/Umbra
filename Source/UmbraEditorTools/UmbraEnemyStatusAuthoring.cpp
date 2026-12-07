#include "UmbraSkillEditorLibrary.h"
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetTree.h"
#include "Components/SizeBox.h"
#include "Components/SizeBoxSlot.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Border.h"
#include "Components/Image.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "Engine/World.h"
#include "NiagaraSystem.h"
#include "NiagaraEmitter.h"
#include "NiagaraScript.h"
#include "UObject/UObjectHash.h"
#include "Skills/UmbraSweepDefinition.h"

bool UUmbraSkillEditorLibrary::ApplyStatusDamageAudioTestHit(AActor* Source, AActor* Target, int32 ElementIndex)
{
    if (!Source || !Target || Target->GetWorld()->WorldType != EWorldType::PIE
        || (ElementIndex != 3 && ElementIndex != 7)) return false;
    // Unlike the tag-only VFX fixture, supply an authored skill payload so real
    // status DOT is created. Transient: never changes production skill assets.
    auto* Definition = NewObject<UUmbraSweepDefinition>(Source);
    Definition->StatusDamageBase = FScalableFloat(10.f);
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill); Hit.SkillDefinition = Definition;
    Hit.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels; Hit.Config.Typed.bCanCritical = false;
    auto& Channel = Hit.Config.Typed.Channels.AddDefaulted_GetRef();
    Channel.Type = EUmbraWeaponDamageType(ElementIndex); Channel.BaseDamage = 1.f;
    Channel.AbilityPowerCoefficient = .1f;
    return UmbraDamage::Apply(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Source),
        UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target), Hit);
}

FString UUmbraSkillEditorLibrary::ConfigureBurningStatusPreview()
{
    auto* System=LoadObject<UNiagaraSystem>(nullptr,TEXT("/Game/Combat/Elements/NS_BurningStatus_Preview"));
    if (!System) return TEXT("Missing preview copy");
    System->Modify();
    FString Report;
    TArray<UObject*> Objects; GetObjectsWithOuter(System,Objects,true);
    // Long-lived candidate sprites allow review of attachment and scale. Production
    // binding still requires review; this does not change damage or GE duration.
    for (auto* Object:Objects) if (auto* Script=Cast<UNiagaraScript>(Object))
    {
        TArray<FNiagaraVariable> Variables; Script->RapidIterationParameters.GetParameters(Variables);
        for (const auto& Variable:Variables)
        {
            if (Variable.GetType()!=FNiagaraTypeDefinition::GetFloatDef()) continue;
            const FString Name=Variable.GetName().ToString();
            if (!Name.EndsWith(TEXT("Loop Duration")) && !Name.EndsWith(TEXT(".Lifetime"))) continue;
            const float Seconds=60.f;
            Script->Modify(); Script->RapidIterationParameters.SetParameterData(reinterpret_cast<const uint8*>(&Seconds),Variable);
            Report+=Name+TEXT("=60s\n");
        }
    }
    for (auto& Handle:System->GetEmitterHandles()) if (auto* Data=Handle.GetEmitterData()) Data->bLocalSpace=true;
    System->RequestCompile(false); System->WaitForCompilationComplete(); System->MarkPackageDirty();
    return Report;
}

bool UUmbraSkillEditorLibrary::ConfigureEnemyStatusIcons(UTexture2D* Burning, UTexture2D* Frozen, UTexture2D* Poisoned)
{
    auto* BP = LoadObject<UWidgetBlueprint>(nullptr, TEXT("/Game/UI/Enemy/WBP_EnemyHealthBar_01"));
    if (!BP || !Burning || !Frozen || !Poisoned) return false;
    auto* Tree = BP->WidgetTree.Get();
    auto* Root = Cast<USizeBox>(Tree->RootWidget);
    if (!Root || !Tree->FindWidget(TEXT("EnemyVitalsFrame"))) return false;
    // Explicit initial authoring only: do not overwrite later Designer adjustments.
    if (Tree->FindWidget(TEXT("OverheadStatuses"))) return true;
    auto* Vitals = Root->GetContent();
    Vitals->RemoveFromParent();
    Root->SetHeightOverride(46.f);
    auto* Layout = Tree->ConstructWidget<UOverlay>(UOverlay::StaticClass(), TEXT("OverheadLayout"));
    Root->AddChild(Layout);
    auto* VitalsSize = Tree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("OverheadVitalsSize"));
    VitalsSize->SetHeightOverride(18.f);
    VitalsSize->AddChild(Vitals);
    auto* VitalsSlot = Layout->AddChildToOverlay(VitalsSize);
    VitalsSlot->SetHorizontalAlignment(HAlign_Fill);
    VitalsSlot->SetVerticalAlignment(VAlign_Bottom);
    // Reserve 28 px even when empty, so status changes never move the health bar.
    auto* Row = Tree->ConstructWidget<UHorizontalBox>(UHorizontalBox::StaticClass(), TEXT("OverheadStatuses"));
    auto* RowSlot = Layout->AddChildToOverlay(Row);
    RowSlot->SetHorizontalAlignment(HAlign_Center);
    RowSlot->SetVerticalAlignment(VAlign_Top);
    const TCHAR* Names[] = {TEXT("OverheadBurning"), TEXT("OverheadFrozen"), TEXT("OverheadPoisoned")};
    UTexture2D* Textures[] = {Burning, Frozen, Poisoned};
    const FLinearColor Colors[] = {FLinearColor(1.f,.38f,.06f), FLinearColor(.45f,.8f,1.f), FLinearColor(.35f,1.f,.16f)};
    for (int32 I=0; I<3; ++I)
    {
        auto* Size = Tree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), Names[I]);
        Size->SetWidthOverride(22.f); Size->SetHeightOverride(22.f);
        Row->AddChildToHorizontalBox(Size)->SetPadding(FMargin(2.f,0.f));
        auto* Back = Tree->ConstructWidget<UBorder>(UBorder::StaticClass(), FName(FString(Names[I])+TEXT("Backing")));
        Back->SetBrush(FSlateRoundedBoxBrush(FLinearColor(.008f,.01f,.012f,.85f),3.f));
        Back->SetPadding(FMargin(1.f));
        Size->AddChild(Back);
        auto* Icon = Tree->ConstructWidget<UImage>(UImage::StaticClass(), FName(FString(Names[I])+TEXT("Icon")));
        Icon->SetBrushFromTexture(Textures[I]); Icon->SetColorAndOpacity(Colors[I]);
        Back->AddChild(Icon);
        Size->SetVisibility(ESlateVisibility::Collapsed);
    }
    Row->SetVisibility(ESlateVisibility::Collapsed);
    BP->ForEachSourceWidget([BP](UWidget* W){if(!BP->WidgetVariableNameToGuidMap.Contains(W->GetFName()))BP->OnVariableAdded(W->GetFName());});
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    return SaveAuthoredWidget(BP);
}

bool UUmbraSkillEditorLibrary::ApplyElementalStatusTestHit(AActor* Source, AActor* Target, float Amount, int32 ElementIndex)
{
    if (!Source || !Target || Target->GetWorld()->WorldType != EWorldType::PIE || !FMath::IsFinite(Amount) || Amount < 0.f
        || (ElementIndex != 3 && ElementIndex != 5 && ElementIndex != 7)) return false;
    // This fixture tests elemental status delivery; unenchanted basic attacks are ineligible.
    FUmbraDamageRequest Hit(EUmbraDamageSource::Skill);
    Hit.Config.Typed.Model=EUmbraDamageModel::ExplicitChannels; Hit.Config.Typed.bCanCritical=false;
    auto& Channel=Hit.Config.Typed.Channels.AddDefaulted_GetRef();
    Channel.Type=EUmbraWeaponDamageType(ElementIndex); Channel.BaseDamage=Amount;
    return UmbraDamage::Apply(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Source),UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target),Hit);
}
