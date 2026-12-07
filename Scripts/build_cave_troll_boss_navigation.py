"""Rebuild the existing prototype navigation and save only after a complete boss-area path exists."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport/Boss'
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert L.load_level('/Game/Maps/L_Prototype');world=E.get_editor_world()
started=time.monotonic();state=0;busy=False;done=False;report={}
def finish(error=''):
 global done
 done=True;report.update(result='failed' if error else 'passed',error=error)
 (out/'navigation-build.json').write_text(json.dumps(report,indent=2))
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False)
 if not error and globals().get('chain_smoke',False):
  import runpy
  runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/smoke_cave_troll_boss.py'))
 else:u.SystemLibrary.quit_editor()
def tick(dt):
 global busy,state
 if busy or done:return
 busy=True
 try:
  assert time.monotonic()-started<90,'navigation rebuild timeout'
  if state==0:
   if time.monotonic()-started<2:return
   report['previous_navigation']=[]
   for nav in u.GameplayStatics.get_all_actors_of_class(world,u.RecastNavMesh):
    report['previous_navigation'].append(dict(runtime=str(nav.get_editor_property('runtime_generation')),force_rebuild=nav.get_editor_property('force_rebuild_on_load')))
    nav.set_editor_property('runtime_generation',u.RuntimeGenerationType.STATIC)
    nav.set_editor_property('force_rebuild_on_load',False)
   assert u.UmbraEnemyRecoveryEditorLibrary.rebuild_boss_test_navigation(world)
   state=1;return
  if u.NavigationSystemV1.is_navigation_being_built(world):return
  if time.monotonic()-started<5:return
  path=u.NavigationSystemV1.find_path_to_location_synchronously(world,u.Vector(0,750,0),u.Vector(-1000,750,0))
  report['path']=[str(p) for p in path.path_points] if path else []
  assert path and path.is_valid() and not path.is_partial() and len(path.path_points)>1,'no complete boss pursuit path after build'
  assert L.save_current_level();finish()
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
