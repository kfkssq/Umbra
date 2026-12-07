"""Existing pack wind candidates only. One comparison capture; no asset/map changes."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill5WindCandidates';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
paths=['/Game/Asset/__AoeVFX/NS/NS_RangeDecal_Wind','/Game/Asset/NiagaeaBigVFXPack/Effects/Niagara/Tornado/NS_Tornado_under','/Game/Asset/NiagaeaBigVFXPack/Effects/Niagara/Explosion/NS_Explosion_Wind']
systems=[u.load_asset(p) for p in paths];assert all(isinstance(s,u.NiagaraSystem) for s in systems)
campos=u.Vector(0,-2600,2100);cam=actors.spawn_actor_from_class(u.CameraActor,campos,u.MathLibrary.find_look_at_rotation(campos,u.Vector(0,0,0)));cam.set_actor_label('WindReviewCamera');cam.get_component_by_class(u.CameraComponent).set_field_of_view(50.)
bp=u.load_asset('/Game/Enemies/DarkKnight/BP_KnightNormal')
for i in range(3):
 e=actors.spawn_actor_from_class(bp.generated_class(),u.Vector((1-i)*950,0,100));e.set_actor_label('WindReview_'+str(i));e.set_editor_property('ai_behavior_enabled',False)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
began=time.monotonic();stage='start';effects=[];captured=False

def finish(err=''):
 (out/'result.json').write_text(json.dumps({'error':err,'paths':paths,'single_capture':captured,'saved_assets':False},indent=2))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 settings.set_editor_property('bThrottleCPUWhenNotForeground',old);u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)
def tick(dt):
 global stage,world,pc,cam,stamp,captured,last_restart
 try:
  if time.monotonic()-began>300:finish();return
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
   if not pc:return
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor):
    if not a.get_actor_label().startswith('WindReview_'):
     for mesh in a.get_components_by_class(u.SkeletalMeshComponent):mesh.set_visibility(False,True)
    elif isinstance(a,u.UmbraEnemyCharacter):
     a.set_editor_property('ai_behavior_enabled',False)
     for w in a.get_components_by_class(u.WidgetComponent):w.set_visibility(False)
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='WindReviewCamera')
   u.WidgetLayoutLibrary.remove_all_widgets(world);u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
   for i,s in enumerate(systems):
    scale=.25 if i==1 else 1.
    effect=u.NiagaraFunctionLibrary.spawn_system_at_location(world,s,u.Vector((1-i)*950,0,5),u.Rotator(),u.Vector(scale,scale,scale),False,True)
    assert effect;effects.append(effect)
   stamp=time.monotonic();last_restart=stamp;stage='live'
  if stage=='live':
   if not level.is_in_play_in_editor():finish();return
   pc.set_view_target_with_blend(cam,0)
   if time.monotonic()-stamp>.3 and not captured:
    u.SystemLibrary.execute_console_command(world,'HighResShot 1920x1080 filename="'+(out/'comparison.png').as_posix()+'"');captured=True
    (out/'ready.json').write_text(json.dumps({'ready':True,'paths':paths}))
   if time.monotonic()-last_restart>5:
    for e in effects:e.activate(True)
    last_restart=time.monotonic()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
