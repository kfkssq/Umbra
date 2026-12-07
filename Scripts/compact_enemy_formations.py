"""Move only the 36 existing formation actors near PlayerStart; verify in PIE."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CompactEnemyFormations';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
all_actors=actors.get_all_level_actors();starts=[a for a in all_actors if isinstance(a,u.PlayerStart)];assert len(starts)==1
start=starts[0];base=start.get_actor_location();forward=start.get_actor_forward_vector();right=start.get_actor_right_vector()
keys=['KnightNormal','KnightElite','SkeletonNormal','SkeletonElite']
formation=[a for a in all_actors if a.get_actor_label().startswith('Formation_')];assert len(formation)==36
def pose(a):
 t=a.get_actor_transform();return [t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w,t.scale3d.x,t.scale3d.y,t.scale3d.z]
others={a.get_path_name():pose(a) for a in all_actors if a not in formation}
report={'map':'/Game/Maps/L_Prototype','start':str(base),'forward':str(forward),'spacing':160,'centers':[],'before':[],'after':[]}
for i,key in enumerate(keys):
 center=base+forward*1250+right*((i-1.5)*550);report['centers'].append({'type':key,'position':str(center)})
 for row in range(3):
  for col in range(3):
   label='Formation_'+key+'_R'+str(row+1)+'C'+str(col+1);found=[a for a in formation if a.get_actor_label()==label];assert len(found)==1,label
   a=found[0];report['before'].append({'label':label,'location':str(a.get_actor_location()),'ai':a.get_editor_property('ai_behavior_enabled')})
   loc=center+forward*((row-1)*160)+right*((col-1)*160);loc.z=a.get_actor_location().z
   a.set_actor_location(loc,False,True)
   assert not a.get_editor_property('ai_behavior_enabled'),label+' AI changed'
   report['after'].append({'label':label,'location':str(a.get_actor_location())})
assert others=={a.get_path_name():pose(a) for a in all_actors if a not in formation},'unrelated transforms changed'
assert level.save_current_level()
assert level.load_level('/Game/Maps/L_Prototype')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True);began=time.monotonic();stage='start';homes={}
def finish(error=''):
 global exit_start,exit_cb
 report.update(result='failed' if error else 'passed',error=error)
 (out/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb);exit_start=time.monotonic();exit_cb=u.register_slate_post_tick_callback(close)
def close(dt):
 if level.is_in_play_in_editor() or time.monotonic()-exit_start<2:return
 u.unregister_slate_post_tick_callback(exit_cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,stamp,homes
 try:
  assert time.monotonic()-began<80,'PIE timeout'
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<8:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   group=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if a.get_actor_label().startswith('Formation_')]
   assert len(group)==36 and all(not a.get_editor_property('ai_behavior_enabled') for a in group)
   for i,key in enumerate(keys):
    g=[a for a in group if a.get_actor_label().startswith('Formation_'+key+'_')];assert len(g)==9
    for a in g:
     loc=a.get_actor_location();relative=loc-base
     assert 1080<relative.dot(forward)<1420
     assert abs(relative.dot(right)-(i-1.5)*550)<170
     homes[a.get_actor_label()]=loc
   report['pie_count']=len(group);report['player_location']=str(p.get_actor_location());stamp=time.monotonic();stage='observe';return
  if stage=='observe' and time.monotonic()-stamp>3:
   world=editor.get_game_world();group=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if a.get_actor_label().startswith('Formation_')]
   assert all((a.get_actor_location()-homes[a.get_actor_label()]).length()<3 for a in group),'formation moved with AI off'
   report['passive_verified']=True;finish()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
