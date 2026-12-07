"""UE-only, idempotent tuning of the shared metal blunt impact row."""
import datetime
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/RockCrackAudio'
out.mkdir(parents=True, exist_ok=True)
asset = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
rows = list(asset.events)
selected = [r for r in rows if r.event == u.UmbraAudioEvent.DAMAGE_IMPACT
    and r.match.damage_form == u.UmbraDamageAudioForm.BLUNT and r.match.surface == u.PhysicalSurface.SURFACE_TYPE2]
assert len(selected) == 1
row = selected[0]
before = row.volume
sounds = [s.get_path_name() for s in row.sounds]
assert len(sounds) == 5 and all('/Breaks/Metal_Armour/' in s for s in sounds)
shutil.copy2(root / 'Content/Asset/Audio/Libraries/DA_Audio_Default.uasset', out / ('BeforeVolume_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.uasset'))
row.set_editor_property('volume', .88)
asset.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(asset, False)
assert abs(row.volume - .88) < .0001
(out / 'volume.json').write_text(json.dumps(dict(before=before, after=row.volume, sounds=sounds), indent=2), encoding='utf8')
u.log('BLUNT_METAL_VOLUME: ' + str(before) + ' -> ' + str(row.volume))
