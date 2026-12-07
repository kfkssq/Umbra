"""Configure the user supplied Vefects pack after editor relocation in staging."""
import unreal as u
import json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/LevelUpVFX';out.mkdir(exist_ok=True)
base='/Game/Asset/Vefects/Level_Up_VFX'
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
stale=[]
for a in registry.get_assets_by_path('/Game/Asset/Vefects',recursive=True):
    stale.extend(str(d) for d in registry.get_dependencies(a.package_name,opts) if str(d).startswith('/Game/Vefects/'))
# The supplied demo references three textures from a separate, absent pack.
# Validate the selected runtime effect's transitive dependencies independently.
pending=[base+'/Shared/Particles/NS_Level_Up_FULL_Custom'];seen=set();runtime_missing=[]
while pending:
    package=pending.pop()
    if package in seen:continue
    seen.add(package)
    for dep in registry.get_dependencies(package,opts):
        dep=str(dep)
        if dep.startswith('/Game/Vefects/'):runtime_missing.append(dep)
        if dep.startswith('/Game/Asset/Vefects/'):pending.append(dep)
assert not runtime_missing,runtime_missing
mpc=u.load_asset(base+'/Shared/Materials/MPC_CustomColor')
vectors=list(mpc.get_editor_property('vector_parameters'))
colors=[]
for i,v in enumerate(vectors):
    color=u.LinearColor(1., .48 if i==0 else .72, .035 if i==0 else .20, 1.)
    colors.append(dict(name=str(v.get_editor_property('parameter_name')),before=str(v.get_editor_property('default_value')),after=str(color)))
    v.set_editor_property('default_value',color)
mpc.set_editor_property('vector_parameters',vectors)
assert u.EditorAssetLibrary.save_loaded_asset(mpc,False)
materials=[]
for a in registry.get_assets_by_path(base+'/Shared/Materials',recursive=True):
    obj=a.get_asset()
    if isinstance(obj,u.MaterialInstanceConstant) and obj.get_name().endswith('_Custom'):
        for name,rgb in [('Color 01',(1.,.48,.035)),('Color 02',(1.,.72,.20))]:
            old=u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(obj,name)
            u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(obj,name,u.LinearColor(*rgb,old.a))
        u.MaterialEditingLibrary.update_material_instance(obj)
        assert u.EditorAssetLibrary.save_loaded_asset(obj,False)
        materials.append(obj.get_path_name())
effect=u.load_asset(base+'/Shared/Particles/NS_Level_Up_FULL_Custom')
assert isinstance(effect,u.NiagaraSystem)
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerController')
cdo=u.get_default_object(u.EditorAssetLibrary.load_blueprint_class('/Game/Blueprints/Player/BP_UmbraPlayerController'))
if cdo.get_editor_property('level_up_effect') != effect or abs(cdo.get_editor_property('level_up_effect_scale')-.7)>.001:
    cdo.set_editor_property('level_up_effect',effect)
    cdo.set_editor_property('level_up_effect_scale',.7)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
(out/'configuration.json').write_text(json.dumps(dict(effect=effect.get_path_name(),colors=colors,materials=materials,scale=.7,old_dependencies=stale,runtime_missing=runtime_missing),indent=2),encoding='utf8')
u.log('LEVEL_UP_VFX_CONFIGURED')
