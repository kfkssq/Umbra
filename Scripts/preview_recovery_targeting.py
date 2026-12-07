"""Live cursor-ray/reticle verification with ticking enabled; captures shader-settled preview."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryTargeting'
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state=dict(stage='start',checks=[]);began=time.monotonic();stamp=0;world=player=aim=None;point=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'cursor.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def check(v,s):
 assert v,s
 state['checks'].append(s)
def tick(dt):
 global world,player,aim,point,stamp
 try:
  assert time.monotonic()-began<100,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   lib.prepare_skill_test(world);lib.set_skill_test_attribute(player,'Resource',0.)
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   point=player.get_actor_location()+u.Vector(350,170,-player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
   check(lib.inject_skill_test_input(player,4),'real slot5 input');state['stage']='ascent';return
  if state['stage']=='ascent':
   if not aim.is_targeting():return
   stamp=time.monotonic();state['stage']='cursor'
  if state['stage']=='cursor':
   lib.inject_lab_ground_click(player,point,False)
   if time.monotonic()-stamp<5:return
   check(aim.is_targeting() and aim.valid_target,'live cursor produces valid preview while ability active')
   check((aim.aim_location-point).length()<10,'cursor ray selects ground despite character being above camera')
   point=aim.aim_location
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'live-cursor-preview.png').as_posix()+'" -nosuffix')
   stamp=time.monotonic();state['stage']='confirm';return
  if state['stage']=='confirm':
   lib.inject_lab_ground_click(player,point,False)
   if time.monotonic()-stamp<.6:return
   # The lab helper above injects PrimaryAction, bypassing InputKey's targeting intercept.
   # Use the raw controller key route for the actual confirmation press/release.
   key=u.Key();key.import_text('LeftMouseButton')
   check(lib.inject_target_pointer(player,key,True),'left click through controller input')
   lib.inject_target_pointer(player,key,False)
   check(not aim.is_targeting(),'left click begins descent');stamp=time.monotonic();state['stage']='land';return
  if state['stage']=='land' and time.monotonic()-stamp>3:
   feet=player.get_actor_location()-u.Vector(0,0,player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
   check((feet-point).length()<12,'live mouse destination matches actual landing');finish()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
