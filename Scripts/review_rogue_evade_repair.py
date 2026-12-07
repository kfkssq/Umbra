import unreal as u,json,time,traceback
from pathlib import Path
candidate='-RogueEvadeCandidate' in u.SystemLibrary.get_command_line()
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueEvadeRepair'/('NativeCandidateR2' if candidate else 'Formal')
out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
# Unsaved fixture is duplicated into this isolated PIE world with the level.
fixture=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SceneCapture2D,u.Vector())
fixture.tags=[u.Name('RogueEvadeReviewCamera')]
light_fixture=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.PointLight,u.Vector())
light_fixture.tags=[u.Name('RogueEvadeReviewLight')]
light_fixture.get_component_by_class(u.PointLightComponent).set_mobility(u.ComponentMobility.MOVABLE)
light_fixture.get_component_by_class(u.PointLightComponent).set_editor_properties(dict(intensity=100.,attenuation_radius=1600.))
def props(o,names):
 r={}
 for n in names:
  try:r[n]=str(o.get_editor_property(n))
  except Exception:pass
 return r
bp=u.load_asset('/Game/Characters/Rogue/BP_Sparrow');c=u.get_default_object(bp.generated_class())
if candidate:c.mesh.set_anim_instance_class(u.load_asset('/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6_EvadeNative').generated_class())
abp=u.load_asset(c.mesh.anim_class.get_path_name().split('.')[0])
ps=u.get_default_object(u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState').generated_class())
sc=ps.survival_component
if candidate:sc.set_editor_properties(dict(dash_montage=u.load_asset('/Game/Characters/Rogue/Animation/EvadeRepairNative/AM_RogueEvadeLowBow'),use_authored_dash_timing=True))
montage=sc.get_editor_property('dash_montage')
audit={'anim_class':c.mesh.anim_class.get_path_name(),'mesh':c.mesh.get_skeletal_mesh_asset().get_path_name(),'dash':props(sc,['dash_montage','use_authored_dash_timing']), 'definition':props(ps.initial_skill_slots[7].definition,['dash_duration','dash_distance','cooldown_seconds']), 'montage':props(montage,['blend_in','blend_out','blend_out_trigger_time','slot_anim_tracks','enable_auto_blend_out','rate_scale'])}
audit['montage_length']=montage.get_play_length()
(out/'audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
for label,asset in [('CurrentABP',abp),('DashMontage',montage),('DashSequence',u.load_asset('/Game/Characters/Rogue/Animation/AS_SparrowEvade'))]:
 task=u.AssetExportTask();task.set_editor_properties(dict(object=asset,filename=str(out/(label+'.t3d')),automated=True,prompt=False,exporter=u.ObjectExporterT3D()));u.Exporter.run_asset_export_task(task)
(out/'graph.txt').write_text(L.describe_template_behavior(abp),encoding='utf8')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'samples':[],'frames':[],'asset_writes':False,'audio_audition':False};state='start';began=time.monotonic();stamp=0;busy=False;p=None;index=0;lastframe=-1
def vec(v):return [v.x,v.y,v.z]
def finish(error=''):
 global state,stamp
 r.update(result='failed' if error else 'recorded',error=error)
 if p:L.set_lab_hardware_input_enabled(p,True)
 (out/'evidence.json').write_text(json.dumps(r,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 state='shutdown';stamp=time.monotonic()
def tick(dt):
 global state,stamp,busy,p,world,index,lastframe,home,cc,rt,light
 if busy:return
 busy=True
 try:
  if state=='shutdown':
   if time.monotonic()-stamp<10:return
   u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
  assert time.monotonic()-began<240,'timeout'
  if state=='start':level.editor_request_begin_play();state='wait';stamp=time.monotonic();return
  if state=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-stamp<10:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0);assert p
   assert L.set_lab_hardware_input_enabled(p,False)
   p.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',650.)
   camera=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.SceneCapture2D) if a.actor_has_tag('RogueEvadeReviewCamera'))
   light=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.PointLight) if a.actor_has_tag('RogueEvadeReviewLight'))
   cc=camera.get_component_by_class(u.SceneCaptureComponent2D);rt=u.RenderingLibrary.create_render_target2d(world,640,640,u.TextureRenderTargetFormat.RTF_RGBA8)
   cc.set_editor_properties(dict(texture_target=rt,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,primitive_render_mode=u.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST,capture_every_frame=False,fov_angle=38.))
   cc.show_only_actor_components(p)
   home=p.get_actor_location();r['actual_class']=p.mesh.get_anim_instance().get_class().get_path_name()
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30');state='next'
  if state=='next':
   if index==5:finish();return
   p.set_actor_location(home,False,True);p.set_actor_rotation(u.Rotator(0,0,0),False)
   stamp=u.GameplayStatics.get_time_seconds(world);state='capture';lastframe=-1
  t=u.GameplayStatics.get_time_seconds(world)-stamp
  case=['idle_dash','run_dash','run_stop','held_dash','dash_then_shot'][index]
  if case=='idle_dash' and not r.get('idle_fired') and t>=.8:
   assert L.inject_skill_test_input(p,7,True);r['idle_fired']=t
  if case=='run_dash' and not r.get('run_fired') and t>=1.8:
   assert L.inject_skill_test_input(p,7,True);r['run_fired']=t
  if case=='held_dash' and not r.get('held_fired') and t>=1.8:
   assert L.inject_skill_test_input(p,7,True);r['held_fired']=t
  if case=='dash_then_shot':
   if not r.get('combo_dash') and t>=.8:
    assert L.inject_skill_test_input(p,7,True);r['combo_dash']=t
   if t>=.9:L.inject_skill_test_input(p,7,False)
   if not r.get('combo_shot') and t>=1.3:
    assert L.inject_skill_test_input(p,0,True);r['combo_shot']=t
   if t>=1.4:L.inject_skill_test_input(p,0,False)
  if (case=='idle_dash' and t>=.9) or (case=='run_dash' and t>=1.9):L.inject_skill_test_input(p,7,False)
  if case in ['run_dash','run_stop'] and .6<t<1.8:L.inject_movement_test_input(p,u.Vector2D(0,-1))
  if case=='held_dash':
   if .6<t<3.3:L.inject_movement_test_input(p,u.Vector2D(0,-1))
   if t>=1.9:L.inject_skill_test_input(p,7,False)
  ai=p.mesh.get_anim_instance();m=ai.get_current_active_montage()
  row={'case':case,'t':t,'speed':p.get_velocity().length(),'position':vec(p.get_actor_location()),'state':u.UmbraSparrowBaselineLibrary.read_ground_playback(ai),'montage':m.get_path_name() if m else None,'montage_time':ai.montage_get_position(m) if m else None,'vars':props(ai,['Speed','IsAccelerating','FullBody','TravelRunPlayRate'])}
  row['bones']={n:vec(p.mesh.get_socket_transform(n,u.RelativeTransformSpace.RTS_COMPONENT).translation) for n in ['hand_l','hand_r','head','pelvis','BowEmitterSocket','foot_l','foot_r']}
  row['fullbody_curve']=ai.get_curve_value('FullBody')
  row['dash_weight']=u.UmbraSurvivalTestLibrary.read_evade_montage_weight(p,montage)
  r['samples'].append(row)
  if t-lastframe>=.04:
   name=case+'_'+str(len(r['frames'])).zfill(4)+'.png'
   target=p.get_actor_location();location=target+p.get_actor_forward_vector()*300.+p.get_actor_right_vector()*-380.+u.Vector(0,0,110);light.set_actor_location(location,False,True);cc.set_world_location(location,False,True);cc.set_world_rotation(u.MathLibrary.find_look_at_rotation(location,target),False,True);cc.capture_scene();u.RenderingLibrary.export_render_target(world,rt,str(out),'detail_'+name)
   ok=u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/name));r['frames'].append({'case':case,'t':t,'file':name,'ok':bool(ok)});lastframe=t
  if t>4:index+=1;state='next'
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)


