# Character identity and persistent switching UI

2026-12-05. Scope: Sparrow character-page name and larger head framing; eliminate whole-UI reconstruction during roster switches; rename the merchant to 行商.

## Configuration and ownership

- `BP_SparrowPlayerState.CharacterDisplayName` is `Sparrow`. `CharacterPortrait` still references `/Game/Characters/Rogue/UI/T_SparrowFabPortrait`. The source remains `SourceArt/Rogue/FabSparrowHoodPortrait.png` (SHA256 `bb4279b8c77af2c0b86b704942d04cca8439ff4d37652b5ec58a0b3aa1520b5e`). No image regeneration or source replacement.
- `CharacterPortraitUV` is normalized left/top/right/bottom, default `(0,0,1,1)`. Sparrow uses `(24/190,8/246,143/190,175/246)`: a 119×167 region of the original 190×246 portrait. This enlarges the head approximately 1.5× vertically. `UUmbraPortrait::ApplyTexture` applies the configured crop to static portrait overrides; dynamic capture UVs remain full-frame.
- `WBP_HeroInfo.CharacterPortrait`, shop/dialogue `PlayerPortrait`, and static party portrait images retain their Designer layout, frame and tint. Runtime overrides their texture/crop only for configured identities. HeroInfo, Portrait and TradeMenu cache the initial Designer brush and restore it for Greystone, which has no static override. A runtime-controlled UV is not freely editable on the WBP: tune `CharacterPortraitUV` on the PlayerState instead.
- `BP_RoguePortraitStudio`, `BP_RogueFullBodyStudio`, their lights, cameras, and the studio workbench map are unchanged.
- `BP_GideonMerchant.DisplayName`, `WBP_MerchantDialogue.DialoguePanelHeading`, `WBP_Shop.DialoguePanelHeading`, and `WBP_Shop.MerchantCaption` now display 行商/与行商交易. Both prototype maps inherit the merchant name; no map save was needed. Service runtime headings read the actor's DisplayName. Existing authoring entry points were updated to prevent reintroducing old text.

## Switching lifecycle

`AUmbraPlayerController::RefreshCharacterWidgets` retains CombatHUD, CharacterMenu, standalone SkillBar, debug panel and service screen. It refreshes nested data owners after successful possession instead of removing/recreating the widgets. The sidebar's two live capture actors/materials survive; selected entry styling still updates normally. Character menu page selection is retained.

`UUmbraSkillTreeView::RefreshPlayerContext` removes old ASC/derived-stat/equipment delegates, binds the new PlayerState, updates definitions/icons, and restores branch-only visibility before applying the new character's supported branches. The approved background and authored layout are not changed.

Trade switches retain the existing screen and hidden-HUD state. `InitializeMerchant` removes the old inventory delegate, resets offers, starts a new stock session, and refreshes player name/portrait. Pending trades remain switch-blocking; a merchant outside interaction range still closes normally. Failed possession keeps the original UI.

## Validation

- Full UmbraEditor Win64 Development build passed with UE 5.8.2; existing deprecation/compiler-version warnings remain.
- `Scripts/configure_identity_ui_sync.py` passed: original portrait/capture references preserved; dialogue/shop text saved; both prototype maps inspected and inherited 行商 without modification. Evidence: `Saved/IdentityUISync/configuration.json`.
- PIE regression: `Scripts/smoke_identity_ui_sync.py` passed 152 assertions: four menu switches across character/skill pages, stable root widgets and sidebar materials across eight consecutive frames per switch, immediate identity/skill definitions, and trade switching in both directions with portrait restoration. PIE-window screenshots were inspected and show the retained menu/sidebar. Rapid Shot requests also captured the separate editor viewport on alternating requests; those images are not valid gameplay frames, so this is not a continuous-video validation. The editor exited normally. Results: `Saved/IdentityUISync/pie.json`.
- The log includes engine-startup `UnifiedErrorTest` / `LogAutomationTest: Condition failed` self-test messages before initialization; these are not this PIE script's assertions. No assertion/exception was reported by the task's script. This is not a claim that all project Automation tests ran.
- Not covered: network character switching (unsupported by the existing design), complete combat/audio regression, packaged build.

Final crop adjustment: moved only Sparrow's UV window 12 source pixels left (24..143), shifting her head right by about 10% of the portrait width without changing magnification. Final PIE check passed; inspected Saved/IdentityUISync/sparrow-right.png. Greystone's authored brush and both studio rigs remain unchanged.
