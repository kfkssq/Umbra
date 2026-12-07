#include "Dungeon/UmbraDungeonDemo.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Loot/UmbraWorldItem.h"
#include "Loot/UmbraPotionPickup.h"
#include "Player/UmbraSurvivalComponent.h"
#include "GameFramework/PlayerState.h"
#include "Kismet/GameplayStatics.h"
#include "NavigationSystem.h"
#include "NavigationPath.h"
#include "GameFramework/PlayerController.h"
#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"
#include "Umbra.h"

UUmbraDungeonShrineEffect::UUmbraDungeonShrineEffect()
{
    DurationPolicy=EGameplayEffectDurationType::HasDuration;
    DurationMagnitude=FScalableFloat(60.f);
    FGameplayModifierInfo Modifier;
    Modifier.Attribute=UUmbraAttributeSet::GetArmorAttribute();
    Modifier.ModifierOp=EGameplayModOp::Additive;
    FSetByCallerFloat Magnitude;Magnitude.DataName=TEXT("DungeonArmor");
    Modifier.ModifierMagnitude=FGameplayEffectModifierMagnitude(Magnitude);
    Modifiers.Add(Modifier);
}
AUmbraDungeonDemo::AUmbraDungeonDemo()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
    PrimaryActorTick.bCanEverTick=true;
}
void AUmbraDungeonDemo::BeginPlay()
{
    Super::BeginPlay();Runs.SetNum(Encounters.Num());RewardInstances.SetNum(Interactions.Num());
    StartTime=GetWorld()->GetTimeSeconds();
    if(auto* C=IConsoleManager::Get().FindConsoleVariable(TEXT("umbra.Skills.IgnoreCooldowns")))
    {OldCooldownSetting=C->GetInt();C->Set(0,ECVF_SetByCode);}
    UE_LOG(LogUmbra,Log,TEXT("[NightDungeon] Started with real cooldowns; encounters=%d"),Encounters.Num());
}
void AUmbraDungeonDemo::ClearShrine()
{
    if(ShrineASC.IsValid() && ShrineHandle.IsValid()) ShrineASC->RemoveActiveGameplayEffect(ShrineHandle);
    ShrineHandle.Invalidate();ShrineASC.Reset();
}
void AUmbraDungeonDemo::EndPlay(EEndPlayReason::Type Reason)
{
    ClearShrine();
    if(auto* C=IConsoleManager::Get().FindConsoleVariable(TEXT("umbra.Skills.IgnoreCooldowns"))) C->Set(OldCooldownSetting,ECVF_SetByCode);
    if(GEngine){GEngine->RemoveOnScreenDebugMessage(83001);GEngine->RemoveOnScreenDebugMessage(83002);}
    Super::EndPlay(Reason);
}
bool AUmbraDungeonDemo::IsUnlocked(int32 Index) const
{
    return Interactions.IsValidIndex(Index) && (Interactions[Index].RequiredEncounter<0 || ClearedEncounters.Contains(Interactions[Index].RequiredEncounter));
}
int32 AUmbraDungeonDemo::NearestInteraction(const APawn* Player) const
{
    if(!Player)return INDEX_NONE;
    int32 Best=INDEX_NONE;float Distance=FMath::Square(FMath::Clamp(InteractionRange,100.f,400.f));
    for(int32 I=0;I<Interactions.Num();++I)
    {
        const float D=FVector::DistSquared(Player->GetActorLocation(),Interactions[I].Location);
        if(D<Distance){Distance=D;Best=I;}
    }
    return Best;
}
bool AUmbraDungeonDemo::Interact(APawn* Player)
{
    if(!HasAuthority() || !Player || Player!=UGameplayStatics::GetPlayerPawn(this,0) || bRestarting)return false;
    auto* ASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Player);
    if(!ASC || ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<=0.f)return false;
    const int32 I=NearestInteraction(Player);
    if(I==INDEX_NONE || !IsUnlocked(I) || UsedInteractions.Contains(I))return false;
    const auto& Prop=Interactions[I];
    // Reserve before GAS or actor callbacks can re-enter this request.
    UsedInteractions.Add(I);bool Success=false;
    if(Prop.Kind==EUmbraDungeonProp::Shrine)
    {
        auto Spec=ASC->MakeOutgoingSpec(UUmbraDungeonShrineEffect::StaticClass(),1.f,ASC->MakeEffectContext());
        if(Spec.IsValid())
        {
            Spec.Data->SetDuration(FMath::Clamp(ShrineDuration,1.f,300.f),true);
            Spec.Data->SetSetByCallerMagnitude(TEXT("DungeonArmor"),FMath::Clamp(ShrineArmor,0.f,100.f));
            ClearShrine();ShrineASC=ASC;ShrineHandle=ASC->ApplyGameplayEffectSpecToSelf(*Spec.Data.Get());
            Success=ShrineHandle.IsValid();
        }
    }
    else if(Prop.Kind==EUmbraDungeonProp::Chest && WorldItemClass && Prop.Reward)
    {
        auto& Item=RewardInstances[I];
        if(Item.IsValid() || FUmbraItemInstance::Create(this,Prop.Reward,FGuid::NewGuid(),Item))
        {
            const FTransform Transform(FRotator::ZeroRotator,Prop.Location+FVector(0,130,45));
            auto* Drop=GetWorld()->SpawnActorDeferred<AUmbraWorldItem>(WorldItemClass,Transform,nullptr,nullptr,ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
            if(Drop)
            {
                Success=Drop->InitializeInstance(Item);
                if(Success)Drop->FinishSpawning(Transform);else Drop->Destroy();
            }
        }
    }
    else if(Prop.Kind==EUmbraDungeonProp::Supply)
    {
        auto* PS=Player->GetPlayerState();auto* Survival=PS?PS->FindComponentByClass<UUmbraSurvivalComponent>():nullptr;
        Success=Survival && Survival->CollectPotion();
    }
    else if(Prop.Kind==EUmbraDungeonProp::Exit)
    {
        Success=true;
        for(int32 E=0;E<Encounters.Num();++E)if(!Encounters[E].bOptional && !ClearedEncounters.Contains(E))Success=false;
        if(Success){bCompleted=true;CompletionSeconds=GetWorld()->GetTimeSeconds()-StartTime;}
    }
    if(Success && Prop.Kind==EUmbraDungeonProp::Chest && IsValid(Prop.RewardLid))
        Prop.RewardLid->SetActorTransform(Prop.OpenedLidTransform, false, nullptr, ETeleportType::TeleportPhysics);
    if(!Success)UsedInteractions.Remove(I);
    UE_LOG(LogUmbra,Log,TEXT("[NightDungeon] Interact %d success=%d completed=%d time=%.1f"),I,Success,bCompleted,CompletionSeconds);
    return Success;
}
void AUmbraDungeonDemo::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if(!HasAuthority() || bRestarting)return;
    auto* PC=UGameplayStatics::GetPlayerController(this,0);APawn* Player=PC?PC->GetPawn():nullptr;
    if(!PC || !Player)return;
    auto* ASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Player);
    if(!ASC)return;
    const bool Dead=ASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())<=0.f;
    if(Dead)ClearShrine();
    if(PC->WasInputKeyJustPressed(EKeys::BackSpace) && (Dead || bCompleted))
    {bRestarting=true;UGameplayStatics::OpenLevel(this,FName(*UGameplayStatics::GetCurrentLevelName(this)));return;}
    FString Objective=TEXT("ASHEN VIGIL | Follow gold inlays | F: interact | R: potion");
    if(Dead)Objective=TEXT("FALLEN - Backspace: restart this run (inventory and encounters reset)");
    else if(bCompleted)Objective=FString::Printf(TEXT("DEMO COMPLETE - %.0f seconds | Temporary elite endpoint, not a Boss | Backspace: new run"),CompletionSeconds);
    else
    {
        bool PreviousClear=true;
        for(int32 I=0;I<Encounters.Num();++I)
        {
            auto& Run=Runs[I];const auto& Config=Encounters[I];
            if(ClearedEncounters.Contains(I))continue;
            const bool Eligible=Config.bOptional || PreviousClear;
            if(!Config.bOptional && PreviousClear){PreviousClear=false;Objective=Config.Title;}
            if(!Run.Started && Eligible && FVector::DistSquared2D(Player->GetActorLocation(),Config.Center)<FMath::Square(Config.TriggerRadius))Run.Started=true;
            if(!Run.Started)continue;
            Run.Living.RemoveAll([](const TWeakObjectPtr<AUmbraEnemyCharacter>& E){return !E.IsValid() || E->IsDead();});
            if(Run.Spawned<Config.Enemies.Num())
            {
                // Retry missing spawn slots, never count a failed spawn as a defeated enemy.
                auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
                FNavLocation Point;const float Angle=Run.Spawned*2.39996f;
                FVector Position=Config.Center+FVector(FMath::Cos(Angle)*450.f,FMath::Sin(Angle)*450.f,0);
                if(Nav && Nav->ProjectPointToNavigation(Position,Point,FVector(150,150,300)) && Config.Enemies[Run.Spawned])
                {
                    FActorSpawnParameters Params;Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButDontSpawnIfColliding;
                    auto* Enemy=GetWorld()->SpawnActor<AUmbraEnemyCharacter>(Config.Enemies[Run.Spawned],Point.Location+FVector(0,0,100),FRotator::ZeroRotator,Params);
                    if(Enemy){Run.Living.Add(Enemy);++Run.Spawned;}
                }
            }
            if(Run.Spawned==Config.Enemies.Num() && Run.Living.IsEmpty())
            {
                ++Run.Wave;Run.Spawned=0;
                if(Run.Wave>=FMath::Clamp(Config.Waves,1,6))
                {ClearedEncounters.Add(I);UE_LOG(LogUmbra,Log,TEXT("[NightDungeon] Cleared encounter %d at %.1f"),I,GetWorld()->GetTimeSeconds()-StartTime);}
            }
            if(!Config.bOptional && Eligible)Objective=FString::Printf(TEXT("%s | Wave %d/%d | Enemies %d"),*Config.Title,Run.Wave+1,Config.Waves,Run.Living.Num());
        }
        if(PC->WasInputKeyJustPressed(EKeys::F))Interact(Player);
    }
    if(GEngine)
    {
        GEngine->AddOnScreenDebugMessage(83001,0.f,FColor(230,195,120),Objective);
        const int32 Near=NearestInteraction(Player);FString Prompt=TEXT("Gold: main route | Blue: optional reliquary | Backspace restarts after death/completion");
        if(Near!=INDEX_NONE)
            Prompt=Interactions[Near].Title+(UsedInteractions.Contains(Near)?TEXT(" - USED"):!IsUnlocked(Near)?TEXT(" - clear encounter first"):TEXT(" - press F (within 250 cm)"));
        if(ShrineASC.IsValid() && ShrineHandle.IsValid())
        {
            const auto* Effect=ShrineASC->GetActiveGameplayEffect(ShrineHandle);
            const float Remaining=Effect?Effect->GetTimeRemaining(GetWorld()->GetTimeSeconds()):0.f;
            if(Remaining>0)Prompt+=FString::Printf(TEXT(" | Shrine: +%.0f armor, %.0fs"),ShrineArmor,Remaining);
        }
        GEngine->AddOnScreenDebugMessage(83002,0.f,FColor::White,Prompt);
    }
}



