"""Real-RHI studio acceptance: skeleton, animation, RT ownership and 20 menu cycles."""
import unreal as u,json,time,traceback,zlib,struct
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueStudioRepair';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
quick='-StudioCaptureOnly' in u.SystemLibrary.get_command_line()
start=stamp=time.monotonic();busy=False;stage=0;cycle=0;checks=[];first={}
def check(ok,label):
 assert ok,label
 checks.append(label)
def rigs():
 return [a for a in u.GameplayStatics.get_all_actors_of_class(editor.get_game_world(),u.Actor) if a.get_class().get_name().startswith('BP_Rogue') and 'Studio' in a.get_class().get_name()]
def shot(name):u.SystemLibrary.execute_console_command(editor.get_game_world(),'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
 (out/('capture-validation.json' if quick else 'validation.json')).write_text(json.dumps({'result':'failed' if error else 'passed','checks':checks,'error':error,'menu_cycles':cycle},indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,stamp,pc,first,cycle,static_target,static_capture,busy
 if busy:return
 busy=True
 try:
  assert time.monotonic()-start<240,'timeout'
  if stage==0:level.editor_request_begin_play();stage=1;return
  if stage==1:
   if not level.is_in_play_in_editor() or time.monotonic()-start<20:return
   pc=u.GameplayStatics.get_player_controller(editor.get_game_world(),0);pc.show_combat_hud();stage=2;stamp=time.monotonic();return
  if time.monotonic()-stamp<(.5 if stage in (6,7) else 3):return
  if stage==2:
   check(len(rigs())==1,'HUD owns one studio')
   legacy=u.load_class(None,'/Game/UI/HeroPortrait/BP_HerorPortraitCapture.BP_HerorPortraitCapture_C')
   check(len(u.GameplayStatics.get_all_actors_of_class(editor.get_game_world(),legacy))==0,'no legacy Greystone capture')
   shot('01-hud');pc.toggle_character_menu();stage=3
  elif stage==3:
   check(len(rigs())==2,'HUD and equipment studios independent')
   targets=[]
   for a in rigs():
    m=a.get_component_by_class(u.SkeletalMeshComponent);c=a.get_component_by_class(u.SceneCaptureComponent2D)
    check(m.get_skeletal_mesh_asset().get_name()=='Sparrow_Rogue','hooded skin '+a.get_name())
    check(m.animation_data.anim_to_play.get_name()=='Travel_Mode_Idle_BowDown','display idle '+a.get_name())
    first[a.get_name()]=str(m.get_socket_transform('head',u.RelativeTransformSpace.RTS_COMPONENT))
    targets.append(c.texture_target)
   check(targets[0]!=targets[1],'distinct render targets');shot('02-equipment');stage=4
  elif stage==4:
   for a in rigs():check(first[a.get_name()]!=str(a.get_component_by_class(u.SkeletalMeshComponent).get_socket_transform('head',u.RelativeTransformSpace.RTS_COMPONENT)),'animated '+a.get_name())
   shot('03-equipment-later');pc.toggle_character_menu();stage=6
  elif stage==6:
   check(len(rigs())==1,'released equipment '+str(cycle));pc.toggle_character_menu();stage=7
  elif stage==7:
   check(len(rigs())==2,'recreated equipment '+str(cycle));cycle+=1
   if cycle<(1 if quick else 20):pc.toggle_character_menu();stage=6
   else:
    shot('04-after-'+str(cycle)+'-cycles');pc.toggle_character_menu()
    actor=rigs()[0];static_capture=actor.get_component_by_class(u.SceneCaptureComponent2D)
    static_target=static_capture.texture_target;stage=8
  elif stage==8:
   source=Path(u.Paths.project_dir()).resolve()/'SourceArt/Rogue'
   pixels=u.RenderingLibrary.read_render_target(editor.get_game_world(),static_target,False)
   if isinstance(pixels,tuple):pixels=next(v for v in pixels if not isinstance(v,bool))
   assert len(pixels)==512*512,len(pixels)
   rgb=bytes(v for p in pixels for v in (p.r,p.g,p.b))
   assert max(rgb)>32 and sum(v>16 for v in rgb)>len(rgb)*.01,'Capture is blank/dark; refuse to import'
   def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
   rows=b''.join(b'\x00'+rgb[y*512*3:(y+1)*512*3] for y in range(512))
   png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',512,512,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b'')
   (source/'RogueStudioPortrait.png').write_bytes(png)
   (out/'static-capture.json').write_text(json.dumps({'result':'exported','studio':'/Game/Characters/Rogue/UI/BP_RoguePortraitStudio','image':str(source/'RogueStudioPortrait.png')},indent=2),encoding='utf8')
   finish();return
  stamp=time.monotonic()
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
