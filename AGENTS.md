# Umbra Repository Guide

## Project

Umbra is a long-term Unreal Engine 5 top-down dark action RPG. Core gameplay and reusable systems belong in C++; Blueprints configure assets, presentation, and rapid iteration. JetBrains Rider is the primary IDE, and GitHub is the source-control remote.

The current milestone is the project foundation and prototype validation. Do not expand scope into complete skill, equipment, loot, or save systems unless explicitly requested.

## User-approved change boundaries and UI requirements (2026-12-01)

- Modify only what the user requested. Do not change unrelated backgrounds, art, colors, opacity, layout or manually tuned parameters as an incidental improvement. In particular, preserve the approved skill-tree magic-circle background; do not fade, replace or reset it during node/layout work.
- All numeric values in skill descriptions must use the existing formatted rich text with underlines, including current/next values, durations, counts, percentages and skill tooltip descriptions. Preserve GAS/configuration sources; formatting must not recalculate combat rules.
- Keep player-facing text concise. The skill-tree reset action is named “重置”. Do not display the left-click/right-click allocation instructions on the page. Avoid unnecessary developer-facing wording.
- When explaining WBP editability, distinguish Designer-owned appearance from properties overwritten by runtime C++ and by explicitly run authoring scripts. Document actual widget/property names and override points; do not imply runtime-controlled layout is freely editable.

## Layout

- `Source/Umbra/`: the `Umbra` runtime module and gameplay C++.
- `Config/`: project-wide Unreal configuration.
- `Content/`: Unreal assets and maps; `.uasset` and `.umap` are Git LFS files.
- New third-party asset imports default to `Content/Asset/<PackName>/`. Preserve each pack's internal layout and provenance. If source references require their original root, stage the pack in a temporary project first, then relocate it through Unreal Editor and fix redirectors. Never reorganize referenced binary assets directly in the filesystem.
- Exception for small web-downloaded audio selections (one or a few individual sounds, including Codex-assisted downloads): import originals under `Content/Asset/DownloadedAudio/<AuthorOrSourceCollection>/`, preserving existing source subfolders. Do not create more top-level `Asset` folders for these selections. Full sound libraries remain under `Content/Asset/<PackName>/`; gameplay-derived clips remain in their feature folders. Record the author, source URL, license/attribution, original hash and current asset path in `Docs` (see `Docs/DownloadedAudioOrganization.md`). Use Unreal Editor for moves, update references/import scripts, and verify redirectors before removing old folders.
- `Binaries/`, `DerivedDataCache/`, `Intermediate/`, `Saved/`: generated local data; never commit.

Prefer feature-oriented folders under `Source/Umbra/` as the codebase grows (for example `Characters`, `Controllers`, `GameModes`, `Input`, and `AI`). Keep public headers minimal and use forward declarations where practical.

## C++ and Blueprint Boundary

- C++ owns stable rules, base classes, components, interfaces, input handling, and reusable gameplay logic.
- Blueprints own asset references, tunable defaults, animation/VFX/SFX wiring, UI presentation, and prototype composition.
- Expose only deliberate extension points with `BlueprintReadOnly`, `BlueprintCallable`, or `BlueprintImplementableEvent`; avoid putting foundational rules only in a Level Blueprint.
- Prefer clear, direct implementations; avoid unnecessary abstractions and inheritance.
- Read combat values through the existing GAS chain. UI formats results and observes attributes; it must not reimplement combat calculations.
- Enemy design rule (2026-11-30): four categories are Normal, Elite, Heavy Armored, and Heavy Armored Elite. Normal enemies have no extra health layer; elites have extra health layers and a larger body. Show actual equipment variants available in the imported packs (for example a barrel helmet for a heavy armored elite), not only recolors. Exact heavy-only layer rules, scale, stats and equipment combinations remain proposals until the user reviews the in-engine previews. See `Docs/EnemyClassificationReview.md`. Do not treat the existing Soldier/Raider/Elite attack archetypes as the final four-category system.
- Preserve the user's current asset scope. Do not substitute another enemy pack, skeleton, faction or visual style unless the user explicitly requests that change. Missing equipment is a limitation to report, not permission to switch packs. The earlier unsolicited Undead_Knight review remains rejected. The subsequent explicit request authorizes knight and skeleton normal/elite enemies using DarkKnightMaleFemale and Undead_Knight respectively, plus existing project recovery-animation sources; see Docs/KnightSkeletonEnemies.md. This authorization does not approve other packs or the earlier failed presentation.
- Damage feedback audio is selected by the actual damage delivery form and the victim's surface (for example Slash/Metal, Blunt/Metal, MagicBurst, Burn), not by skill number, current equipped weapon, or damage arithmetic type alone. Each independently damaging skill phase supplies its own feedback description; compound hits can have deduplicated layers without extra damage applications. Trigger damage sounds from authoritative settled damage, keep skill/VFX presentation and status-lifecycle audio separate, and share sound families in the central audio library. Preserve cast snapshots, shield/zero-damage gates, and per-family audio throttling. The approved architecture and staged implementation contract are in `Docs/DamageAudioArchitecture.md`; the initial runtime migration is implemented as of 2026-11-22. Configure skill DamageAudio/DamageAudioPhases and DamageImpact library rows; retain None for deliberate legacy routing. Current validation and deferred extensions are recorded in the document.
- Separate core rules from tuning parameters. Each parameter must have a documented configuration source and override order.
- Comments explain reasons, units, and boundaries, rather than restating code.
- Keep new features and refactors separate, with changes independently reviewable and reversible.
- Update affected documentation with every feature change and provide relevant validation steps.

## Naming

- Follow Unreal conventions: `A` actors, `U` UObject types, `F` structs, `E` enums, `I` interfaces, and `b` booleans.
- Use PascalCase for types/functions and descriptive Unreal property names.
- C++ gameplay types use the `Umbra` project prefix where ambiguity is likely.
- Suggested asset prefixes: `BP_`, `WBP_`, `IA_`, `IMC_`, `ABP_`, `M_`, `MI_`, `T_`, `S_`, and `NS_`.

## Build and Validation

- Generate/refresh Rider project files from the `.uproject` after module or target changes.
- Build the `UmbraEditor` target for Win64 Development in Rider or with Unreal's `Build.bat`.
- When Umbra Editor is open, use its Live Coding action (`Ctrl+Alt+F11`) for compatible C++ implementation changes and inspect the compilation result. Do not run a normal Build.bat build against loaded modules or bypass the Live Coding lock. For reflected type/layout, module/target, or constructor/CDO changes, save and close the editor before a full build and reopen; Live Coding is not final validation for these changes. See Docs/EditorSetup.md for configuration and limitations.
- For gameplay-facing changes, open the project, check the Output Log, and run the smallest relevant PIE smoke test.
- Every change report must state exactly what was validated and what was not validated.
- Use the engine associated with `Umbra.uproject` (currently 5.8; historical validation used 5.8.2). Do not guess the local install path. Example: `& '<UE_ROOT>\Engine\Build\BatchFiles\Build.bat' UmbraEditor Win64 Development '-Project=<absolute path>\Umbra.uproject' -WaitMutex`.
- Run relevant `Umbra.*` tests in Session Frontend → Automation; exact names, coverage and PIE steps are in [Docs/Progress.md](Docs/Progress.md). Documentation-only work needs link/source checks, not an invented build result.

## Git and Asset Safety

- Inspect `git status` before and after work; keep generated directories out of commits.
- Never push, force-push, rewrite history, reset destructively, clean user files, or discard unrelated changes without explicit user approval.
- Do not directly edit, fabricate, or replace `.uasset`/`.umap` binary contents. Asset changes must be made and saved through the matching Unreal Editor version.
- Do not delete user files or migrate assets unless the task explicitly requires it.
- Keep Unreal binary assets under Git LFS and verify LFS status when adding new binary asset types.
- Move or rename referenced assets through Unreal Editor, maintain references and review redirectors; never move them directly in the filesystem.
- Preserve third-party resource provenance/license information; see [Docs/EditorSetup.md](Docs/EditorSetup.md). Asset filenames alone do not prove Blueprint parents, graphs or references; mark unread/unverified contents “待编辑器确认”.

## Documentation Entry Points

- [Architecture](Docs/Architecture.md): class map, ownership, data flows and maintenance evidence.
- [Editor setup](Docs/EditorSetup.md): configuration sources, Blueprint contracts, units and resource rules.
- [Progress](Docs/Progress.md): implemented, verified, pending verification, known issues and next steps. Historical test results are not current validation.
