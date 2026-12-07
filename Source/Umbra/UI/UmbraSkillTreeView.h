#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "AttributeSet.h"
#include "UmbraSkillTreeView.generated.h"

class UCanvasPanel;
class UBorder;
class UTextBlock;
class UImage;
class UWidgetSwitcher;
class UUmbraSweepDefinition;
class UUmbraSkillTreeView;
class UUmbraSchoolBanner;
class UUmbraEquipmentComponent;
struct FUmbraEquipmentSnapshot;
struct FUmbraDerivedStatsSnapshot;
struct FOnAttributeChangeData;
class UUmbraDerivedStatsComponent;
class UAbilitySystemComponent;
class UUmbraSkillDescription;

/** Designer-authored navigation button. Never grants abilities or spends points. */
UCLASS()
class UMBRA_API UUmbraSkillTreeNode : public UButton
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree") int32 SkillIndex = 0;
    /** 0 base skill, 1..3 bonuses, 4/5 mutations on opted-in definitions. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree", meta=(ClampMin="0",ClampMax="5")) int32 NodeKind = 0;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree") bool bShortcut = false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree") TObjectPtr<UUmbraSweepDefinition> Definition;
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void ActivateNode();
    UFUNCTION() void PreviewNode();
    void BindView(UUmbraSkillTreeView* View);
private:
    TWeakObjectPtr<UUmbraSkillTreeView> OwnerView;
};

/** Read-only skill presentation and viewport navigation. Layout remains in WBP Designer. */
UCLASS()
class UMBRA_API UUmbraSkillTreeView : public UUserWidget
{
    GENERATED_BODY()
public:
    void RefreshPlayerContext();
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree|Navigation", meta=(ClampMin="0.1")) float MinZoom = .3f;
    /** Designer coordinate extent; the compact canvas scales to the allotted menu rectangle. */
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree|Layout") FVector2D LayoutReferenceSize = FVector2D(1695,900);
    UFUNCTION(BlueprintCallable, Category="Skill Tree|Layout") void FitLayout(FVector2D AllocatedSize);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree|Navigation", meta=(ClampMin="0.1")) float MaxZoom = 1.25f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree|Navigation") float FocusZoom = .85f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Skill Tree|Navigation") float WheelZoomStep = .12f;
    UPROPERTY(BlueprintReadOnly, Category="Skill Tree") float ViewZoom = 1.f;
    UPROPERTY(BlueprintReadOnly, Category="Skill Tree") FVector2D ViewPan = FVector2D::ZeroVector;
    UPROPERTY(BlueprintReadOnly, Category="Skill Tree") int32 SelectedSkill = INDEX_NONE;
    UPROPERTY(BlueprintReadOnly, Category="Skill Tree") int32 SelectedNodeKind = 0;
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void ResetView();
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void FocusSkill(int32 SkillIndex);
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void SelectNode(int32 SkillIndex, int32 NodeKind);
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void ToggleDescriptionMode();
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void RefreshDescription();
    UFUNCTION() void UpgradeSelectedSkill();
    UFUNCTION(BlueprintCallable) void RefundSelectedNode();
    UFUNCTION() void ResetSelectedBranches();
    UPROPERTY(BlueprintReadOnly, Category="Skill Tree") bool bDetailedDescription = false;
    /** Anchor and delta are in TreeViewport local Slate units, not screen pixels. */
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void ZoomAt(float Zoom, FVector2D Anchor);
    UFUNCTION(BlueprintCallable, Category="Skill Tree") void PanCanvas(FVector2D Delta);
protected:
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
    virtual void NativeTick(const FGeometry& Geometry, float DeltaTime) override;
    virtual FReply NativeOnMouseWheel(const FGeometry& Geometry,const FPointerEvent& Event) override;
    virtual FReply NativeOnPreviewMouseButtonDown(const FGeometry& Geometry,const FPointerEvent& Event) override;
    virtual FReply NativeOnMouseButtonDown(const FGeometry& Geometry,const FPointerEvent& Event) override;
    virtual FReply NativeOnMouseButtonUp(const FGeometry& Geometry,const FPointerEvent& Event) override;
    virtual FReply NativeOnMouseMove(const FGeometry& Geometry,const FPointerEvent& Event) override;
    virtual void NativeOnMouseCaptureLost(const FCaptureLostEvent& Event) override;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UBorder> TreeViewport;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UCanvasPanel> BranchPlaceholderCanvas;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UButton> OverviewButton;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UWidgetSwitcher> SkillPageSwitcher;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UButton> ResetViewButton;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UTextBlock> SelectedSkillName;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UTextBlock> SelectedSkillDescription;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UTextBlock> SelectedNodeType;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UUmbraSkillDescription> SkillMetadata;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UImage> SelectedSkillIcon;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UTextBlock> ZoomLabel;
private:
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UUmbraSkillDescription> SkillRichDescription;
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UButton> DescriptionModeButton;
    UFUNCTION() void OnDescriptionDerivedChanged(const FUmbraDerivedStatsSnapshot& Snapshot);
    void OnDescriptionAttributeChanged(const FOnAttributeChangeData& Data);
    TWeakObjectPtr<UUmbraDerivedStatsComponent> DescriptionDerived;
    TWeakObjectPtr<UAbilitySystemComponent> DescriptionASC;
    TMap<FGameplayAttribute,FDelegateHandle> DescriptionHandles;
    void RefreshSchoolBanner();
    UFUNCTION() void OnBannerEquipmentChanged(const FUmbraEquipmentSnapshot& Snapshot);
    UPROPERTY(meta=(BindWidgetOptional)) TObjectPtr<UUmbraSchoolBanner> SchoolBanner;
    TWeakObjectPtr<UUmbraEquipmentComponent> BannerEquipment;
    FVector2D ViewportSize() const;
    FVector2D BoardSize() const;
    void ApplyTransform();
    FReply BeginPan(const FPointerEvent& Event);
    TArray<TWeakObjectPtr<UUmbraSkillTreeNode>> Nodes;
    FVector2D LastViewportSize = FVector2D::ZeroVector;
    FVector2D LastPointer = FVector2D::ZeroVector;
    bool bOverview = true;
    bool bPanning = false;
    int32 LastDescriptionRank = INDEX_NONE;
    int32 LastBranchSignature = INDEX_NONE;
    TMap<TWeakObjectPtr<UWidget>, ESlateVisibility> AuthoredBranchVisibility;
    FKey DragKey;
};
