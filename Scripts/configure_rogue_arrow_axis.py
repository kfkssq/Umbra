"""UE-only axis correction from exported, inspected source geometry. No supplier edits."""
import unreal as u,json,hashlib,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/NightRun_2026-11-30/A_Dungeon/ArrowAxis';out.mkdir(exist_ok=True)
report={'geometry_evidence':'A_Dungeon/arrow_geometry.png','source_tip_axis':'negative Z','changes':[]}
for name in ['RapidFire','PenetratingShot','ArrowRain']:
    path='/Game/Skills/Rogue/DA_'+name;asset=u.load_asset(path);assert asset
    disk=root/'Content/Skills/Rogue'/('DA_'+name+'.uasset');backup=out/(name+'.before.uasset')
    if not backup.exists():shutil.copy2(disk,backup)
    report['changes'].append({'asset':path,'before_sha256':hashlib.sha256(backup.read_bytes()).hexdigest(),'before_rotation':str(asset.arrow_mesh_rotation),'before_scale':str(asset.projectile_mesh_scale)})
    # UE UpVector at Pitch+90 is -X: the mesh's -Z arrowhead now points +X.
    asset.set_editor_property('arrow_mesh_rotation',u.Rotator(pitch=90,yaw=0,roll=0))
    asset.set_editor_property('projectile_mesh_scale',u.Vector(.55,.55,.55))
    assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
    report['changes'][-1]['after_sha256']=hashlib.sha256(disk.read_bytes()).hexdigest()
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
