"""Review-only fire on production knight/skeleton; no enemy or map asset saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'StatusImplementation/FirePreview';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary
report=L.configure_burning_status_preview();assert '=60s' in report,report
(out/'tuning.txt').write_text(report,encoding='utf-8')
system=u.load_asset('/Game/Combat/Elements/NS_BurningStatus_Preview');assert system
assert u.EditorAssetLibrary.save_loaded_asset(system,False)
# EditDefaultsOnly references are set only on in-memory defaults before loading
# the map. Enemy Blueprints are deliberately never compiled or saved here.
for path in ['/Game/Enemies/DarkKnight/BP_KnightNormal','/Game/Enemies/Skeleton/BP_SkeletonNormal']:
 s=u.get_default_object(u.load_asset(path).generated_class()).get_editor_property('statuses')
 s.set_editor_property('burning_effect',system);s.set_editor_property('burning_duration',12.)
 s.set_editor_property('effect_scale',u.Vector(.8,.8,3.))
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector());camera.set_actor_label('FireReviewCamera')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','samples':[]};began=time.monotonic();world=p=e=cam=None;index=-1;targets=[];stamp=0;shots=[]
def finish(err=''):
 global closing,close_cb
 state.update(result='failed' if err else 'passed',error=err)
 (out/'result.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(cb)
 closing=time.monotonic();close_cb=u.register_slate_post_tick_callback(close_editor)
def close_editor(dt):
 if level.is_in_play_in_editor() or time.monotonic()-closing<2:return
 u.unregister_slate_post_tick_callback(close_cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def next_target():
 global index,e,stamp,shots
 index+=1
 if index==len(targets):finish();return
 e=targets[index]
 for n,v in [('MaxHealth',10000.),('Health',10000.),('Toughness',0.),('Shield',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(e,n,v)
 origin=e.get_actor_location();cam.set_actor_location(origin+u.Vector(420,-530,280),False,True)
 cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),origin+u.Vector(0,0,25)),False)
 p.set_actor_location(origin+u.Vector(700,0,0),False,True)
 assert L.apply_elemental_status_test_hit(p,e,10.,3)
 stamp=u.GameplayStatics.get_time_seconds(world);shots=[];state['stage']='active'
def tick(dt):
 global world,p,cam,targets
 try:
  assert time.monotonic()-began<180,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<12:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   for a in enemies:a.set_editor_property('ai_behavior_enabled',False)
   targets=[next(a for a in enemies if a.get_actor_label()=='Formation_'+key+'_R3C2') for key in ['KnightNormal','SkeletonNormal']]
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='FireReviewCamera')
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0.)
   next_target();return
  elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
  for moment in [.7,4.,8.]:
   if elapsed>=moment and moment not in shots:
    shots.append(moment);name=e.get_actor_label().split('_')[1]+'-'+str(moment)
    components=[c for c in e.get_components_by_class(u.NiagaraComponent) if c.get_asset()==system]
    state['samples'].append({'name':name,'components':len(components),'active':bool(components and components[0].is_active())})
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix');return
  if elapsed>9:next_target()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
