"""Reuse real-hit PIE, additionally inspect the audio device's effective master gain."""
import unreal as u
from pathlib import Path
project=Path(u.Paths.project_dir()).resolve()
assert 'DefaultBaseSoundMix=/Game/Asset/Audio/Mixes/SM_UmbraMaster.SM_UmbraMaster' in (project/'Config/DefaultEngine.ini').read_text()
mix=u.load_asset('/Game/Asset/Audio/Mixes/SM_UmbraMaster')
assert mix and all(abs(a.volume_adjuster-2.)<.001 and a.apply_to_children for a in mix.sound_class_effects)
source=(project/'Scripts/smoke_damage_audio.py').read_text(encoding='utf8')
# Inspect after PIE initialization; do not manually apply a mix, so the project default is tested.
source=source.replace("u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')", "u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose');u.SystemLibrary.execute_console_command(world,'au.Debug.ListSoundClassVolumes')")
source=source.replace("/'DamageAudio';L=", "/'MasterAudio';L=")
exec(compile(source,str(project/'Scripts/smoke_damage_audio.py'),'exec'))
