#include "Skills/UmbraOrbitSword.h"
#include "Audio/UmbraEnchantmentAudio.h"
#include "Components/AudioComponent.h"
#include "Components/ChildActorComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Particles/ParticleSystemComponent.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "AbilitySystem/UmbraAbilitySystemComponent.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystemBlueprintLibrary.h"
#include "Interfaces/UmbraAttackable.h"
#include "GameplayTags/UmbraGameplayTags.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/MovementComponent.h"
#include "Net/UnrealNetwork.h"
#include "Engine/World.h"
#include "Engine/OverlapResult.h"
#include "EngineUtils.h"

AUmbraOrbitSword::AUmbraOrbitSword()
{
    bReplicates=true; PrimaryActorTick.bCanEverTick=true;
    Blade=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("OrbitBlade")); SetRootComponent(Blade);
    SourceVisual=CreateDefaultSubobject<UChildActorComponent>(TEXT("SourceVisual"));
    SourceVisual->SetupAttachment(Blade);
    OrbitAudio=CreateDefaultSubobject<UAudioComponent>(TEXT("OrbitAudio"));
    OrbitAudio->SetupAttachment(Blade); OrbitAudio->bAutoActivate=false; OrbitAudio->bStopWhenOwnerDestroyed=true;
    FlameAudio=CreateDefaultSubobject<UAudioComponent>(TEXT("FlameAudio"));
    EnchantmentAudio=CreateDefaultSubobject<UUmbraEnchantmentAudioComponent>(TEXT("EnchantmentAudio"));
    FlameAudio->SetupAttachment(Blade); FlameAudio->bAutoActivate=false; FlameAudio->bStopWhenOwnerDestroyed=true;
    Blade->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Blade->SetGenerateOverlapEvents(false);
    Trail=CreateDefaultSubobject<UParticleSystemComponent>(TEXT("SwordTrail")); Trail->SetupAttachment(Blade);
    Trail->bAutoActivate=false; Trail->bAutoDestroy=false; Trail->AddTickPrerequisiteActor(this);
    ElementalTrail=CreateDefaultSubobject<UNiagaraComponent>(TEXT("ElementalTrail"));
    SwordAura=CreateDefaultSubobject<UNiagaraComponent>(TEXT("SwordAura"));
    for (auto* FX : {ElementalTrail.Get(),SwordAura.Get()})
    { FX->SetupAttachment(Blade); FX->SetAutoActivate(false); FX->AddTickPrerequisiteActor(this); }
    // The ribbon frame translates with its owner but never inherits blade rotation or scale.
    ElementalTrail->SetAbsolute(true,true,true);
}
void AUmbraOrbitSword::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AUmbraOrbitSword, VisualSchool);
    DOREPLIFETIME(AUmbraOrbitSword, Branches);DOREPLIFETIME(AUmbraOrbitSword, SwordIndex);
    DOREPLIFETIME(AUmbraOrbitSword, Definition); DOREPLIFETIME(AUmbraOrbitSword, StartTime); DOREPLIFETIME(AUmbraOrbitSword, bRetiring);
}
void AUmbraOrbitSword::Initialize(const UUmbraSweepDefinition* InDefinition, const FUmbraSkillDamageSnapshot& InDamage,int32 InIndex,TSharedPtr<FUmbraSkillHitGroup> InGroup)
{
    CastDamage = InDamage;
    Branches=InDamage.Branches;SwordIndex=InIndex;HitGroup=InGroup?InGroup:MakeShared<FUmbraSkillHitGroup>();
    VisualSchool=InDamage.bHasEnchantment ? InDamage.Element : EUmbraWeaponDamageType::Slashing;
    Definition=InDefinition; StartTime=GetWorld()->GetTimeSeconds();
    PreviousCenter=GetOwner()->GetActorLocation(); OnRepDefinition();
    SetActorLocation(OrbitPoint(PreviousCenter,0.f));
}
void AUmbraOrbitSword::OnRepDefinition()
{
    if (!Definition) return;
    if (GetOwner())
    {
        AddTickPrerequisiteActor(GetOwner());
        if (auto* Movement=GetOwner()->FindComponentByClass<UMovementComponent>()) AddTickPrerequisiteComponent(Movement);
    }
    Blade->SetStaticMesh(Definition->OrbitSwordMesh);
    Blade->SetRelativeScale3D(Definition->OrbitSwordScale*Branches.VisualScale);
    const auto* Style=Definition->OrbitSchoolVisuals.Find(VisualSchool);
    const bool bOriginalFire=IsFireEnchanted() && Definition->OrbitFireVisual;
    UClass* VisualClass=bOriginalFire ? Definition->OrbitFireVisual.Get() : Style ? Style->SourceVisual.Get() : nullptr;
    if (VisualClass)
    {
        // Position before instantiating the untouched source components to avoid an origin streak.
        if (!GetOwner() || bRetiring) return;
        const float Clock=GetWorld()->GetGameState() ? GetWorld()->GetGameState()->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
        const float T=FMath::Max(0.f,Clock-StartTime);
        SetActorLocation(OrbitPoint(GetOwner()->GetActorLocation(),T));SetActorRotation(OrbitRotation(T));
        // Adapt only the source model's axes; the orbit actor keeps the original motion frame.
        const FRotator SourceRotation=bOriginalFire ? Definition->OrbitFireRotation : Style->SourceRotation;
        SourceVisual->SetRelativeRotation(Definition->OrbitSwordRotation.Quaternion().Inverse()*SourceRotation.Quaternion());
        Blade->SetVisibility(false,false);
        if (GetNetMode()!=NM_DedicatedServer && SourceVisual->GetChildActorClass()!=VisualClass)
            SourceVisual->SetChildActorClass(VisualClass);
        auto* SourceTrail=bOriginalFire ? Definition->OrbitFireTrail.Get() : Style->Trail.Get();
        if (GetNetMode()!=NM_DedicatedServer && SourceTrail && !ElementalTrail->GetAsset())
        {
            ElementalTrail->SetAsset(SourceTrail);
            UpdateTrailFrame();
            ElementalTrail->Activate(true);
        }
        return;
    }
    auto* TrailSystem=Style ? Style->Trail.Get() : Definition->OrbitTrailNiagara.Get();
    auto* AuraSystem=Style ? Style->Aura.Get() : Definition->OrbitSwordNiagara.Get();
    auto* Overlay=Style ? Style->Overlay.Get() : Definition->OrbitSwordOverlay.Get();
    auto* TrailMaterial=Style ? Style->TrailMaterial.Get() : Definition->OrbitTrailMaterial.Get();
    const FLinearColor TrailColor=Style ? Style->Color : Definition->OrbitTrailColor;
    const FLinearColor GlowColor=Style ? Style->Color : Definition->OrbitSwordGlowColor;
    const float GlowIntensity=Style ? Style->GlowIntensity : Definition->OrbitSwordGlowIntensity;
    FLinearColor AuraColor=Style ? Style->Color*Style->AuraIntensity : Definition->OrbitEnchantColor;
    if (Style) AuraColor.A=Style->Color.A;
    if ((IsFireEnchanted() || Style) && !bRetiring && GetNetMode()!=NM_DedicatedServer && !ElementalTrail->GetAsset() && TrailSystem)
    {
        if (!GetOwner()) return;
        const float Clock=GetWorld()->GetGameState() ? GetWorld()->GetGameState()->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
        const float T=FMath::Max(0.f,Clock-StartTime);
        SetActorLocation(OrbitPoint(GetOwner()->GetActorLocation(),T));
        SetActorRotation(OrbitRotation(T));
        Blade->SetOverlayMaterial(Overlay);
        if (Overlay)
        {
            auto* Glow=UMaterialInstanceDynamic::Create(Overlay,this);
            FLinearColor Color=GlowColor*GlowIntensity; Color.A=1.f;
            Glow->SetVectorParameterValue(TEXT("Color"),Color);
            Blade->SetOverlayMaterial(Glow);
        }
        const FVector Root=Blade->GetSocketTransform(TEXT("TrailRoot"),RTS_Component).GetLocation();
        const FVector Tip=Blade->GetSocketTransform(TEXT("TrailTip"),RTS_Component).GetLocation();
        const float Length=FVector::Distance(Root,Tip);
        for (auto* FX : {SwordAura.Get()})
        {
            FX->SetRelativeLocation((Root+Tip)*.5f);
            FX->SetRelativeRotation(FRotationMatrix::MakeFromZ(Tip-Root).Rotator());
        }
        ElementalTrail->SetAsset(TrailSystem);
        if (TrailMaterial)
        {
            auto* TrailMID=UMaterialInstanceDynamic::Create(TrailMaterial,this);
            FLinearColor Core=TrailColor*300.f; Core.A=1.f;
            TrailMID->SetVectorParameterValue(TEXT("emissive color"),Core);
            ElementalTrail->SetVariableMaterial(TEXT("User.TrailMaterial"),TrailMID);
        }
        ElementalTrail->SetVariableLinearColor(TEXT("User.Color"),TrailColor);
        ElementalTrail->SetVariableFloat(TEXT("User.Trail Width"),Definition->OrbitTrailWidth);
        ElementalTrail->SetVariableFloat(TEXT("User.TrailLifetime"),Definition->OrbitTrailLifetime);
        UpdateTrailFrame();
        ElementalTrail->Activate(true);
        if (AuraSystem)
        {
            SwordAura->SetAsset(AuraSystem);
            SwordAura->SetVariableLinearColor(TEXT("User.Color"),AuraColor);
            SwordAura->SetVariableLinearColor(TEXT("User.Color001"),AuraColor);
            SwordAura->SetVariableFloat(TEXT("User.SwordLength"),Length);
            SwordAura->SetVariableVec2(TEXT("User.FlameSizeMin"),FVector2D(5.629706f,6.62435f)*Definition->OrbitFlameSizeScale);
            SwordAura->SetVariableVec2(TEXT("User.FlameSizeMax"),FVector2D(10.502908f,12.107136f)*Definition->OrbitFlameSizeScale);
            SwordAura->Activate(true);
        }
    }
    if (IsFireEnchanted() && !bRetiring && !Definition->OrbitTrailNiagara && Definition->OrbitTrail && GetNetMode()!=NM_DedicatedServer && !Trail->Template)
    {
        // Seed after positioning the mesh; never create a world-origin-to-sword streak.
        if (GetOwner()) { const float Clock=GetWorld()->GetGameState() ? GetWorld()->GetGameState()->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds(); const float T=FMath::Max(0.f,Clock-StartTime); SetActorLocation(OrbitPoint(GetOwner()->GetActorLocation(),T)); SetActorRotation(OrbitRotation(T)); }
        Trail->SetTemplate(Definition->OrbitTrail);
        Trail->BeginTrails(TEXT("TrailRoot"),TEXT("TrailTip"),ETrailWidthMode_FromFirst,1.f);
    }
}
FVector AUmbraOrbitSword::OrbitPoint(const FVector& Center, float Time) const
{
    const float A=Time*2.f*PI/RotationPeriod()+FMath::DegreesToRadians(SwordIndex*120.f);
    return Center+FVector(FMath::Cos(A)*Definition->OrbitRadius,FMath::Sin(A)*Definition->OrbitRadius,Definition->OrbitHeight);
}
FRotator AUmbraOrbitSword::OrbitRotation(float Time) const
{
    return FRotator(0.f,Time*360.f/RotationPeriod()+SwordIndex*120.f,0.f)+Definition->OrbitSwordRotation;
}
float AUmbraOrbitSword::RotationPeriod() const { return Definition->OrbitPeriod/FMath::Max(1.f,Branches.Speed); }
void AUmbraOrbitSword::UpdateTrailFrame()
{
    if (!IsValid(GetOwner())) return;
    const FVector Center=GetOwner()->GetActorLocation();
    ElementalTrail->SetWorldLocationAndRotation(Center,FRotator::ZeroRotator);
    ElementalTrail->SetWorldScale3D(FVector::OneVector);
    if (bRetiring) return; // Existing local samples follow the center while fading.
    if (SourceVisual->GetChildActorClass())
    {
        auto* VisualActor=SourceVisual->GetChildActor();
        auto* Mesh=VisualActor ? VisualActor->FindComponentByClass<USkeletalMeshComponent>() : nullptr;
        auto* SourceTrail=ElementalTrail->GetAsset();
        if (!Mesh || !Mesh->GetSkeletalMeshAsset() || !SourceTrail) return;
        // Use the source mesh's actual longitudinal bounds, including its copied component transform.
        const auto Bounds=Mesh->GetSkeletalMeshAsset()->GetImportedBounds();
        FVector Root=Mesh->GetComponentTransform().TransformPosition(Bounds.Origin-FVector(0,0,Bounds.BoxExtent.Z));
        FVector Tip=Mesh->GetComponentTransform().TransformPosition(Bounds.Origin+FVector(0,0,Bounds.BoxExtent.Z));
        if (FVector::DistSquared2D(Tip,Center)<FVector::DistSquared2D(Root,Center)) Swap(Root,Tip);
        const FVector Facing=(Tip-Root).GetSafeNormal();
        const float Width=SourceTrail->GetExposedParameters().GetParameterValue<float>(
            FNiagaraVariable(FNiagaraTypeDefinition::GetFloatDef(),TEXT("User.OrbitTrailWidth")));
        // Ribbon samples are its centerline; its outer edge, not its center, must meet the tip.
        const FVector Position=Tip-Center-Facing*(Width*.5f);
        ElementalTrail->SetVariablePosition(TEXT("User.OrbitBladePosition"),Position);
        ElementalTrail->SetVariableVec3(TEXT("User.OrbitBladeFacing"),Facing);
        // Two coincident samples per frame tolerate fractional spawn-count rounding.
        // Only ribbon geometry uses this rate; decorative particles retain source spawn rates.
        ElementalTrail->SetVariableFloat(TEXT("User.OrbitRibbonSpawnRate"),
            2.f/FMath::Max(GetWorld()->GetDeltaSeconds(),.001f));
        ElementalTrail->SetVariablePosition(TEXT("User.OrbitBladeTipPosition"),Tip-Center);
        // SpawnPerUnit samples orbit motion, independent of the character's movement over the ground.
        const FVector LocalTip=Tip-Center;
        ElementalTrail->SetVariableVec3(TEXT("User.OrbitBladeVelocity"),
            FVector(-LocalTip.Y,LocalTip.X,0.f)*(2.f*PI/RotationPeriod()));
        return;
    }
    const FVector Root=Blade->GetSocketLocation(TEXT("TrailRoot"));
    const FVector Tip=Blade->GetSocketLocation(TEXT("TrailTip"));
    ElementalTrail->SetVariablePosition(TEXT("User.OrbitBladePosition"),(Root+Tip)*.5f-Center);
    ElementalTrail->SetVariableVec3(TEXT("User.OrbitBladeFacing"),(Tip-Root).GetSafeNormal());
}
float AUmbraOrbitSword::EffectiveDuration() const
{
    return Definition?FMath::Max(.1f,Definition->OrbitDuration+Branches.ExtraSeconds):0.f;
}
bool AUmbraOrbitSword::ReadEffectTime(float& Remaining,float& Duration) const
{
    Remaining=Duration=0.f;
    if(bRetiring||!Definition||!GetWorld())return false;
    const float Clock=GetWorld()->GetGameState()?GetWorld()->GetGameState()->GetServerWorldTimeSeconds():GetWorld()->GetTimeSeconds();
    Duration=EffectiveDuration();
    Remaining=FMath::Clamp(Duration-FMath::Max(0.f,Clock-StartTime),0.f,Duration);
    return Remaining>0.f;
}
void AUmbraOrbitSword::Tick(float Dt)
{
    Super::Tick(Dt);
    if (bRetiring) { UpdateTrailFrame(); return; }
    if (!Definition || !IsValid(GetOwner())) { if (HasAuthority()) Destroy(); return; }
    const FVector Center=GetOwner()->GetActorLocation();
    const float Clock=GetWorld()->GetGameState() ? GetWorld()->GetGameState()->GetServerWorldTimeSeconds() : GetWorld()->GetTimeSeconds();
    const float NewAge=FMath::Max(0.f,Clock-StartTime);
    if (HasAuthority())
    {
        auto* ASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner());
        if (!ASC || ASC->GetAvatarActor()!=GetOwner() || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead)
            || ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Stunned) || NewAge>=EffectiveDuration())
        { Retire(); return; }
    }
    if (HasAuthority())
    {
        // Subdivide the arc, including movement of its center, to avoid tunnelling at ordinary low frame rates.
        const int32 Steps=FMath::Clamp(FMath::CeilToInt((NewAge-Age)/RotationPeriod()*36.f),1,128);
        FVector From=OrbitPoint(PreviousCenter,Age);
        for (int32 I=1;I<=Steps;++I)
        {
            const float Alpha=float(I)/Steps;
            const FVector To=OrbitPoint(FMath::Lerp(PreviousCenter,Center,Alpha),FMath::Lerp(Age,NewAge,Alpha));
            SweepBlade(From,To,FMath::Lerp(Age,NewAge,float(I-1)/Steps),FMath::Lerp(Age,NewAge,Alpha)); From=To;
        }
    }
    SetActorLocation(OrbitPoint(Center,NewAge));
    SetActorRotation(OrbitRotation(NewAge));
    UpdateTrailFrame();
    // A short pass per revolution, independent of the summon montage and damage ticks.
    if (const auto* Audio = Definition->EnchantmentAudio.Find(VisualSchool);Audio && SwordIndex==0)
        EnchantmentAudio->Start(*Audio, Blade, Definition->SkillAttenuation, Definition->SkillSoundVolume);
    if (SwordIndex==0 && !Definition->EnchantmentAudio.Contains(VisualSchool) && IsFireEnchanted() && GetNetMode()!=NM_DedicatedServer && Definition->OrbitLoopSound && !FlameAudio->Sound)
    {
        FlameAudio->SetSound(Definition->OrbitLoopSound);
        FlameAudio->AttenuationSettings=Definition->SkillAttenuation;
        // Keep the continuous bed separate from transient skill concurrency, which can steal voices.
        FlameAudio->FadeIn(.1f,Definition->SkillSoundVolume*Definition->OrbitLoopVolume);
    }
    const int32 Revolution=FMath::FloorToInt(NewAge/RotationPeriod());
    if (SwordIndex==0 && GetNetMode()!=NM_DedicatedServer && Revolution!=LastAudioRevolution && Definition->SustainPulseSound)
    {
        LastAudioRevolution=Revolution;
        OrbitAudio->SetSound(Definition->SustainPulseSound);
        OrbitAudio->AttenuationSettings=Definition->SkillAttenuation;
        OrbitAudio->SetVolumeMultiplier(Definition->SkillSoundVolume*Definition->OrbitPassVolume);
        OrbitAudio->Play();
    }
    Age=NewAge; PreviousCenter=Center;
}
void AUmbraOrbitSword::SweepBlade(const FVector& From, const FVector& To, float FromTime, float ToTime)
{
    auto* ASC=Cast<UUmbraAbilitySystemComponent>(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner()));
    if (!ASC) return;
    TArray<FHitResult> Hits; FCollisionQueryParams Query(SCENE_QUERY_STAT(OrbitSword),false,GetOwner());Query.AddIgnoredActor(this);
    const float Radius=Definition->OrbitHitRadius*Branches.HitRadiusScale;
    FVector Root=Blade->GetSocketTransform(TEXT("TrailRoot"),RTS_Component).GetLocation();
    FVector Tip=Blade->GetSocketTransform(TEXT("TrailTip"),RTS_Component).GetLocation();
    if(auto* Visual=SourceVisual->GetChildActor())
        if(auto* Mesh=Visual->FindComponentByClass<USkeletalMeshComponent>();Mesh&&Mesh->GetSkeletalMeshAsset())
        {
            const auto B=Mesh->GetSkeletalMeshAsset()->GetImportedBounds();
            Root=Blade->GetComponentTransform().InverseTransformPosition(Mesh->GetComponentTransform().TransformPosition(B.Origin-FVector(0,0,B.BoxExtent.Z)));
            Tip=Blade->GetComponentTransform().InverseTransformPosition(Mesh->GetComponentTransform().TransformPosition(B.Origin+FVector(0,0,B.BoxExtent.Z)));
        }
    const FTransform PreviousBlade(OrbitRotation(FromTime),From,Blade->GetComponentScale());
    const FTransform After(OrbitRotation(ToTime),To,Blade->GetComponentScale());
    const int32 Segments=FMath::Clamp(FMath::CeilToInt(FVector::Distance(PreviousBlade.TransformPosition(Root),PreviousBlade.TransformPosition(Tip))/FMath::Max(1.f,Radius)),1,32);
    for(int32 I=0;I<=Segments;++I)
    {
        const FVector Local=FMath::Lerp(Root,Tip,float(I)/Segments);TArray<FHitResult> Part;
        GetWorld()->SweepMultiByObjectType(Part,PreviousBlade.TransformPosition(Local),After.TransformPosition(Local),FQuat::Identity,
            FCollisionObjectQueryParams(ECC_Pawn),FCollisionShape::MakeSphere(Radius),Query);
        Hits.Append(Part);
    }
    TSet<TWeakObjectPtr<AActor>> Contacts;
    FCollisionQueryParams CoverQuery=Query;
    for(TActorIterator<APawn> It(GetWorld());It;++It)CoverQuery.AddIgnoredActor(*It);
    FCollisionObjectQueryParams CoverTypes;CoverTypes.AddObjectTypesToQuery(ECC_WorldStatic);CoverTypes.AddObjectTypesToQuery(ECC_WorldDynamic);
    for (const auto& Hit : Hits)
    {
        AActor* Target=Hit.GetActor();
        if (!IsValid(Target) || !Target->Implements<UUmbraAttackable>() || !IUmbraAttackable::Execute_CanBeAttacked(Target)) continue;
        if(Contacts.Contains(Target))continue;
        Contacts.Add(Target);
        const float Now=StartTime+ToTime;
        // One hit per blade contact episode; continuous overlap can hit once per actual revolution.
        if(const float* Previous=LastHit.Find(Target);Previous&&Touching.Contains(Target)&&Now-*Previous<RotationPeriod())continue;
        FHitResult Block;
        if (GetWorld()->LineTraceSingleByObjectType(Block,GetOwner()->GetActorLocation(),Target->GetActorLocation(),CoverTypes,CoverQuery)) continue;
        auto* TargetASC=UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(Target);
        if (!TargetASC) continue;
        const auto DamagePools=[&](){return TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute())
            +TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetToughnessAttribute())+TargetASC->GetNumericAttribute(UUmbraAttributeSet::GetShieldAttribute());};
        const float Before=DamagePools();
        const FVector Location=Target->GetActorLocation();
        FUmbraDamageRequest Request(EUmbraDamageSource::Skill); Request.SkillDefinition=Definition; Request.Config=Definition->Damage; Request.EffectClass=Definition->DamageEffect;
        Request.SkillDamage = CastDamage;
        Request.Level = CastDamage.Level;
        LastHit.Add(Target,Now); // Reserve before reentrant GAS events; other blades keep independent contacts.
        if (UmbraDamage::Apply(ASC,TargetASC,Request))
        {
            LastHit.Add(Target,Now);
            ++HitCounts.FindOrAdd(Target);
            FGameplayEventData Event; Event.EventTag=UmbraGameplayTags::Event_Combat_HitReceived; Event.Instigator=GetOwner(); Event.Target=Target;
            UAbilitySystemBlueprintLibrary::SendGameplayEventToActor(Target,Event.EventTag,Event);
            if (IsValid(TargetASC) && DamagePools() < Before)
                ASC->MulticastStormHit(Definition,Location,(Location-From).Rotation(),IsFireEnchanted());
        }
    }
    Touching=MoveTemp(Contacts);
}



void AUmbraOrbitSword::Retire()
{
    if (bRetiring) return;
    bRetiring=true; OnRepRetiring();
    if(HasAuthority()&&HitGroup)
        for(TActorIterator<AUmbraOrbitSword> It(GetWorld());It;++It)
            if(*It!=this&&!It->bRetiring&&It->HitGroup==HitGroup)It->Retire();
    if (HasAuthority() && Definition && SwordIndex==0)
        if (auto* ASC=Cast<UUmbraAbilitySystemComponent>(UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(GetOwner()));
            ASC && !ASC->HasMatchingGameplayTag(UmbraGameplayTags::State_Dead))
            ASC->MulticastSkillAccent(Definition,Definition->EndSound,.4f);
    if (HasAuthority())
    {
        ForceNetUpdate();
        const auto* Style=Definition ? Definition->OrbitSchoolVisuals.Find(VisualSchool) : nullptr;
        const float Tail=Definition && IsFireEnchanted() && Definition->OrbitFireVisual && Definition->OrbitFireTrail
            ? Definition->OrbitFireTrailCleanupDelay
            : Style && Style->SourceVisual && Style->Trail ? Style->SourceTrailCleanupDelay
            : Definition && Definition->OrbitTrailNiagara ? Definition->OrbitTrailLifetime+.1f : .2f;
        SetLifeSpan(Definition ? FMath::Max(Tail,Definition->OrbitTrailCleanupDelay) : .3f);
    }
}
void AUmbraOrbitSword::OnRepRetiring()
{
    if (!bRetiring) return;
    EnchantmentAudio->Stop();
    OrbitAudio->FadeOut(.1f,0.f);
    FlameAudio->FadeOut(.1f,0.f);
    // Stop emission and hide only the weapon; local ribbon samples still follow the owner until expiry.
    Blade->SetVisibility(false,false);
    SourceVisual->DestroyChildActor();
    Trail->EndTrails();
    ElementalTrail->Deactivate();
    SwordAura->DeactivateImmediate();
}
