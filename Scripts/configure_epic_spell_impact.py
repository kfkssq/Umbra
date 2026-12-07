"""UE 5.8: replace only BreachSlash SkillHit with Pixabay Epic Spell Impact."""
import datetime,hashlib,json,shutil
from pathlib import Path
import unreal as u
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/EpicSpellImpact'
source=out/'Source/dragon-studio-epic-spell-impact-478364.mp3'
assert source.is_file()
package='/Game/Asset/DownloadedAudio/DragonStudioEpicSpellImpact/SW_EpicSpellImpact'
library_path='/Game/Asset/Audio/Libraries/DA_Audio_Default'
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
for p in [package,library_path]:
 src=root/'Content'/(p.removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
dest,name=package.rsplit('/',1)
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(source),destination_path=dest,destination_name=name,automated=True,replace_existing=True,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sound=u.load_asset(package);assert isinstance(sound,u.SoundWave),'MP3 import failed'
assert 1.<sound.duration<4.
sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD))
assert u.EditorAssetLibrary.save_loaded_asset(sound,False)
skill=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');assert skill.impact_sound is None
lib=u.load_asset(library_path);rows=list(lib.events)
selected=[e for e in rows if e.event==u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id==skill.skill_id]
assert len(selected)==1
entry=selected[0];previous=[s.get_path_name() for s in entry.sounds]
entry.set_editor_property('sounds',[sound]);lib.set_editor_property('events',rows)
assert u.EditorAssetLibrary.save_loaded_asset(lib,False)
report=dict(author='DRAGON-STUDIO',license='Pixabay Content License',source_url='https://pixabay.com/sound-effects/film-special-effects-epic-spell-impact-478364/',
 license_url='https://pixabay.com/service/license-summary/',sha256=hashlib.sha256(source.read_bytes()).hexdigest(),duration=sound.duration,
 processing='UE native MP3 import; no trimming, pitch shift or gain change',sound=sound.get_path_name(),previous=previous,
 volume=entry.volume,cooldown=entry.cooldown,global_cooldown=entry.global_cooldown,flight=skill.projectile_sound.get_path_name(),backup=str(backup))
(out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('EPIC_SPELL_IMPACT_CONFIGURED')
