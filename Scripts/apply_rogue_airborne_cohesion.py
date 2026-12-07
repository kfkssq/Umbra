"""Promote the measured takeoff/landing and cloth candidate with exact rollback copies."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueAirborneCohesion_20261207'
e=json.loads((out/'Stable60/PIE/evidence.json').read_text())
assert e['result']=='recorded' and len(e['samples'])>=1200
assert not any(s['falling'] or s['vars']['IsInAir']=='True' for s in e['samples'])
bp=E.load_asset('/Game/Characters/Rogue/BP_Sparrow');c=u.get_default_object(bp.generated_class())
psbp=E.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState');ps=u.get_default_object(psbp.generated_class())
oldmesh=c.mesh.get_skeletal_mesh_asset();oldmontage=ps.survival_component.get_editor_property('dash_montage')
assert oldmesh.get_path_name().startswith('/Game/Characters/Rogue/Meshes/SK_SparrowRogueCloth_Inertia.')
assert oldmontage.get_path_name().startswith('/Game/Characters/Rogue/Animation/AirborneRepair/AM_Airborne_Contact.')
backup='/Game/Characters/Rogue/Review/AirborneCohesionRollback_20261207/'
for asset in [bp,psbp]:
 dest=backup+asset.get_name();assert not E.does_asset_exist(dest)
 saved=E.duplicate_asset(asset.get_path_name().split('.')[0],dest);assert saved and E.save_loaded_asset(saved,False)
mesh=E.load_asset('/Game/Characters/Rogue/Meshes/SK_SparrowRogueCloth_EvadeStable')
montage=E.load_asset('/Game/Characters/Rogue/Animation/AirborneCohesion/AM_Airborne_Cohesive')
assert mesh and montage
oldclass=c.mesh.anim_class.get_path_name()
c.mesh.set_skeletal_mesh_asset(mesh)
ps.survival_component.set_editor_property('dash_montage',montage)
for asset in [bp,psbp]:
 u.BlueprintEditorLibrary.compile_blueprint(asset);assert E.save_loaded_asset(asset,False)
assert c.mesh.anim_class.get_path_name()==oldclass
(out/'application.json').write_text(json.dumps({'result':'applied_pending_formal_review','old_mesh':oldmesh.get_path_name(),'new_mesh':mesh.get_path_name(),'old_montage':oldmontage.get_path_name(),'new_montage':montage.get_path_name(),'backup':backup,'anim_class':oldclass},indent=2),encoding='utf8')
