"""Readable frost at the production top-down camera, through material-instance brightness and compatible mesh usage flags."""
import unreal as u,json
from pathlib import Path
root='/Game/Combat/Elements';tools=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary
report={}
for kind,color in [('Frost',(2.4,3.6,4.25)),('Crystal',(1.2,2.48,3.28)),('Mist',(.64,.9,1.02))]:
    path=root+'/MI_NightFrozen'+kind
    mi=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset('MI_NightFrozen'+kind,root,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    assert mi
    parent=u.load_asset(root+'/M_Frozen'+kind)
    if kind in ('Frost','Crystal'):
        for usage in [u.MaterialUsage.MATUSAGE_SKELETAL_MESH,u.MaterialUsage.MATUSAGE_CLOTHING,u.MaterialUsage.MATUSAGE_MORPH_TARGETS]:
            u.MaterialEditingLibrary.set_material_usage(parent,usage)
        u.MaterialEditingLibrary.recompile_material(parent);assert E.save_loaded_asset(parent,False)
    u.MaterialEditingLibrary.set_material_instance_parent(mi,parent)
    # UE 5.8 implementation writes successfully but returns its unchanged false local; verify readback.
    u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(*color,1.))
    read=u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mi,'Tint')
    assert max(abs(a-b) for a,b in zip((read.r,read.g,read.b),color))<.001
    assert E.save_loaded_asset(mi,False)
    report[kind]=mi.get_path_name()
bp=u.load_asset(root+'/BP_FrozenPresentation');cdo=u.get_default_object(bp.generated_class())
for kind,field in [('Frost','frost_material'),('Crystal','crystal_material'),('Mist','mist_material')]:
    cdo.set_editor_property(field,u.load_asset(report[kind]))
u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon'
(out/'frost_readability.json').write_text(json.dumps(report,indent=2),encoding='utf8')


