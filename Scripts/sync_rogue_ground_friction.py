"""Copy only GroundFriction from the saved Greystone character defaults."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueGroundFriction_20261207'
out.mkdir(exist_ok=True)
bp=u.load_asset('/Game/Characters/Rogue/BP_Sparrow')
rogue=u.get_default_object(bp.generated_class())
greystone=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerCharacter').generated_class())
keys=['ground_friction','max_acceleration','braking_deceleration_walking','use_separate_braking_friction','braking_friction','braking_friction_factor','max_walk_speed']
def values(c):return {k:c.character_movement.get_editor_property(k) for k in keys}
target=greystone.character_movement.get_editor_property('ground_friction')
verify='-VerifyFriction' in u.SystemLibrary.get_command_line()
if not verify:
 before=values(rogue)
 rogue.character_movement.set_editor_property('ground_friction',target)
 u.BlueprintEditorLibrary.compile_blueprint(bp)
 after=values(u.get_default_object(bp.generated_class()))
 assert after['ground_friction']==target
 assert all(before[k]==after[k] for k in keys if k!='ground_friction')
 assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
 (out/'application.json').write_text(json.dumps({'before':before,'after':after,'greystone':values(greystone)},indent=2),encoding='utf8')
else:
 assert rogue.character_movement.ground_friction==target
 level=u.get_editor_subsystem(u.LevelEditorSubsystem)
 editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
 previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
 assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
 state='start';began=time.monotonic();stamp=began
 def tick(dt):
  global state,stamp
  try:
   if state=='shutdown':
    if time.monotonic()-stamp<3:return
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
   assert time.monotonic()-began<90,'PIE timeout'
   if state=='start':level.editor_request_begin_play();state='wait';stamp=time.monotonic();return
   if time.monotonic()-stamp<8 or not level.is_in_play_in_editor():return
   pawn=u.GameplayStatics.get_player_character(editor.get_game_world(),0);assert pawn
   assert pawn.get_class()==bp.generated_class()
   assert pawn.character_movement.ground_friction==target
   result={'result':'passed','saved_default':rogue.character_movement.ground_friction,'PIE':pawn.character_movement.ground_friction,'greystone':target}
  except Exception:result={'result':'failed','error':traceback.format_exc()}
  (out/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf8')
  if level.is_in_play_in_editor():level.editor_request_end_play()
  state='shutdown';stamp=time.monotonic()
 u.EditorPythonScripting.set_keep_python_script_alive(True)
 handle=u.register_slate_post_tick_callback(tick)
