"""Rendered PIE validation of turn direction, interpolation, pose blending and interruption."""
import unreal as u, math, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ServicePresentation'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
s={'stage':'start','checks':[],'cases':[]}; began=stamp=time.monotonic(); index=0
cases=[(0,90,'Turn_Right_90'),(0,-90,'Turn_Left_90'),(0,179,'Turn_Right_180'),(179,-179,None)]
world=pc=player=npc=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,msg):
 assert v,msg
 s['checks'].append(msg)
def stage(v):
 global stamp
 s['stage']=v;stamp=time.monotonic()
def delta(a,b):return (b-a+180)%360-180
def finish(error=''):
 s.update(result='failed' if error else 'passed',error=error)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 (out/'turn-pie.json').write_text(json.dumps(s,indent=2),encoding='utf-8')
 u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False)
 u.SystemLibrary.quit_editor()
def tick(dt):
 global world,pc,player,npc,index
 try:
  assert time.monotonic()-began<120,'timeout '+s['stage']
  t=time.monotonic()-stamp
  if s['stage']=='start':level.editor_request_begin_play();stage('wait');return
  if s['stage']=='wait' and t>7:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   pc=u.GameplayStatics.get_player_controller(world,0)
   npc=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(x) for x in a.tags])
   stage('case');return
  if s['stage']=='case':
   start,target,clip=cases[index]
   npc.set_actor_rotation(u.Rotator(pitch=0,yaw=start,roll=0),True)
   a=math.radians(target+90)
   player.set_actor_location(npc.get_actor_location()+u.Vector(math.cos(a)*175,math.sin(a)*175,90),False,True)
   s['cases'].append(dict(start=start,target=target,expected_clip=clip,samples=[]))
   pc.begin_service_interaction(npc)
   check(pc.get_service_screen() is not None,'dialogue opened case '+str(index))
   check(abs(delta(start,npc.get_actor_rotation().yaw))<.1,'no snap on open '+str(index))
   stage('turn');return
  if s['stage']=='turn':
   start,target,clip=cases[index]
   yaw=npc.get_actor_rotation().yaw
   s['cases'][-1]['samples'].append([round(t,3),yaw])
   if .25<t<.7 and clip and not s['cases'][-1].get('mid'):
    moved=abs(delta(start,yaw));total=abs(delta(start,target))
    check(.1<moved<total-.1,'intermediate yaw without teleport '+str(index))
    s['cases'][-1]['mid']=True
    if index==0:u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'turn-mid.png').as_posix()+'" -nosuffix')
   if t<1.7:return
   check(abs(delta(yaw,target))<1,'settles facing player '+str(index))
   check(not npc.is_actor_tick_enabled(),'turn tick stops '+str(index))
   if clip:check(s['cases'][-1].get('mid',False),'intermediate sample captured '+str(index))
   pc.close_service_screen()
   check(abs(delta(yaw,npc.get_actor_rotation().yaw))<.1,'no snap on close '+str(index))
   stage('return');return
  if s['stage']=='return' and t>1.7:
   check(abs(delta(npc.get_actor_rotation().yaw,cases[index][0]))<1,'returns to original yaw '+str(index))
   index+=1
   if index<len(cases):stage('case');return
   # Interrupt a large turn and reopen while it is returning.
   npc.set_actor_rotation(u.Rotator(pitch=0,yaw=0,roll=0),True)
   player.set_actor_location(npc.get_actor_location()+u.Vector(-175,0,90),False,True)
   pc.begin_service_interaction(npc);stage('interrupt');return
  if s['stage']=='interrupt' and t>.25:
   before=npc.get_actor_rotation().yaw;pc.close_service_screen()
   check(abs(delta(before,npc.get_actor_rotation().yaw))<.1,'close mid-step does not snap')
   stage('reopen');return
  if s['stage']=='reopen' and t>.9:
   before=npc.get_actor_rotation().yaw;pc.begin_service_interaction(npc)
   check(abs(delta(before,npc.get_actor_rotation().yaw))<.1,'reopen during return does not snap')
   stage('settle');return
  if s['stage']=='settle' and t>3:
   check(abs(delta(npc.get_actor_rotation().yaw,90))<1,'reopen settles toward player')
   pc.close_service_screen();stage('final');return
  if s['stage']=='final' and t>1.7:
   check(abs(delta(npc.get_actor_rotation().yaw,0))<1,'interrupted session preserves original yaw')
   check(not npc.conversation_indicator.is_visible(),'final close clears icon')
   finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
