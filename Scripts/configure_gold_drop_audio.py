"""Independent spatial landing cue; reuse the documented CC0 coin chime."""
import unreal as u,json
from pathlib import Path
lib=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
sound=u.load_asset('/Game/Asset/DownloadedAudio/Freesound/LeMudCrab/SW_MoneyPickup')
assert isinstance(sound,u.SoundWave)
rows=[r for r in lib.events if r.event!=u.UmbraAudioEvent.GOLD_LAND]
row=u.UmbraAudioEntry()
row.set_editor_properties(dict(event=u.UmbraAudioEvent.GOLD_LAND,category=u.UmbraAudioCategory.LOOT,sounds=[sound],spatial=True,volume=.65,pitch_min=.94,pitch_max=1.02,cooldown=.15,global_cooldown=.05))
rows.append(row)
lib.set_editor_property('events',rows)
assert u.EditorAssetLibrary.save_loaded_asset(lib,False)
out=Path(u.Paths.project_saved_dir())/'GoldDrop';out.mkdir(exist_ok=True)
(out/'landing_audio.json').write_text(json.dumps(dict(event='GoldLand',sound=sound.get_path_name(),duration=sound.duration,spatial=True,volume=.65),indent=2),encoding='utf8')
