"""UE-only import and configuration. Run after configure_audio_refinement.py if rebuilding audio."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/DamageAudio'
dest='/Game/Skills/Greystone/Audio/Damage'
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def back(p):
 src=root/'Content'/(p.removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):assert u.EditorAssetLibrary.save_loaded_asset(a,False)
recipes=json.loads((out/'recipes.json').read_text(encoding='utf8'))
for r in recipes['clips']:
 name='SW_'+r['name'];back(dest+'/'+name)
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=r['file'],destination_path=dest,destination_name=name,automated=True,replace_existing=True,save=True))
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
 a=load(dest+'/'+name);a.set_editor_properties(dict(looping=False,loading_behavior=u.SoundWaveLoadingBehavior.RETAIN_ON_LOAD));save(a)
# Dedicated near-field attenuation keeps top-down camera distance from burying impacts.
attpath=dest+'/ATT_DamageImpact';back(attpath)
att=u.load_asset(attpath) or u.AssetToolsHelpers.get_asset_tools().create_asset('ATT_DamageImpact',dest,u.SoundAttenuation,u.SoundAttenuationFactory())
s=att.get_editor_property('attenuation');s.set_editor_properties(dict(attenuate=True,spatialize=True,attenuation_shape_extents=u.Vector(1200,0,0),falloff_distance=1800.));att.set_editor_property('attenuation',s);save(att)
p='/Game/Asset/Audio/Libraries/DA_Audio_Default';back(p);lib=load(p);rows=list(lib.events)
for e in rows:
 if e.event==u.UmbraAudioEvent.HIT and e.match.weapon in [u.UmbraWeaponType.ONE_HANDED_SWORD,u.UmbraWeaponType.TWO_HANDED_SWORD,u.UmbraWeaponType.RAPIER]:
  e.set_editor_properties(dict(sounds=[load(dest+'/SW_SwordImpact'+str(i)) for i in range(1,6)],volume=1.1,pitch_min=.98,pitch_max=1.02,attenuation=att,cooldown=0.,global_cooldown=0.))
 if e.event==u.UmbraAudioEvent.CRITICAL:
  e.set_editor_properties(dict(sounds=[load(dest+'/SW_CriticalAccent')],volume=.65,pitch_min=1.15,pitch_max=1.15,attenuation=att,cooldown=.08,global_cooldown=.025))
lib.set_editor_property('events',rows);save(lib)
report=dict(backup=str(backup),rows=[dict(event=str(e.event),weapon=str(e.match.weapon),volume=e.volume,sounds=[s.get_path_name() for s in e.sounds]) for e in rows if e.event in [u.UmbraAudioEvent.HIT,u.UmbraAudioEvent.CRITICAL]])
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
(root/'Docs/DamageAudioSources.json').write_text(json.dumps(recipes,indent=2),encoding='utf8')
u.log('DAMAGE_AUDIO_CONFIGURED')
