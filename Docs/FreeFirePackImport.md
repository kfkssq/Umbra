# Realistic Fire & Explosion free pack

## Provenance

- Author: DeepBlues.
- Product: Realistic Fire & Explosion VFX Vol.1 - FREE Starter Pack.
- Source: https://www.fab.com/listings/2adf4e4e-5f1d-4543-9e8c-192fe3c9a8ed
- License: Fab Standard License, as displayed on the acquired listing: https://www.fab.com/eula
- Listing advertises UE 5.6–5.7. User acquired and added the pack through Epic Games Launcher on 2026-11-30; exact downloaded version was not independently recorded.
- Original root: `/Game/Fire_EXP_Vol01_Free`.
- Current root: `/Game/Asset/Fire_EXP_Vol01_Free`. Internal folder layout preserved.

## Integration and validation — 2026-11-30

`Scripts/organize_free_fire_pack.py` relocated and saved assets using UE 5.8 Editor APIs. A separate fresh editor commandlet process successfully loaded all 50 assets, including 10 Niagara systems. Registry dependency audit found no old-root references and no old-root redirectors. `.uasset` and `.umap` paths use Git LFS.

The pack includes four looping fire systems (Small, Mid, Large, Torch), three rate fire systems and three explosion systems. Original overview map: `/Game/Asset/Fire_EXP_Vol01_Free/Map/Map_Overview`.

Evidence: `Saved/FreeFireImport/Import.log`, `Verify.log`, `assets.json`, `references.json`. Both commandlets completed with zero errors and two existing unrelated tooltip Python-name warnings.

Validation used NullRHI: GPU material rendering, Niagara visual quality, PIE lifecycle and performance have **not** been validated. No C++ change/build was needed. No enemy binding or artistic parameter changes were made. User review of the actual visual preview is required before production presentation changes.

## Manual review configuration

The subsequent continuous screenshot experiment was stopped at the user's request due to computer load. Incomplete captures in `Saved/FreeFireReview` are not an accepted comparison or performance validation. `preview_free_fire_loops.py` now fails immediately to prevent accidental repeat recording.

`Scripts/open_free_fire_review.py` is the replacement fresh-editor startup script: opens an empty unsaved level, applies a session-only `t.MaxFPS 30`, and opens only the Small Niagara system. It saves no assets, runs no PIE, records no screenshots and changes no enemy references. Original system parameters remain intact. The four source assets are highlighted in the Content Browser. Close the current Niagara asset tab before opening the next one to keep only one preview active. The Niagara timeline pause control can stop playback while reviewing.

For script-assisted switching in the same Python session, `show_free_fire(1)` through `show_free_fire(4)` select Small, Mid, Large and Torch respectively and close the other review asset editors first. The startup script must not be run over unsaved user map work because it deliberately creates a blank review world without saving the current level. Its frame cap is session-only and can be restored using `t.MaxFPS 0` or restarting the editor.

Launch validation: `Saved/FreeFireReview/Manual.log` confirms the 30 FPS cap, Small asset editor opening and successful Niagara system compilation. The initial report-writing step used an unavailable Python getter after opening the preview; this diagnostic-only call was removed. The amended report writer has not been rerun to avoid disturbing the user's active editor. Mid/Large/Torch visual approval, enemy integration and performance remain pending. No continuous screenshots were taken by this manual script.

## Enemy-attached manual preview

The user clarified that review must show burning on an enemy, not the standalone resource. `Scripts/preview_enemy_free_fire.py` launches disposable PIE with the existing normal knight, a close camera and a session-only 30 FPS cap. It attaches the stock Small loop at spine_02 (component scale 0.55) and both upper arms (0.35 each). These are preview composition choices awaiting user review; original Niagara/material parameters are unchanged. Other enemies are hidden and their actor ticks disabled in this PIE instance.

Only transient PIE components are created: no Blueprint defaults, map assets or status-system bindings are saved. A small real Fire test hit every two seconds keeps the Burning indicator visible. The three visual components intentionally persist for manual review and do not constitute final status-lifecycle integration. Esc/Stop ends PIE and removes them; the script restores previous play settings and removes its temporary editor camera. No screenshot or video capture is used. Verification evidence is `Saved/EnemyFreeFireReview/Live.log` and `ready.json`; final artistic approval, lifecycle integration and performance profiling remain pending.
