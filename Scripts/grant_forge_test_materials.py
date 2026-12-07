"""Top up current PIE player's forge supplies; start PIE if needed and leave it running."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ForgeUpgrade';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
started=time.monotonic();requested=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(report):
 (out/'player-materials.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 u.unregister_slate_post_tick_callback(handle)
 if report.get("result") != "passed":u.EditorPythonScripting.set_keep_python_script_alive(False)
 # ExecutePythonScript exits the editor when its keep-alive flag is cleared; retain it for manual testing.
def tick(dt):
 global requested
 try:
  assert time.monotonic()-started<120,'Timed out waiting for playable character'
  if not level.is_in_play_in_editor():
   if not requested:level.editor_request_begin_play();requested=True
   return
  world=editor.get_game_world()
  pc=u.GameplayStatics.get_player_controller(world,0)
  if not pc or not pc.player_state or not pc.get_controlled_pawn():return
  bag=pc.player_state.get_inventory_component()
  if not bag.get_snapshot().ready:return
  rows=[]
  targets=[(f'/Game/Items/NativeAccessoriesV1/Items/DA_Item_EquipParamGoods_{row}',120) for row in range(10100,10108)]
  targets += [('/Game/Items/NativeAccessoriesV1/Items/DA_Item_EquipParamGoods_10140',10),('/Game/Items/Currency/DA_Gold',1000000)]
  for path,target in targets:
   definition=u.load_asset(path);assert definition,path
   owned=sum(e.instance.quantity for e in bag.get_snapshot().items if e.definition==definition)
   if owned<target:
    identity=u.UmbraForgeUpgradeEditorLibrary.grant_fixture(bag,definition,target-owned,0)
    assert identity.to_string()!=u.Guid().to_string(),'Grant failed: '+path
   actual=sum(e.instance.quantity for e in bag.get_snapshot().items if e.definition==definition)
   assert actual>=target,path
   rows.append({'name':str(definition.display_name),'definition':path,'added':max(0,target-owned),'total':actual})
  finish({'result':'passed','player':pc.player_state.get_player_name(),'materials':rows,'note':'PIE retained; no map or production assets changed'})
 except Exception:finish({'result':'failed','error':traceback.format_exc()})
handle=u.register_slate_post_tick_callback(tick)
