"""Promote approved bake to production assets and six existing enemy defaults."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PoisonBakedBinding';out.mkdir(exist_ok=True)
src='/Game/Combat/Elements/Review/Poison/Baked/'
dst='/Game/Combat/Elements/Poison/'
def copy(name):
    asset=u.load_asset(dst+name)
    if not asset:asset=u.EditorAssetLibrary.duplicate_asset(src+name,dst+name)
    assert asset,name
    return asset
texture=copy('T_PoisonBakedCaptured');material=copy('M_PoisonBaked')
M=u.MaterialEditingLibrary
expressions=M.get_material_expressions(material)
for expression in expressions:
    if isinstance(expression,u.MaterialExpressionTextureObject):expression.set_editor_property('texture',texture)
if not any(isinstance(e,u.MaterialExpressionScalarParameter) and str(e.get_editor_property('parameter_name'))=='Fade' for e in expressions):
    alpha=M.get_material_property_input_node(material,u.MaterialProperty.MP_OPACITY)
    output=M.get_material_property_input_node_output_name(material,u.MaterialProperty.MP_OPACITY)
    fade=M.create_material_expression(material,u.MaterialExpressionScalarParameter,200,400)
    fade.set_editor_properties(dict(parameter_name='Fade',default_value=1.))
    multiply=M.create_material_expression(material,u.MaterialExpressionMultiply,400,200)
    assert M.connect_material_expressions(alpha,output,multiply,'A')
    assert M.connect_material_expressions(fade,'',multiply,'B')
    assert M.connect_material_property(multiply,'',u.MaterialProperty.MP_OPACITY)
M.recompile_material(material)
for asset in [texture,material]:assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
plane=u.load_asset('/Engine/BasicShapes/Plane');assert plane
paths=['/Game/Blueprints/Enemies/BP_Enemy_Melee_01','/Game/Enemies/DarkKnight/BP_Enemy_ARPGDarkKnight',
       '/Game/Enemies/DarkKnight/BP_KnightNormal','/Game/Enemies/DarkKnight/BP_KnightElite',
       '/Game/Enemies/Skeleton/BP_SkeletonNormal','/Game/Enemies/Skeleton/BP_SkeletonElite']
report=[]
for path in paths:
    bp=u.load_asset(path);assert bp,path
    s=u.get_default_object(bp.generated_class()).get_editor_property('statuses')
    duration_keys=['frozen_duration','burning_duration','poisoned_duration']
    durations={key:s.get_editor_property(key) for key in duration_keys}
    s.set_editor_properties(dict(poisoned_baked_mesh=plane,poisoned_baked_material=material,poisoned_baked_size=260.,
        poisoned_effect=None,poisoned_effect_parameters={},poisoned_fade_in=.8))
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
    s=u.get_default_object(bp.generated_class()).get_editor_property('statuses')
    assert s.get_editor_property('poisoned_baked_material')==material
    assert not s.get_editor_property('poisoned_effect')
    assert durations=={key:s.get_editor_property(key) for key in duration_keys}
    report.append(dict(path=path,durations=durations))
(out/'binding.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.SystemLibrary.quit_editor()
