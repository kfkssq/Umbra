#include "Skills/UmbraArrowTrail.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Components/SplineMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

AUmbraArrowTrail::AUmbraArrowTrail()
{
    PrimaryActorTick.bCanEverTick=true;
    SetReplicates(false);
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void AUmbraArrowTrail::Initialize(AActor* Arrow,const FUmbraArrowVisual& V)
{
    Target=Arrow;
    Lifetime=FMath::Clamp(V.TrailSeconds,.02f,1.f);
    MaxLength=FMath::Clamp(V.TrailLength,1.f,1500.f);
    Width=FMath::Clamp(V.TrailWidth,.1f,80.f);
    if (!Arrow || !V.TrailMaterial || !V.TrailMesh) { Destroy(); return; }
    AddTickPrerequisiteActor(Arrow);
    Append(Arrow->GetActorLocation());
    // Fixed bounded pool. Each plane spans two samples of the authoritative path.
    for (int32 I=0;I<24;++I)
    {
        auto* S=NewObject<USplineMeshComponent>(this);
        S->SetupAttachment(RootComponent);
        S->SetMobility(EComponentMobility::Movable);
        S->SetStaticMesh(V.TrailMesh);
        S->SetForwardAxis(ESplineMeshAxis::X,false);
        S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        S->SetGenerateOverlapEvents(false);
        S->SetCastShadow(false);
        S->SetCanEverAffectNavigation(false);
        S->SetVisibility(false);
        S->RegisterComponent();
        auto* M=UMaterialInstanceDynamic::Create(V.TrailMaterial,this);
        M->SetVectorParameterValue(TEXT("TrailColor"),V.TrailColor);
        S->SetMaterial(0,M);
        Segments.Add(S);Materials.Add(M);
    }
}

void AUmbraArrowTrail::Append(const FVector& P)
{
    if (P.ContainsNaN()) return;
    const float Spacing=FMath::Max(1.f,MaxLength/24.f);
    if (!Samples.IsEmpty() && FVector::DistSquared(Samples.Last().Position,P)<FMath::Square(Spacing)) return;
    Samples.Add({P,Clock});
    if (Samples.Num()>25) Samples.RemoveAt(0);
}

void AUmbraArrowTrail::Finish(const FVector& End)
{
    Append(End);
    if (!Samples.IsEmpty() && !End.ContainsNaN()) Samples.Last()={End,Clock};
    Target.Reset();
    SetLifeSpan(Lifetime+.05f);
}

void AUmbraArrowTrail::Tick(float Dt)
{
    Super::Tick(Dt);
    Clock+=FMath::Max(0.f,Dt);
    if (Target.IsValid()) Append(Target->GetActorLocation());
    while (Samples.Num()>1 && Clock-Samples[1].Time>Lifetime) Samples.RemoveAt(0);
    float Along=0.f;
    int32 Visible=0;
    for (int32 I=Samples.Num()-1;I>0 && Visible<Segments.Num();--I)
    {
        const auto& Newer=Samples[I];const auto& Older=Samples[I-1];
        const float Length=FVector::Distance(Newer.Position,Older.Position);
        if (Length<.1f || Along>=MaxLength) continue;
        const float Used=FMath::Min(Length,MaxLength-Along);
        const FVector Start=FMath::Lerp(Newer.Position,Older.Position,Used/Length);
        const FVector End=Newer.Position;
        const FVector Tangent=End-Start;
        const float Tail=FMath::Max(.04f,1.f-(Along+Used)/MaxLength);
        const float Head=FMath::Max(.04f,1.f-Along/MaxLength);
        const float Fade=FMath::Clamp(1.f-(Clock-Newer.Time)/Lifetime,0.f,1.f);
        auto* S=Segments[Visible].Get();
        // Plane is authored 100 cm wide; all coordinates are world-space at identity root.
        S->SetStartAndEnd(Start,Tangent,End,Tangent,false);
        S->SetStartScale(FVector2D(Width*Tail/100.f,1.f),false);
        S->SetEndScale(FVector2D(Width*Head/100.f,1.f),false);
        S->UpdateMesh();
        Materials[Visible]->SetScalarParameterValue(TEXT("Fade"),Fade);
        S->SetVisibility(Fade>.001f);
        ++Visible;Along+=Used;
    }
    for (int32 I=Visible;I<Segments.Num();++I) Segments[I]->SetVisibility(false);
    if (!Target.IsValid() && (Samples.IsEmpty() || Clock-Samples.Last().Time>Lifetime)) Destroy();
}
