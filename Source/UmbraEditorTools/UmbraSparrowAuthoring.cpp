#include "UmbraSkillEditorLibrary.h"
#include "Animation/UmbraLocomotionAnimInstance.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimBlueprintGeneratedClass.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimMontage.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "Player/UmbraPlayerState.h"
#include "GameFramework/Character.h"
#include "Animation/Skeleton.h"
#include "AnimGraphNode_Root.h"
#include "AnimGraphNode_SequencePlayer.h"
#include "AnimGraphNode_BlendListByBool.h"
#include "AnimGraphNode_Slot.h"
#include "K2Node_VariableGet.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"
#include "UObject/SavePackage.h"
#include "Misc/PackageName.h"
#include "Editor.h"
#include "Builders/CubeBuilder.h"
#include "ActorFactories/ActorFactory.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "NavMesh/RecastNavMesh.h"
#include "NavigationSystem.h"
#include "NavigationPath.h"
#include "EngineUtils.h"
#include "UmbraPlayerController.h"
#include "GameFramework/Pawn.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "InputAction.h"
#include "UObject/UnrealType.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Characters/UmbraPlayerCharacter.h"

bool UUmbraSkillEditorLibrary::RogueCoreTestInput(AActor* Player,int32 Command,AActor* Target)
{
    auto* C=Cast<AUmbraPlayerCharacter>(Player);
    auto* PC=C?Cast<AUmbraPlayerController>(C->GetController()):nullptr;
    auto* PS=C?C->GetPlayerState<AUmbraPlayerState>():nullptr;
    if(!PC||!PC->SkillTargeting||!PS||C->GetWorld()->WorldType!=EWorldType::PIE)return false;
    if(Command==-1){PC->SkillTargeting->ResetForCharacterSwitch();return true;}
    if(Command==2)return C->TryActivatePrimaryAttack(Target,false);
    if(!PS->InitialSkillSlots.IsValidIndex(Command))return false;
    const bool Handled=PC->SkillTargeting->HandleSkillInput(PS->InitialSkillSlots[Command].InputTag);
    FGameplayTagContainer Tags;PS->GetUmbraAbilitySystemComponent()->GetOwnedGameplayTags(Tags);
    UE_LOG(LogTemp,Log,TEXT("[RogueCoreTest] key=%d handled=%d mode=%d menu=%d tags=%s"),Command,Handled,
        PC->SkillTargeting->IsWaveAttackMode(),PC->IsCharacterMenuOpen(),*Tags.ToString());
    return Handled;
}

bool UUmbraSkillEditorLibrary::CreateSparrowAnimBlueprint()
{
    const FString Path = TEXT("/Game/Characters/Rogue/ABP_Sparrow");
    if (FPackageName::DoesPackageExist(Path)) return true;
    auto* Skeleton = LoadObject<USkeleton>(nullptr, TEXT("/Game/ParagonSparrow/Characters/Heroes/Sparrow/Meshes/Sparrow_Skeleton.Sparrow_Skeleton"));
    auto* Idle = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/idle.idle"));
    auto* Run = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Jog_Fwd.Jog_Fwd"));
    if (!Skeleton || !Idle || !Run) return false;
    UPackage* Package = CreatePackage(*Path);
    auto* BP = Cast<UAnimBlueprint>(FKismetEditorUtilities::CreateBlueprint(UUmbraLocomotionAnimInstance::StaticClass(), Package,
        TEXT("ABP_Sparrow"), BPTYPE_Normal, UAnimBlueprint::StaticClass(), UAnimBlueprintGeneratedClass::StaticClass()));
    if (!BP) return false;
    BP->TargetSkeleton = Skeleton;
    TArray<UEdGraph*> Graphs;
    BP->GetAllGraphs(Graphs);
    UAnimGraphNode_Root* Root = nullptr;
    for (UEdGraph* Graph : Graphs)
        for (UEdGraphNode* Node : Graph->Nodes)
            if (auto* Found = Cast<UAnimGraphNode_Root>(Node)) Root = Found;
    if (!Root) return false;
    UEdGraph* Graph = Root->GetGraph();
    auto Add = [Graph](UEdGraphNode* Node, int32 X, int32 Y)
    {
        Graph->AddNode(Node, false, false); Node->CreateNewGuid(); Node->PostPlacedNewNode();
        Node->AllocateDefaultPins(); Node->NodePosX = X; Node->NodePosY = Y;
    };
    auto* IdleNode = NewObject<UAnimGraphNode_SequencePlayer>(Graph);
    IdleNode->Node.SetSequence(Idle); IdleNode->Node.SetLoopAnimation(true); Add(IdleNode, -650, 200);
    auto* RunNode = NewObject<UAnimGraphNode_SequencePlayer>(Graph);
    RunNode->Node.SetSequence(Run); RunNode->Node.SetLoopAnimation(true); Add(RunNode, -650, 0);
    auto* Blend = NewObject<UAnimGraphNode_BlendListByBool>(Graph); Add(Blend, -350, 100);
    auto* Moving = NewObject<UK2Node_VariableGet>(Graph);
    Moving->VariableReference.SetSelfMember(TEXT("bMoving")); Add(Moving, -650, -150);
    auto* Slot = NewObject<UAnimGraphNode_Slot>(Graph);
    Slot->Node.SlotName = TEXT("UpperBody"); Add(Slot, -100, 100);
    const UEdGraphSchema* Schema = Graph->GetSchema();
    auto Link = [Schema](UEdGraphNode* A, const TCHAR* APin, UEdGraphNode* B, const TCHAR* BPin)
    {
        auto* From = A->FindPin(APin); auto* To = B->FindPin(BPin);
        return From && To && Schema->TryCreateConnection(From, To);
    };
    if (!Link(RunNode, TEXT("Pose"), Blend, TEXT("BlendPose_0"))
        || !Link(IdleNode, TEXT("Pose"), Blend, TEXT("BlendPose_1"))
        || !Link(Moving, TEXT("bMoving"), Blend, TEXT("bActiveValue"))
        || !Link(Blend, TEXT("Pose"), Slot, TEXT("Source"))
        || !Link(Slot, TEXT("Pose"), Root, TEXT("Result"))) return false;
    FKismetEditorUtilities::CompileBlueprint(BP);
    if (BP->Status == BS_Error) return false;
    FSavePackageArgs Args; Args.TopLevelFlags = RF_Public | RF_Standalone;
    return UPackage::SavePackage(Package, BP, *FPackageName::LongPackageNameToFilename(Path, FPackageName::GetAssetPackageExtension()), Args);
}

bool UUmbraSkillEditorLibrary::ConfigureSparrowPenetratingMontage(UAnimMontage* Montage,UAnimSequence* Draw,UAnimSequence* Fire)
{
    if (!Montage || !Draw || !Fire || Montage->GetSkeleton()!=Draw->GetSkeleton() || Draw->GetSkeleton()!=Fire->GetSkeleton()) return false;
    Montage->Modify(); Montage->SlotAnimTracks.SetNum(1);
    auto& Slot=Montage->SlotAnimTracks[0]; Slot.SlotName=TEXT("UpperBody"); Slot.AnimTrack.AnimSegments.Reset();
    FAnimSegment Pull; Pull.SetAnimReference(Draw,true); Pull.AnimEndTime=1.8f; Pull.AnimPlayRate=3.f;
    FAnimSegment Release; Release.SetAnimReference(Fire,true); Release.StartPos=.6f; Release.AnimPlayRate=2.4f;
    Slot.AnimTrack.AnimSegments={Pull,Release};
    Montage->SetCompositeLength(Montage->CalculateSequenceLength());
    Montage->PostEditChange(); Montage->MarkPackageDirty(); return true;
}

bool UUmbraSkillEditorLibrary::ActivateSparrowTestSkill(AActor* Player,int32 Index,FVector Target)
{
    auto* Character=Cast<ACharacter>(Player);
    auto* State=Character ? Character->GetPlayerState<AUmbraPlayerState>() : nullptr;
    auto* ASC=State ? State->GetUmbraAbilitySystemComponent() : nullptr;
    if (!ASC || Player->GetWorld()->WorldType!=EWorldType::PIE || !State->InitialSkillSlots.IsValidIndex(Index)) return false;
    const auto* Definition=State->InitialSkillSlots[Index].Definition.Get();
    if (auto* PC=Cast<APlayerController>(Character->GetController()))
    {
        FVector2D Screen;
        if (PC->ProjectWorldLocationToScreen(Target,Screen)) PC->SetMouseLocation(FMath::RoundToInt(Screen.X),FMath::RoundToInt(Screen.Y));
    }
    for (const auto& Spec:ASC->GetActivatableAbilities())
        if (Spec.SourceObject.Get()==Definition)
        {
            FText Reason;const bool Accepted=ASC->ActivateTargetedLeap(Spec.Handle,Target,Reason);
            if(!Accepted)
            {
                FGameplayTagContainer Tags;ASC->GetOwnedGameplayTags(Tags);
                FString Validation;Definition->Validate(Validation);
                UE_LOG(LogTemp,Warning,TEXT("[RogueTest] Cast rejected skill=%s reason=%s active=%d tags=%s validation=%s"),*Definition->SkillId.ToString(),*Reason.ToString(),Spec.IsActive(),*Tags.ToString(),*Validation);
            }
            return Accepted;
        }
    return false;
}
