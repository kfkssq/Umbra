"""Incremental focus sword trail configuration; preserves the existing focus look and gameplay tuning."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/BattleFocusTrail';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def save(a):
 src=root/'Content'/(a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(a,False)
def copy(src,name):
 dst='/Game/Skills/Greystone/FX/'+name
 a=u.load_asset(dst) if u.EditorAssetLibrary.does_asset_exist(dst) else u.EditorAssetLibrary.duplicate_asset(src,dst)
 assert a;return a
trail=copy('/Game/Skills/Greystone/FX/NS_OrbitSword_RedTrail','NS_BattleFocus_SwordTrail')
material=copy('/Game/Skills/Greystone/FX/M_OrbitSword_TunableTrail','M_BattleFocus_SwordTrail')
assert u.UmbraSkillEditorLibrary.bind_orbit_tuning(trail,True,material);save(material);save(trail)
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus');assert d
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerCharacter');m=u.get_default_object(bp.generated_class()).get_component_by_class(u.SkeletalMeshComponent)
for bone in ['sword_bottom','sword_top']:assert m.does_socket_exist(bone),bone
pose=u.AnimPoseExtensions.get_reference_pose(m.get_editor_property('skeletal_mesh_asset').get_editor_property('skeleton'))
root_pose=u.AnimPoseExtensions.get_bone_pose(pose,'sword_bottom',u.AnimPoseSpaces.WORLD)
tip_pose=u.AnimPoseExtensions.get_bone_pose(pose,'sword_top',u.AnimPoseSpaces.WORLD)
axis_v=u.MathLibrary.inverse_transform_location(root_pose,tip_pose.translation)
n=axis_v.length();assert n>10
axis=[axis_v.x/n,axis_v.y/n,axis_v.z/n]
mesh=d.focus_sword_mesh;assert mesh
obj=out/'blade.obj';task=u.AssetExportTask();task.set_editor_properties(dict(object=mesh,filename=str(obj),automated=True,prompt=False,replace_identical=True,exporter=u.StaticMeshExporterOBJ()));assert u.Exporter.run_asset_export_task(task)
verts=[]
for line in obj.read_text().splitlines():
 if line.startswith('v '):
  x,z,y=map(float,line.split()[1:4]);verts.append([x,y,z])
projections=[sum(v[i]*axis[i] for i in range(3)) for v in verts];lo,hi=min(projections),max(projections)
blade=[(v,t) for v,t in zip(verts,projections) if t>lo+.45*(hi-lo)]
center=[sum(v[i]-t*axis[i] for v,t in blade)/len(blade) for i in range(3)]
start=[center[i]+axis[i]*(lo+.25*(hi-lo)) for i in range(3)]
end=[center[i]+axis[i]*(hi-.01*(hi-lo)) for i in range(3)]
d.set_editor_properties(dict(focus_trail_niagara=trail,focus_trail_material=material,focus_trail_root=u.Vector(*start),focus_trail_tip=u.Vector(*end),focus_trail_lifetime=.08,focus_trail_color=u.LinearColor(1,.015,.005,1)));save(d)
(out/'configuration.json').write_text(json.dumps(dict(root=start,tip=end,blade_span=(hi-lo)*.74,lifetime=d.focus_trail_lifetime,system=trail.get_path_name()),indent=2),encoding='utf-8')
u.log('BATTLE_FOCUS_TRAIL_CONFIGURED')
