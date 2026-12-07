import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryLava';lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True);began=time.monotonic();state=0;stamp=0;world=None;rows=[]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def end(err=''):
 (out/'stagger-poses.json').write_text(json.dumps(dict(rows=rows,error=err),ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev);u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global state,stamp,world
 try:
  if time.monotonic()-began>100:end('timeout');return
  if state==0:level.editor_request_begin_play();state=1;return
  if state==1 and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=ed.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   lib.prepare_skill_test(world);p.mesh.set_hidden_in_game(True,True);start=p.get_actor_location()
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   for i,e in enumerate(enemies[:5]):
    seq=u.load_asset('/Game/ParagonMinions/Characters/Minions/Down_Minions/Animations/Melee/'+['HitReact_Front','HitReact_Back','HitReact_Left','HitReact_Right','Stun'][i])
    e.set_editor_property('ai_behavior_enabled',False);e.set_actor_location(start+u.Vector(180,(i-2)*210,0),False,True)
    e.mesh.play_animation(seq,False);e.mesh.set_play_rate(0.);e.mesh.set_position(min(.25,seq.sequence_length-.03),False)
    rows.append(dict(letter=chr(65+i),sequence=seq.get_path_name(),length=seq.sequence_length,rootlock=seq.get_editor_property('force_root_lock'),root_motion=seq.get_editor_property('enable_root_motion'),position=e.mesh.get_position(),tick=e.mesh.is_component_tick_enabled(),mode=str(e.mesh.get_animation_mode())))
   stamp=time.monotonic();state=2;return
  if state==2 and time.monotonic()-stamp>2:
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'stagger-poses.png').as_posix()+'" -nosuffix');state=3;stamp=time.monotonic();return
  if state==3 and time.monotonic()-stamp>1:end()
 except Exception:end(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)


