"""UE-only: bind requested sword whoosh to the existing visual-release event."""
import datetime
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/Skill1Swing'
out.mkdir(parents=True, exist_ok=True)
definition = u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
sound = u.load_asset('/Game/Asset/Audio/Asset/Attack/swordswing_fast_01')
assert definition and sound
fields = ['cast_sound', 'projectile_sound', 'impact_sound', 'montage', 'play_rate',
          'strike_time', 'windup_end_time', 'windup_duration', 'skill_sound_volume',
          'skill_attenuation', 'skill_sound_concurrency', 'damage', 'cooldown_seconds']
before = {k: str(definition.get_editor_property(k)) for k in fields}
backup = out / 'Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup.mkdir(parents=True)
shutil.copy2(root / 'Content/Skills/Greystone/DA_BreachSlash.uasset', backup)
previous = str(definition.strike_sound)
definition.set_editor_property('strike_sound', sound)
assert u.EditorAssetLibrary.save_loaded_asset(definition, False)
assert before == {k: str(definition.get_editor_property(k)) for k in fields}
library = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
player_rows = [e for e in library.events if e.event == u.UmbraAudioEvent.ATTACK_SWING
               and str(e.match.character_type) == 'Player.Greystone']
assert len(player_rows) == 1 and sound not in player_rows[0].sounds
(out / 'configuration.json').write_text(json.dumps(dict(previous=previous,
    sound=sound.get_path_name(), release_delay=definition.get_release_delay(),
    preserved=before, backup=str(backup)), indent=2), encoding='utf8')
