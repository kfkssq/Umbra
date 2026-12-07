"""UE 5.8 editor: import the downloaded original and change only sword-wave flight audio.

Place the original Freesound WAV in Saved/MagicWhoosh/Source first.
Run after broad skill/audio initialization scripts, which may restore old references.
"""
import datetime
import hashlib
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/MagicWhoosh'
source = out / 'Source/715784__dustywind__magic-whoosh.wav'
assert source.is_file(), 'Download the original Freesound WAV first; do not substitute a preview.'
assert source.read_bytes()[:4] == b'RIFF', 'Expected original WAV'
destination = '/Game/Asset/DustyWindMagicWhoosh'
package = destination + '/SW_MagicWhoosh'
skill_path = '/Game/Skills/Greystone/DA_BreachSlash'
skill = u.load_asset(skill_path)
assert skill
backup = out / 'Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
for p in [skill_path, package]:
    original = root / 'Content' / (p.removeprefix('/Game/') + '.uasset')
    if original.exists():
        target = backup / original.relative_to(root / 'Content')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, target)
previous = str(skill.projectile_sound)
preserve = ['cast_sound', 'strike_sound', 'impact_sound', 'cast_voice', 'resolve_voice',
            'skill_sound_volume', 'skill_attenuation', 'skill_sound_concurrency',
            'projectile_initial_speed', 'projectile_max_speed', 'target_line_length',
            'target_line_half_width', 'montage', 'damage', 'resource_cost', 'cooldown_seconds']
before = {k: str(skill.get_editor_property(k)) for k in preserve}
task = u.AssetImportTask()
task.set_editor_properties(dict(filename=str(source), destination_path=destination,
    destination_name='SW_MagicWhoosh', automated=True, replace_existing=True, save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sound = u.load_asset(package)
assert sound and isinstance(sound, u.SoundWave)
assert abs(sound.duration - .874) < .03, 'Unexpected source duration'
sound.set_editor_property('looping', False)
assert u.EditorAssetLibrary.save_loaded_asset(sound, False)
skill.set_editor_property('projectile_sound', sound)
assert before == {k: str(skill.get_editor_property(k)) for k in preserve}
assert u.EditorAssetLibrary.save_loaded_asset(skill, False)
report = dict(source_url='https://freesound.org/people/DustyWind/sounds/715784/',
    author='DustyWind', license='CC0', sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    previous=previous, sound=sound.get_path_name(), duration=sound.duration,
    flight_seconds=skill.target_line_length / skill.projectile_initial_speed,
    gain=skill.skill_sound_volume * .35, backup=str(backup), preserved=before)
(out / 'configuration.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
u.log('MAGIC_WHOOSH_CONFIGURED')
