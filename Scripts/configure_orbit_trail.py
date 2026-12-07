import unreal as u,math,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SwordStorm';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def save(o):
 src=root/'Content'/(o.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(o,False),o.get_path_name()
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm');mesh=d.orbit_sword_mesh
pose=u.AnimPoseExtensions.get_reference_pose(u.load_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone').get_editor_property('skeleton'))
a=u.AnimPoseExtensions.get_bone_pose(pose,'sword_bottom',u.AnimPoseSpaces.WORLD).translation
b=u.AnimPoseExtensions.get_bone_pose(pose,'sword_top',u.AnimPoseSpaces.WORLD).translation
v=b-a;n=v.length();axis=[v.x/n,v.y/n,v.z/n]
t=u.AssetExportTask();t.set_editor_properties(dict(object=mesh,filename=str(out/'orbit-trail-source.obj'),automated=True,prompt=False,replace_identical=True,exporter=u.StaticMeshExporterOBJ()));assert u.Exporter.run_asset_export_task(t)
verts=[]
for line in (out/'orbit-trail-source.obj').read_text().splitlines():
 if line.startswith('v '):
  x,z,y=map(float,line.split()[1:4]);verts.append([x,y,z])
proj=[sum(p[i]*axis[i] for i in range(3)) for p in verts];lo,hi=min(proj),max(proj)
blade=[(p,s) for p,s in zip(verts,proj) if s>lo+.45*(hi-lo)]
center=[sum(p[i]-s*axis[i] for p,s in blade)/len(blade) for i in range(3)]
start=[center[i]+axis[i]*(lo+.25*(hi-lo)) for i in range(3)];end=[center[i]+axis[i]*(hi-.01*(hi-lo)) for i in range(3)]
p='/Game/Skills/Greystone/FX/P_OrbitSword_OnlyWind'
fx=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else u.EditorAssetLibrary.duplicate_asset('/Game/ParagonGreystone/FX/Particles/Greystone/Abilities/Primary/FX/P_Greystone_Trail_OnlyWind',p)
assert u.UmbraSkillEditorLibrary.configure_orbit_trail(mesh,fx,u.Vector(*start),u.Vector(*end))
save(mesh);save(fx);d.set_editor_properties(dict(orbit_trail=fx,orbit_trail_cleanup_delay=.3));save(d)
(out/'orbit-trail.json').write_text(json.dumps(dict(root=start,tip=end,lifetime=.15,cleanup_delay=.3,asset=fx.get_path_name()),indent=2),encoding='utf-8')
u.log('ORBIT_TRAIL_CONFIGURED')
