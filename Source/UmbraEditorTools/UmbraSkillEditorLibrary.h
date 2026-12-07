#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "UmbraSkillEditorLibrary.generated.h"
class UUserWidget;
class UWidget;

/** Editor-only creation of editable widget templates; existing assets are never overwritten. */
UCLASS()
class UMBRAEDITORTOOLS_API UUmbraSkillEditorLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureGreystoneMobileGraph(class UAnimBlueprint* Blueprint, class UBlendSpace* Movement);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool PolishCharacterMenu();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ExtractLegendaryPowerEntry();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureStatAdjustmentUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigurePlayerVitals(class UMaterialInterface* ShieldMaterial);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureGreystoneBranches();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Testing") static bool ClickSkillNodeForTest(class UWidget* Node, bool bRightButton);
    /** Copies the approved whole C nameplate and installs two dynamic roster entries. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigurePartyUI();
    /** Retunes the approved poison volume for a persistent character status. Caller saves. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Status Authoring") static FString TunePoisonStatusVolume();
    /** Only modifies the project-owned review copy, never supplier assets. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Status Authoring") static FString ConfigurePoisonCloudReview(class UNiagaraSystem* System);
    /** Audits or refreshes only the approved BuffLoop poison system, never engine dependencies. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Status Authoring") static FString RefreshPoisonStatusSystem(bool bRefresh);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static class UBlueprint* CreateOriginalFireVisual(class USkeletalMeshComponent* SourceMesh, class UNiagaraComponent* SourceAura, const FString& AssetPath);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureGuardLayer(class UNiagaraSystem* System, bool bShell, class UMaterialInterface* ShieldMaterial = nullptr);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static int32 WhitenNeutralFocus(class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString AuditNiagaraColors(class UNiagaraSystem* System);
    /** Replaces rows through UE's CSV importer; caller saves the actual CurveTable package. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Balance") static bool FillBalanceCurveTable(class UCurveTable* Table, const FString& CSV);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureSchoolBanner();
    /** Register Designer widget identities before compiling Python-authored presentation changes. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool SaveAuthoredWidget(class UBlueprint* Blueprint);
    /** Restore the thin XP strip and place a skill-key styled level badge under the portrait. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureProgressionHUD();
    /** Explicit approved migration of the skill-tree asset; later calls preserve Designer edits. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool MigrateSixSkillTree(const TArray<class UUmbraSweepDefinition*>& Definitions);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool MigrateSkillPages(const TArray<class UUmbraSweepDefinition*>& Definitions);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool MigrateSkillColumns();
    /** Explicit reference-A shop migration. Existing migrated Designer layouts are preserved. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool MigrateShopReferenceA();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RefineShopControls();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RefineShopGoldRow();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RefineShopHeavyFrame();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RefineShopPortraitFrames();
    /** Explicit compact conversation migration; keeps service bindings and existing widget names. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool CompactMerchantDialogue();
    /** Explicit one-time migration to the user-approved Diablo IV reference B geometry. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool MigrateForgeReferenceB();
    /** Creates the missing merchant conversation Designer asset without overwriting edits. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool CreateMerchantDialogue();
    /** Creates missing service presentation assets; preserves all existing Designer edits. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool CreateServiceScreens();
    /** Renders a saved Widget Blueprint through Slate for visual layout review. Editor only. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RenderServiceScreen(class UBlueprint* Blueprint, const FString& Filename, FVector2D Size);
    /** Transient PIE preview only; does not install gameplay/NPC interactions. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static UUserWidget* ShowServiceScreen(class APlayerController* Player, class UBlueprint* Blueprint);
    UFUNCTION(BlueprintCallable, Category="Umbra|School UI") static bool AddItemSchoolRow(class UBlueprint* Blueprint);
    UFUNCTION(BlueprintCallable, Category="Umbra|School UI") static bool BuildPrototypeSchoolReferences(class UUmbraSchoolRules* Rules, const TArray<class UUmbraAffixDefinition*>& Affixes);
    /** PIE-only fixture: temporary slot school, AP100, direct1 and DOT100 over2.5s. Never saves assets. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ConfigurePeriodicEnchantmentTest(AActor* Player, int32 SlotIndex);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool StartAudioTestAttack(AActor* Player, AActor* Target);
    /** PIE-only: -1 clears controller intent, 0/1 dispatch mode keys, 2 dispatches the normal primary attack handler. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool RogueCoreTestInput(AActor* Player, int32 Command, AActor* Target = nullptr);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static FString ReadCastLocomotion(AActor* Actor);
    /** PIE only: submit post-mitigation incoming damage through GAS for shield audio integration checks. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ApplySkillAudioTestDamage(AActor* Target, float Damage);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureDirectionalCastLocomotion(class UAnimBlueprint* Blueprint, class UBlendSpace* BlendSpace);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureEzrealProjectile(class UNiagaraSystem* System);
    /** Empty keep list audits only; otherwise filters a project-owned Niagara copy by exact emitter names. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString FilterWaveEmitters(class UNiagaraSystem* System, const TArray<FName>& Keep);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureElementalOrbit(class UNiagaraSystem* System, bool bTrail);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureOrbitSchoolAura(class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool BindOrbitTuning(class UNiagaraSystem* System, bool bTrail, class UMaterialInterface* TrailMaterial = nullptr);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool BindOriginalFireTrail(class UNiagaraSystem* System);
    /** Extend a one-swing source system to the orbit lifetime without changing particle art/timing. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ExtendOriginalOrbitTrail(class UNiagaraSystem* System);
    /** Set an existing source color control on a project copy; never rewrites particle or material graphs. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool SetOriginalOrbitColor(class UNiagaraSystem* System, FLinearColor Color);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static class UBlueprint* CreateOriginalOrbitVisual(class USkeletalMeshComponent* SourceMesh, class UNiagaraComponent* SourceAura, const FString& AssetPath);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static TArray<FVector> ReadOrbitTrailPositions(AActor* Actor, class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static int32 CountOrbitNiagaraParticles(AActor* Actor, class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool AlignWaveRenderer(class UNiagaraSystem* System, FRotator Rotation, FVector Pivot);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString TuneWaveTrail(class UNiagaraSystem* System, FString ParameterSuffix, float Width);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureWaveRibbon(class UNiagaraSystem* System, class UMaterialInterface* TrailMaterial, class UMaterialInterface* ArcMaterial);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString ConfigureRecoveryTeleport(class UUmbraSweepDefinition* Definition, class UBlueprint* Blueprint, class UCurveVector* Curves, class UAnimSequence* Animation, class USkeleton* TargetSkeleton);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureSkyRecoveryMontage(class UAnimMontage* Montage, class UAnimSequence* Animation);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static int32 CountSkillTestSound(AActor* Player, class USoundBase* Sound);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static int32 CountSkillTestNiagara(AActor* Player, class UNiagaraSystem* System);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool SendSkillTestHit(AActor* Player);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureTargetLeapCurve(class UCurveVector* Curve, float Height);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool InjectTargetPointer(AActor* Player, FKey Key, bool bPressed);
    /** PIE-only raw mouse-axis event; exercises the controller's actual input route. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool InjectCameraMouseDelta(AActor* Player, float DeltaX);
	UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool CreateTargetAndMenuPages();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool AdoptEnemyNameplateTemplate();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool CreateSkillTooltipPresentation();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Lab") static bool ConfigureLabNavigation(UObject* WorldContext);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static TArray<FVector> GetLabNavigationPath(AActor* Player, FVector Destination);
    /** PIE-only cursor projection and real PrimaryAction injection for click-to-move acceptance. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool InjectLabGroundClick(AActor* Player, FVector Destination, bool bPressed);
    /** Creates the isolated lab's editable idle/run blend and full-body montage slot. Never overwrites. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Lab") static bool CreateNativeLabAnimBlueprint();
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static bool CreateSparrowAnimBlueprint();
    /** Explicit project-only low-bow locomotion and one-shot pose authoring. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static bool AuthorRogueBowDown(class UAnimSequence* Idle, class UAnimSequence* Run, class UAnimSequence* Draw, class UAnimSequence* Fire, class UAnimSequence* Destination);
    /** Explicit project montage edit: rotate a cyclic vendor shot so draw precedes its release. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static bool ConfigureSparrowCyclicMontage(class UAnimMontage* Montage, class UAnimSequence* Sequence, float CycleStart, int32 Shots);
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static bool ConfigureBowPhaseMontage(class UAnimMontage* Montage, class UAnimSequence* RaiseLower, class UAnimSequence* Draw, class UAnimSequence* Fire, bool bPenetrating);
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static bool ConfigureBowMobileGraph(class UAnimBlueprint* Blueprint, class UBlendSpace* Start, class UBlendSpace* Run, class UBlendSpace* Stop);
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static class UBlendSpace* CreateBowDirectionSpace(const TArray<class UAnimSequence*>& Directions, const FString& Path);
    /** Read-only graph and montage inventory; Slot names alone do not establish bone masking. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static FString DescribeSparrowCombatAnimation(class UAnimBlueprint* Blueprint, class UAnimMontage* Montage);
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static bool ActivateSparrowTestSkill(AActor* Player, int32 Index, FVector Target);
    UFUNCTION(BlueprintCallable, Category="Umbra|Sparrow") static bool ConfigureSparrowPenetratingMontage(class UAnimMontage* Montage, class UAnimSequence* Draw, class UAnimSequence* Fire);
    /** Import the installed engine's Characters template via package load/save; never overwrite existing project assets. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Lab") static int32 ImportEngineCharacterBaseline();
    /** Copies only resource-bar presentation into a static experience placeholder. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool CreateExperienceBarPlaceholder();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool CreateSkillWidgets();
    /** Explicit migration of the prototype bar into the existing HUD's middle column. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool EmbedSkillBarInHUD();
    /** Explicit one-time adoption of Fantasy GUI 4 template widget trees. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool AdoptActionbarTemplates();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString DescribeWidget(UObject* Asset);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureForgeReuse();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RefineForgePrimaryAttributes();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool PolishForgeScreens();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool MatchForgeSharedStyles();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureForgeAffixComparison();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool CompactForgePresentation();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureBurningStatusUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureEnemyDefenseUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureStaticProgressUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RestoreHeroHealthBarStyle();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RestoreHeroResourceBarStyle();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RestoreHeroExperienceBarStyle();
    /** Strictly world enemy WBP only; caller creates the UI material through the editor. */
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureEnemyToughnessUI(class UMaterialInterface* OverlayMaterial);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureEnemyStatusIcons(class UTexture2D* Burning, class UTexture2D* Frozen, class UTexture2D* Poisoned);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString ConfigureBurningStatusPreview();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ApplyElementalStatusTestHit(AActor* Source, AActor* Target, float Amount, int32 ElementIndex);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ApplyStatusDamageAudioTestHit(AActor* Source, AActor* Target, int32 ElementIndex);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ApplyToughnessTestHit(AActor* Source, AActor* Target, float Amount, bool bMagical);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ApplyDefenseTestHit(AActor* Source, AActor* Target, bool bMagical);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigurePlayerStatusUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureWarriorSkillBar();
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString DescribeTemplateBehavior(UObject* Asset);
    /** Transient PIE fixture only; never saves map actors or assets. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static AActor* PrepareSkillTest(UObject* WorldContext);
    UFUNCTION(BlueprintPure, Category="Umbra|Skill Test") static float ReadTestAttribute(AActor* Actor, FName Attribute);
    /** PIE-only fixtures; input enters the real Enhanced Input action binding. */
    /** Isolate an owned PIE recording from physical input; restore true before ending PIE. Injected actions still run. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool SetLabHardwareInputEnabled(AActor* Player, bool bEnabled);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool InjectSkillTestInput(AActor* Actor, int32 SlotIndex, bool bPressed = true);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool InjectMovementTestInput(AActor* Actor, FVector2D Axis);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool SetSkillTestAttribute(AActor* Actor, FName Attribute, float Value);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static void InterruptSkillTest(AActor* Actor, bool bMovement);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static AActor* SpawnSkillTestWall(AActor* Player);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString DescribeParticleSystem(UObject* Asset);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString ConfigureStormParticle(class UParticleSystem* System, float CycleSeconds = 0.f);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureStormHitParticle(class UParticleSystem* System);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString ExtractFocusSword(class USkeletalMesh* Source, class UStaticMesh* Destination);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static FString ExtractOrbitSword(class USkeletalMesh* Source, class UStaticMesh* Destination);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureOrbitSummon(class UAnimMontage* Montage, class UAnimSequence* Animation);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureOrbitTrail(class UStaticMesh* Mesh, class UParticleSystem* System, FVector Root, FVector Tip);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static int32 CountStormParticles(AActor* Player, class UParticleSystem* System);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static int32 CountStormHitParticlesNear(AActor* Actor, class UParticleSystem* System, float Radius = 60.f);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool InstallRadialCooldown(class UMaterialInterface* Material);
    /** Retains the source timing/pose but scales its root height into a readable visual leap. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ScaleSkillRootHeight(class UAnimSequence* Source, class UAnimSequence* Destination, float MaximumHeight);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool SetSkillMontageSequence(class UAnimMontage* Montage, class UAnimSequence* Animation, int32 Loops);
    /** Normal-speed entry/exit, extended middle pose; source sequence is never modified. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureGuardMontage(class UAnimMontage* Montage, class UAnimSequence* Animation, float Duration);
    /** Bake an in-place 360-degree loop from the skill's sword pose and native stepping legs. Vendor sources stay untouched. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureSwordStormAnimation(class UAnimSequence* Upper, class UAnimSequence* Legs, class UAnimSequence* Destination);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureSwordStormAnimBlueprint(class UAnimBlueprint* Blueprint, class UAnimMontage* Montage);
    UFUNCTION(BlueprintPure, Category="Umbra|Skill Test") static FString ReadCooldownText(UUserWidget* Widget);
    /** Keeps all three original impact variants in an editable Sound Cue. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigureOrbitImpactLayers(
        class USoundCue* Cue, class USoundWave* Blade, class USoundWave* Fire);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigurePebbleImpactAudio(
        class USoundCue* Cue, const TArray<class USoundWave*>& Variants);
    /** Creates editable, project-authored emitters. Stage: 0 cast, 1 flight, 2 impact, 3 release. Not an FXR converter. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Authoring") static bool ConfigurePebbleParticles(
        class UParticleSystem* System, class UMaterialInterface* GlowMaterial, class UMaterialInterface* NoiseMaterial, int32 Stage);
    UFUNCTION(BlueprintPure, Category="Umbra|Skill Test") static UWidget* FindPresentationWidget(UUserWidget* Widget, const FString& Path);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool AddLuckyHitRow(UBlueprint* Blueprint);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ReviseCharacterInventoryUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigurePrimaryAllocationUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool AddEquipmentLoadUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RefineItemReadabilityUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureArmorTooltipIcons();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool RefineInventorySortingUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Authoring") static bool ConfigureTradeUI();
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Test") static bool DragTradeItem(class UUmbraInventorySlot* Source, class UUmbraInventorySlot* Target);
    UFUNCTION(BlueprintCallable, Category="Umbra|UI Test") static bool AddItemReadabilityFixture(class UUmbraInventoryComponent* Inventory, class UUmbraItemDefinition* Definition, int32 Quantity);
    /** Transient PIE-only school UI fixture; never saves tuning or equipment. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static class UUmbraItemTooltip* ShowSchoolUITest(AActor* Player, int32 ElementIndex);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ConfigureSchoolBuffTest(AActor* Player, int32 SkillIndex, bool bFire);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static bool ConfigureElementSchoolTest(AActor* Player, int32 SkillIndex, int32 ElementIndex);
    /** PIE-only presentation of a real equipped instance; never creates or replaces equipment. */
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static class UUmbraItemTooltip* ShowEquippedSchoolTooltip(AActor* Player, int32 EquipmentSlot);
    /** Read-only PIE diagnostic; does not expose private cast state to runtime Blueprints. */
    UFUNCTION(BlueprintPure, Category="Umbra|Skill Test") static FString ReadSchoolProjectileSnapshot(AActor* Projectile);
    UFUNCTION(BlueprintCallable, Category="Umbra|Skill Test") static FString VerifySurvivalAccessoryOrder(AActor* Player);
    UFUNCTION(BlueprintPure, Category="Umbra|Skill Test") static FString InspectSurvivalNiagara(class UNiagaraSystem* System);
};
