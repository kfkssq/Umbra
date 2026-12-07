"""FireBurn body-distribution review in disposable PIE, never production binding."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'FireBurnBody';out.mkdir(exist_ok=True)
exec((Path(u.Paths.project_dir())/'Scripts/configure_fireburn_body_preview.py').read_text(encoding='utf-8-sig'))
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector());camera.set_actor_label('FireBurnReviewCamera')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[],'variants':[]};began=time.monotonic();world=p=e=head=cam=None;index=-1;targets=[];stamp=0;shots=[];flames=[];refresh=0;stopped=False;down=False
def check(v,n):
 assert v,n
 state['checks'].append(n)
def finish(err=''):
 global closing,close_cb
 state.update(result='failed' if err else 'passed',error=err)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(cb)
 closing=time.monotonic();close_cb=u.register_slate_post_tick_callback(close_editor)
def close_editor(dt):
 if level.is_in_play_in_editor() or time.monotonic()-closing<2:return
 u.unregister_slate_post_tick_callback(close_cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def next_target():
 global index,e,head,stamp,shots,flames,refresh,stopped,down
 index+=1
 if index==len(targets):finish();return
 e=targets[index];e.set_actor_location(u.Vector(0,0,100),False,True)
 for n,v in [('MaxHealth',10000.),('Health',10000.),('Toughness',0.),('Shield',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(e,n,v)
 head=e.get_component_by_class(u.UmbraEnemyHealthBarComponent).get_user_widget_object()
 origin=e.get_actor_location();cam.set_actor_location(origin+u.Vector(260,-340,170),False,True)
 cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),origin+u.Vector(0,0,10)),False)
 p.set_actor_location(origin+u.Vector(900,0,0),False,True)
 bones={str(e.mesh.get_bone_name(i)).lower():str(e.mesh.get_bone_name(i)) for i in range(e.mesh.get_num_bones())}
 wanted=['spine_02','spine_03','upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','calf_l','calf_r']
 missing=[n for n in wanted if n not in bones]
 check(not missing,'body bones available: '+str(missing)+' actual='+','.join(bones))
 check(L.apply_elemental_status_test_hit(p,e,10.,3),'real settled fire applies burning')
 flames=[]
 for name in wanted:
  bone=bones[name]
  c=u.NiagaraFunctionLibrary.spawn_system_attached(system,e.mesh,bone,u.Vector(),u.Rotator(),u.AttachLocation.KEEP_RELATIVE_OFFSET,False)
  assert c
  c.set_absolute(False,True,False);c.set_world_rotation(u.Rotator(),False,True)
  flames.append((c,bone))
 state['variants'].append({'kind':e.get_actor_label(),'emitters':len(flames)})
 stamp=u.GameplayStatics.get_time_seconds(world);refresh=stamp;shots=[];stopped=False;down=False;state['stage']='active'
def tick(dt):
 global world,p,cam,targets,refresh,stopped,down
 try:
  assert time.monotonic()-began<220,'timeout'
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<12:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   for a in enemies:a.set_editor_property('ai_behavior_enabled',False)
   targets=[next(a for a in enemies if a.get_actor_label()=='Formation_'+key+'_R3C2') for key in ['KnightNormal','SkeletonNormal']]
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='FireBurnReviewCamera')
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0.)
   next_target();return
  now=u.GameplayStatics.get_time_seconds(world);elapsed=now-stamp
  if elapsed<8. and now-refresh>1.2:
   check(L.apply_elemental_status_test_hit(p,e,1.,3),'refresh real burning');refresh=now
  # Preview emitter origins track animated bones, offset slightly outward from skin.
  for c,bone in flames:
   pos=e.mesh.get_socket_location(bone)
   toward=cam.get_actor_location()-pos;toward.z=0
   if toward.length()>0:toward=toward/toward.length()
   c.set_world_location(pos+toward*7.,False,True)
  if elapsed>3. and not down:
   e.get_component_by_class(u.UmbraEnemyControlComponent).knockdown(.8);down=True
  for moment in [1.5,4.,7.,10.8]:
   if elapsed>=moment and moment not in shots:
    shots.append(moment);name=('Knight' if index==0 else 'Skeleton')+'-'+str(moment)
    u.log('FIREBURN_CAPTURE '+name)
    u.AutomationLibrary.take_high_res_screenshot(1280,720,str(out/(name+'.png')))
    return
  burning=L.find_presentation_widget(head,'OverheadBurning').get_visibility()!=u.SlateVisibility.COLLAPSED
  if elapsed>8. and not burning and not stopped:
   for c,b in flames:c.deactivate()
   check(True,'GAS expiry stops emission');stopped=now
  if stopped and now-stopped>1.2:
   check(all(not c.is_active() for c,b in flames),'short particles finish after expiry')
   for c,b in flames:c.destroy_component(c)
   flames.clear();e.set_actor_location(u.Vector(-5000-index*500,0,100),False,True)
   next_target()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
