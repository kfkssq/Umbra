"""Create review-only motion and cloth candidates. Never edit vendor mesh or formal player here."""
import unreal as u,json,traceback
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueMotionRepair_2026-12-03';E=u.EditorAssetLibrary;r={}
try:
 path='/Game/Characters/Rogue/Review/ABP_SparrowMotionRepair'
 assert not E.does_asset_exist(path),'Candidate already exists; inspect before overwriting'
 bp=E.duplicate_asset('/Game/Characters/Rogue/ABP_SparrowLocomotion',path);assert bp
 assert u.UmbraRogueLocomotionLibrary.configure_ground_transitions_repair(bp,.65)
 assert E.save_loaded_asset(bp,False)
 r['animation']=path
 (out/'Candidate.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
 path='/Game/Characters/Rogue/Meshes/SK_SparrowRogueMotion_R1'
 assert not E.does_asset_exist(path),'Mesh candidate already exists'
 mesh=E.duplicate_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Skins/Rogue/Meshes/Sparrow_Rogue',path);assert mesh
 r['configs']=[]
 for asset in mesh.get_editor_property('mesh_clothing_assets'):
  for name,cfg in asset.get_editor_property('cloth_configs').items():
   assert cfg.get_path_name().startswith(path),cfg.get_path_name()
   row={'class':cfg.get_class().get_path_name(),'path':cfg.get_path_name(),'before':{},'after':{}};r['configs'].append(row)
   if str(name)=='ChaosClothConfig':
    for key,value in [('DampingCoefficient',.2),('LocalDampingCoefficient',.1),('LinearVelocityScale',u.Vector(.35,.35,.35)),('AngularVelocityScale',.1),('FictitiousAngularScale',0.)]:
     row['before'][key]=str(cfg.get_editor_property(key));cfg.set_editor_property(key,value);row['after'][key]=str(cfg.get_editor_property(key))
    for key,lo,hi in [('AnimDriveStiffness',.2,.5),('AnimDriveDamping',.3,.6)]:
     value=cfg.get_editor_property(key);row['before'][key]=str(value)
     value.set_editor_property('Low',lo);value.set_editor_property('High',hi);cfg.set_editor_property(key,value);row['after'][key]=str(cfg.get_editor_property(key))
 assert E.save_loaded_asset(mesh,False)
 r.update(status='review_candidates_created',mesh=path)
except Exception:r.update(status='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'candidate_configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8')
script=root/'Scripts/probe_rogue_motion_repair.py';exec(compile(script.read_text(encoding='utf-8-sig'),str(script),'exec'),globals())
