"""Create red Fresnel overlay and configure the existing enemy blueprint only."""
import unreal as u
from pathlib import Path
tools=u.AssetToolsHelpers.get_asset_tools()
dest='/Game/Blueprints/Enemies/Materials'
path=dest+'/M_EnemyHover'
if u.EditorAssetLibrary.does_asset_exist(path):
    mat=u.load_asset(path)
else:
    mat=tools.create_asset('M_EnemyHover',dest,u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    lib=u.MaterialEditingLibrary
    lib.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    rim=lib.create_material_expression(mat,u.MaterialExpressionFresnel,-400,0)
    rim.set_editor_property('exponent',3.0)
    rim.set_editor_property('base_reflect_fraction',.035)
    color=lib.create_material_expression(mat,u.MaterialExpressionVectorParameter,-400,200)
    color.set_editor_property('parameter_name','HighlightColor')
    color.set_editor_property('default_value',u.LinearColor(1.5,.025,.01,1))
    lib.connect_material_property(color,'RGB',u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.connect_material_property(rim,'',u.MaterialProperty.MP_OPACITY)
    lib.recompile_material(mat)
    assert u.EditorAssetLibrary.save_loaded_asset(mat,False)
bp=u.load_asset('/Game/Blueprints/Enemies/BP_Enemy_Melee_01')
cdo=u.get_default_object(bp.generated_class())
cdo.set_editor_property('attack_highlight_material',mat)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
assert u.get_default_object(bp.generated_class()).get_editor_property('attack_highlight_material')==mat
exec((Path(u.Paths.project_dir())/'Scripts/smoke_enemy_highlight.py').read_text(encoding='utf-8-sig'))
