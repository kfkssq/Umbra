"""Author isolated airborne candidates with coherent foot targets; no formal BP writes."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueAirborneCohesion_20261207';out.mkdir(exist_ok=True)
base='/Game/Characters/Rogue/Animation/AirborneCohesion'
def load(p):
 a=u.load_asset(p);assert a,p;return a
def copy(a,p):return load(p) if E.does_asset_exist(p) else E.duplicate_asset(a.get_path_name().split('.')[0],p)
def ease(x):
 x=max(0.,min(1.,x));return x*x*(3.-2.*x)
source=load('/Game/Characters/Rogue/Animation/AS_SparrowEvade')
old=load('/Game/Characters/Rogue/Animation/AirborneEvade/AS_RogueAirborneEvade')
idle=load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Travel_Mode_Idle_BowDown')
original_montage=load('/Game/Characters/Rogue/Animation/AirborneEvade/AM_RogueAirborneEvade')
owner=u.get_default_object(load('/Game/Characters/Rogue/BP_Sparrow').generated_class())
# Author raw local tracks; do not bake retarget translation compensation a second time.
opt=u.AnimPoseEvaluationOptions();opt.set_editor_properties(dict(should_retarget=False,incorporate_root_motion_into_pose=False))
def sample(a,t):return u.AnimPoseExtensions.get_anim_pose_at_time(a,t,opt)
def local(p,n):return u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.LOCAL).copy()
ip=sample(idle,0.);names=[str(n) for n in u.AnimPoseExtensions.get_bone_names(ip)]
parents={n:str(owner.mesh.get_parent_bone(n)) for n in names}
def components(poses):
 result={}
 def get(n):
  if n not in result:
   p=parents[n];result[n]=u.MathLibrary.compose_transforms(poses[n],get(p)) if p in poses else poses[n].copy()
  return result[n]
 for n in names:get(n)
 return result
rest_local={n:local(ip,n) for n in names};rest_cs=components(rest_local)
kind={}
for n in names:
 p=n;kind[n]='body'
 while p in parents:
  if p.startswith('hand_') or p.startswith('bow') or p.startswith('ik_hand'):kind[n]='grip';break
  if p.startswith('upperarm_') or p.startswith('clavicle_'):kind[n]='arm'
  p=parents[p]
report={'formal_modified':False,'variants':{},'raw_sampling':True,'leg_ik_disabled':False}
for variant in ['Cohesive']:
 dest=copy(old,base+'/AS_Airborne_'+variant)
 rate=dest.get_editor_property('platform_target_frame_rate').get_editor_property('default');fps=rate.numerator/rate.denominator;frames=round(.7*fps)
 tracks={n:[[],[],[]] for n in names};target_report=[]
 for f in range(frames+1):
  t=f/fps;rest=sample(idle,t)
  if variant=='IKOnly':
   old_pose=sample(old,t);poses={n:local(old_pose,n) for n in names}
  else:
   st=(.12*t/.08 if t<.08 else .12+.53*(t-.08)/.34 if t<.42 else .65+.15*(t-.42)/.13 if t<.55 else .8+(source.get_play_length()-.8)*(t-.55)/.15)
   sp=sample(source,st);poses={n:local(sp,n) for n in names}
   arm=.65+.35*ease((t-.38)/.18)
   body_envelope=.82*ease(t/.14)*(1.-ease((t-.44)/.18))
   for n in names:
    weight=1. if kind[n]=='grip' else arm if kind[n]=='arm' else 0.
    poses[n]=u.MathLibrary.t_lerp(poses[n],local(rest,n),weight)
    # Ease the whole body from its native stance, including pelvis and spine.
    poses[n]=u.MathLibrary.t_lerp(local(rest,n),poses[n],body_envelope)
    if any(s in n.lower() for s in ['cape','cloth','coat']):poses[n]=local(rest,n)
  poses['root']=rest_local['root'].copy()
  poses['ik_foot_root']=rest_local['ik_foot_root'].copy()
  cs=components(poses);targets={}
  for side in ['l','r']:
   foot='foot_'+side;ik='ik_foot_'+side
   # Flight tracks the final FK pose. Landing converges onto stable support targets;
   # once gameplay translation ends at .55, these remain stationary in actor space.
   w=ease((t-.42)/.13) if variant=='Cohesive' else 0.
   target=u.MathLibrary.t_lerp(cs[foot],rest_cs[foot],w)
   poses[ik]=u.MathLibrary.make_relative_transform(target,cs[parents[ik]])
   targets[side]=[target.translation.x,target.translation.y,target.translation.z]
  target_report.append({'t':t,'targets':targets})
  for n,p in poses.items():
   tracks[n][0].append(p.translation);tracks[n][1].append(p.rotation);tracks[n][2].append(p.scale3d)
 ctl=dest.get_editor_property('controller');ctl.open_bracket('Repair Rogue airborne foot targets',False)
 ctl.remove_all_bone_tracks(False);ctl.remove_all_curves_of_type(u.RawCurveTrackTypes.RCT_FLOAT,False);ctl.set_frame_rate(rate,False);ctl.set_number_of_frames(u.FrameNumber(frames),False)
 for n,(p,q,s) in tracks.items():
  assert ctl.add_bone_curve(n,False);assert ctl.set_bone_track_keys(n,p,q,s,False)
 ctl.close_bracket(False);dest.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True))
 u.AnimationLibrary.add_curve(dest,'FullBody',u.RawCurveTrackTypes.RCT_FLOAT,False);u.AnimationLibrary.add_float_curve_keys(dest,'FullBody',[0.,.7],[1.,1.])
 assert E.save_loaded_asset(dest,False)
 # Targets must match FK AFTER the formal mesh's translation retargeting. Raw
 # animation translations are not the final limb proportions used by Leg IK.
 evaluated=u.AnimPoseEvaluationOptions();evaluated.set_editor_properties(dict(should_retarget=True,incorporate_root_motion_into_pose=False,optional_skeletal_mesh=owner.mesh.get_skeletal_mesh_asset()))
 idle_evaluated=u.AnimPoseExtensions.get_anim_pose_at_time(idle,0.,evaluated)
 def world(p,n):return u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD).copy()
 ik_tracks={side:[[],[],[]] for side in ['l','r']};target_report=[]
 for f in range(frames+1):
  t=f/fps;p=u.AnimPoseExtensions.get_anim_pose_at_time(dest,t,evaluated);row={'t':t,'targets':{}}
  for side in ['l','r']:
   foot='foot_'+side;ik='ik_foot_'+side;w=ease((t-.42)/.13) if variant=='Cohesive' else 0.
   target=u.MathLibrary.t_lerp(world(p,foot),world(idle_evaluated,foot),w)
   value=u.MathLibrary.make_relative_transform(target,world(p,parents[ik]))
   ik_tracks[side][0].append(value.translation);ik_tracks[side][1].append(value.rotation);ik_tracks[side][2].append(value.scale3d)
   row['targets'][side]=[target.translation.x,target.translation.y,target.translation.z]
  target_report.append(row)
 ctl.open_bracket('Match IK targets to retargeted formal mesh',False)
 for side,(p,q,s) in ik_tracks.items():assert ctl.set_bone_track_keys('ik_foot_'+side,p,q,s,False)
 ctl.close_bracket(False);assert E.save_loaded_asset(dest,False)
 errors=[]
 for row in target_report:
  p=u.AnimPoseExtensions.get_anim_pose_at_time(dest,row['t'],evaluated)
  for side in ['l','r']:
   actual=world(p,'ik_foot_'+side).translation;target=u.Vector(*row['targets'][side])
   errors.append((actual-target).length())
 assert max(errors)<.1,('IK target roundtrip error',variant,max(errors))
 montage=copy(original_montage,base+'/AM_Airborne_'+variant)
 assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,dest,1);assert E.save_loaded_asset(montage,False)
 report['variants'][variant]={'sequence':dest.get_path_name(),'montage':montage.get_path_name(),'targets':target_report,'max_target_error_cm':max(errors)}
report['bone_names']=names
report['cloth']=[]
for ca in owner.mesh.get_skeletal_mesh_asset().get_editor_property('mesh_clothing_assets'):
 for key,cfg in ca.get_editor_property('cloth_configs').items():
  props={}
  for prop in ['damping_coefficient','local_damping_coefficient','linear_velocity_scale','angular_velocity_scale','fictitious_angular_scale','anim_drive_stiffness','anim_drive_damping','num_iterations','num_substeps']:
   try:props[prop]=str(cfg.get_editor_property(prop))
   except Exception:pass
  report['cloth'].append({'type':str(key),'props':props})
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
