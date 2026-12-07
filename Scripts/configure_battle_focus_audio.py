"""UE editor: add skill 6 fire layers without changing existing audio assets/settings."""
import datetime, json, shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/BattleFocusAudio'
backup = out / 'Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup.mkdir(parents=True, exist_ok=True)
d = u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
orbit = u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
fire = u.load_asset('/Game/Skills/Greystone/Audio/SW_OrbitSword_FireImpact')
assert d and orbit.orbit_loop_sound and fire
shutil.copy2(root / 'Content/Skills/Greystone/DA_BattleFocus.uasset', backup / 'DA_BattleFocus.uasset')

d.set_editor_properties(dict(focus_loop_sound=orbit.orbit_loop_sound, focus_hit_sound=fire,
    focus_loop_volume=orbit.skill_sound_volume * orbit.orbit_loop_volume / d.skill_sound_volume,
    focus_hit_volume=.42))
assert u.EditorAssetLibrary.save_loaded_asset(d, False)
(out / 'configuration.json').write_text(json.dumps(dict(loop=d.focus_loop_sound.get_path_name(),
    hit=d.focus_hit_sound.get_path_name(), loop_gain=d.focus_loop_volume*d.skill_sound_volume,
    hit_gain=d.focus_hit_volume), indent=2), encoding='utf-8')
u.log('FOCUS_AUDIO_CONFIGURED')
