"""UE5.8: import the user-selected CC0 Magical Hit with a short, gently faded tail."""
import unreal as u,json,hashlib,datetime,shutil,wave,struct
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/MagicalCritical'
dest='/Game/Asset/DownloadedAudio/Freesound/SailorErick';name='SW_MagicalHit'
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def back(p):
 src=root/'Content'/(p.removeprefix('/Game/')+'.uasset')
 if src.exists():
  d=backup/src.relative_to(root/'Content');d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,d)
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):assert u.EditorAssetLibrary.save_loaded_asset(a,False)
back(dest+'/'+name)
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(out/'MagicalHit-hq.mp3'),destination_path=dest,destination_name=name,automated=True,replace_existing=True,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
sound=load(dest+'/'+name);sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD));save(sound)
assert sound.duration>2.3,'tail unexpectedly shortened'
export=u.AssetExportTask();export.set_editor_properties(dict(object=sound,filename=str(out/'MagicalHit-decoded.wav'),automated=True,prompt=False,replace_identical=True));assert u.Exporter.run_asset_export_task(export)
original=sound
# Preserve the attack and shorten only the derived clip; keep the source untouched.
with wave.open(str(out/'MagicalHit-decoded.wav'),'rb') as w:
 sr,ch,sw=w.getframerate(),w.getnchannels(),w.getsampwidth();raw=w.readframes(w.getnframes())
assert sw==2
pcm=struct.unpack('<'+'h'*(len(raw)//2),raw);peak=max(map(abs,pcm))
onset=next(i for i,v in enumerate(pcm) if abs(v)>=peak*.05)//ch
cut=max(0,onset-round(sr*.002));trim=cut/sr
frames=min(round(sr*.8),len(pcm)//ch-cut)
short=list(pcm[cut*ch:(cut+frames)*ch]);fade=round(sr*.25)
for frame in range(max(0,frames-fade),frames):
 gain=(frames-1-frame)/fade
 for channel in range(ch):short[frame*ch+channel]=round(short[frame*ch+channel]*gain)
with wave.open(str(out/'SW_MagicalCritical.wav'),'wb') as w:
 w.setnchannels(ch);w.setsampwidth(sw);w.setframerate(sr);w.writeframes(struct.pack('<'+'h'*len(short),*short))
derived='/Game/Skills/Greystone/Audio/Damage';back(derived+'/SW_MagicalCritical')
task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(out/'SW_MagicalCritical.wav'),destination_path=derived,destination_name='SW_MagicalCritical',automated=True,replace_existing=True,save=True))
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
sound=load(derived+'/SW_MagicalCritical');sound.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD));save(sound)
cp='/Game/Skills/Greystone/Audio/Damage/CON_Critical';back(cp)
con=u.load_asset(cp) or u.AssetToolsHelpers.get_asset_tools().create_asset('CON_Critical','/Game/Skills/Greystone/Audio/Damage',u.SoundConcurrency,u.SoundConcurrencyFactory())
cs=con.get_editor_property('concurrency');cs.set_editor_properties(dict(max_count=8,resolution_rule=u.MaxConcurrentResolutionRule.STOP_OLDEST));con.set_editor_property('concurrency',cs);save(con)
p='/Game/Asset/Audio/Libraries/DA_Audio_Default';back(p);lib=load(p);rows=list(lib.events)
for e in rows:
 if e.event==u.UmbraAudioEvent.CRITICAL:e.set_editor_properties(dict(sounds=[sound],pitch_min=1.,pitch_max=1.,volume=.45,cooldown=0.,global_cooldown=0.,concurrency=con))
lib.set_editor_property('events',rows);save(lib)
report=dict(title='Magical Hit',author='SailorErick',page='https://freesound.org/people/SailorErick/sounds/430769/',license='CC0 1.0',license_url='https://creativecommons.org/publicdomain/zero/1.0/',download='https://cdn.freesound.org/previews/430/430769_8617758-hq.mp3',source_type='Public HQ MP3 preview; login-only original M4A not downloaded',sha256=hashlib.sha256((out/'MagicalHit-hq.mp3').read_bytes()).hexdigest(),source_package=original.get_path_name(),package=sound.get_path_name(),duration=sound.duration,volume=.45,processing='Retain 2ms before 5% peak onset; shorten derived clip to 0.8s with 0.25s tail fade; source unchanged',trim_seconds=trim,pitch=dict(window_seconds=1.5,step=.03,cap=1.12),backup=str(backup))
(root/'Docs/MagicalCriticalSource.json').write_text(json.dumps(report,indent=2),encoding='utf8');(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('MAGICAL_CRITICAL_CONFIGURED')
