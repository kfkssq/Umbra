"""UE editor: a persistent +6 dB base mix, once per SoundClass root."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/MasterAudio';out.mkdir(parents=True,exist_ok=True)
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
classes=[u.load_asset('/Engine/EngineSounds/Master')]
for a in registry.get_assets_by_class(u.TopLevelAssetPath('/Script/Engine','SoundClass'),True):
 if str(a.package_name).startswith('/Game/'):classes.append(a.get_asset())
roots={};report=[]
for c in classes:
 assert c
 top=c;seen=set()
 while top.get_editor_property('parent_class'):
  assert top.get_path_name() not in seen,'SoundClass cycle'
  seen.add(top.get_path_name());top=top.get_editor_property('parent_class')
 roots[top.get_path_name()]=top;report.append(dict(sound_class=c.get_path_name(),root=top.get_path_name()))
dest='/Game/Asset/Audio/Mixes';name='SM_UmbraMaster';p=dest+'/'+name
src=root/'Content/Asset/Audio/Mixes/SM_UmbraMaster.uasset'
if src.exists():shutil.copy2(src,out/('SM_UmbraMaster_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset'))
mix=u.load_asset(p) or u.AssetToolsHelpers.get_asset_tools().create_asset(name,dest,u.SoundMix,u.SoundMixFactory())
adjusters=[]
for c in roots.values():
 a=u.SoundClassAdjuster();a.set_editor_properties(dict(sound_class_object=c,volume_adjuster=2.,pitch_adjuster=1.,apply_to_children=True));adjusters.append(a)
mix.set_editor_properties(dict(sound_class_effects=adjusters,initial_delay=0.,fade_in_time=0.,duration=-1.,fade_out_time=.1,apply_eq=False))
assert u.EditorAssetLibrary.save_loaded_asset(mix,False)
(out/'configuration.json').write_text(json.dumps(dict(mix=p,gain=2.,classes=report,roots=list(roots)),indent=2),encoding='utf8')
u.log('MASTER_AUDIO_CONFIGURED '+str(list(roots)))
