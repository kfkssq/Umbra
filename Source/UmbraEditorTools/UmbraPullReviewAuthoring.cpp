#include "UmbraEnemyRecoveryEditorLibrary.h"
#include "Characters/UmbraEnemyCharacter.h"
#include "Characters/UmbraEnemyControlComponent.h"
#include "Animation/AnimBlueprint.h"
#include "Animation/AnimSequence.h"
#include "Animation/BlendSpace1D.h"
#include "AnimGraphNode_Root.h"
#include "AnimGraphNode_BlendSpacePlayer.h"
#include "AnimGraphNode_BlendListByBool.h"
#include "K2Node_VariableGet.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"
#include "Misc/PackageName.h"
#include "UObject/UnrealType.h"
#include "UObject/SavePackage.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/World.h"

namespace
{
bool ReviewPath(const FString& P)
{
    return P.StartsWith(TEXT("/Game/Enemies/DarkKnight/Review/Pull/")) || P.StartsWith(TEXT("/Game/Enemies/Skeleton/Review/Pull/"))
        || P.StartsWith(TEXT("/Game/Enemies/DarkKnight/Animation/Pull/")) || P.StartsWith(TEXT("/Game/Enemies/Skeleton/Animation/Pull/"))
        || P==TEXT("/Game/Enemies/DarkKnight/Animation/ABP_DarkKnight") || P==TEXT("/Game/Enemies/Skeleton/Animation/ABP_Skeleton");
}
bool SaveReview(UObject* A)
{
    A->MarkPackageDirty(); FSavePackageArgs Args; Args.TopLevelFlags=RF_Public|RF_Standalone;
    return UPackage::SavePackage(A->GetOutermost(),A,*FPackageName::LongPackageNameToFilename(A->GetOutermost()->GetName(),FPackageName::GetAssetPackageExtension()),Args);
}
}

UBlendSpace* UUmbraEnemyRecoveryEditorLibrary::CreatePullReviewBlendSpace(const TArray<UAnimSequence*>& Directions,const FString& Path)
{
    // Ordered -180,-135,-90,-45,0,45,90,135,180; endpoints share backward gait.
    if (!ReviewPath(Path) || FPackageName::DoesPackageExist(Path) || Directions.Num()!=9 || !Directions[0]) return nullptr;
    for (auto* A:Directions) if (!A || A->GetSkeleton()!=Directions[0]->GetSkeleton() || A->IsValidAdditive()) return nullptr;
    auto* B=NewObject<UBlendSpace1D>(CreatePackage(*Path),*FPackageName::GetLongPackageAssetName(Path),RF_Public|RF_Standalone);
    B->SetSkeleton(Directions[0]->GetSkeleton());
    auto* Property=FindFProperty<FStructProperty>(UBlendSpace::StaticClass(),TEXT("BlendParameters"));
    if (!Property) return nullptr;
    auto* Axis=Property->ContainerPtrToValuePtr<FBlendParameter>(B);
    Axis->DisplayName=TEXT("Direction"); Axis->Min=-180.f; Axis->Max=180.f; Axis->GridNum=8; Axis->bWrapInput=true;
    for(int32 I=0;I<9;++I) if (B->AddSample(Directions[I],FVector(-180.f+I*45.f,0,0))==INDEX_NONE) return nullptr;
    B->ValidateSampleData(); B->ResampleData(); B->PostEditChange(); FAssetRegistryModule::AssetCreated(B);
    return SaveReview(B) ? B : nullptr;
}

bool UUmbraEnemyRecoveryEditorLibrary::ConfigurePullReviewGraph(UAnimBlueprint* BP,UBlendSpace* Space)
{
    if (!BP || !Space || !ReviewPath(BP->GetOutermost()->GetName()) || BP->TargetSkeleton!=Space->GetSkeleton()) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs); UAnimGraphNode_Root* Root=nullptr;
    for(auto* G:Graphs) for(UEdGraphNode* N:G->Nodes) if(auto* R=Cast<UAnimGraphNode_Root>(N)) Root=R;
    if (!Root) return false;
    auto* G=Root->GetGraph();
    for(UEdGraphNode* N:G->Nodes) if(N->NodeComment==TEXT("Umbra pull review")) return BP->Status!=BS_Error;
    auto* Result=Root->FindPin(TEXT("Result")); if(!Result || Result->LinkedTo.Num()!=1) return false;
    auto* Original=Result->LinkedTo[0]; Result->BreakAllPinLinks();
    auto Add=[G](UEdGraphNode* N,int32 X,int32 Y){ G->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->AllocateDefaultPins();N->NodePosX=X;N->NodePosY=Y; };
    auto Var=[&](FName Name,int X,int Y){auto* N=NewObject<UK2Node_VariableGet>(G);N->VariableReference.SetSelfMember(Name);Add(N,X,Y);return N;};
    auto* Player=NewObject<UAnimGraphNode_BlendSpacePlayer>(G);Player->Node.SetBlendSpace(Space);Add(Player,0,-400);
    for(int32 I=0;I<Player->ShowPinForProperties.Num();++I)
        if(Player->ShowPinForProperties[I].PropertyName==TEXT("PlayRate")) Player->SetPinVisibility(true,I);
    auto* Blend=NewObject<UAnimGraphNode_BlendListByBool>(G);Add(Blend,350,0);Blend->NodeComment=TEXT("Umbra pull review");
    for(const TCHAR* Name : {TEXT("BlendTime_0"),TEXT("BlendTime_1")})
        if(auto* P=Blend->FindPin(Name)) P->DefaultValue=TEXT("0.15");
    auto Link=[G](UEdGraphNode* A,const TCHAR* AP,UEdGraphNode* B,const TCHAR* BPName)
    {auto* P=A->FindPin(AP);auto* Q=B->FindPin(BPName);return P && Q && G->GetSchema()->TryCreateConnection(P,Q);};
    const bool OK=G->GetSchema()->TryCreateConnection(Original,Blend->FindPin(TEXT("BlendPose_1")))
        && Link(Player,TEXT("Pose"),Blend,TEXT("BlendPose_0"))
        && Link(Var(TEXT("PullDirection"),-250,-500),TEXT("PullDirection"),Player,TEXT("X"))
        && Link(Var(TEXT("PullPlayRate"),-250,-300),TEXT("PullPlayRate"),Player,TEXT("PlayRate"))
        && Link(Var(TEXT("bPullMoving"),0,100),TEXT("bPullMoving"),Blend,TEXT("bActiveValue"))
        && Link(Blend,TEXT("Pose"),Root,TEXT("Result"));
    if(!OK) return false;
    FKismetEditorUtilities::CompileBlueprint(BP);return BP->Status!=BS_Error && SaveReview(BP);
}

bool UUmbraEnemyRecoveryEditorLibrary::ConfigurePullReviewBlendTimes(UAnimBlueprint* BP,float EnterSeconds,float ExitSeconds)
{
    if (!BP || !BP->GetOutermost()->GetName().Contains(TEXT("/Review/Pull/"))
        || !ReviewPath(BP->GetOutermost()->GetName()) || !FMath::IsFinite(EnterSeconds) || !FMath::IsFinite(ExitSeconds)
        || EnterSeconds<0.f || ExitSeconds<0.f) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    for (auto* Graph:Graphs) for (UEdGraphNode* Node:Graph->Nodes)
        if (auto* Blend=Cast<UAnimGraphNode_BlendListByBool>(Node); Blend && Node->NodeComment==TEXT("Umbra pull review"))
        {
            auto* Enter=Blend->FindPin(TEXT("BlendTime_0"));
            auto* Exit=Blend->FindPin(TEXT("BlendTime_1"));
            if (!Enter || !Exit || !Enter->LinkedTo.IsEmpty() || !Exit->LinkedTo.IsEmpty()) return false;
            Enter->DefaultValue=FString::SanitizeFloat(EnterSeconds);
            Exit->DefaultValue=FString::SanitizeFloat(ExitSeconds);
            FKismetEditorUtilities::CompileBlueprint(BP);
            return BP->Status!=BS_Error && SaveReview(BP);
        }
    return false;
}

bool UUmbraEnemyRecoveryEditorLibrary::BeginPullReview(AActor* Enemy,AActor* Source,FVector Center,float Duration)
{
    auto* E=Cast<AUmbraEnemyCharacter>(Enemy);
    if(!E || !Source || E->GetWorld()->WorldType!=EWorldType::PIE || !E->CrowdControl) return false;
    E->CrowdControl->bSmoothPull=true;
    return E->CrowdControl->Pull(Source,Center,Duration,500.f,150.f,1400.f);
}

bool UUmbraEnemyRecoveryEditorLibrary::ConfigurePullControlBlend(UAnimBlueprint* BP)
{
    if (!BP || !ReviewPath(BP->GetOutermost()->GetName())) return false;
    TArray<UEdGraph*> Graphs; BP->GetAllGraphs(Graphs);
    for (auto* G:Graphs) for (UEdGraphNode* Node:G->Nodes)
    {
        auto* Blend=Cast<UAnimGraphNode_BlendListByBool>(Node);
        if (!Blend) continue;
        auto* Active=Blend->FindPin(TEXT("bActiveValue"));
        if (!Active || Active->LinkedTo.Num()!=1 || Active->LinkedTo[0]->PinName!=TEXT("bControlPose")) continue;
        auto* Existing=Blend->FindPin(TEXT("BlendTime_1"));
        if (Existing && Existing->LinkedTo.Num()==1 && Existing->LinkedTo[0]->PinName==TEXT("ControlBlendTime")) return true;
        auto* Var=NewObject<UK2Node_VariableGet>(G);
        Var->VariableReference.SetSelfMember(TEXT("ControlBlendTime"));
        G->AddNode(Var,false,false); Var->CreateNewGuid(); Var->PostPlacedNewNode(); Var->AllocateDefaultPins();
        Var->NodePosX=Blend->NodePosX-250; Var->NodePosY=Blend->NodePosY+220;
        for (const TCHAR* Name:{TEXT("BlendTime_0"),TEXT("BlendTime_1")})
        {
            auto* Pin=Blend->FindPin(Name); if (!Pin) return false;
            Pin->BreakAllPinLinks();
            if (!G->GetSchema()->TryCreateConnection(Var->FindPin(TEXT("ControlBlendTime")),Pin)) return false;
        }
        FKismetEditorUtilities::CompileBlueprint(BP);
        return BP->Status!=BS_Error && SaveReview(BP);
    }
    return false;
}
