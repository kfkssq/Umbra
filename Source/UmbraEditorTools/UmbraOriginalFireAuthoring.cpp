#include "UmbraSkillEditorLibrary.h"
#include "Engine/Blueprint.h"
#include "Engine/SimpleConstructionScript.h"
#include "Engine/SCS_Node.h"
#include "Components/SkeletalMeshComponent.h"
#include "NiagaraComponent.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Misc/PackageName.h"
#include "GameFramework/Actor.h"
#include "NiagaraSystem.h"
#include "NiagaraScriptSource.h"
#include "NiagaraGraph.h"
#include "NiagaraNodeFunctionCall.h"
#include "UObject/UObjectHash.h"

bool UUmbraSkillEditorLibrary::SetOriginalOrbitColor(UNiagaraSystem* System,FLinearColor Color)
{
    if (!System || !System->GetPathName().StartsWith(TEXT("/Game/Skills/Greystone/"))) return false;
    FNiagaraVariable Variable(FNiagaraTypeDefinition::GetColorDef(),TEXT("User.Color"));
    auto& Parameters=System->GetExposedParameters();
    if (!Parameters.GetParameterData(Variable)) return false;
    System->Modify();
    Parameters.SetParameterData(reinterpret_cast<const uint8*>(&Color),Variable);
    System->MarkPackageDirty();
    return true;
}

bool UUmbraSkillEditorLibrary::ExtendOriginalOrbitTrail(UNiagaraSystem* System)
{
    if (!System || !System->GetPathName().StartsWith(TEXT("/Game/Skills/"))) return false;
    TArray<UObject*> Objects;GetObjectsWithOuter(System,Objects,true);
    int32 Changed=0;
    for (auto* Object : Objects)
        if (auto* Node=Cast<UNiagaraNodeFunctionCall>(Object);
            Node && (Node->GetFunctionName()==TEXT("EmitterState") || Node->GetFunctionName()==TEXT("SystemState")))
        {
            if (auto* Loop=Node->FindPin(TEXT("Loop Behavior")))
            {
                // ENiagara_EmitterStateOptions: Infinite. Deactivate still owns retirement.
                Loop->DefaultValue=TEXT("NewEnumerator0");
                Node->GetGraph()->NotifyGraphChanged();++Changed;
            }
        }
    System->RequestCompile(true);System->WaitForCompilationComplete();System->MarkPackageDirty();
    return Changed>0;
}

UBlueprint* UUmbraSkillEditorLibrary::CreateOriginalFireVisual(USkeletalMeshComponent* SourceMesh,UNiagaraComponent* SourceAura,const FString& AssetPath)
{
    return CreateOriginalOrbitVisual(SourceMesh,SourceAura,AssetPath);
}

UBlueprint* UUmbraSkillEditorLibrary::CreateOriginalOrbitVisual(USkeletalMeshComponent* SourceMesh,UNiagaraComponent* SourceAura,const FString& AssetPath)
{
    if(!SourceMesh || !SourceAura || !AssetPath.StartsWith(TEXT("/Game/Skills/Greystone/")))return nullptr;
    if(auto* Existing=LoadObject<UBlueprint>(nullptr,*(AssetPath+TEXT(".")+FPackageName::GetLongPackageAssetName(AssetPath))))return Existing;
    auto* Package=CreatePackage(*AssetPath);
    auto* BP=FKismetEditorUtilities::CreateBlueprint(AActor::StaticClass(),Package,*FPackageName::GetLongPackageAssetName(AssetPath),BPTYPE_Normal,UBlueprint::StaticClass(),UBlueprintGeneratedClass::StaticClass());
    auto* SCS=BP->SimpleConstructionScript.Get();
    auto* Root=SCS->CreateNode(USceneComponent::StaticClass(),TEXT("SourceRoot"));SCS->AddNode(Root);
    // Preserve the map's complete component settings, including all Niagara instance overrides.
    const FTransform Frame(FQuat::Identity,SourceMesh->Bounds.Origin);
    auto Add=[&](USceneComponent* Source,const TCHAR* Name)
    {
        auto* Node=SCS->CreateNode(Source->GetClass(),Name);
        UObject* Old=Node->ComponentTemplate;
        const FName TemplateName=Old->GetFName();
        Old->Rename(nullptr,GetTransientPackage(),REN_DontCreateRedirectors|REN_NonTransactional);
        Node->ComponentTemplate=DuplicateObject<UActorComponent>(Source,BP->GeneratedClass,TemplateName);
        Node->ComponentTemplate->SetFlags(RF_ArchetypeObject|RF_Public|RF_Transactional);
        auto* Component=CastChecked<USceneComponent>(Node->ComponentTemplate);
        Component->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
        Component->SetAbsolute(false,false,false);
        Component->SetRelativeTransform(Source->GetComponentTransform().GetRelativeTransform(Frame));
        Component->SetMobility(EComponentMobility::Movable);
        if(auto* Primitive=Cast<UPrimitiveComponent>(Component))
        { Primitive->SetCollisionEnabled(ECollisionEnabled::NoCollision);Primitive->SetGenerateOverlapEvents(false); }
        Root->AddChildNode(Node);
    };
    Add(SourceMesh,TEXT("OriginalSword"));Add(SourceAura,TEXT("OriginalAura"));
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FKismetEditorUtilities::CompileBlueprint(BP);
    FAssetRegistryModule::AssetCreated(BP);BP->MarkPackageDirty();return BP;
}
