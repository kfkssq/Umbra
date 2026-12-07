"""Author isolated low-bow evade/stop candidates through UE animation controllers.
Does not change formal Pawn/PlayerState references. See RogueDashAnimationReview.
"""
import unreal as u,json,traceback
from pathlib import Path
E=u.EditorAssetLibrary
root=Path(u.Paths.project_saved_dir()).resolve()/'RogueEvadeRepair';root.mkdir(exist_ok=True)
base='/Game/Characters/Rogue/Animation/EvadeRepairNative'
srcbase='/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'
def load(path):
 a=u.load_asset(path);assert a,path;return a
def clone(source,path):
 return load(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name().split('.')[0],path)
def ease(x):
 x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def blend(a,b,w):return u.MathLibrary.t_lerp(a,b,w)
def export(asset,name):
 t=u.AssetExportTask();t.set_editor_properties(dict(object=asset,filename=str(root/name),automated=True,prompt=False,exporter=u.ObjectExporterT3D()));assert u.Exporter.run_asset_export_task(t)
try:
 idle=load(srcbase+'Travel_Mode_Idle_BowDown');dash=load(srcbase+'Sprint_Fwd');stop=load(srcbase+'Sprint_Fwd_Stop')
 owner=u.get_default_object(load('/Game/Characters/Rogue/BP_Sparrow').generated_class())
 state=u.get_default_object(load('/Game/Characters/Rogue/BP_SparrowPlayerState').generated_class())
 definition=state.initial_skill_slots[7].definition
 movement_duration=float(definition.dash_duration);distance=float(definition.dash_distance)
 assert movement_duration<.50,'Legacy .32s authoring only; use configure_rogue_greystone_motion.py for the approved Greystone contract'
 progress_curve=definition.get_editor_property('dash_progress_curve')
 opt=u.AnimPoseEvaluationOptions();ip=u.AnimPoseExtensions.get_anim_pose_at_time(idle,0.,opt)
 names=[str(n) for n in u.AnimPoseExtensions.get_bone_names(ip)]
 parents={n:str(owner.mesh.get_parent_bone(n)) for n in names}
 def local(p,n):return u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.LOCAL).copy()
 reference={n:local(ip,n) for n in names}
 arms=set()
 for n in names:
  p=n
  while p in parents:
   if p.startswith('clavicle_') or p.startswith('ik_hand') or p.lower().startswith('bow'):
    arms.add(n);break
   p=parents[p]
 report={'assets':[],'formal_modified':False,'stop_arm_bones':sorted(arms),'source':dash.get_path_name(),'progress_curve':progress_curve.get_path_name() if progress_curve else None,'parameters':{'movement_duration':movement_duration,'distance':distance,'stride_reference_cm_per_sec':830.,'target_recovery_end':.50,'blend_in':.04,'blend_out':.10,'ground_fitting':False}}
 for kind,source,path,duration in [('dash',dash,base+'/AS_RogueEvadeLowBow',.50),('stop',stop,base+'/AS_RogueStopLowBow',stop.get_play_length())]:
  dest=clone(source,path);assert dest
  rate=dest.get_editor_property('platform_target_frame_rate').get_editor_property('default')
  fps=rate.numerator/rate.denominator
  assert fps>0
  frames=round(duration*fps);tracks={n:[[],[],[]] for n in names}
  for f in range(frames+1):
   t=f/fps
   # Travel completes with the existing .32s gameplay motion; recovery is visual only.
   progress=min(t/movement_duration,1.)
   if progress_curve:progress=progress_curve.get_float_value(progress)
   st=(max(0.,min(1.,progress))*distance/830.)%dash.get_play_length() if kind=='dash' else t
   sp=u.AnimPoseExtensions.get_anim_pose_at_time(source,st,opt)
   armed=u.AnimPoseExtensions.get_anim_pose_at_time(idle,t,opt)
   poses={n:local(sp,n) for n in names}
   if kind=='dash':
    recovery=ease((t-movement_duration)/(.50-movement_duration))
    for n in names:poses[n]=blend(poses[n],local(armed,n),recovery)
   else:
    # Preserve native legs/spine and their timing. Only shoulder/weapon closure is changed.
    for n in arms:poses[n]=blend(local(sp,n),local(armed,n),ease(t/.75))
   poses['root']=reference['root'].copy()
   # Native stride retains the authored foot/hip relationship, without ground fitting.
   for n,p in poses.items():
    tracks[n][0].append(p.translation);tracks[n][1].append(p.rotation);tracks[n][2].append(p.scale3d)
  controller=dest.get_editor_property('controller')
  if controller is None:
   controller=u.new_object(u.AnimDataController);controller.set_model(dest.get_editor_property('data_model_interface'))
  controller.open_bracket('Author Rogue low bow '+kind,False)
  controller.remove_all_bone_tracks(False);controller.remove_all_curves_of_type(u.RawCurveTrackTypes.RCT_FLOAT,False);controller.set_frame_rate(rate,False);controller.set_number_of_frames(u.FrameNumber(frames),False)
  for n,(p,q,s) in tracks.items():
   assert controller.add_bone_curve(n,False)
   assert controller.set_bone_track_keys(n,p,q,s,False)
  controller.close_bracket(False)
  dest.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True))
  if kind=='dash':
   u.AnimationLibrary.add_curve(dest,'FullBody',u.RawCurveTrackTypes.RCT_FLOAT,False)
   u.AnimationLibrary.add_float_curve_keys(dest,'FullBody',[0.,.50],[1.,1.])
  assert E.save_loaded_asset(dest,False)
  report['assets'].append(dest.get_path_name())
  report[kind+'_duration']=dest.get_play_length()
  report[kind+'_fps']=fps
 montage=clone(load('/Game/Characters/Rogue/Animation/AM_SparrowEvade'),base+'/AM_RogueEvadeLowBow')
 assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,load(base+'/AS_RogueEvadeLowBow'),1)
 for field,seconds in [('blend_in',.04),('blend_out',.10)]:
  b=montage.get_editor_property(field);b.set_editor_property('blend_time',seconds);montage.set_editor_property(field,b)
 montage.set_editor_property('blend_out_trigger_time',.50-movement_duration)
 assert E.save_loaded_asset(montage,False)
 current=load(owner.mesh.anim_class.get_path_name().split('.')[0])
 abp=clone(current,'/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6_EvadeNative')
 assert u.UmbraSparrowBaselineLibrary.replace_travel_pose(abp,'JogStop',load(base+'/AS_RogueStopLowBow'))
 node=u.find_object(None,abp.get_path_name()+':AnimGraph.AnimGraphNode_Slot_23')
 assert node and isinstance(node,u.AnimGraphNode_Slot),'Reviewed UpperBody slot must exist'
 value=node.get_editor_property('node').copy();value.set_editor_property('always_update_source_pose',True);node.set_editor_property('node',value)
 u.BlueprintEditorLibrary.compile_blueprint(abp)
 before=u.UmbraSkillEditorLibrary.describe_template_behavior(current);after=u.UmbraSkillEditorLibrary.describe_template_behavior(abp)
 assert before.split('GRAPH EventGraph',1)[1]==after.split('GRAPH EventGraph',1)[1],'Preserve original event graph'
 assert E.save_loaded_asset(abp,False)
 report.update(result='saved_candidates',montage=montage.get_path_name(),abp=abp.get_path_name())
 (root/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
except Exception:
 (root/'authoring_error.txt').write_text(traceback.format_exc(),encoding='utf8');raise


