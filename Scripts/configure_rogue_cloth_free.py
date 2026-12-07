"""Second cloth trial: less pull towards the animated cape, more simulation freedom and substeps."""
import unreal as u,json,traceback
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueMotionRepair_2026-12-03';E=u.EditorAssetLibrary;r={}
try:
 path='/Game/Characters/Rogue/Meshes/SK_SparrowRogueMotion_R2'
 assert not E.does_asset_exist(path),'Candidate already exists'
 mesh=E.duplicate_asset('/Game/Characters/Rogue/Meshes/SK_SparrowRogueMotion_R1',path);assert mesh
 r['configs']=[]
 for asset in mesh.get_editor_property('mesh_clothing_assets'):
  for name,cfg in asset.get_editor_property('cloth_configs').items():
   assert cfg.get_path_name().startswith(path),cfg.get_path_name()
   row={'path':cfg.get_path_name(),'values':{}};r['configs'].append(row)
   if str(name)=='ChaosClothConfig':
    for key,lo,hi in [('AnimDriveStiffness',0.,.15),('AnimDriveDamping',.2,.4)]:
     value=cfg.get_editor_property(key);value.set_editor_property('Low',lo);value.set_editor_property('High',hi);cfg.set_editor_property(key,value)
     row['values'][key]={'Low':value.get_editor_property('Low'),'High':value.get_editor_property('High')}
   if str(name)=='ChaosClothSharedSimConfig':
    for key,value in [('IterationCount',4),('MaxIterationCount',8),('SubdivisionCount',2)]:
     row['values'][key]={'before':cfg.get_editor_property(key),'after':value};cfg.set_editor_property(key,value)
 assert E.save_loaded_asset(mesh,False);r.update(status='candidate_saved',mesh=path)
except Exception:r.update(status='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'cloth_free_configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8')
script=root/'Scripts/probe_rogue_motion_repair.py';exec(compile(script.read_text(encoding='utf-8-sig'),str(script),'exec'),globals())
