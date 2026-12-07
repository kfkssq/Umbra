"""Independent gameplay mesh candidate; keep original cloth, studios and material slots."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueAirborneCohesion_20261207'
src='/Game/Characters/Rogue/Meshes/SK_SparrowRogueCloth_Inertia'
dst='/Game/Characters/Rogue/Meshes/SK_SparrowRogueCloth_EvadeStable'
assert not E.does_asset_exist(dst),'Do not overwrite a reviewed mesh'
mesh=E.duplicate_asset(src,dst);assert mesh
report={'source':src,'candidate':dst,'changes':[]}
for ca in mesh.get_editor_property('mesh_clothing_assets'):
 for name,cfg in ca.get_editor_property('cloth_configs').items():
  assert cfg.get_path_name().startswith(dst),'Never edit shared vendor config'
  changes=[('DampingCoefficient',.14),('LocalDampingCoefficient',.08)] if str(name)=='ChaosClothConfig' else [('IterationCount',6),('SubdivisionCount',2)] if str(name)=='ChaosClothSharedSimConfig' else []
  for key,value in changes:
   old=cfg.get_editor_property(key);cfg.set_editor_property(key,value)
   report['changes'].append({'config':str(name),'property':key,'before':str(old),'after':str(cfg.get_editor_property(key))})
assert len(report['changes'])==4
assert E.save_loaded_asset(mesh,False)
(out/'cloth_candidate.json').write_text(json.dumps(report,indent=2),encoding='utf8')
