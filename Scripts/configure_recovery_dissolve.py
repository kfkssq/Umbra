"""Restore the source fire dissolution on a project material copy; preserve gameplay tuning."""
import unreal as u,json,shutil,datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RecoveryDissolve';out.mkdir(exist_ok=True)
backup=out/('Backup_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
def save(asset):
 path=root/'Content'/(asset.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if path.exists():
  dest=backup/path.relative_to(root/'Content');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
 assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
u.EditorLoadingAndSavingUtils.load_map('/Game/Asset/TeleportationFX/Map/Overview')
actors=[a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='BP_Teleport_4'];assert len(actors)==1
actor=actors[0];color=actor.get_editor_property('Color Teleport')
path='/Game/Skills/Greystone/FX/M_RecoveryFireDissolve'
m=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.EditorAssetLibrary.duplicate_asset('/Game/Asset/TeleportationFX/Material/M_Metal',path)
assert m
# Keep the source mask, deformation, UV noise and emissive graph. Replace only its white surface.
edit=u.MaterialEditingLibrary
node=edit.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
assert isinstance(node,u.MaterialExpressionConstant)
node.set_editor_property('r',.015)
# The vendor keeps Dissolve=1: its displaced triangles stay opaque. Fade them into embers
# with the same authored color-opacity curve, retaining the source noise and deformation.
nodes=edit.get_material_expressions(m)
mask=next(x for x in nodes if x.get_name()=='MaterialExpressionAdd_0')
opacity=next(x for x in nodes if isinstance(x,u.MaterialExpressionScalarParameter) and str(x.get_editor_property('parameter_name'))=='color Opacity')
fade=next((x for x in nodes if x.get_editor_property('desc')=='Umbra ember fade'),None)
if not fade:
 fade=edit.create_material_expression(m,u.MaterialExpressionMultiply,100,900);fade.set_editor_properties(dict(desc='Umbra ember fade',const_b=1.8))
 cut=edit.create_material_expression(m,u.MaterialExpressionSubtract,350,900);cut.set_editor_property('desc','Umbra ember mask')
 assert edit.connect_material_expressions(opacity,'',fade,'A')
 assert edit.connect_material_expressions(mask,'',cut,'A') and edit.connect_material_expressions(fade,'',cut,'B')
 assert edit.connect_material_property(cut,'',u.MaterialProperty.MP_OPACITY_MASK)
edit.recompile_material(m);save(m)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');assert d
d.set_editor_properties(dict(recovery_teleport_materials=[m]*17,recovery_teleport_color=u.LinearColor(color.x,color.y,color.z,1),recovery_material_start_time=.9,
 recovery_vanish_time=2.05,recovery_ascend_start_time=1.0,recovery_hidden_duration=.1,recovery_ascend_niagara=actor.get_editor_property('Niagara'),recovery_ascend_scale=actor.get_editor_property('Scale_Niagara')))
save(d)
(out/'configuration.json').write_text(json.dumps(dict(material=m.get_path_name(),color=[color.x,color.y,color.z],material_start=.9,vanish=2.05,hidden=.1,backup=str(backup)),indent=2),encoding='utf8')
u.log('RECOVERY_DISSOLVE_CONFIGURED')
