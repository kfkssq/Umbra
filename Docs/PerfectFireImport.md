# User-supplied Perfect Fire VFX archive

> 2026-12-02：本地导入暂存/下载副本的当前保留状态以 [清理记录](ProjectCleanup.md) 和清单为准；下文原路径与“保留”描述为导入时的历史状态。正式素材目录保留。

- Imported 2026-11-30 from `C:/baidunetdiskdownload/Perfect Fire VFX.rar` at the user's explicit request.
- SHA256: `EEB9070016C9310C0A7E335AE9949C5D84ADDDBBC80F9DEC0AD277F4DB878157`.
- Archive contents identify the pack as `Vefects/Free_Fire`; the archive filename differs. No license document was present in the archive listing; provenance is the user-supplied archive, not an independently verified marketplace acquisition.
- Original package root `/Game/Vefects/Free_Fire`; current root `/Game/Asset/Vefects/Free_Fire`. Internal layout preserved.
- Extracted original files to `Saved/PerfectFireStage/Content`, then relocated and migrated 66 assets using UE 5.8 Editor APIs via `Scripts/import_perfect_fire.py`. No binary package editing or filesystem relocation of referenced packages.
- Migration completed but the staging commandlet returned code 1 due to a handled FindInBlueprintManager ensure for the demo GameMode during migration. Do not report the import log as error-free. Evidence: `Saved/PerfectFireStage/Import.log` and `import.json`.

## Temporary review

`Scripts/preview_enemy_free_fire.py` accepts `REVIEW_SYSTEM` and `REVIEW_SINGLE_STILL=True` for a bounded review: one screenshot after warmup, then stop PIE and exit the review editor. The selected system is `NS_Fire_Small_Simple`; spine_02 component scale 0.55, upperarm_l/r scales 0.35. The current normal knight is reused. No production enemy defaults or maps are saved. Source Niagara and materials remain unchanged. The previous continuous capture approach remains disabled.

Expected evidence: `Saved/EnemyFreeFireReview/PerfectFire.log`, `ready.json`, `PerfectFireKnight.png`. User approval and final status-lifecycle integration remain pending.

Rendered validation completed: one 1280x720 screenshot shows visible flame and light on the knight with no prominent black smoke. The initial immediate activation count was zero while the newly imported system initialized; it is not used as proof of a rendering failure or successful lifecycle behavior. The actual screenshot confirms rendering. Fire rises well above the head and is bright at the shoulders; size/intensity remain review choices. The temporary PIE ended and the preview editor exited. This is visual validation only, not a status-expiry or performance test.

## Full-body review variant

User requested fire on the other body parts and approved a temporary full-body preview. `REVIEW_FULL_BODY=True` selects ten smaller attachments: spine_01 0.22, spine_03 0.18, upper arms and thighs 0.12, forearms and calves 0.09. Component origins are offset 7 cm outside the bones toward the review camera, with the upper-back attachment opposite; this is a preview placement approximation, not mesh-surface sampling. Hands, weapon and head receive no additional attachments. The source system remains `NS_Fire_Small_Simple` and is unchanged.

This variant takes exactly one still (`Saved/EnemyFreeFireReview/PerfectFireKnightFullBody.png`) after warmup, stops PIE and exits. Evidence log: `FullBody.log`. Ten separate systems are a review composition, not a performance-approved production implementation. Formal binding still awaits user approval.

Full-body visual result: ten components were created and one screenshot captured; the editor exited successfully. The screenshot shows excessive flame overlap and accumulated lighting obscuring the torso. Reducing component scales alone did not produce the intended smaller separated tongues in this composition. This candidate is **not approved for production**. Further tuning must inspect the system's actual particle-size/velocity/light controls and reduce density/lighting rather than simply multiplying full systems. No further screenshots were taken in this pass; no enemy binding was saved.

## Particle-level refinement

`audit_perfect_fire.py` and the editor-only `ReviewPerfectFire` helper read actual emitter settings. Original emitters use world-space simulation, 35–70 cm sprites, velocities up to 300 cm/s and a separate particle-light emitter on every instance. Thus reducing component scale alone did not adequately reduce the visible particle footprint, travel or lighting.

`configure_perfect_fire_review.py` creates two isolated copies at `/Game/Combat/Elements/NS_PerfectFire_Torso_Preview` and `NS_PerfectFire_Limb_Preview`. Only copies with this prefix can be tuned by the helper. Source assets remain unchanged. Preview tuning is stored in these copied Niagara assets; component scale is now 1, avoiding an additional scale override:

| Setting | Torso | Limb |
|---|---|---|
| Sprite size min/max (cm) | 32 / 48 | 22 / 34 |
| Upward speed min/max (cm/s) | 35 / 65 | 22 / 40 |
| Lifetime min/max (s) | 0.6 / 0.95 | 0.6 / 0.95 |
| Spawn rate per flame emitter (/s) | 10 | 7 |
| Spawn radius (cm) | 4 | 2 |
| Alpha multiplier | 0.8 | 0.8 |

Both copies use local-space simulation with world-aligned attachment rotation, and disable `NE_Lights` and `NE_Heat`. Ten review attachments reuse these two systems. The preview uses `REVIEW_TUNED_BODY=True`, takes one `PerfectFireKnightTuned.png` and exits. This does not implement or validate production lifecycle/performance.

Validation: full UmbraEditor Win64 Development build succeeded (`BuildTuneFinal.log`); configuration commandlet exited 0 (`ConfigureTunedFinal.log`); parameter dumps `tuned_Torso.txt` and `tuned_Limb.txt` confirm authored values. The initial build attempt needed the third UE 5.8 `SetIsEnabled` argument and was corrected before the successful build. No runtime gameplay C++ was changed.

The first refined still eliminated the fire column but reduced fire to sparse points (15–25 cm torso / 9–16 cm limbs, shorter lifetime). A second, separately warmed-up still was authorized within the ongoing refinement and uses the intermediate values above. No continuous capture or recording was used. Final render log: `TunedBodyFinal.log`.

Final still was visually inspected: localized orange flames are visible along the upper body, arm and leg; the overhead fire column and bright ground-light patch are gone, and the armor silhouette remains visible. This single side view does not establish far-side coverage, moving-animation quality, simultaneous-enemy performance or status cleanup correctness. User visual approval remains pending.

## User correction: original upper body plus feet

The user rejected the refined full-body presentation as less immediately readable and requested the original accepted upper-body version with fire added only to the feet. `REVIEW_ORIGINAL_WITH_FEET=True` restores the untouched vendor `NS_Fire_Small_Simple` at spine_02 (0.55) and both upper arms (0.35), identical to the first PerfectFire screenshot. Only foot_l and foot_r are added, using the same-source `NS_PerfectFire_Limb_Preview` at scale 1 to avoid duplicating the large light/flame column at ground level. No full-body attachment distribution is used. The refined torso asset remains an unused rejected candidate, not a production replacement.

This temporary five-component preview writes one `PerfectFireKnightOriginalWithFeet.png` and exits; evidence log is `OriginalWithFeet.log`. It does not save enemy bindings. Visual approval, animation review and production lifecycle/performance validation remain pending.

### Feet readability adjustment

User found the added foot fire too small and authorized refinement. The original upper-body composition remains unchanged. The local-space Limb copy now uses component scale 1.7 at each foot and a 5 cm upward offset from the foot bone to avoid hiding the origin at the boot/ground intersection. Unlike the vendor world-space upper-body system, this copied system uses local-space particles. No smoke, light emitters or further attachment points are added. This is a script-level preview override, not an asset-default or production-binding change.

The bounded preview captures one `PerfectFireKnightFeetEnhanced.png`, logs to `FeetEnhanced.log`, then exits. No build is needed for this Python-only composition change; final user approval and production lifecycle/performance tests remain pending.

The initial 1.7 component-scale still remained weak around the boots. Final refinement instead uses `/Game/Combat/Elements/NS_PerfectFire_Feet_Preview`, duplicated via UE from the larger tuned torso copy: 32–48 cm sprite range, 35–65 cm/s upward speed, 0.6–0.95 s lifetime, lights/heat disabled. Foot component scale returns to 1, with a 9 cm horizontal camera-facing offset plus 5 cm upward offset to keep origins outside boot geometry. This placement remains a review approximation. The accepted original upper-body system and its three attachments remain unchanged.

`configure_perfect_fire_feet.py` completed successfully (`ConfigureFeet.log`); final single-still session uses `FeetFinal.log` and replaces `PerfectFireKnightFeetEnhanced.png`. Two separated stills were taken during this refinement, not continuous recording. Production binding remains unchanged.

## Approved production binding — 2026-11-30

The user approved this final original-upper-body-plus-feet composition and requested continuation. `Scripts/configure_burning_bindings.py` now saves five `BurningAttachments` on KnightNormal, KnightElite, SkeletonNormal and SkeletonElite. Upper body uses the original vendor system at spine_02 (0.55), upperarm_l/r (0.35); feet use `NS_PerfectFire_Feet_Preview` at scale 1 with +5 cm height and +9 cm camera-facing surface offset. The asset retains its historical Preview name. Offsets are sampled at activation and then follow the bone; this does not continuously reposition fire toward the camera. Missing bones are skipped. The approved composition is unchanged.

`UUmbraEnemyStatusComponent` owns these components through the GAS Burning tag: a nonempty attachment array replaces the legacy single BurningEffect, tag refresh reuses the set, expiry/death/EndPlay clears it. Blueprint CDOs supply assets, bones, scales and offsets; legacy enemies with an empty array keep their existing configuration. Dedicated servers create no presentation components. No additional burn damage is introduced.

Validation: full UmbraEditor build passed; UE configuration/save and CDO readback passed (`Bind.log`, `bindings.json`). No-screenshot 30 FPS PIE passed for all four variants (`BindingPIE.log`, `binding_smoke.json`): shield gate, five expected bones, fire refresh plus freeze without duplication, refreshed lifetime, expiry, reapplication, poison/fire interaction, death cleanup and actor-destruction cleanup. Animation appearance, network behavior and crowd GPU cost remain untested. The three original upper-body systems retain vendor lighting, so no crowd-performance claim is made. See [elemental reaction review](ElementalReactionReview.md).
