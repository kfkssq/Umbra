"""Read vendor weapon, sockets and demonstration instances without saving them."""
import unreal as u,json,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Axe';out.mkdir(exist_ok=True)
r={'instances':[],'sockets':[],'characters':[]}
def vec(v):return [v.x,v.y,v.z]
def tf(t):
 q=u.MathLibrary.quat_rotator(t.rotation)
 return dict(location=vec(t.translation),scale=vec(t.scale3d),rotation=dict(pitch=q.pitch,yaw=q.yaw,roll=q.roll))
try:
 axe=u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe');assert isinstance(axe,u.StaticMesh)
 c=u.StaticMeshComponent();c.set_static_mesh(axe);lo,hi=c.get_local_bounds();r['bounds']=[vec(lo),vec(hi)];r['materials']=[str(x.material_interface) for x in axe.static_materials]
 mesh=u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll');probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(mesh)
 for n in probe.get_all_socket_names():
  socket=mesh.find_socket(n)
  if socket:r['sockets'].append(dict(name=str(n),bone=str(socket.bone_name),location=vec(socket.relative_location),rotation=str(socket.relative_rotation),scale=vec(socket.relative_scale)))
 level=u.get_editor_subsystem(u.LevelEditorSubsystem)
 for path in ['/Game/Asset/TrollCollection/Cave_Troll/Maps/Cave_Troll','/Game/Asset/TrollCollection/Maps/Troll_Collection']:
  if not level.load_level(path):continue
  for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
   for component in actor.get_components_by_class(u.StaticMeshComponent):
    if component.static_mesh!=axe:continue
    parent=component.get_attach_parent()
    r['instances'].append(dict(map=path,actor=actor.get_actor_label(),class_name=actor.get_class().get_name(),component=component.get_name(),relative=tf(component.get_relative_transform()),world=tf(component.get_world_transform()),socket=str(component.get_attach_socket_name()),parent=parent.get_name() if parent else None,parent_mesh=str(parent.get_skeletal_mesh_asset()) if isinstance(parent,u.SkeletalMeshComponent) else None,materials=[str(component.get_material(i)) for i in range(component.get_num_materials())]))
   for c in actor.get_components_by_class(u.SkeletalMeshComponent):
    if c.get_skeletal_mesh_asset()!=mesh:continue
    r['characters'].append(dict(map=path,actor=actor.get_actor_label(),world=tf(c.get_world_transform()),hand=tf(c.get_socket_transform('hand_r',u.RelativeTransformSpace.RTS_WORLD)),animation=str(c.get_editor_property('animation_data').anim_to_play)))
 r['result']='passed'
except Exception:r.update(result='failed',error=traceback.format_exc())
(out/'vendor.json').write_text(json.dumps(r,indent=2),encoding='utf8')
