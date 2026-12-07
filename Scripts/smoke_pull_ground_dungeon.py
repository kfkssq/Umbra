"""Real slot5 in the dungeon: isolated mesh surfaces, no receiver mutation, one capture."""
import unreal as u,time,json,traceback
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/Skill5PullGroundDungeon';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
assert d and d.recovery_pull_ground_material and d.recovery_pull_ground_material.get_path_name()=='/Game/Skills/Greystone/Presentation/M_PullGround.M_PullGround'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
began=time.monotonic();stage='start';report={'saved_binding':d.recovery_pull_ground_material.get_path_name()};captured=False
L=u.UmbraSkillEditorLibrary

def finish(error=''):
 global stage
 report['error']=error;report['passed']=not error
 (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 settings.set_editor_property('bThrottleCPUWhenNotForeground',old)
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 stage='end'

def tick(dt):
 global stage,world,player,stamp,baseline,captured
 try:
  if stage=='end':
   if level.is_in_play_in_editor():return
   u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
  assert time.monotonic()-began<240,'timeout'
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<15 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   L.prepare_skill_test(world);assert L.configure_element_school_test(player,4,-1)
   player.set_actor_location(u.Vector(-33412.563412,-28178.880048,-2137.553363),False,True)
   u.WidgetLayoutLibrary.remove_all_widgets(world)
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
   stamp=u.GameplayStatics.get_time_seconds(world);stage='settle';return
  now=u.GameplayStatics.get_time_seconds(world)
  if stage=='settle':
   if now-stamp<3:return
   baseline=[(c,c.get_editor_property('receives_decals')) for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor) for c in a.get_components_by_class(u.StaticMeshComponent)]
   assert L.inject_skill_test_input(player,4),'cast rejected'
   stamp=now;stage='cast';return
  if stage=='cast':
   age=now-stamp;visuals=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraPullGroundVisual))
   if .25<age<1.5 and not captured:
    assert visuals,'missing real-skill ground visual'
    surfaces=visuals[0].get_components_by_class(u.StaticMeshComponent)
    report['surface_count']=len(surfaces);assert surfaces
    assert all(not c.is_collision_enabled() for c in surfaces)
    u.SystemLibrary.execute_console_command(world,'HighResShot 1600x900 filename="'+(out/'preview.png').as_posix()+'"')
    captured=True
   if age<3:return
   assert captured
   assert not visuals,'visual survived ascent'
   checked=0
   for c,value in baseline:
    try:valid=u.SystemLibrary.is_valid(c)
    except TypeError:continue
    if valid:
     assert c.get_editor_property('receives_decals')==value,'receiver changed'
     checked+=1
   report['unchanged_receiver_components']=checked
   L.interrupt_skill_test(player,False)
   finish()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)



