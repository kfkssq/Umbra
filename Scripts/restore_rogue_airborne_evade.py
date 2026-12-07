"""Restore the previously used airborne evade source, preserving the Greystone motion contract."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueAirborneEvade_20261207';out.mkdir(exist_ok=True)
base='/Game/Characters/Rogue/Animation/AirborneEvade'
def load(p):
 a=u.load_asset(p);assert a,p;return a
def clone(a,p):
 return load(p) if E.does_asset_exist(p) else E.duplicate_asset(a.get_path_name().split('.')[0],p)
bp=load('/Game/Characters/Rogue/BP_SparrowPlayerState');ps=u.get_default_object(bp.generated_class())
c=u.get_default_object(load('/Game/Characters/Rogue/BP_Sparrow').generated_class())
sc=ps.survival_component;previous=sc.get_editor_property('dash_montage')
definition=ps.initial_skill_slots[7].definition
assert abs(definition.dash_duration-.55)<.001 and not c.get_editor_property('enable_travel_turn')
assert previous.get_path_name().startswith('/Game/Characters/Rogue/Animation/GreystoneMotion/')
backup='/Game/Characters/Rogue/Review/AirborneRollback_20261207/BP_SparrowPlayerState'
assert not E.does_asset_exist(backup),'Preserve the first rollback snapshot'
b=E.duplicate_asset(bp.get_path_name().split('.')[0],backup);assert b and E.save_loaded_asset(b,False)
src=load('/Game/Characters/Rogue/Animation/AS_SparrowEvade')
idle=load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Travel_Mode_Idle_BowDown')
dest=clone(src,base+'/AS_RogueAirborneEvade');opt=u.AnimPoseEvaluationOptions()
ip=u.AnimPoseExtensions.get_anim_pose_at_time(idle,0.,opt)
names=[str(n) for n in u.AnimPoseExtensions.get_bone_names(ip)]
parents={n:str(c.mesh.get_parent_bone(n)) for n in names}
weights={}
for n in names:
 p=n;w=0.
 while p in parents:
  if p.startswith('hand_') or p.startswith('bow') or p.startswith('ik_hand'):
   w=1.;break
  if p.startswith('upperarm_') or p.startswith('clavicle_'):w=max(w,.72)
  p=parents[p]
 weights[n]=w
def local(p,n):return u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.LOCAL).copy()
rate=dest.get_editor_property('platform_target_frame_rate').get_editor_property('default');fps=rate.numerator/rate.denominator
duration=.7;frames=round(duration*fps);tracks={n:[[],[],[]] for n in names}
for f in range(frames+1):
 t=f/fps
 st=(.12*t/.08 if t<.08 else .12+.53*(t-.08)/.34 if t<.42 else .65+.15*(t-.42)/.13 if t<.55 else .80+(src.get_play_length()-.80)*(t-.55)/.15)
 pose=u.AnimPoseExtensions.get_anim_pose_at_time(src,st,opt);rest=u.AnimPoseExtensions.get_anim_pose_at_time(idle,t,opt)
 recovery=max(0.,min(1.,(t-.55)/.15));recovery=recovery*recovery*(3.-2.*recovery)
 for n in names:
  value=u.MathLibrary.t_lerp(local(pose,n),local(rest,n),weights[n])
  value=u.MathLibrary.t_lerp(value,local(rest,n),recovery)
  if n=='root':value=local(ip,n)
  # Keep the original airborne pelvis/legs. Do not flatten them onto a walking arc.
  tracks[n][0].append(value.translation);tracks[n][1].append(value.rotation);tracks[n][2].append(value.scale3d)
ctl=dest.get_editor_property('controller');ctl.open_bracket('Restore Rogue airborne evade',False)
ctl.remove_all_bone_tracks(False);ctl.remove_all_curves_of_type(u.RawCurveTrackTypes.RCT_FLOAT,False);ctl.set_frame_rate(rate,False);ctl.set_number_of_frames(u.FrameNumber(frames),False)
for n,(p,q,s) in tracks.items():
 assert ctl.add_bone_curve(n,False);assert ctl.set_bone_track_keys(n,p,q,s,False)
ctl.close_bracket(False);dest.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True))
u.AnimationLibrary.add_curve(dest,'FullBody',u.RawCurveTrackTypes.RCT_FLOAT,False)
u.AnimationLibrary.add_float_curve_keys(dest,'FullBody',[0.,duration],[1.,1.]);assert E.save_loaded_asset(dest,False)
montage=clone(previous,base+'/AM_RogueAirborneEvade')
assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,dest,1)
assert E.save_loaded_asset(montage,False)
sc.set_editor_property('dash_montage',montage)
u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
(out/'application.json').write_text(json.dumps({'result':'saved_pending_PIE','source':src.get_path_name(),'montage':montage.get_path_name(),'previous':previous.get_path_name(),'rollback':backup,'definition':definition.get_path_name(),'airborne_pelvis_preserved':True,'duration':dest.get_play_length(),'fps':fps},indent=2),encoding='utf8')
