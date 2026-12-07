"""Explicit Greystone-derived Rogue studio authoring. Run in a full UE editor.
Re-running preserves hand-tuned studios; pass -ResetRogueStudios to reapply staging defaults.
"""
import unreal as u,json,runpy
from pathlib import Path
assert '-run=' not in u.SystemLibrary.get_command_line().lower(), 'Use full UnrealEditor -ExecutePythonScript, not a commandlet'
E=u.EditorAssetLibrary
root='/Game/Characters/Rogue/UI'
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueStudioRepair';out.mkdir(exist_ok=True)
sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
lib=u.SubobjectDataBlueprintFunctionLibrary
reset='-ResetRogueStudios' in u.SystemLibrary.get_command_line()
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 if isinstance(a,u.Blueprint):u.BlueprintEditorLibrary.compile_blueprint(a)
 assert E.save_loaded_asset(a,False)
def duplicate(source,target):
 exists=E.does_asset_exist(target)
 return (load(target) if exists else E.duplicate_asset(source,target)),not exists
def components(bp):
 result=[]
 for h in sub.k2_gather_subobject_data_for_blueprint(bp):
  data=lib.get_data(h);obj=lib.get_object_for_blueprint(data,bp)
  if obj and obj not in result:result.append(obj)
 return result
mesh=load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Skins/Rogue/Meshes/Sparrow_Rogue')
idle=load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Travel_Mode_Idle_BowDown')
report=[];classes=[]
for name,source,rt_source,size,pos,aim in [
 ('Portrait','BP_HerorPortraitCapture','RT_HeroPortrait',(512,512),u.Vector(100,-5,168),u.Vector(0,0,161)),
 ('FullBody','BP_CharacterFullBodyPreview','RT_CharacterFullBody',(1300,1500),u.Vector(340,18,90),u.Vector(0,0,90))]:
 rt,fresh_rt=duplicate('/Game/UI/HeroPortrait/'+rt_source,root+'/RT_Rogue'+name)
 if fresh_rt or reset:
  rt.set_editor_properties(dict(size_x=size[0],size_y=size[1],clear_color=u.LinearColor(0,0,0,1)))
  save(rt)
 bp,fresh=duplicate('/Game/UI/HeroPortrait/'+source,root+'/BP_Rogue'+name+'Studio')
 if fresh or reset:
  cs=components(bp)
  (out/(name+'-components.json')).write_text(json.dumps([{'name':c.get_name(),'path':c.get_path_name(),'class':c.get_class().get_name()} for c in cs],indent=2),encoding='utf8')
  meshes=[c for c in cs if isinstance(c,u.SkeletalMeshComponent)];captures=[c for c in cs if isinstance(c,u.SceneCaptureComponent2D)]
  assert len(meshes)==len(captures)==1,(meshes,captures)
  m=meshes[0];m.set_skeletal_mesh_asset(mesh);m.set_editor_property('override_materials',[])
  m.set_editor_properties(dict(relative_rotation=u.Rotator(pitch=0,yaw=-90,roll=0),animation_mode=u.AnimationMode.ANIMATION_SINGLE_NODE,
   animation_data=u.SingleAnimationPlayData(anim_to_play=idle,saved_looping=True,saved_playing=True,saved_play_rate=1.)))
  captures[0].set_editor_properties(dict(texture_target=rt,fov_angle=30.,relative_location=pos,relative_rotation=u.MathLibrary.find_look_at_rotation(pos,aim),capture_every_frame=False,capture_on_movement=False,show_flag_settings=[u.EngineShowFlagsSetting(show_flag_name=n,enabled=False) for n in ['Atmosphere','Fog','VolumetricFog']]))
  for light in [c for c in cs if isinstance(c,u.PointLightComponent)]:
   key='Key' in light.get_name()
   light.set_editor_properties(dict(relative_location=u.Vector(150,-100,210) if key else u.Vector(140,100,180),intensity=4500. if key else 3000.,attenuation_radius=700.,light_color=u.Color(255,241,226) if key else u.Color(226,237,255)))
  save(bp)
 classes.append(bp.generated_class());report.append({'studio':bp.get_path_name(),'configured':fresh or reset,'render_target':rt.get_path_name()})
bp=load('/Game/Characters/Rogue/BP_SparrowPlayerState')
u.get_default_object(bp.generated_class()).set_editor_properties(dict(character_portrait=load(root+'/T_SparrowFabPortrait'),portrait_capture_class=classes[0],full_body_preview_class=classes[1],dynamic_portrait_material=load('/Game/UI/HeroPortrait/M_UI_HeroPortrait')))
save(bp)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/remove_rogue_legacy_capture.py'))
u.log('ROGUE_STUDIOS_CONFIGURED')

