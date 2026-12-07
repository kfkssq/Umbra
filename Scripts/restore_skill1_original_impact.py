"""Restore skill 1's unprocessed source impact through Unreal Editor."""
import datetime
import hashlib
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/Skill1OriginalImpact'
out.mkdir(parents=True, exist_ok=True)
source_path = '/Game/Asset/DownloadedAudio/DragonStudioEpicSpellImpact/SW_EpicSpellImpact'
source_file = root / 'Content/Asset/DownloadedAudio/DragonStudioEpicSpellImpact/SW_EpicSpellImpact.uasset'
source_hash = hashlib.sha256(source_file.read_bytes()).hexdigest()
sound = u.load_asset(source_path)
library = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
definition = u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
assert sound and library and definition
rows = list(library.events)
selected = [e for e in rows if e.event == u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id == definition.skill_id]
assert len(selected) == 1
entry = selected[0]
before = [s.get_path_name() for s in entry.sounds]
asset_file = root / 'Content/Asset/Audio/Libraries/DA_Audio_Default.uasset'
shutil.copy2(asset_file, out / ('DA_Audio_Default_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.uasset'))
entry.set_editor_property('sounds', [sound])
library.set_editor_property('events', rows)
assert u.EditorAssetLibrary.save_loaded_asset(library, False)
assert hashlib.sha256(source_file.read_bytes()).hexdigest() == source_hash
assert definition.strike_sound.get_name() == 'swordswing_fast_01'
(out / 'restore.json').write_text(json.dumps(dict(before=before, after=[s.get_path_name() for s in entry.sounds], duration=sound.get_editor_property('duration'), volume=entry.volume, source_sha256=source_hash), indent=2), encoding='utf8')
