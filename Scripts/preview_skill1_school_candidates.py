"""Render complete vendor systems in PIE. No assets/maps are saved."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill1Schools';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
candidates=[('FireGround','/Game/Asset/Barbar/Particles/Projectiles/PS_Projectile_Ground',u.Rotator(roll=90),.54),
 ('IceCrystal','/Game/Asset/ProjectileHitVFX/NS/NS_IceCrystal',u.Rotator(),1.),
 ('Iceicle3D','/Game/Asset/ProjectileHitVFX/NS/NS_Iceicle3D',u.Rotator(),1.),
 ('PoisonSkullFish','/Game/Asset/ProjectileHitVFX/NS/NS_PoisonSkullFish',u.Rotator(),1.),
 ('VenomDart','/Game/Asset/ProjectileHitVFX/NS/NS_VenomDart',u.Rotator(),1.)]
candidates += [('Ezreal%02d'%i,'/Game/Asset/StylizedSlashesVol1/Particles/NiagaraSystems/NS_EzrealSlash%02d'%i,u.Rotator(yaw=90),.54) for i in range(1,9)]
systems=[(n,u.load_asset(p),r,s) for n,p,r,s in candidates]
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector());camname=camera.get_name()
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'index':-1,'ready':False,'shots':[]};start=time.monotonic();world=effect=None
u.EditorPythonScripting.set_keep_python_script_alive(True);level.editor_request_begin_play()
def finish(error=''):
 state['error']=error
 (out/'candidate-preview.json').write_text(json.dumps(state,indent=2))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,effect
 try:
  assert time.monotonic()-start<240,'timeout'
  if not state['ready']:
   if time.monotonic()-start<10 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);lib.prepare_skill_test(world)
   origin=player.get_actor_location()+u.Vector(350,0,0);state['origin']=origin
   camera=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camname)
   loc=origin+u.Vector(550,-600,650);camera.set_actor_location(loc,False,False);camera.set_actor_rotation(u.MathLibrary.find_look_at_rotation(loc,origin),False)
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(camera,0)
   state.update(ready=True,stamp=-10)
  now=u.GameplayStatics.get_time_seconds(world);age=now-state['stamp']
  if age>2:
   if effect:effect.destroy_component(effect)
   state['index']+=1
   if state['index']>=len(systems):state.pop('origin');finish();return
   n,s,r,scale=systems[state['index']];assert s,n
   effect=u.NiagaraFunctionLibrary.spawn_system_at_location(world,s,state['origin'],r,u.Vector(scale,scale,scale),False,True)
   state.update(stamp=now,early=False,late=False)
  else:
   for flag,at in [('early',.18),('late',.55)]:
    if age>=at and not state[flag]:
     name=systems[state['index']][0]+'-'+flag
     u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix');state[flag]=True;state['shots'].append(name)
 except Exception:
  state.pop('origin',None);finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
