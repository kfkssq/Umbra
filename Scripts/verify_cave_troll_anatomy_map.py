import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'TrollGolemImport/GripStudy'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);level.load_level('/Game/Enemies/CaveTroll/Review/L_CaveTrollAnatomyStudy')
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);start=time.monotonic();phase=0;first={}
def finish(r):
 (out/'map-pie.json').write_text(json.dumps(r,indent=2),encoding='utf8');u.unregister_slate_post_tick_callback(cb)
 level.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global phase,start,first
 try:
  if time.monotonic()-start<2:return
  if phase==0:level.editor_request_begin_play();phase=1;start=time.monotonic();return
  world=editor.get_game_world()
  if not world:return
  meshes=[a.skeletal_mesh_component for a in u.GameplayStatics.get_all_actors_of_class(world,u.SkeletalMeshActor)]
  expected=len(json.loads((out/'map.json').read_text())['actors']);assert len(meshes)==expected,len(meshes)
  positions={c.get_owner().get_name():c.get_position() for c in meshes}
  if phase==1:first=positions;phase=2;start=time.monotonic();return
  assert any(abs(positions[k]-first[k])>.01 for k in positions),(first,positions)
  for c in meshes:
   asset=c.get_editor_property('animation_data').anim_to_play
   if asset and asset.get_name() in ['A_Study_AttackSwingSmashDown01','A_Study_KneelCycle']:
    key=c.get_owner().get_name();assert abs(positions[key]-first[key])>.01,(key,'motion did not advance')
  weapons=u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor)
  axes=[a.static_mesh_component for a in weapons if a.static_mesh_component.get_attach_socket_name()=='hand_r']
  assert len(axes)==expected-1,len(axes)
  assert all((c.get_relative_transform().scale3d-u.Vector(1,1,1)).length()<.001 for c in axes)
  finish(dict(result='passed',skeletal_actors=expected,attached_axes=len(axes),animation_advanced=True,scope='PIE playback and attachments; no visual acceptance'))
 except Exception:finish(dict(result='failed',error=traceback.format_exc()))
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
