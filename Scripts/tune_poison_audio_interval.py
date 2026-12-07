"""Run in the open editor; update only the two approved poison timing values."""
import unreal as u
import json
from pathlib import Path

report = []
for path in ['/Game/Skills/Greystone/DA_SwordStorm', '/Game/Skills/Greystone/DA_BattleFocus']:
    asset = u.load_asset(path)
    assert asset
    rows = dict(asset.get_editor_property('enchantment_audio'))
    row = rows[u.UmbraWeaponDamageType.POISON]
    before = [row.interval_min, row.interval_max]
    row.set_editor_properties(dict(interval_min=.15, interval_max=.5))
    rows[u.UmbraWeaponDamageType.POISON] = row
    asset.set_editor_property('enchantment_audio', rows)
    assert u.EditorAssetLibrary.save_loaded_asset(asset, False)
    actual = asset.enchantment_audio[u.UmbraWeaponDamageType.POISON]
    assert abs(actual.interval_min-.15)<.001 and abs(actual.interval_max-.5)<.001
    report.append(dict(asset=path, before=before, after=[actual.interval_min, actual.interval_max]))
out = Path(u.Paths.project_saved_dir())/'EnchantmentAudio'/'IntervalTuning.json'
out.write_text(json.dumps(dict(result='passed', assets=report), indent=2), encoding='utf8')
u.log('Poison interval tuning saved: 0.15-0.5 seconds')
