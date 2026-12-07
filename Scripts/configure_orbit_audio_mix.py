"""UE: louder orbit/bed and layered original blade + fire impacts."""
import datetime,json,shutil
from pathlib import Path
import unreal as u
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/OrbitAudio'
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm');lib=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
for asset in [d,lib]:
 src=root/'Content'/(asset.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
fire=u.load_asset('/Game/Skills/Greystone/Audio/SW_OrbitSword_FireImpact');assert fire
cues=[];pairs=[]
for variant in [6,37,68]:
 blade=u.load_asset('/Game/Asset/BattleSoundLibrary/Combined_Clips__Battle/Sword/OnFlesh/SwordOnFlesh_'+str(variant));assert blade
 name='SC_OrbitSword_Impact_'+str(variant);folder='/Game/Skills/Greystone/Audio'
 cue=u.load_asset(folder+'/'+name) if u.EditorAssetLibrary.does_asset_exist(folder+'/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.SoundCue,u.SoundCueFactoryNew())
 assert u.UmbraSkillEditorLibrary.configure_orbit_impact_layers(cue,blade,fire),'Invalid mixer graph'
 assert u.EditorAssetLibrary.save_loaded_asset(cue,False)
 cues.append(cue);pairs.append(dict(cue=cue.get_path_name(),blade=blade.get_path_name(),fire=fire.get_path_name(),input_volumes=[1,1]))
rows=list(lib.events);selected=[e for e in rows if e.event==u.UmbraAudioEvent.SKILL_HIT and e.match.skill_id==d.skill_id];assert len(selected)==1
e=selected[0];previous=dict(pass_volume=d.orbit_pass_volume,loop_volume=d.orbit_loop_volume,sounds=[s.get_path_name() for s in e.sounds])
d.set_editor_properties(dict(orbit_pass_volume=.6,orbit_loop_volume=.3))
e.set_editor_property('sounds',cues);lib.set_editor_property('events',rows)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
assert u.EditorAssetLibrary.save_loaded_asset(lib,False)
(out/'mix-configuration.json').write_text(json.dumps(dict(previous=previous,backup=str(backup),pairs=pairs,pass_gain=d.skill_sound_volume*d.orbit_pass_volume,loop_gain=d.skill_sound_volume*d.orbit_loop_volume,hit_volume=e.volume,cooldown=e.cooldown,global_cooldown=e.global_cooldown),indent=2),encoding='utf8')
u.log('ORBIT_AUDIO_MIX_CONFIGURED')
