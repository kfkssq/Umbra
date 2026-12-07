"""Regression: CharacterMenu -> forge -> CharacterMenu must release the shared authored RT."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeIdleFix';out.mkdir(exist_ok=True)
fixed=globals().get('expect_fixed',True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};pc=world=char_eq=forge_eq=view=mesh=None

def check(v,label):
 assert v,label
 state['checks'].append(label)
def step(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def find(n):return u.UmbraSkillEditorLibrary.find_presentation_widget(view,n)
def sample(eq):
 p=eq.get_preview_component();check(p and p.is_preview_active(),'Active preview')
 m=p.get_owner().get_component_by_class(u.SkeletalMeshComponent)
 return m,{'position':m.get_position(),'animation':m.get_editor_property('animation_data').get_editor_property('anim_to_play').get_path_name(),'head':str(m.get_socket_transform('head',u.RelativeTransformSpace.RTS_COMPONENT))}
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/('fixed.json' if fixed else 'before.json')).write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global pc,world,char_eq,forge_eq,view,mesh
 try:
  assert time.monotonic()-start<110,state['stage']
  s=state['stage'];t=time.monotonic()-stamp
  if s=='start':level.editor_request_begin_play();step('character');return
  if s=='character' and level.is_in_play_in_editor() and time.monotonic()-start>15:
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
   pc.toggle_character_menu();step('character_sample');return
  if s=='character_sample' and t>2:
   char_eq=next(w for w in u.ObjectIterator(u.UmbraEquipmentMenu) if w.get_owning_player()==pc and w.is_page_active())
   mesh,state['character_before']=sample(char_eq);step('character_close');return
  if s=='character_close' and t>.8:
   _,state['character_after']=sample(char_eq)
   check(state['character_before']['position']!=state['character_after']['position'],'Character idle advances')
   pc.toggle_character_menu();state['closed_character_retains_preview']=bool(char_eq.get_preview_component())
   if fixed:check(not char_eq.get_preview_component(),'Closed character page releases preview rig')
   pawn=u.GameplayStatics.get_player_pawn(world,0)
   anvil=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags])
   pawn.set_actor_location(anvil.get_actor_location()+u.Vector(-120,0,96),False,False);pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
   pc.begin_service_interaction(anvil);view=pc.get_service_screen();u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages')
   if hasattr(pc,'set_mouse_location'):pc.set_mouse_location(0,0)
   step('forge');return
  if s=='forge' and t>2:
   forge_eq=find('ForgeEquipment');p=forge_eq.get_preview_component();state['forge_active']=bool(p and p.is_preview_active())
   if not fixed:pc.close_service_screen();finish();return
   mesh,state['forge_before']=sample(forge_eq)
   check(state['forge_before']['animation']==state['character_before']['animation'],'Forge uses exact CharacterMenu idle animation')
   find('AttributesButton').on_clicked.broadcast();step('forge_animated');return
  if s=='forge_animated' and t>.8:
   _,state['forge_after']=sample(forge_eq)
   check(state['forge_before']['position']!=state['forge_after']['position'],'Forge idle advances after CharacterMenu closes')
   check(state['forge_before']['head']!=state['forge_after']['head'],'Forge head bone pose changes')
   frame=find('SecondaryAttributesFrame')
   check(frame.brush.draw_as==u.SlateBrushDrawType.BOX and frame.color_and_opacity.a==1,'Details frame is visible')
   background=find('SecondaryAttributesBackground')
   check(background and background.brush.tint_color.specified_color.a==1,'Details has independent opaque fill behind its frame')
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'attributes-idle-fixed.png').as_posix()+'" -nosuffix')
   step('return');return
  if s=='return' and t>2:
   pc.close_service_screen();check(not forge_eq.get_preview_component(),'Closed forge releases preview rig')
   pc.toggle_character_menu();step('reopened');return
  if s=='reopened' and t>2:
   mesh,state['reopened_before']=sample(char_eq);step('reopened_motion');return
  if s=='reopened_motion' and t>.8:
   _,state['reopened_after']=sample(char_eq)
   check(state['reopened_before']['position']!=state['reopened_after']['position'],'Reopened CharacterMenu idle advances')
   pc.toggle_character_menu();finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
