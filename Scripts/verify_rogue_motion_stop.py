"""Read-only current movement/cloth audit, followed by transient cloth on/off PIE comparison."""
import unreal as u,json,os
from pathlib import Path
root=Path(u.Paths.project_dir());audit=root/'Saved/RogueMobile/MotionRepair/AuditAfter';audit.mkdir(exist_ok=True)
c=u.get_default_object(u.load_asset('/Game/Characters/Rogue/BP_Sparrow').generated_class())
mesh=c.mesh.get_skeletal_mesh_asset()
keys=['ground_friction','max_acceleration','braking_deceleration_walking','use_separate_braking_friction','braking_friction','braking_friction_factor','max_walk_speed','rotation_rate']
r={'movement':{k:str(c.character_movement.get_editor_property(k)) for k in keys},'reference_speed':c.get_editor_property('locomotion_animation_reference_speed'),'mesh':mesh.get_path_name(),'anim':c.mesh.anim_class.get_path_name(),'cloth':{k:str(c.mesh.get_editor_property(k)) for k in ['cloth_velocity_scale','cloth_max_distance_scale','disable_cloth_simulation','cloth_blend_weight','teleport_rotation_threshold','teleport_distance_threshold','reset_after_teleport']}}
for ca in mesh.get_editor_property('mesh_clothing_assets'):
 for key,cfg in ca.get_editor_property('cloth_configs').items():
  task=u.AssetExportTask();task.set_editor_properties(dict(object=cfg,filename=str(audit/(str(key)+'.t3d')),automated=True,prompt=False,exporter=u.ObjectExporterT3D()));assert u.Exporter.run_asset_export_task(task)
opt=u.AnimPoseEvaluationOptions();r['clips']={}
for name in ['Jog_Fwd','Jog_Bwd','Jog_Left','Jog_Right']:
 a=u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'+name);rows=[]
 for i in range(round(a.get_play_length()*60)+1):
  t=min(i/60,a.get_play_length());pose=u.AnimPoseExtensions.get_anim_pose_at_time(a,t,opt)
  row={'t':t}
  for bone in ['foot_l','foot_r','pelvis','spine_03']:
   v=u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD).translation;row[bone]=[v.x,v.y,v.z]
  rows.append(row)
 r['clips'][name]=rows
(audit/'asset-audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
p=(root/'Scripts/smoke_rogue_mobile_legs.py').read_text(encoding='utf-8-sig');a=p.index('cases=[');b=p.index("r={'input'",a)
p=p[:a]+"cases=[('travel_move',-1,1),('travel_nocloth_move',-1,1),('rapid_move',0,1),('rapid_nocloth_move',0,1)]\n"+p[b:]
p=p.replace("name,slot,speed=cases[idx]","name,slot,speed=cases[idx]\n            p.mesh.set_editor_property('disable_cloth_simulation','nocloth' in name)")
p=p.replace("click(target.get_actor_location());case['events']", "if case['slot']>=0:click(target.get_actor_location())\n            case['events']")
p=p.replace("sample['core_bow_layer']=", "sample['yaw']=p.get_actor_rotation().yaw\n            sample['core_rate']=float(anim.get_editor_property('CoreBowRate'))\n            sample['travel_rate']=float(anim.get_editor_property('TravelRunPlayRate'))\n            sample['core_bow_layer']=")
exec(compile(p,str(root/'Scripts/smoke_rogue_mobile_legs.py'),'exec'),globals())

