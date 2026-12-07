"""Transient Rogue-skin presentation trials. No asset writes."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueParityRepair/Candidates'
out.mkdir(parents=True,exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=stamp=time.monotonic();stage=0;index=0
report={'asset_writes':False,'candidates':[]}
mesh_asset=u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Skins/Rogue/Meshes/Sparrow_Rogue')
clips=['idle','Idle_FrontEnd','FrontEndPose','idle_relaxed','Travel_Mode_Idle_BowDown']
def finish(error=''):
 report.update(result='failed' if error else 'rendered',error=error)
 (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,stamp,index,pc
 try:
  assert time.monotonic()-start<240,'timeout'
  if stage==0:level.editor_request_begin_play();stage=1;return
  if stage==1:
   if not level.is_in_play_in_editor() or time.monotonic()-start<20:return
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
   pc.show_combat_hud();pc.toggle_character_menu();stamp=time.monotonic();stage=2;return
  if time.monotonic()-stamp<3:return
  if stage==2:
   if index>=len(clips):finish();return
   world=editor.get_game_world()
   clip=u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'+clips[index]);assert clip
   rows=[]
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraPresentationActor):
    m=a.portrait_mesh;m.set_skeletal_mesh_asset(mesh_asset);m.set_editor_property('override_materials',[])
    m.set_relative_rotation(u.Rotator(pitch=0,yaw=-90,roll=0),False,True)
    m.play_animation(clip,True)
    cc=a.portrait_capture
    full='FullBody' in a.get_name()
    pos=u.Vector(270,0,92) if full else u.Vector(86,-5,166)
    aim=u.Vector(0,0,92) if full else u.Vector(0,0,161)
    cc.set_relative_location(pos,False,True);cc.set_relative_rotation(u.MathLibrary.find_look_at_rotation(pos,aim),False,True)
    a.key_light.set_intensity(7000);a.fill_light.set_intensity(5000)
    rows.append({'actor':a.get_name(),'clip':clip.get_path_name(),'animation':str(m.animation_data),'anim_instance':str(m.get_anim_instance())})
   report['candidates'].append({'clip':clips[index],'rigs':rows})
   stage=3;stamp=time.monotonic();return
  if stage==3:
   u.SystemLibrary.execute_console_command(editor.get_game_world(),'Shot SHOWUI filename="'+(out/(clips[index]+'.png')).as_posix()+'" -nosuffix')
   stage=4;stamp=time.monotonic();return
  if stage==4:
   index+=1;stage=2;stamp=time.monotonic()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
