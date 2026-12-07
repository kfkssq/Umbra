"""Read-only rendered comparison of already imported ascent FX."""
import unreal as u,time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SkyRecovery';out.mkdir(exist_ok=True)
l=u.get_editor_subsystem(u.LevelEditorSubsystem);e=u.get_editor_subsystem(u.UnrealEditorSubsystem);prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
items=[('pillar','/Game/Asset/NiagaeaBigVFXPack/Effects/Niagara/FlamePillar/NS_FlamePillar',u.Vector(.25,.25,.6)),('magic','/Game/Asset/NiagaeaBigVFXPack/Effects/Niagara/BigMagic2/NS_BigMagic2',u.Vector(.25,.25,.6))]
state='start';start=time.monotonic();world=player=fx=None;name='';phase=0;then=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish():
 l.editor_request_end_play();u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev);u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global state,world,player,fx,name,phase,then
 try:
  if time.monotonic()-start>150:finish();return
  if state=='start':l.editor_request_begin_play();state='wait';return
  if state=='wait' and l.is_in_play_in_editor() and time.monotonic()-start>8:
   world=e.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   u.UmbraSkillEditorLibrary.prepare_skill_test(world);state='next'
  if state=='next':
   if not items:finish();return
   name,path,scale=items.pop(0);p=player.get_actor_location()+u.Vector(150,0,-90)
   fx=u.NiagaraFunctionLibrary.spawn_system_at_location(world,u.load_asset(path),p,u.Rotator(),scale,False,True)
   assert fx,'spawn failed';then=u.GameplayStatics.get_time_seconds(world);phase=0;state='fx';return
  if state=='fx':
   t=u.GameplayStatics.get_time_seconds(world)-then
   if t>.45 and phase==0:u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'-early.png')).as_posix()+'" -nosuffix');phase=1
   if t>1.0 and phase==1:u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'-late.png')).as_posix()+'" -nosuffix');phase=2
   if t>1.7:fx.destroy_component(fx);state='next'
 except Exception as ex:u.log_error('SKY_PREVIEW '+repr(ex));finish()
cb=u.register_slate_post_tick_callback(tick)
