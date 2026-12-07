"""Read-only inspection of source-pack material warnings and actual map assignments."""
import unreal as u,json
from pathlib import Path
project=Path(u.Paths.project_dir()).resolve()
out=project/'Saved/HallowedDepthsImport' if (project/'Umbra.uproject').exists() else project.parent
root='/Game/Asset/HallowedDepths'
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
result={'virtual_textures_enabled':u.SystemLibrary.get_console_variable_int_value('r.VirtualTextures'),'materials':{},'textures':{},'maps':{}}
for a in r.get_assets_by_path(root,recursive=True):
    name=str(a.asset_name);path=str(a.package_name)
    if name in ['Material','MI_Displace_TimSheet']:
        result['materials'][path]={'referencers':[str(p) for p in r.get_referencers(path,opts)]}
        obj=a.get_asset()
        if isinstance(obj,u.MaterialInstanceConstant):
            result['materials'][path]['parameters']={str(n):str(u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(obj,n)) for n in u.MaterialEditingLibrary.get_texture_parameter_names(obj)}
    if name in ['StoneWall_Crypt_ORD','T_StoneWall_CryptDamage_ORD']:
        result['textures'][path]={'virtual':a.get_asset().get_editor_property('virtual_texture_streaming')}
for name in ['LVL_HallowedDepths_Main','LV_HallowedDepths_Showcase']:
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(root+'/Levels/'+name)
    used={}
    for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        for comp in actor.get_components_by_class(u.MeshComponent):
            for i in range(comp.get_num_materials()):
                mat=comp.get_material(i)
                if mat:
                    path=mat.get_path_name()
                    used[path]=used.get(path,0)+1
    result['maps'][name]=used
(out/'material-audit.json').write_text(json.dumps(result,indent=2),encoding='utf8')
