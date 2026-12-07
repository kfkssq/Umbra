"""Rendered preview-only checks; no asset saves or changes to combat tuning."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'AimStyle';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state=dict(stage='start',checks=[]);began=time.monotonic();stamp=began
world=player=aim=wall=None;case=None
cases=[('wave',0,False),('leap',2,False),('sector',8,False),('invalid_wave',0,True),('invalid_leap',2,True)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(value,label):
 assert value,label
 state['checks'].append(label)
def stage(name):
 global stamp
 state['stage']=name;stamp=time.monotonic()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if aim:aim.set_component_tick_enabled(True)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(callback);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,aim,wall,case
 try:
  assert time.monotonic()-began<150,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-stamp>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent);stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   case=cases.pop(0);lib.prepare_skill_test(world);lib.set_skill_test_attribute(player,'Resource',0.)
   aim.set_component_tick_enabled(True);check(lib.inject_skill_test_input(player,case[1]),case[0]+' key opens');stage('aim');return
  if state['stage']=='aim' and time.monotonic()-stamp>.3:
   check(aim.is_targeting(),case[0]+' aiming');origin=player.get_actor_location();destination=origin+u.Vector(350,80,-96)
   if case[0]=='invalid_wave':destination=origin
   if case[0]=='invalid_leap':
    destination=origin+u.Vector(400,0,-96);wall=lib.spawn_skill_test_wall(player);wall.set_actor_scale3d(u.Vector(.2,4,20));wall.set_actor_location(origin+u.Vector(200,0,400),False,True)
   lib.inject_lab_ground_click(player,destination,False)
   aim.set_component_tick_enabled(False)
   check(aim.update_target_location(destination)==(not case[2]),case[0]+' validity')
   if case[2]:aim.confirm_targeting();check(aim.is_targeting(),case[0]+' cannot confirm')
   # Hide only the test wall's rendering so the rejected landing reticle is visible.
   if wall:wall.set_actor_hidden_in_game(True)
   stage('settle');return
  if state['stage']=='settle' and time.monotonic()-stamp>.7:
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(case[0]+'.png')).as_posix()+'" -nosuffix');stage('capture');return
  if state['stage']=='capture' and time.monotonic()-stamp>.6:
   key=u.Key();key.import_text('RightMouseButton');check(lib.inject_target_pointer(player,key,True),case[0]+' right cancel');lib.inject_target_pointer(player,key,False)
   check(not aim.is_targeting(),case[0]+' closed');check(lib.read_test_attribute(player,'Resource')==0,case[0]+' zero resource')
   if wall:wall.destroy_actor();wall=None
   stage('next')
 except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
