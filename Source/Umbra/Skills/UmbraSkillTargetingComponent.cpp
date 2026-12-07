#include "Skills/UmbraSkillTargetingComponent.h"
#include "Skills/UmbraTraversal.h"
#include "Camera/UmbraCutawayRegion.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Skills/UmbraSweepAbility.h"
#include "Skills/UmbraTargetingPrompt.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "UmbraPlayerController.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "GameFramework/Character.h"
#include "Characters/UmbraPlayerCharacter.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/DecalComponent.h"
#include "Curves/CurveVector.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Framework/Application/SlateApplication.h"
#include "Layout/WidgetPath.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "InputCoreTypes.h"
#include "Net/UnrealNetwork.h"
#include "Interfaces/UmbraAttackable.h"

UUmbraSkillTargetingComponent::UUmbraSkillTargetingComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    SetIsReplicatedByDefault(true);
}

bool UUmbraSkillTargetingComponent::ResolveLeapImpactGround(ACharacter* C, const UUmbraSweepDefinition* D,
    const FVector& Landing, const FVector& Facing, FVector& Impact)
{
    Impact=D->GetLeapImpactOrigin(Landing,Facing);
    if (!D->UsesLeapContactFootprint()) return true;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(LeapCrackGround),false,C);
    for (TActorIterator<APawn> It(C->GetWorld()); It; ++It) Query.AddIgnoredActor(*It);
    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    FHitResult Hit;
    if (!C->GetWorld()->LineTraceSingleByObjectType(Hit,Impact+FVector(0,0,50),Impact-FVector(0,0,D->TargetMaxHeightDifference+50.f),Objects,Query)) return false;
    Impact=Hit.ImpactPoint;
    return C->GetCharacterMovement()->IsWalkable(Hit) && FMath::Abs(Impact.Z-Landing.Z)<=D->TargetMaxHeightDifference;
}

bool UUmbraSkillTargetingComponent::EvaluateRecoveryTarget(ACharacter* C,const UUmbraSweepDefinition* D,
    const FVector& Requested,FVector& Ground,FText& Reason,bool bProjectPreview)
{
    Ground=Requested;
    const auto Fail=[&Reason](const TCHAR* Text) { Reason=FText::FromString(Text); return false; };
    if (!C || !D || !D->bSkyRecovery || !D->bRecoveryAimAfterAscent || Requested.ContainsNaN()) return Fail(TEXT("目标无效"));
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RecoveryLanding),false,C);
    for (TActorIterator<APawn> It(C->GetWorld()); It; ++It) Q.AddIgnoredActor(*It);
    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    FHitResult Hit;
    // Probe around the selected surface, never around the caster's starting elevation.
    if (!C->GetWorld()->LineTraceSingleByObjectType(Hit,Requested+FVector(0,0,50),Requested-FVector(0,0,50),Objects,Q)
        || !C->GetCharacterMovement()->IsWalkable(Hit)) return Fail(TEXT("请选择可站立的地面"));
    Ground=Hit.ImpactPoint;
    if (!bProjectPreview && FVector::DistSquared(Ground,Requested)>FMath::Square(5.f)) return Fail(TEXT("地面已改变，请重新选择"));
    float R,H; C->GetCapsuleComponent()->GetScaledCapsuleSize(R,H);
    const FVector End=Ground+FVector(0,0,H+2.5f);
    const auto Shape=FCollisionShape::MakeCapsule(R,H);
    const auto Channel=C->GetCapsuleComponent()->GetCollisionObjectType();
    if (C->GetWorld()->OverlapBlockingTestByChannel(End,FQuat::Identity,Channel,Shape,Q)) return Fail(TEXT("落点被阻挡"));
    float AvailableHeight;
    if (!UmbraTraversal::ResolveVerticalClearance(C,End,D->RecoverySkyHeight,AvailableHeight))
        return Fail(TEXT("落点上方空间不足"));
    Reason=FText::FromString(TEXT("飞升落点 · 无距离限制 · 左键落下 · 右键取消"));
    return true;
}

void UUmbraSkillTargetingComponent::BeginRecoveryAim(UUmbraSweepAbility* Ability,FGameplayAbilitySpecHandle Handle,const UUmbraSweepDefinition* Data)
{
    if (!GetOwner()->HasAuthority() || !Ability || !Data) return;
    RecoveryAbility=Ability; RecoveryHandle=Handle; ServerRecoveryToken=++RecoveryTokenSerial;
    ClientBeginRecoveryAim(Handle,Data,ServerRecoveryToken);
}

void UUmbraSkillTargetingComponent::EndRecoveryAim(FGameplayAbilitySpecHandle Handle)
{
    if (!GetOwner()->HasAuthority() || RecoveryHandle!=Handle) return;
    const uint32 Token=ServerRecoveryToken;
    RecoveryAbility.Reset(); RecoveryHandle=FGameplayAbilitySpecHandle(); ServerRecoveryToken=0;
    ClientEndRecoveryAim(Token);
}

void UUmbraSkillTargetingComponent::ClientBeginRecoveryAim_Implementation(FGameplayAbilitySpecHandle Handle,const UUmbraSweepDefinition* Data,uint32 Token)
{
    CancelTargeting();
    auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    if (!PC || !PC->GetPawn() || !Data || !Data->TargetIndicatorMaterial) { ServerCancelRecovery(Token); return; }
    PC->StopPointerActionsForDebugUI();
    bRecoveryAim=true; LocalRecoveryToken=Token;
    Definition=const_cast<UUmbraSweepDefinition*>(Data); SpecHandle=Handle; AimingPawn=PC->GetPawn();
    IndicatorActor=GetWorld()->SpawnActor<AActor>();
    if (!IndicatorActor) { CancelTargeting(); return; }
    const auto Make=[this,Data](TObjectPtr<UDecalComponent>& Decal,TObjectPtr<UMaterialInstanceDynamic>& Material)
    {
        Decal=NewObject<UDecalComponent>(IndicatorActor); Decal->RegisterComponent();
        Material=UMaterialInstanceDynamic::Create(Data->TargetIndicatorMaterial,this);
        Decal->SetDecalMaterial(Material); Decal->SetWorldRotation(FRotator(-90,0,0)); Decal->SetFadeScreenSize(0.f);
    };
    Make(RangeDecal,RangeMaterial); Make(ImpactDecal,ImpactMaterial);
    RangeDecal->SetVisibility(false);
    ImpactMaterial->SetScalarParameterValue(TEXT("Preview"),1.f);
    ImpactMaterial->SetScalarParameterValue(TEXT("ShowMarker"),1.f);
    ImpactMaterial->SetScalarParameterValue(TEXT("Fill"),.03f);
    ImpactMaterial->SetScalarParameterValue(TEXT("LineWidth"),3.f/Data->Radius);
    UpdateCursorTarget();
}

void UUmbraSkillTargetingComponent::ClientEndRecoveryAim_Implementation(uint32 Token)
{
    if (!Token || LocalRecoveryToken!=Token) return;
    bRecoveryAim=false; CancelTargeting();
}

void UUmbraSkillTargetingComponent::ServerConfirmRecovery_Implementation(FVector_NetQuantize Location,uint32 Request,uint32 Token)
{
    FText Reason=FText::FromString(TEXT("飞升选点已结束"));
    const bool Accepted=Token==ServerRecoveryToken && RecoveryAbility.IsValid() && RecoveryAbility->ConfirmRecoveryTarget(Location,Reason);
    ClientConfirmResult(Request,Accepted,Reason);
}

void UUmbraSkillTargetingComponent::ServerCancelRecovery_Implementation(uint32 Token)
{
    if (Token==ServerRecoveryToken && RecoveryAbility.IsValid()) RecoveryAbility->CancelRecoveryTarget();
}

bool UUmbraSkillTargetingComponent::EvaluateTarget(ACharacter* C, const UUmbraSweepDefinition* D,
    const FVector& Requested, bool bClamp, FVector& Ground, FText& Reason)
{
    const auto Fail = [&Reason](const TCHAR* Message) { Reason = FText::FromString(Message); return false; };
    Ground = Requested;
    if (!C || !D || !D->UsesTargeting() || Requested.ContainsNaN()) return Fail(TEXT("目标无效"));
    auto* Move = C->GetCharacterMovement();
    if (!Move->IsMovingOnGround()) return Fail(TEXT("需要站在地面上"));
    const FVector Start = C->GetActorLocation();
    if (D->Execution==EUmbraSkillExecution::ArrowRain)
    {
        FVector Delta=Requested-Start; Delta.Z=0;
        if (!bClamp && Delta.Size2D()>D->TargetLineLength+2.f) return Fail(TEXT("超出距离"));
        const FVector XY=Start+Delta.GetClampedToMaxSize(D->TargetLineLength);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RainGround),false,C);
        for (TActorIterator<APawn> It(C->GetWorld());It;++It) Query.AddIgnoredActor(*It);
        FHitResult Hit;
        if (!C->GetWorld()->LineTraceSingleByChannel(Hit,XY+FVector(0,0,300),XY-FVector(0,0,500),ECC_Visibility,Query)
            || !Move->IsWalkable(Hit)) return Fail(TEXT("请选择地面"));
        Ground=Hit.ImpactPoint; Reason=FText::GetEmpty(); return true;
    }
    if (D->bTargetedDirection)
    {
        const FVector Facing = (Requested-Start).GetSafeNormal2D();
        if (FVector::DistSquared2D(Requested,Start)<FMath::Square(10.f)) return Fail(TEXT("鼠标离角色太近，请选择方向"));
        Ground=Start+Facing*D->DirectionExtent();
        Ground.Z-=C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        Reason=FText::FromString(TEXT("鼠标选择方向 · 左键确认 · 右键取消"));
        return true;
    }
    if (!D->TargetLeapCurve) return Fail(TEXT("缺少跃击轨迹"));
    float Radius, Half; C->GetCapsuleComponent()->GetScaledCapsuleSize(Radius, Half);
    FVector Delta = Requested - Start; Delta.Z = 0;
    if (!bClamp && Delta.SizeSquared() > FMath::Square(D->LeapDistance + 1.f)) return Fail(TEXT("超出距离"));
    Delta = Delta.GetClampedToMaxSize(D->LeapDistance);
    FVector XY = Start + Delta;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(SkillTargetGround), false, C);
    for (TActorIterator<APawn> It(C->GetWorld()); It; ++It) Query.AddIgnoredActor(*It);
    FHitResult Floor;
    const float FeetZ = Start.Z - Half;
    Ground=FVector(XY.X,XY.Y,FeetZ);
    // Trace only world geometry; a pawn or loot under the cursor must not become a landing surface.
    FCollisionObjectQueryParams Objects;
    Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    // Start near the visible selected ground, not above a low ceiling in an enclosed room.
    if (!C->GetWorld()->LineTraceSingleByObjectType(Floor, FVector(XY.X, XY.Y, Requested.Z + 50.f),
        FVector(XY.X, XY.Y, Requested.Z - D->TargetMaxHeightDifference - 50.f), Objects, Query)) return Fail(TEXT("没有可落地表面"));
    Ground = Floor.ImpactPoint;
    if (!Move->IsWalkable(Floor) || FMath::Abs(Ground.Z - FeetZ) > D->TargetMaxHeightDifference) return Fail(TEXT("坡度或高度不允许落地"));
    if (!bClamp && FVector::DistSquared(Ground, Requested) > FMath::Square(5.f)) return Fail(TEXT("落点已改变，请重新选择"));
    const FVector End = Ground + FVector(0,0,Half + 2.5f);
    const auto Capsule = FCollisionShape::MakeCapsule(Radius, Half);
    if (C->GetWorld()->OverlapBlockingTestByChannel(End, FQuat::Identity, C->GetCapsuleComponent()->GetCollisionObjectType(), Capsule, Query))
        return Fail(TEXT("落点被阻挡"));
    float HeightScale;
    if (!UmbraTraversal::ResolveLeapArc(C,D,End,HeightScale)) return Fail(TEXT("跳跃路径被阻挡"));
    FVector Contact, ContactFacing=(Ground-Start).GetSafeNormal2D();
    if (ContactFacing.IsNearlyZero()) ContactFacing=C->GetActorForwardVector().GetSafeNormal2D();
    if (!ResolveLeapImpactGround(C,D,Ground,ContactFacing,Contact)) return Fail(TEXT("剑身落点没有合适地面"));
    Reason = FText::FromString(TEXT("左键确认 · 右键取消"));
    return true;
}

bool UUmbraSkillTargetingComponent::HandleSkillInput(FGameplayTag Tag)
{
    if (bRecoveryAim) return true;
    auto* PC = Cast<AUmbraPlayerController>(GetOwner());
    if (!PC || !PC->IsLocalController()) return false;
    auto* ASC = Cast<UUmbraAbilitySystemComponent>(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()));
    if (!ASC) return false;
    for (const auto& Spec : ASC->GetActivatableAbilities())
    {
        auto* D = Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get());
        if (!D || !Spec.GetDynamicSpecSourceTags().HasTagExact(Tag)) continue;
        if (D->bTogglePrimaryAttackMode && (Tag==UmbraGameplayTags::Input_Skill_One || (D->IsBowSkill() && Tag==UmbraGameplayTags::Input_Skill_Two)))
        {
            if (PC->IsCharacterMenuOpen() || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)
                || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned) || bPending) return true;
            CancelTargeting(); PrimaryModeInput=PrimaryModeInput==Tag?FGameplayTag():Tag; OnRep_WaveAttackMode(); ServerSetWaveAttackMode(PrimaryModeInput); return true;
        }
        if (!D->UsesTargeting()) { CancelTargeting(); return false; }
        if (IsTargeting() && SpecHandle == Spec.Handle) { if (!bPending) CancelTargeting(); return true; }
        if (bPending) return true;
        CancelTargeting();
        if (PC->IsCharacterMenuOpen() || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking)
            || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)
            || (UmbraSkills::AreCooldownsEnabled() && ASC->HasMatchingGameplayTag(D->CooldownTag))) return true;
        auto* C = Cast<ACharacter>(PC->GetPawn());
        if (!C || !C->GetCharacterMovement()->IsMovingOnGround()) return true;
        if (!D->bCastWhileMoving)
        { PC->StopPointerActionsForDebugUI(); C->GetCharacterMovement()->StopMovementImmediately(); }
        Definition=D; SpecHandle=Spec.Handle; AimingPawn=C;
        if (D->bQuickCast)
        {
            if (UpdateCursorTarget())
            {
                PredictionForward=(AimLocation-C->GetActorLocation()).GetSafeNormal2D();
                PredictionAimPoint=C->GetActorLocation()+PredictionForward*D->TargetLineLength*UmbraSkillBranches::Capture(D,ASC).Range;
                const FVector Phases=D->bScaleCastWithAttackSpeed ? D->GetCastPhaseDurations(ASC->GetNumericAttribute(UUmbraAttributeSet::GetAttackSpeedAttribute())) : FVector::ZeroVector;
                PredictionLockUntil=GetWorld()->GetTimeSeconds()+(D->bScaleCastWithAttackSpeed ? Phases.X+Phases.Y : D->GetReleaseDelay());
                ConfirmTargeting();
            }
            else CancelTargeting();
            return true;
        }
        // Controllers are hidden actors; decals owned by them inherit that hidden state.
        IndicatorActor=GetWorld()->SpawnActor<AActor>();
        if (!IndicatorActor) { CancelTargeting(); return true; }
        const auto MakeDecal = [this,D](TObjectPtr<UDecalComponent>& Decal, TObjectPtr<UMaterialInstanceDynamic>& Material)
        {
            Decal=NewObject<UDecalComponent>(IndicatorActor); Decal->RegisterComponent();
            Material=UMaterialInstanceDynamic::Create(D->TargetIndicatorMaterial, this);
            Decal->SetDecalMaterial(Material); Decal->SetWorldRotation(FRotator(-90,0,0));
            Decal->SetFadeScreenSize(0.f);
        };
        MakeDecal(RangeDecal,RangeMaterial); MakeDecal(ImpactDecal,ImpactMaterial);
        if (D->UsesLeapContactFootprint() && D->LeapImpactIndicatorMaterial)
        {
            ImpactMaterial=UMaterialInstanceDynamic::Create(D->LeapImpactIndicatorMaterial,this);
            ImpactDecal->SetDecalMaterial(ImpactMaterial);
        }
        RangeMaterial->SetVectorParameterValue(TEXT("Tint"), FLinearColor::White);
        RangeMaterial->SetScalarParameterValue(TEXT("Preview"),1.f);
        RangeMaterial->SetScalarParameterValue(TEXT("Strength"),.55f);
        RangeMaterial->SetScalarParameterValue(TEXT("ShowMarker"),0.f);
        ImpactMaterial->SetScalarParameterValue(TEXT("Preview"),1.f);
        ImpactMaterial->SetScalarParameterValue(TEXT("ShowMarker"),1.f);
        ImpactMaterial->SetScalarParameterValue(TEXT("Fill"),.03f);
        RangeMaterial->SetScalarParameterValue(TEXT("Fill"),0.015f);
        RangeMaterial->SetScalarParameterValue(TEXT("LineWidth"),2.f/D->LeapDistance);
        ImpactMaterial->SetScalarParameterValue(TEXT("LineWidth"),3.f/D->Radius);
        return true;
    }
    if (Tag.ToString().StartsWith(TEXT("Input.Skill."))) CancelTargeting();
    return false;
}

bool UUmbraSkillTargetingComponent::IsPointerOverUI() const
{
    if (!FSlateApplication::IsInitialized()) return false;
    auto& Slate=FSlateApplication::Get();
    const FWidgetPath Path=Slate.LocateWindowUnderMouse(Slate.GetCursorPos(),Slate.GetInteractiveTopLevelWindows());
    for (int32 I=0; I<Path.Widgets.Num(); ++I)
        if (Path.Widgets[I].Widget->GetTypeAsString()==TEXT("SObjectWidget")) return true;
    return false;
}

bool UUmbraSkillTargetingComponent::UpdateTargetLocation(FVector Requested)
{
    auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    if (!Definition || !PC || bPending) return false;
    bValidTarget=bRecoveryAim
        ? EvaluateRecoveryTarget(Cast<ACharacter>(PC->GetPawn()),Definition,Requested,AimLocation,TargetStatus,true)
        : EvaluateTarget(Cast<ACharacter>(PC->GetPawn()), Definition, Requested, true, AimLocation, TargetStatus);
    UpdateIndicators(); return bValidTarget;
}

void UUmbraSkillTargetingComponent::UpdateIndicators()
{
    auto* C=Cast<ACharacter>(AimingPawn.Get());
    if (!C || !Definition || !RangeDecal || !ImpactDecal) return;
    FVector Feet=C->GetActorLocation(); Feet.Z-=C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    if (bRecoveryAim)
    {
        RangeDecal->SetVisibility(false);
        const FVector Size(150,Definition->Radius,Definition->Radius);
        if (ImpactDecal->DecalSize!=Size) { ImpactDecal->DecalSize=Size; ImpactDecal->MarkRenderStateDirty(); }
        ImpactDecal->SetWorldLocation(AimLocation+FVector(0,0,8));
        ImpactMaterial->SetScalarParameterValue(TEXT("WorldRadius"),Definition->Radius);
        ImpactMaterial->SetVectorParameterValue(TEXT("Tint"),bValidTarget ? FLinearColor::White : FLinearColor(1.f,.06f,.04f));
        ImpactMaterial->SetScalarParameterValue(TEXT("Invalid"),bValidTarget ? 0.f : 1.f);
        return;
    }
    if (Definition->bTargetedDirection)
    {
        RangeDecal->SetVisibility(false);
        const float Extent=Definition->DirectionExtent();
        const FVector Size(40,Extent,Extent);
        if (ImpactDecal->DecalSize!=Size) { ImpactDecal->DecalSize=Size; ImpactDecal->MarkRenderStateDirty(); }
        ImpactDecal->SetWorldLocation(Feet+FVector(0,0,8));
        // Material uses world XY, avoiding decal UV orientation assumptions.
        ImpactMaterial->SetVectorParameterValue(TEXT("ShapeOrigin"),FLinearColor(Feet.X,Feet.Y,Feet.Z));
        const FVector Facing=(AimLocation-Feet).GetSafeNormal2D();
        ImpactMaterial->SetVectorParameterValue(TEXT("ShapeForward"),FLinearColor(Facing.X,Facing.Y,0));
        ImpactMaterial->SetScalarParameterValue(TEXT("Radius"),Definition->Radius);
        ImpactMaterial->SetScalarParameterValue(TEXT("HalfAngle"),FMath::DegreesToRadians(Definition->ArcDegrees*.5f));
        ImpactMaterial->SetScalarParameterValue(TEXT("Length"),Definition->TargetLineLength);
        ImpactMaterial->SetScalarParameterValue(TEXT("HalfWidth"),Definition->TargetLineHalfWidth);
        ImpactMaterial->SetScalarParameterValue(TEXT("Shape"),Definition->UsesLineTargeting() ? 1.f : 0.f);
        ImpactMaterial->SetVectorParameterValue(TEXT("Tint"),bValidTarget ? FLinearColor::White : FLinearColor(1.f,.06f,.04f));
        ImpactMaterial->SetScalarParameterValue(TEXT("Invalid"),bValidTarget ? 0.f : 1.f);
        return;
    }
    RangeMaterial->SetScalarParameterValue(TEXT("WorldRadius"),Definition->LeapDistance);
    ImpactMaterial->SetScalarParameterValue(TEXT("WorldRadius"),Definition->Radius);
    const FVector RangeSize(40,Definition->LeapDistance,Definition->LeapDistance);
    if (RangeDecal->DecalSize!=RangeSize) { RangeDecal->DecalSize=RangeSize; RangeDecal->MarkRenderStateDirty(); }
    RangeDecal->SetWorldLocation(Feet+FVector(0,0,8));
    const float ImpactExtent=Definition->GetImpactQueryRadius();
    const FVector ImpactSize(150,ImpactExtent,ImpactExtent);
    if (ImpactDecal->DecalSize!=ImpactSize) { ImpactDecal->DecalSize=ImpactSize; ImpactDecal->MarkRenderStateDirty(); }
    FVector Facing=(AimLocation-Feet).GetSafeNormal2D();
    if (Facing.IsNearlyZero()) Facing=C->GetActorForwardVector().GetSafeNormal2D();
    FVector Impact;
    ResolveLeapImpactGround(C,Definition,AimLocation,Facing,Impact);
    ImpactDecal->SetWorldLocation(Impact+FVector(0,0,8));
    if (Definition->UsesLeapContactFootprint())
    {
        ImpactMaterial->SetVectorParameterValue(TEXT("ShapeOrigin"),FLinearColor(Impact.X,Impact.Y,Impact.Z));
        ImpactMaterial->SetVectorParameterValue(TEXT("ShapeForward"),FLinearColor(Facing.X,Facing.Y,0));
        ImpactMaterial->SetScalarParameterValue(TEXT("Radius"),Definition->Radius);
        ImpactMaterial->SetScalarParameterValue(TEXT("PresentationScale"),Definition->EffectScale.X);
        ImpactMaterial->SetScalarParameterValue(TEXT("PitRadius"),Definition->RockPitRadius);
        ImpactMaterial->SetScalarParameterValue(TEXT("CrackHalfWidth"),Definition->RockCrackHalfWidth);
        ImpactMaterial->SetScalarParameterValue(TEXT("RingInner"),Definition->RockRingInnerRadius);
        ImpactMaterial->SetScalarParameterValue(TEXT("Length"),Definition->LeapCrackLength);
        ImpactMaterial->SetScalarParameterValue(TEXT("HalfWidth"),Definition->LeapCrackHalfWidth);
    }
    ImpactMaterial->SetVectorParameterValue(TEXT("Tint"), bValidTarget ? FLinearColor::White : FLinearColor(1.f,.06f,.04f));
    ImpactMaterial->SetScalarParameterValue(TEXT("Invalid"), bValidTarget ? 0.f : 1.f);
}

void UUmbraSkillTargetingComponent::TickComponent(float Delta,ELevelTick Tick,FActorComponentTickFunction* Function)
{
    Super::TickComponent(Delta,Tick,Function);
    if (GetOwner()->HasAuthority() && PrimaryModeInput.IsValid())
    {
        auto* PC=Cast<APlayerController>(GetOwner());
        auto* ASC=PC ? UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()) : nullptr;
        if (!ASC || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || !FindWaveAttackDefinition())
        { PrimaryModeInput=FGameplayTag(); OnRep_WaveAttackMode(); }
    }
    UpdateProjectilePrediction();
    if (!Definition) return;
    auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    auto* ASC=PC ? UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()) : nullptr;
    if (!PC || !ASC || PC->GetPawn()!=AimingPawn.Get() || PC->IsCharacterMenuOpen()
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned))
    { CancelTargeting(); return; }
    if (bPending) return;
    if (!bRecoveryAim && ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking)) { CancelTargeting(); return; }
    UpdateCursorTarget();
}

bool UUmbraSkillTargetingComponent::UpdateCursorTarget()
{
    auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    if (!PC || !Definition) return false;
    FVector Origin,Direction; FHitResult Hit;
    FCollisionObjectQueryParams Objects; Objects.AddObjectTypesToQuery(ECC_WorldStatic); Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(SkillAimCursor),false,PC->GetPawn());
    PC->AddCameraCursorIgnores(Query);
    if (bRecoveryAim) for (TActorIterator<APawn> It(GetWorld()); It; ++It) Query.AddIgnoredActor(*It);
    if (IsPointerOverUI() || !PC->DeprojectMousePositionToWorld(Origin,Direction)
        || !AUmbraCutawayRegion::TraceVisible(GetWorld(),Hit,Origin,Origin+Direction*(bRecoveryAim ? HALF_WORLD_MAX : 100000.f),Query,&Objects))
    { bValidTarget=false; TargetStatus=FText::FromString(TEXT("请选择地面位置")); UpdateIndicators(); return false; }
    return UpdateTargetLocation(Hit.ImpactPoint);
}

bool UUmbraSkillTargetingComponent::HandlePointerKey(FKey Key,EInputEvent Event)
{
    if (ConsumedKeys.Contains(Key))
    { if (Event==IE_Released) ConsumedKeys.Remove(Key); return true; }
    if (Definition && Definition->bQuickCast) return false;
    if (!IsTargeting() || (Key!=EKeys::LeftMouseButton && Key!=EKeys::RightMouseButton && Key!=EKeys::Escape)) return false;
    if (Event==IE_Pressed)
    {
        ConsumedKeys.Add(Key);
        if (Key==EKeys::LeftMouseButton) { if (!IsPointerOverUI()) ConfirmTargeting(); }
        else if (!bPending) CancelTargeting();
    }
    return true;
}

void UUmbraSkillTargetingComponent::ConfirmTargeting()
{
    if (!Definition || !bValidTarget || bPending) return;
    bPending=true;
    if (bRecoveryAim) ServerConfirmRecovery(AimLocation,++Serial,LocalRecoveryToken);
    else ServerConfirm(SpecHandle,AimLocation,++Serial,PrimaryAimActor.Get());
}

void UUmbraSkillTargetingComponent::ServerConfirm_Implementation(FGameplayAbilitySpecHandle Handle,FVector_NetQuantize Location,uint32 Request,AActor* Target)
{
    auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    auto* ASC=PC ? Cast<UUmbraAbilitySystemComponent>(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn())) : nullptr;
    FText Reason=FText::FromString(TEXT("当前无法释放"));
    bool Accepted=false;
    if (ASC)
    {
        const auto* Spec=ASC->FindAbilitySpecFromHandle(Handle);
        const auto* D=Spec ? Cast<UUmbraSweepDefinition>(Spec->SourceObject.Get()) : nullptr;
        if (D && (!D->bTogglePrimaryAttackMode || (IsWaveAttackMode() && D==FindWaveAttackDefinition())))
        {
            const auto* Character=Cast<AUmbraPlayerCharacter>(PC->GetPawn());
            const bool bValidActor = !Target || (D->IsMobilePrimarySkill() && IsValid(Target)
                && Target!=PC->GetPawn() && Target->GetWorld()==GetWorld()
                && Target->Implements<UUmbraAttackable>() && IUmbraAttackable::Execute_CanBeAttacked(Target)
                && Character && Character->IsTargetInPrimaryAttackRange(Target));
            if (bValidActor) Accepted=ASC->ActivateTargetedLeap(Handle,Target ? Target->GetActorLocation() : FVector(Location),Reason,Target);
        }
    }
    ClientConfirmResult(Request,Accepted,Reason);
}

void UUmbraSkillTargetingComponent::ClientConfirmResult_Implementation(uint32 Request,bool bAccepted,const FText& Reason)
{
    if (Request!=Serial || !Definition) return;
    bPending=false;
    if (!bAccepted) PredictionLockUntil=0.;
    if (bAccepted || Definition->bQuickCast) { bRecoveryAim=false; CancelTargeting(); }
    else { bValidTarget=false; TargetStatus=Reason; UpdateIndicators(); }
}

void UUmbraSkillTargetingComponent::ResetForCharacterSwitch()
{
    CancelTargeting();
    PrimaryModeInput=FGameplayTag();
    OnRep_WaveAttackMode();
    PredictionLockUntil = 0.;
    if (PredictionActor) PredictionActor->Destroy();
    PredictionActor = nullptr; SidePredictionDecals.Reset(); SidePredictionMaterials.Reset();
    PredictionDecal = nullptr;
    PredictionMaterial = nullptr;
    PredictionDefinition = nullptr;
    ConsumedKeys.Reset();
}

void UUmbraSkillTargetingComponent::CancelTargeting()
{
    const uint32 CancelToken=bRecoveryAim ? LocalRecoveryToken : 0;
    bRecoveryAim=false; LocalRecoveryToken=0;
    ++Serial; bPending=false; PrimaryAimActor.Reset(); bValidTarget=false; Definition=nullptr; SpecHandle=FGameplayAbilitySpecHandle(); AimingPawn.Reset();
    if (RangeDecal) RangeDecal->DestroyComponent();
    if (ImpactDecal) ImpactDecal->DestroyComponent();
    RangeDecal=nullptr; ImpactDecal=nullptr; RangeMaterial=nullptr; ImpactMaterial=nullptr;
    if (IndicatorActor) IndicatorActor->Destroy();
    IndicatorActor=nullptr;
    if (Prompt) Prompt->RemoveFromParent();
    Prompt=nullptr;
    if (CancelToken) ServerCancelRecovery(CancelToken);
}
void UUmbraSkillTargetingComponent::EndPlay(const EEndPlayReason::Type Reason)
{ CancelTargeting(); if (PredictionActor) PredictionActor->Destroy(); PredictionActor=nullptr;SidePredictionDecals.Reset();SidePredictionMaterials.Reset(); PredictionDecal=nullptr; PredictionMaterial=nullptr; PredictionDefinition=nullptr; Super::EndPlay(Reason); }


void UUmbraSkillTargetingComponent::UpdateProjectilePrediction()
{
    if (PredictionDecal) PredictionDecal->SetVisibility(false);
    for(auto Side:SidePredictionDecals)if(IsValid(Side))Side->SetVisibility(false);
    auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    auto* C=PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr;
    auto* ASC=C ? Cast<UUmbraAbilitySystemComponent>(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(C)) : nullptr;
    if (!PC || !PC->IsLocalController() || !C || !ASC || PC->IsCharacterMenuOpen()
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned))
    { PredictionLockUntil=0.; return; }
    if (!C->GetCharacterMovement()->IsMovingOnGround() || (Definition && !Definition->bQuickCast)) return;
    const bool bAttacking=ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking);
    const bool bLocked=PredictionLockUntil>GetWorld()->GetTimeSeconds() && (bPending || bAttacking);
    const UUmbraSweepDefinition* D=nullptr;
    for (const auto& Spec:ASC->GetActivatableAbilities())
    {
        auto* Candidate=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get());
        if (Candidate && Candidate->bShowProjectilePrediction && Candidate->bQuickCast
            && Candidate->bTargetedDirection && Candidate->Execution==EUmbraSkillExecution::Projectile)
        {
            if (!bLocked && (bAttacking || (UmbraSkills::AreCooldownsEnabled() && ASC->HasMatchingGameplayTag(Candidate->CooldownTag)))) return;
            D=Candidate; break;
        }
    }
    if (!D || !D->TargetIndicatorMaterial || !bLocked) return;
    FVector Facing=bLocked && D->bCastWhileMoving ? (PredictionAimPoint-C->GetActorLocation()).GetSafeNormal2D() : PredictionForward;
    if (Facing.IsNearlyZero()) Facing=PredictionForward;
    if (!bLocked)
    {
        FVector Ray,Direction,Ground; FHitResult Hit; FText Reason;
        FCollisionObjectQueryParams Objects;Objects.AddObjectTypesToQuery(ECC_WorldStatic);Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(ProjectilePreviewCursor),false,C);
        PC->AddCameraCursorIgnores(Query);
        if (IsPointerOverUI() || !PC->DeprojectMousePositionToWorld(Ray,Direction)
            || !AUmbraCutawayRegion::TraceVisible(GetWorld(),Hit,Ray,Ray+Direction*100000.f,Query,&Objects)
            || !EvaluateTarget(C,D,Hit.ImpactPoint,true,Ground,Reason)) return;
        Facing=(Ground-C->GetActorLocation()).GetSafeNormal2D();
    }
    if (!PredictionActor)
    {
        PredictionActor=GetWorld()->SpawnActor<AActor>(); if (!PredictionActor) return;
        PredictionDecal=NewObject<UDecalComponent>(PredictionActor);
        PredictionDecal->ComponentTags.Add(TEXT("Umbra.ProjectilePrediction"));PredictionDecal->RegisterComponent();
        PredictionDecal->SetWorldRotation(FRotator(-90,0,0));PredictionDecal->SetFadeScreenSize(0.f);
    }
    if (PredictionDefinition!=D || !PredictionMaterial)
    {
        PredictionDefinition=const_cast<UUmbraSweepDefinition*>(D);
        PredictionMaterial=UMaterialInstanceDynamic::Create(D->TargetIndicatorMaterial,this);
        PredictionDecal->SetDecalMaterial(PredictionMaterial);
        PredictionMaterial->SetScalarParameterValue(TEXT("Preview"),1.f);
        PredictionMaterial->SetScalarParameterValue(TEXT("Shape"),1.f);
        PredictionMaterial->SetScalarParameterValue(TEXT("Fill"),.015f);
        PredictionMaterial->SetScalarParameterValue(TEXT("ShowMarker"),1.f);
        PredictionMaterial->SetScalarParameterValue(TEXT("Invalid"),0.f);
    }
    const auto Branch=UmbraSkillBranches::Capture(D,ASC);
    const auto Draw=[&](UDecalComponent* Decal,UMaterialInstanceDynamic* Material,FVector Direction)
    {
        const FVector Launch=C->GetActorLocation()+FVector(0,0,15);
        float Length=D->TargetLineLength*Branch.Range;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(ProjectilePreviewPath),false,C);
        for(TActorIterator<APawn> It(GetWorld());It;++It)Query.AddIgnoredActor(*It);
        FCollisionObjectQueryParams Objects;Objects.AddObjectTypesToQuery(ECC_WorldStatic);Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
        FHitResult Wall;
        if(GetWorld()->SweepSingleByObjectType(Wall,Launch,Launch+Direction*Length,Direction.Rotation().Quaternion(),Objects,
            FCollisionShape::MakeBox(FVector(D->ProjectileRadius,D->TargetLineHalfWidth*Branch.Width,D->ProjectileRadius)),Query))Length*=Wall.Time;
        if(Branch.Mutation!=5)
            for(TActorIterator<APawn> It(GetWorld());It;++It)
                if(*It!=C&&It->Implements<UUmbraAttackable>()&&IUmbraAttackable::Execute_CanBeAttacked(*It)
                    &&UmbraSkillBranches::ContainsWaveTarget(D,Branch,Launch,Direction,It->GetActorLocation()))
                    Length=FMath::Min(Length,FVector::DotProduct(It->GetActorLocation()-Launch,Direction));
        FVector Feet=C->GetActorLocation();Feet.Z-=C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        Decal->DecalSize=FVector(80,D->TargetLineLength*Branch.Range+100,D->TargetLineLength*Branch.Range+100);
        Decal->MarkRenderStateDirty();Decal->SetWorldLocation(Feet+FVector(0,0,8));
        Material->SetVectorParameterValue(TEXT("ShapeOrigin"),FLinearColor(Feet.X,Feet.Y,Feet.Z));
        Material->SetVectorParameterValue(TEXT("ShapeForward"),FLinearColor(Direction.X,Direction.Y,0));
        Material->SetVectorParameterValue(TEXT("Tint"),FLinearColor(1,.82f,.35f));
        Material->SetScalarParameterValue(TEXT("Length"),Length);
        Material->SetScalarParameterValue(TEXT("HalfWidth"),D->TargetLineHalfWidth*Branch.Width);
        Material->SetScalarParameterValue(TEXT("Strength"),.9f);
        Decal->SetVisibility(Length>1.f);
    };
    Draw(PredictionDecal,PredictionMaterial,Facing);
    if(Branch.Mutation==4)
    {
        while(SidePredictionDecals.Num()<2)
        {
            auto* Decal=NewObject<UDecalComponent>(PredictionActor);Decal->RegisterComponent();
            Decal->ComponentTags.Add(TEXT("Umbra.ProjectilePrediction"));Decal->SetWorldRotation(FRotator(-90,0,0));Decal->SetFadeScreenSize(0.f);
            auto* Material=UMaterialInstanceDynamic::Create(D->TargetIndicatorMaterial,this);
            Material->SetScalarParameterValue(TEXT("Preview"),1.f);Material->SetScalarParameterValue(TEXT("Shape"),1.f);
            Material->SetScalarParameterValue(TEXT("Fill"),.005f);Material->SetScalarParameterValue(TEXT("ShowMarker"),1.f);
            Material->SetScalarParameterValue(TEXT("Invalid"),0.f);Decal->SetDecalMaterial(Material);
            SidePredictionDecals.Add(Decal);SidePredictionMaterials.Add(Material);
        }
        for(int32 I=0;I<2;++I)Draw(SidePredictionDecals[I],SidePredictionMaterials[I],Facing.RotateAngleAxis((I==0?-1.f:1.f)*Branch.SpreadDegrees,FVector::UpVector));
    }
}

void UUmbraSkillTargetingComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UUmbraSkillTargetingComponent,PrimaryModeInput);
}
UUmbraSweepDefinition* UUmbraSkillTargetingComponent::FindWaveAttackDefinition(FGameplayAbilitySpecHandle* Handle) const
{
    const auto* PC=Cast<APlayerController>(GetOwner());
    const auto* ASC=PC ? Cast<UUmbraAbilitySystemComponent>(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn())) : nullptr;
    if (!ASC) return nullptr;
    for (const auto& Spec:ASC->GetActivatableAbilities())
        if (auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get()); D && D->bTogglePrimaryAttackMode
            && Spec.GetDynamicSpecSourceTags().HasTagExact(PrimaryModeInput))
        { if (Handle) *Handle=Spec.Handle; return D; }
    return nullptr;
}
bool UUmbraSkillTargetingComponent::IsCoreBowMode() const
{
    const auto* D=FindWaveAttackDefinition(); return D && D->IsCoreBowSkill();
}
bool UUmbraSkillTargetingComponent::IsMobilePrimaryMode() const
{
    const auto* D=FindWaveAttackDefinition(); return D && D->IsMobilePrimarySkill();
}
bool UUmbraSkillTargetingComponent::HasActiveMobilePrimaryCast() const
{
    const auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    const auto* ASC=PC ? UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()) : nullptr;
    if (ASC) for (const auto& Spec:ASC->GetActivatableAbilities())
        if (const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get()); Spec.IsActive() && D && D->IsMobilePrimarySkill()) return true;
    return false;
}
void UUmbraSkillTargetingComponent::ServerCancelMobilePrimaryCast_Implementation()
{
    const auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    if (auto* C=PC ? Cast<AUmbraPlayerCharacter>(PC->GetPawn()) : nullptr) C->WaveReadyUntil=0.;
    auto* ASC=PC ? UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()) : nullptr;
    if (!ASC) return;
    TArray<FGameplayAbilitySpecHandle> Handles;
    for (const auto& Spec:ASC->GetActivatableAbilities())
        if (const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get()); Spec.IsActive() && D && D->IsMobilePrimarySkill()) Handles.Add(Spec.Handle);
    for (const auto Handle:Handles) ASC->CancelAbilityHandle(Handle);
}
bool UUmbraSkillTargetingComponent::HasActiveCoreBowCast() const
{
    const auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    const auto* ASC=PC ? UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()) : nullptr;
    if (ASC) for (const auto& Spec:ASC->GetActivatableAbilities())
        if (const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get()); Spec.IsActive() && D && D->IsCoreBowSkill()) return true;
    return false;
}
void UUmbraSkillTargetingComponent::ServerCancelCoreBowCast_Implementation()
{
    const auto* PC=Cast<AUmbraPlayerController>(GetOwner());
    auto* ASC=PC ? UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()) : nullptr;
    if (!ASC) return;
    TArray<FGameplayAbilitySpecHandle> Handles;
    for (const auto& Spec:ASC->GetActivatableAbilities())
        if (const auto* D=Cast<UUmbraSweepDefinition>(Spec.SourceObject.Get()); Spec.IsActive() && D && D->IsCoreBowSkill()) Handles.Add(Spec.Handle);
    for (const auto Handle:Handles) ASC->CancelAbilityHandle(Handle);
}
bool UUmbraSkillTargetingComponent::IsWaveAttackMode() const { return PrimaryModeInput.IsValid() && FindWaveAttackDefinition()!=nullptr; }
float UUmbraSkillTargetingComponent::GetWaveAttackRange() const
{ const auto* D=FindWaveAttackDefinition();return IsWaveAttackMode() && D ? D->TargetLineLength*UmbraSkillBranches::Capture(D,UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Cast<AUmbraPlayerController>(GetOwner())->GetPawn())).Range : 0.f; }
void UUmbraSkillTargetingComponent::OnRep_WaveAttackMode()
{
    if (auto* PC=Cast<AUmbraPlayerController>(GetOwner())) PC->ClearPrimaryAttackIntent();
}
void UUmbraSkillTargetingComponent::ServerSetWaveAttackMode_Implementation(FGameplayTag Input)
{
    const auto* PC=Cast<APlayerController>(GetOwner());
    const auto* ASC=PC ? UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(PC->GetPawn()) : nullptr;
    PrimaryModeInput=Input;
    if (!ASC || !FindWaveAttackDefinition() || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)) PrimaryModeInput=FGameplayTag();
    OnRep_WaveAttackMode();ClientWaveAttackMode(PrimaryModeInput);GetOwner()->ForceNetUpdate();
}
bool UUmbraSkillTargetingComponent::TryWavePrimaryAttack(AActor* Target)
{
    auto* PC=Cast<AUmbraPlayerController>(GetOwner());auto* C=PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr;
    auto* ASC=C ? Cast<UUmbraAbilitySystemComponent>(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(C)) : nullptr;
    FGameplayAbilitySpecHandle Handle;auto* D=FindWaveAttackDefinition(&Handle);
    if (!IsWaveAttackMode() || !PC || !PC->IsLocalController() || !C || !ASC || !D || bPending || bRecoveryAim
        || PC->IsCharacterMenuOpen() || !C->GetCharacterMovement()->IsMovingOnGround()
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Attacking) || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)
        || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned)
        || (UmbraSkills::AreCooldownsEnabled() && ASC->HasMatchingGameplayTag(D->CooldownTag))) return false;
    if (Target && (!Target->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Target)
        || FVector::DistSquared2D(C->GetActorLocation(),Target->GetActorLocation())>FMath::Square(D->TargetLineLength*UmbraSkillBranches::Capture(D,ASC).Range))) return false;
    CancelTargeting(); Definition=D;SpecHandle=Handle;AimingPawn=C;
    const bool bValid=Target ? UpdateTargetLocation(Target->GetActorLocation()) : UpdateCursorTarget();
    if (!bValid) { CancelTargeting(); return false; }
    PredictionForward=(AimLocation-C->GetActorLocation()).GetSafeNormal2D();
    PredictionAimPoint=C->GetActorLocation()+PredictionForward*D->TargetLineLength*UmbraSkillBranches::Capture(D,ASC).Range;
    const FVector Phases=D->bScaleCastWithAttackSpeed ? D->GetCastPhaseDurations(ASC->GetNumericAttribute(UUmbraAttributeSet::GetAttackSpeedAttribute())) : FVector::ZeroVector;
    PredictionLockUntil=GetWorld()->GetTimeSeconds()+(D->bScaleCastWithAttackSpeed ? Phases.X+Phases.Y : D->GetReleaseDelay());
    PrimaryAimActor=D->IsMobilePrimarySkill() ? Target : nullptr; ConfirmTargeting();return true;
}

void UUmbraSkillTargetingComponent::ClientWaveAttackMode_Implementation(FGameplayTag Input)
{
    if (PrimaryModeInput!=Input) { PrimaryModeInput=Input; OnRep_WaveAttackMode(); }
}
