#include "UmbraDungeonTraversalTestLibrary.h"
#include "Skills/UmbraSkillTargetingComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraTraversal.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"

bool UUmbraDungeonTraversalTestLibrary::FindTraversalFloor(ACharacter* C,FVector Probe,FVector& Center)
{
    if(!C || C->GetWorld()->WorldType!=EWorldType::PIE)return false;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(DoorFloor),false,C);FHitResult Hit;
    if(!C->GetWorld()->LineTraceSingleByChannel(Hit,Probe,Probe-FVector(0,0,1000),ECC_Pawn,Q)
        || Hit.bStartPenetrating || !C->GetCharacterMovement()->IsWalkable(Hit))return false;
    Center=Hit.ImpactPoint+FVector(0,0,C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2.5f);
    return true;
}

FString UUmbraDungeonTraversalTestLibrary::InspectTraversal(ACharacter* C, UUmbraSweepDefinition* Leap, UUmbraSweepDefinition* Recovery,FVector Target)
{
    if (!C || !Leap || !Recovery || C->GetWorld()->WorldType!=EWorldType::PIE) return TEXT("Invalid PIE input");
    FString Out;
    auto Describe=[&Out](const TCHAR* Name,const FHitResult& Hit)
    {
        auto* Comp=Hit.GetComponent(); auto* Mesh=Cast<UStaticMeshComponent>(Comp);
        Out+=FString::Printf(TEXT("%s: block=%d initial=%d location=%s impact=%s normal=%s actor=%s component=%s mesh=%s step=%d\n"),Name,
            Hit.bBlockingHit,Hit.bStartPenetrating,*Hit.Location.ToString(),*Hit.ImpactPoint.ToString(),*Hit.ImpactNormal.ToString(),
            *GetNameSafe(Hit.GetActor()),*GetNameSafe(Comp),*GetNameSafe(Mesh?Mesh->GetStaticMesh():nullptr),Comp?int32(Comp->CanCharacterStepUpOn):-1);
    };
    auto* W=C->GetWorld(); auto* Move=C->GetCharacterMovement();
    float R,H;C->GetCapsuleComponent()->GetScaledCapsuleSize(R,H);
    const FVector Start=C->GetActorLocation();
    Out+=FString::Printf(TEXT("start=%s target=%s radius=%.1f half=%.1f step=%.1f slope=%.1f ground=%d\n"),*Start.ToString(),*Target.ToString(),R,H,Move->MaxStepHeight,Move->GetWalkableFloorAngle(),Move->IsMovingOnGround());
    FCollisionQueryParams Q(SCENE_QUERY_STAT(DungeonAudit),false,C);FHitResult Hit;
    W->SweepSingleByChannel(Hit,Start,Start+FVector(0,0,Recovery->RecoverySkyHeight),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(R,H),Q);Describe(TEXT("ascent"),Hit);
    W->SweepSingleByChannel(Hit,Start,Start+(Target-Start).GetSafeNormal2D()*500.f,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(R,H-2),Q);Describe(TEXT("dash"),Hit);
    for(bool Complex : {false,true})
    {
        Q.bTraceComplex=Complex;
        W->LineTraceSingleByObjectType(Hit,Target+FVector(0,0,50),Target-FVector(0,0,150),FCollisionObjectQueryParams(ECC_WorldStatic),Q);
        Describe(Complex?TEXT("floor complex"):TEXT("floor simple"),Hit);
    }
    FVector Ground;FText Reason;
    bool Valid=UUmbraSkillTargetingComponent::EvaluateTarget(C,Leap,Target,true,Ground,Reason);
    Out+=FString::Printf(TEXT("skill3 valid=%d ground=%s reason=%s\n"),Valid,*Ground.ToString(),*Reason.ToString());
    Valid=UUmbraSkillTargetingComponent::EvaluateRecoveryTarget(C,Recovery,Target,Ground,Reason);
    Out+=FString::Printf(TEXT("skill5 valid=%d ground=%s reason=%s\n"),Valid,*Ground.ToString(),*Reason.ToString());
    Valid=UUmbraSkillTargetingComponent::EvaluateRecoveryTarget(C,Recovery,Target,Ground,Reason,true);
    Out+=FString::Printf(TEXT("skill5 preview=%d canonical=%s reason=%s\n"),Valid,*Ground.ToString(),*Reason.ToString());
    Out+=TEXT("resolved dash=")+UmbraTraversal::ResolveDashEnd(C,(Target-Start).GetSafeNormal2D(),500.f).ToString()+TEXT("\n");
    return Out;
}

FVector UUmbraDungeonTraversalTestLibrary::ResolveDashTestEnd(ACharacter* C,FVector Direction,float Distance)
{
    return C && C->GetWorld()->WorldType==EWorldType::PIE ? UmbraTraversal::ResolveDashEnd(C,Direction.GetSafeNormal2D(),Distance) : FVector::ZeroVector;
}

FString UUmbraDungeonTraversalTestLibrary::InspectDoorCollision(UStaticMeshComponent* M)
{
    if(!M || !M->GetStaticMesh())return TEXT("No mesh");
    const FBox Box=M->Bounds.GetBox();const FVector Center=Box.GetCenter(),Extent=Box.GetExtent();
    const bool ThinX=Extent.X<Extent.Y;
    const FVector Axis=ThinX?FVector::ForwardVector:FVector::RightVector;
    const FVector Side=ThinX?FVector::RightVector:FVector::ForwardVector;
    const float Reach=(ThinX?Extent.X:Extent.Y)+10.f;
    FString Out=FString::Printf(TEXT("min=%s extent=%s cross=%s\n"),*Box.Min.ToString(),*Extent.ToString(),ThinX?TEXT("X"):TEXT("Y"));
    for(float Offset:{-100.f,0.f,100.f})
    {
        Out+=FString::Printf(TEXT("offset=%.0f z,simple,complex:"),Offset);
        for(int32 Z=10;Z<=300;Z+=10)
        {
            FVector P=Center+Side*Offset;P.Z=Box.Min.Z+Z;
            FHitResult Simple,Complex;FCollisionQueryParams Q;
            const bool S=M->LineTraceComponent(Simple,P-Axis*Reach,P+Axis*Reach,Q);
            Q.bTraceComplex=true;
            const bool C=M->LineTraceComponent(Complex,P-Axis*Reach,P+Axis*Reach,Q);
            Out+=FString::Printf(TEXT(" %d:%d%d"),Z,S,C);
        }
        Out+=TEXT("\n");
    }
    return Out;
}
