#include "Skills/UmbraPullGroundVisual.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInstanceDynamic.h"

AUmbraPullGroundVisual::AUmbraPullGroundVisual()
{
    PrimaryActorTick.bCanEverTick=true;
    SetActorEnableCollision(false);
}

void AUmbraPullGroundVisual::Initialize(const UUmbraSweepDefinition* Data,AActor* Caster)
{
    Source=Caster;
    if (!Data || !Caster || !Data->RecoveryPullGroundMaterial || GetNetMode()==NM_DedicatedServer)
    { Destroy(); return; }
    FVector Center=Caster->GetActorLocation();
    if (const auto* Character=Cast<ACharacter>(Caster))
        Center.Z-=Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    const float Radius=FMath::Max(1.f,Data->RecoveryPullRadius);
    Duration=Data->GetRecoveryPullDuration(); Fade=FMath::Max(.01f,Data->RecoveryPullGroundFade);
    Material=UMaterialInstanceDynamic::Create(Data->RecoveryPullGroundMaterial,this);
    Material->SetVectorParameterValue(TEXT("Center"),FLinearColor(Center.X,Center.Y,Center.Z));
    Material->SetScalarParameterValue(TEXT("WorldRadius"),Radius);
    Material->SetScalarParameterValue(TEXT("HeightLimit"),Data->HeightTolerance+24.f);
    Material->SetScalarParameterValue(TEXT("Strength"),0.f);
    const FBox Region(Center-FVector(Radius,Radius,Data->HeightTolerance+24.f),Center+FVector(Radius,Radius,Data->HeightTolerance+24.f));
    for (TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if (*It==this || It->IsHidden() || It->IsA<AUmbraPullGroundVisual>() || It->IsA<APawn>()) continue;
        TInlineComponentArray<UStaticMeshComponent*> Components(*It);
        for (auto* Original:Components)
        {
            if (!Original->GetStaticMesh() || !Original->IsVisible() || Original->bHiddenInGame
                || Original->GetCollisionObjectType()!=ECC_WorldStatic || !Original->Bounds.GetBox().Intersect(Region)) continue;
            // Explicit tags override the legacy pack-name fallback, without changing other decals.
            if (Original->ComponentHasTag(TEXT("Umbra.PullGround.Exclude"))) continue;
            const FString Name=Original->GetStaticMesh()->GetName().ToLower();
            // Tall generic block/rock meshes may intersect the volume with their side only.
            // Actual floor/stair modules can span multiple elevations and remain eligible.
            if (Original->Bounds.GetBox().Max.Z>Center.Z+Data->HeightTolerance+24.f
                && !Name.Contains(TEXT("floor")) && !Name.Contains(TEXT("stair"))
                && !Original->ComponentHasTag(TEXT("Umbra.PullGround.Include"))) continue;
            bool bExcluded=false;
            for (const TCHAR* Word:{TEXT("wall"),TEXT("column"),TEXT("trim"),TEXT("gate"),TEXT("root"),TEXT("ivy"),TEXT("candle"),TEXT("torch"),TEXT("urn"),TEXT("skull"),TEXT("skeleton"),TEXT("spiderweb"),TEXT("sphere_inverse"),TEXT("fence")})
                bExcluded|=Name.Contains(Word);
            if (bExcluded && !Original->ComponentHasTag(TEXT("Umbra.PullGround.Include"))) continue;
            auto AddSurface=[&](const FTransform& Transform)
            {
                const FBox Bounds=Original->GetStaticMesh()->GetBoundingBox().TransformBy(Transform);
                if (!Bounds.Intersect(Region)) return;
                auto* Copy=NewObject<UStaticMeshComponent>(this);
                Copy->SetStaticMesh(Original->GetStaticMesh());
                Copy->SetMobility(EComponentMobility::Movable);
                Copy->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Copy->SetGenerateOverlapEvents(false); Copy->SetCanEverAffectNavigation(false);
                Copy->SetCastShadow(false); Copy->SetReceivesDecals(false);
                Copy->SetWorldTransform(Transform);
                for (int32 I=0;I<Copy->GetNumMaterials();++I) Copy->SetMaterial(I,Material);
                Copy->ComponentTags.Add(TEXT("Umbra.PullGround.Surface"));
                Copy->RegisterComponent(); Surfaces.Add(Copy);
            };
            if (auto* Instances=Cast<UInstancedStaticMeshComponent>(Original))
            {
                for (int32 I=0;I<Instances->GetInstanceCount();++I)
                { FTransform Transform; if (Instances->GetInstanceTransform(I,Transform,true)) AddSurface(Transform); }
            }
            else AddSurface(Original->GetComponentTransform());
        }
    }
    SetLifeSpan(Duration+Fade+1.f);
}
void AUmbraPullGroundVisual::Stop()
{
    if (StopAge<0.f) StopAge=Age;
}
void AUmbraPullGroundVisual::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    Age+=FMath::Max(0.f,DeltaSeconds);
    if (!Source.IsValid()) { Destroy(); return; }
    if (Age>=Duration && StopAge<0.f) StopAge=Duration;
    const float Strength=FMath::Min(1.f,Age/.12f)*(StopAge<0.f?1.f:FMath::Clamp(1.f-(Age-StopAge)/Fade,0.f,1.f));
    if (Material)
    { Material->SetScalarParameterValue(TEXT("Age"),Age); Material->SetScalarParameterValue(TEXT("Strength"),Strength); }
    if (StopAge>=0.f && Strength<=0.f) Destroy();
}
