"""Match the live Greystone dash/turn contract, retaining Sparrow's native bow stride."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueGreystoneMotion_20261207';out.mkdir(exist_ok=True)
base='/Game/Characters/Rogue/Animation/GreystoneMotion'
def load(p):
 a=u.load_asset(p);assert a,p;return a
def clone(a,p):
 return load(p) if E.does_asset_exist(p) else E.duplicate_asset(a.get_path_name().split('.')[0],p)
g=u.get_default_object(load('/Game/Blueprints/Player/BP_UmbraPlayerCharacter').generated_class())
gs=u.get_default_object(load('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class())
gd=gs.initial_skill_slots[7].definition;gm=gs.survival_component.get_editor_property('dash_montage')
bp=load('/Game/Characters/Rogue/BP_Sparrow');psbp=load('/Game/Characters/Rogue/BP_SparrowPlayerState')
c=u.get_default_object(bp.generated_class());ps=u.get_default_object(psbp.generated_class())
old={'anim_class':c.mesh.anim_class.get_path_name(),'mesh':c.mesh.get_skeletal_mesh_asset().get_path_name(),'turn':c.get_editor_property('enable_travel_turn'),'definition':ps.initial_skill_slots[7].definition.get_path_name(),'montage':ps.survival_component.get_editor_property('dash_montage').get_path_name()}
assert old['turn'] is True,'Already migrated or baseline changed: inspect before reapplying'
for a in [bp,psbp]:
 p='/Game/Characters/Rogue/Review/GreystoneMotionRollback_20261207/'+a.get_name()
 assert not E.does_asset_exist(p),'Do not overwrite a rollback snapshot'
 b=E.duplicate_asset(a.get_path_name().split('.')[0],p);assert b and E.save_loaded_asset(b,False)
(out/'before.json').write_text(json.dumps(old,indent=2),encoding='utf8')
src=load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Sprint_Fwd')
idle=load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Travel_Mode_Idle_BowDown')
dest=clone(src,base+'/AS_RogueEvade');opt=u.AnimPoseEvaluationOptions()
ip=u.AnimPoseExtensions.get_anim_pose_at_time(idle,0.,opt)
names=[str(n) for n in u.AnimPoseExtensions.get_bone_names(ip)]
def local(p,n):return u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.LOCAL).copy()
rate=dest.get_editor_property('platform_target_frame_rate').get_editor_property('default');fps=rate.numerator/rate.denominator
duration=gm.get_play_length();frames=round(duration*fps);move=gd.dash_duration;curve=gd.get_editor_property('dash_progress_curve')
assert 0.<move<duration
tracks={n:[[],[],[]] for n in names}
for f in range(frames+1):
 t=f/fps;progress=min(t/move,1.)
 if curve:progress=curve.get_float_value(progress)
 st=(max(0.,min(1.,progress))*gd.dash_distance/830.)%src.get_play_length()
 pose=u.AnimPoseExtensions.get_anim_pose_at_time(src,st,opt);rest=u.AnimPoseExtensions.get_anim_pose_at_time(idle,t,opt)
 w=max(0.,min(1.,(t-move)/(duration-move)));w=w*w*(3.-2.*w)
 for n in names:
  value=local(ip,n) if n=='root' else u.MathLibrary.t_lerp(local(pose,n),local(rest,n),w)
  tracks[n][0].append(value.translation);tracks[n][1].append(value.rotation);tracks[n][2].append(value.scale3d)
ctl=dest.get_editor_property('controller');ctl.open_bracket('Match Greystone motion contract',False)
ctl.remove_all_bone_tracks(False);ctl.remove_all_curves_of_type(u.RawCurveTrackTypes.RCT_FLOAT,False);ctl.set_frame_rate(rate,False);ctl.set_number_of_frames(u.FrameNumber(frames),False)
for n,(p,q,s) in tracks.items():
 assert ctl.add_bone_curve(n,False);assert ctl.set_bone_track_keys(n,p,q,s,False)
ctl.close_bracket(False);dest.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True))
u.AnimationLibrary.add_curve(dest,'FullBody',u.RawCurveTrackTypes.RCT_FLOAT,False)
u.AnimationLibrary.add_float_curve_keys(dest,'FullBody',[0.,duration],[1.,1.]);assert E.save_loaded_asset(dest,False)
montage=clone(ps.survival_component.get_editor_property('dash_montage'),base+'/AM_RogueEvade')
assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,dest,1)
for key in ['blend_in','blend_out','blend_out_trigger_time','enable_auto_blend_out','rate_scale']:
 montage.set_editor_property(key,gm.get_editor_property(key))
assert E.save_loaded_asset(montage,False)
definition=clone(ps.initial_skill_slots[7].definition,base+'/DA_RogueEvade')
for key in ['dash_distance','dash_duration','dash_progress_curve','cooldown_seconds']:
 definition.set_editor_property(key,gd.get_editor_property(key))
assert E.save_loaded_asset(definition,False)
# Disable only the stationary-turn opt-in; the shared CharacterMovement facing path then owns turns.
c.set_editor_property('enable_travel_turn',False)
for key in ['rotation_rate','orient_rotation_to_movement','use_controller_desired_rotation']:
 c.character_movement.set_editor_property(key,g.character_movement.get_editor_property(key))
for key in ['use_controller_rotation_yaw','use_controller_rotation_pitch','use_controller_rotation_roll']:
 c.set_editor_property(key,g.get_editor_property(key))
slots=list(ps.initial_skill_slots);slots[7].set_editor_property('definition',definition);ps.set_editor_property('initial_skill_slots',slots)
ps.survival_component.set_editor_properties(dict(dash_montage=montage,use_authored_dash_timing=gs.survival_component.get_editor_property('use_authored_dash_timing')))
for a in [bp,psbp]:
 u.BlueprintEditorLibrary.compile_blueprint(a);assert E.save_loaded_asset(a,False)
assert c.mesh.anim_class.get_path_name()==old['anim_class'] and c.mesh.get_skeletal_mesh_asset().get_path_name()==old['mesh']
(out/'application.json').write_text(json.dumps({'result':'saved_pending_PIE','before':old,'definition':definition.get_path_name(),'montage':montage.get_path_name(),'duration':duration,'movement_duration':move,'curve':curve.get_path_name(),'turn_enabled':False},indent=2),encoding='utf8')
