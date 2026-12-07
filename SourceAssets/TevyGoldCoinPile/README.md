# tevy Gold Coin Pile

Author/source: tevy, https://tevy.dev/models/gold-coin-pile
License: CC0 1.0, https://creativecommons.org/publicdomain/zero/1.0/
Downloaded: 2026-11-23. Pinned version: v1.

Original downloads:
- https://tevy.dev/models/gold-coin-pile/v1/lod0.glb
  SHA-256 0e28d50d421e4d8fc5b87077b640d7ad479580864137c9098e0098e065d18812
- https://tevy.dev/models/gold-coin-pile/v1/lod1.glb
  SHA-256 859ac973198bca9dda33ea66c88a99fcbf33fd213262f2ed85971a95c63908f7

Original GLBs retained unchanged. `Scripts/decode_tevy_gold.cjs` expands meshopt compressed
buffers, normalized attributes and Basis/KTX2 textures into standard GLB/PNG for Unreal.
Tools: official BinomialLLC/basis_universal webgl transcoder and zeux/meshoptimizer v0.25
JS decoder, fetched into ignored Saved/GoldTools. Generated *_UE.glb files retain the
source meshes/materials/textures; no external-model substitution.

Unreal imports preserve each LOD's internal folder layout under Content/Asset/TevyGoldCoinPile.
LOD1 is the ground model; LOD0 supplies the 512px transparent icon rendered by UE.
T_GoldPile.png is a derived orthographic model render with scene opacity as PNG alpha.
Current references and hashes are recorded in Docs/GoldCurrencySources.json.
