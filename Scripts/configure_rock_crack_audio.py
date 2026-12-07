"""Run in UE: override only LeapSlam's crack damage sound, preserving presentation."""
import datetime
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/RockCrackAudio'
out.mkdir(parents=True, exist_ok=True)
asset = u.load_asset('/Game/Skills/Greystone/DA_LeapSlam')
shutil.copy2(root / 'Content/Skills/Greystone/DA_LeapSlam.uasset', out / ('DA_LeapSlam_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.uasset'))
phases = dict(asset.get_editor_property('damage_audio_phases'))
burn = u.UmbraDamageAudioDescriptor()
burn.set_editor_properties(dict(form=u.UmbraDamageAudioForm.BURN, style=u.UmbraDamageAudioStyle.ANY, fire_layer=True))
phases[u.UmbraDamageAudioPhase.ROCK_CRACK] = burn
asset.set_editor_property('damage_audio_phases', phases)
assert u.EditorAssetLibrary.save_loaded_asset(asset, False)
assert asset.damage_audio.form == u.UmbraDamageAudioForm.BLUNT
assert phases[u.UmbraDamageAudioPhase.ROCK_IMPACT].form == u.UmbraDamageAudioForm.BLUNT
assert phases[u.UmbraDamageAudioPhase.ROCK_BURST].form == u.UmbraDamageAudioForm.BLUNT
(out / 'configuration.json').write_text(json.dumps({str(k): str(v.form) for k, v in phases.items()}, indent=2), encoding='utf8')
u.log('ROCK_CRACK_AUDIO_SAVED: Crack=Burn, Impact/Burst=Blunt')

library = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
shutil.copy2(root / 'Content/Asset/Audio/Libraries/DA_Audio_Default.uasset', out / ('DA_Audio_Default_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.uasset'))
sounds = [u.load_asset('/Game/Asset/BattleSoundLibrary/Battle/Breaks/Metal_Armour/Metal_Armour_Break_' + str(i)) for i in range(1, 6)]
assert all(sounds) and all(s.duration > 0 and not s.get_editor_property('looping') for s in sounds)
rows = list(library.events)
changed = 0
for row in rows:
    if row.event == u.UmbraAudioEvent.DAMAGE_IMPACT and row.match.damage_form == u.UmbraDamageAudioForm.BLUNT and row.match.surface == u.PhysicalSurface.SURFACE_TYPE2:
        row.set_editor_properties(dict(sounds=sounds, volume=.88))
        changed += 1
assert changed == 1
library.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(library, False)
(out / 'metal_armour.json').write_text(json.dumps([s.get_path_name() for s in sounds], indent=2), encoding='utf8')
u.log('BLUNT_METAL_AUDIO_SAVED: Metal_Armour_Break_1..5')
