"""Rendered PIE: real settled GAS hits on all four production enemy variants."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'StatusImplementation';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector())
camera.set_actor_label('StatusReviewCamera')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[],'variants':[]};began=time.monotonic();world=p=e=head=cam=None;stamp=0;index=-1;targets=[]
def check(v,n):
 assert v,n
 state['checks'].append(n)
def setv(a,n,v):L.set_skill_test_attribute(a,n,v)
def widget(n):return L.find_presentation_widget(head,n)
def shown(n):return widget(n).get_visibility()!=u.SlateVisibility.COLLAPSED
def fx():return [c for c in e.get_components_by_class(u.NiagaraComponent) if c.get_asset()==poison]
def hit(element):check(L.apply_elemental_status_test_hit(p,e,10.,element),'settled hit '+str(element))
def stage(s):
 global stamp
 state['stage']=s;stamp=u.GameplayStatics.get_time_seconds(world)
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def finish(err=''):
 global closing,close_cb
 state.update(result='failed' if err else 'passed',error=err)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(cb)
 closing=time.monotonic();close_cb=u.register_slate_post_tick_callback(close_editor)
def close_editor(dt):
 if level.is_in_play_in_editor() or time.monotonic()-closing<2:return
 u.unregister_slate_post_tick_callback(close_cb)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def next_target():
 global index,e,head
 index+=1
 if index==len(targets):finish();return
 e=targets[index];head=e.get_component_by_class(u.UmbraEnemyHealthBarComponent).get_user_widget_object();check(bool(head),'head widget')
 key=e.get_actor_label().split('_')[1];state['variants'].append(key)
 for n,v in [('MaxHealth',10000.),('Health',10000.),('HealthRegen',0.),('Shield',1000.),('Toughness',0.),('DodgeChance',0.),('BlockChance',0.)]:setv(e,n,v)
 origin=e.get_actor_location();cam.set_actor_location(origin+u.Vector(480,-600,380),False,True)
 cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),origin+u.Vector(0,0,35)),False)
 p.set_actor_location(origin+u.Vector(700,0,0),False,True)
 check(not shown('OverheadStatuses'),'no status row initially '+key)
 hit(7);check(not shown('OverheadPoisoned') and not fx(),'shield blocks poison '+key)
 setv(e,'Shield',0.);setv(e,'MaxToughness',1000.);setv(e,'ToughnessLayerSize',1000.);setv(e,'Toughness',1000.)
 hit(7);check(not shown('OverheadPoisoned'),'intact toughness blocks poison '+key)
 setv(e,'Toughness',.01);hit(3)
 check(shown('OverheadBurning'),'breaking fire shows icon '+key)
 hit(5);hit(7)
 check(all(shown(n) for n in ['OverheadBurning','OverheadFrozen','OverheadPoisoned']),'three icons coexist '+key)
 check(len(fx())==1,'one poison component '+key)
 stage('active')
poison=u.load_asset('/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison')
def tick(dt):
 global world,p,cam,targets
 try:
  assert time.monotonic()-began<240,'timeout'
  s=state['stage']
  if s=='start':level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<12:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   for a in enemies:a.set_editor_property('ai_behavior_enabled',False)
   targets=[next(a for a in enemies if a.get_actor_label()=='Formation_'+key+'_R3C2') for key in ['KnightNormal','KnightElite','SkeletonNormal','SkeletonElite']]
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='StatusReviewCamera')
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0.)
   next_target();return
  elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
  key=state['variants'][-1]
  if s=='active' and elapsed>1.5:
   shot(key+'-statuses');hit(7);check(len(fx())==1,'refresh reuses poison component '+key);stage('refreshed');return
  if s=='refreshed' and elapsed>1.7:
   check(not shown('OverheadBurning') and not shown('OverheadFrozen') and shown('OverheadPoisoned'),'independent expiry '+key)
   shot(key+'-poison');stage('expiry');return
  if s=='expiry' and elapsed>1.5:
   check(not shown('OverheadStatuses') and len(fx())==0,'expiry clears icons and VFX '+key)
   hit(7);hit(3)
   check(not shown('OverheadPoisoned') and not fx(),'poison-fire consumes poison '+key)
   setv(e,'Health',.1);hit(3)
   check(head.get_visibility()==u.SlateVisibility.COLLAPSED and not fx(),'death clears UI and VFX '+key)
   next_target()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
cb=u.register_slate_post_tick_callback(tick)
