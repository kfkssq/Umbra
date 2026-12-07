#include "Skills/UmbraPeriodicEnchantmentComponent.h"
#include "Skills/UmbraSweepDefinition.h"
#include "AbilitySystem/Damage/UmbraDamage.h"
#include "AbilitySystem/UmbraAttributeSet.h"
#include "AbilitySystemComponent.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "GameplayTags/UmbraGameplayTags.h"

bool UUmbraPeriodicEnchantmentComponent::Attach(UAbilitySystemComponent* Source, UAbilitySystemComponent* Target,
	const UUmbraSweepDefinition* Definition, const FUmbraSkillDamageSnapshot& Snapshot, UUmbraDamageRules* Rules, float Total, bool bStatusOwned)
{
	float Unused;
	// Validate without drawing another base value; sampling already happened once in the hit request.
	FUmbraSkillDamageSnapshot Validation = Snapshot; Validation.Enchantment.Maximum = Validation.Enchantment.Minimum;
	if (!IsValid(Source) || !IsValid(Target) || !IsValid(Definition) || !Source->IsOwnerActorAuthoritative()
		|| !Target->IsOwnerActorAuthoritative() || !IsValid(Target->GetOwnerActor()) || !Target->GetWorld()
		|| !IsValid(Source->GetAvatarActor()) || !IsValid(Target->GetAvatarActor())
		|| !FMath::IsFinite(Total) || Total < 0.f || !Validation.SamplePeriodic(0.f, Unused)
		|| Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f) return false;
	auto* Component = Target->GetOwnerActor()->FindComponentByClass<UUmbraPeriodicEnchantmentComponent>();
	if (!Component)
	{
		Component = NewObject<UUmbraPeriodicEnchantmentComponent>(Target->GetOwnerActor());
		Component->RegisterComponent();
	}
	for (int32 Index = Component->Entries.Num() - 1; Index >= 0; --Index)
	{
		const auto& Old = Component->Entries[Index];
        // Keep the existing source/skill overwrite key; the single visible status
        // must not silently collapse independently authored skill payloads.
		if (Old.Source == Source && Old.Target == Target && Old.Definition == Definition)
		{
			Component->Cancel(Old.Id);
		}
	}
	auto& Entry = Component->Entries.AddDefaulted_GetRef();
	Entry.Source = Source; Entry.Target = Target; Entry.SourceAvatar = Source->GetAvatarActor(); Entry.TargetAvatar = Target->GetAvatarActor();
	Entry.Definition = Definition; Entry.Snapshot = Snapshot; Entry.Rules = Rules; Entry.Total = Total;
    Entry.bStatusOwned = bStatusOwned;
	Entry.Started = Component->GetWorld()->GetTimeSeconds(); Entry.Id = ++Component->NextId;
	const uint64 Id = Entry.Id;
	Entry.HealthHandle = Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute())
		.AddWeakLambda(Component, [Component, Id](const FOnAttributeChangeData& Change)
		{ if (Change.NewValue <= 0.f) Component->Cancel(Id); });
	Component->Schedule(Entry); return true;
}

void UUmbraPeriodicEnchantmentComponent::Cancel(uint64 Id)
{
	const int32 Index = Entries.IndexOfByPredicate([&](const auto& Entry) { return Entry.Id == Id; });
	if (Index == INDEX_NONE) return;
	auto& Entry = Entries[Index];
	GetWorld()->GetTimerManager().ClearTimer(Entry.Timer);
	if (Entry.Target.IsValid()) Entry.Target->GetGameplayAttributeValueChangeDelegate(UUmbraAttributeSet::GetHealthAttribute()).Remove(Entry.HealthHandle);
	Entries.RemoveAt(Index);
}

void UUmbraPeriodicEnchantmentComponent::Schedule(FUmbraPeriodicEnchantment& Entry)
{
	const double Boundary = FMath::Min(double(Entry.TickIndex) * Entry.Snapshot.PeriodicInterval, double(Entry.Snapshot.PeriodicDuration));
	const double Delay = Entry.Started + Boundary - GetWorld()->GetTimeSeconds();
	GetWorld()->GetTimerManager().SetTimer(Entry.Timer, FTimerDelegate::CreateUObject(this, &ThisClass::Pulse, Entry.Id),
		float(FMath::Max(Delay, double(SMALL_NUMBER))), false);
}

void UUmbraPeriodicEnchantmentComponent::Pulse(uint64 Id)
{
	for (;;)
	{
		const int32 Index = Entries.IndexOfByPredicate([&](const auto& Item) { return Item.Id == Id; });
		if (Index == INDEX_NONE) return;
		const auto Copy = Entries[Index];
		if (!Copy.Source.IsValid() || !Copy.Target.IsValid() || !Copy.SourceAvatar.IsValid() || !Copy.TargetAvatar.IsValid()
			|| Copy.Source->GetAvatarActor() != Copy.SourceAvatar.Get() || Copy.Target->GetAvatarActor() != Copy.TargetAvatar.Get()
			|| Copy.Target->GetNumericAttribute(UUmbraAttributeSet::GetHealthAttribute()) <= 0.f)
		{ Cancel(Id); return; }
		const double Boundary = FMath::Min(double(Copy.TickIndex) * Copy.Snapshot.PeriodicInterval, double(Copy.Snapshot.PeriodicDuration));
		if (double(GetWorld()->GetTimeSeconds()) < Copy.Started + Boundary)
		{ Schedule(Entries[Index]); return; }
		// Advance/remove before GAS callbacks: a reentrant hit can replace this entry safely.
		if (Boundary >= Copy.Snapshot.PeriodicDuration) Cancel(Id);
		else { Entries[Index].PreviousBoundary = Boundary; ++Entries[Index].TickIndex; }
		FUmbraDamageRequest Request(EUmbraDamageSource::Skill);
		Request.SkillDefinition = Copy.Definition; Request.Level = Copy.Snapshot.Level;
		Request.bIndependentPeriodicDamage = true; Request.bEnchantmentPeriodicDamage = true;
        Request.bStatusPeriodicDamage = Copy.bStatusOwned;
		Request.SkillDamage.bAudioCaptured = true; Request.SkillDamage.Audio = Copy.Snapshot.PeriodicAudio;
        // Status-owned ticks describe corrosion/burning, not the skill that applied
        // them. Ordinary authored periodic phases retain their captured descriptor.
        if (Copy.bStatusOwned && (Copy.Snapshot.Element == EUmbraWeaponDamageType::Fire
            || Copy.Snapshot.Element == EUmbraWeaponDamageType::Poison))
        {
            Request.SkillDamage.Audio.Form = Copy.Snapshot.Element == EUmbraWeaponDamageType::Fire
                ? EUmbraDamageAudioForm::Burn : EUmbraDamageAudioForm::Poison;
            Request.SkillDamage.Audio.Style = EUmbraDamageAudioStyle::Any;
            Request.SkillDamage.Audio.bFireLayer = false;
        }
		Request.Config.Typed.Model = EUmbraDamageModel::ExplicitChannels;
		Request.Config.Typed.bCanCritical = false; Request.Config.Typed.bUseDamageBuckets = true; Request.Config.Typed.Rules = Copy.Rules;
		auto& Channel = Request.Config.Typed.Channels.AddDefaulted_GetRef(); Channel.Type = Copy.Snapshot.Element;
		Channel.BaseDamage = float(double(Copy.Total) * (Boundary - Copy.PreviousBoundary) / Copy.Snapshot.PeriodicDuration);
		UmbraDamage::Apply(Copy.Source.Get(), Copy.Target.Get(), Request);
	}
}

void UUmbraPeriodicEnchantmentComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	while (!Entries.IsEmpty()) Cancel(Entries.Last().Id);
	Super::EndPlay(Reason);
}

void UUmbraPeriodicEnchantmentComponent::CancelElement(EUmbraWeaponDamageType Element)
{
    TArray<uint64> Ids;
    for (const auto& Entry : Entries) if (Entry.Snapshot.Element == Element) Ids.Add(Entry.Id);
    for (const uint64 Id : Ids) Cancel(Id);
}

void UUmbraPeriodicEnchantmentComponent::CancelStatusElement(EUmbraWeaponDamageType Element)
{
    TArray<uint64> Ids;
    for (const auto& Entry : Entries) if (Entry.bStatusOwned && Entry.Snapshot.Element == Element) Ids.Add(Entry.Id);
    for (const uint64 Id : Ids)
    {
        const auto* Entry = Entries.FindByPredicate([Id](const auto& Item) { return Item.Id == Id; });
        // GE expiry can run before TimerManager on the same frame. Settle the due
        // tail once before cancellation; early dispels never award future damage.
        if (Entry && GetWorld()->GetTimeSeconds() >= Entry->Started + Entry->Snapshot.PeriodicDuration) Pulse(Id);
        Cancel(Id);
    }
}
