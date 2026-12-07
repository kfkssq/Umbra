"""Import approved SFXMint CC0 shield dissipation and wire expiry/depletion."""
import datetime,hashlib,json,shutil
from pathlib import Path
import unreal as u
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/GuardAudio';out.mkdir(exist_ok=True)
source=Path.home()/'Downloads/sfxmint-magic-debuff-02.wav'
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f');backup.mkdir(parents=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_Guard.uasset',backup/'DA_Guard.uasset')
d=u.load_asset('/Game/Skills/Greystone/DA_Guard')
def path(x):return x.get_path_name() if x else None
props=['cast_sound','end_sound','shield_break_sound','shield_hit_sound'];before={p:path(d.get_editor_property(p)) for p in props}
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(source),destination_path='/Game/Asset/DownloadedAudio/SFXMintMagicDebuff',destination_name='SW_CurseMagicDebuff02',automated=True,replace_existing=False,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sound=u.load_asset('/Game/Asset/DownloadedAudio/SFXMintMagicDebuff/SW_CurseMagicDebuff02');assert isinstance(sound,u.SoundWave)
sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD));assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
d.set_editor_properties(dict(end_sound=sound,shield_break_sound=sound));assert u.EditorAssetLibrary.save_loaded_asset(d,False)
report=dict(before=before,after={p:path(d.get_editor_property(p)) for p in props},duration=sound.duration,volume=d.skill_sound_volume,expiry_volume=d.skill_sound_volume*.45,depletion_volume=d.skill_sound_volume*.85,source='https://sfxmint.com/sounds/magic-debuff-02',license='CC0 1.0',author='SFXMint',ai_generated=True,modifications='None; native WAV import, nonlooping',sha256=hashlib.sha256(source.read_bytes()).hexdigest())
(out/'end-configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('GUARD_END_AUDIO_CONFIGURED')
