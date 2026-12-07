import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueGreystoneMotion_20261207';out.mkdir(exist_ok=True)
def prop(o,n):
 v=o.get_editor_property(n)
 if isinstance(v,u.Object):return v.get_path_name()
 if isinstance(v,(bool,int,float,str)) or v is None:return v
 return str(v)
r={}
for name,pawn,state in [('greystone','/Game/Blueprints/Player/BP_UmbraPlayerCharacter','/Game/Blueprints/Player/BP_UmbraPlayerState'),('rogue','/Game/Characters/Rogue/BP_Sparrow','/Game/Characters/Rogue/BP_SparrowPlayerState')]:
 c=u.get_default_object(u.load_asset(pawn).generated_class());s=u.get_default_object(u.load_asset(state).generated_class());d=s.initial_skill_slots[7].definition;m=s.survival_component.get_editor_property('dash_montage')
 r[name]={'pawn':pawn,'state':state,'mesh':c.mesh.get_skeletal_mesh_asset().get_path_name(),'anim_class':c.mesh.anim_class.get_path_name(),'movement':{k:prop(c.character_movement,k) for k in ['rotation_rate','orient_rotation_to_movement','use_controller_desired_rotation','max_acceleration','ground_friction','braking_deceleration_walking']},'definition':d.get_path_name(),'dash':{k:prop(d,k) for k in ['dash_distance','dash_duration','dash_progress_curve','cooldown_seconds']},'montage':m.get_path_name(),'length':m.get_play_length(),'blend_in':m.get_editor_property('blend_in').get_editor_property('blend_time'),'blend_out':m.get_editor_property('blend_out').get_editor_property('blend_time'),'blend_out_trigger_time':m.get_editor_property('blend_out_trigger_time'),'authored':prop(s.survival_component,'use_authored_dash_timing')}
 try:r[name]['travel_turn']=prop(c,'enable_travel_turn')
 except Exception:r[name]['travel_turn']=None
(out/'baseline.json').write_text(json.dumps(r,indent=2),encoding='utf8')
