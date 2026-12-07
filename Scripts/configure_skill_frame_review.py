"""Only authors /Game/UI/Review/SkillFrame. No production HUD or gameplay asset writes."""
import unreal as u
from pathlib import Path
import json

root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/SkillFrameReview';out.mkdir(parents=True,exist_ok=True)
folder='/Game/UI/Review/SkillFrame'
M=u.MaterialEditingLibrary;E=u.EditorAssetLibrary;A=u.AssetToolsHelpers.get_asset_tools()

def material(name,edge):
    path=folder+'/'+name
    mat=u.load_asset(path) if E.does_asset_exist(path) else A.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert mat.get_path_name().startswith(folder+'/')
    mat.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_UI,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True))
    M.delete_all_material_expressions(mat)
    uv=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-500,-100)
    rem=M.create_material_expression(mat,u.MaterialExpressionScalarParameter,-500,50)
    rem.set_editor_properties(dict(parameter_name='Remaining',default_value=.65))
    intensity=M.create_material_expression(mat,u.MaterialExpressionScalarParameter,-500,200)
    intensity.set_editor_properties(dict(parameter_name='Intensity',default_value=1.))
    code='float2 p=UV-0.5; float angle=frac(atan2(-p.x,-p.y)/6.28318530718+1.0); float sweep=Remaining>=0.99999?1.0:step(1.0-Remaining,angle); '
    if edge:
        code+='float d=0.5-max(abs(p.x),abs(p.y)); float aa=max(fwidth(d),0.001); float ring=smoothstep(0.0,aa,d)*(1.0-smoothstep(0.018,0.018+aa,d)); return ring*sweep*Intensity;'
    else:
        code+='return sweep*0.72*step(0.00001,Remaining);'
    custom=M.create_material_expression(mat,u.MaterialExpressionCustom,0,0)
    custom.set_editor_properties(dict(code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1))
    inputs=[]
    for name in ['UV','Remaining','Intensity']:
        inp=u.CustomInput();inp.set_editor_property('input_name',name);inputs.append(inp)
    custom.set_editor_property('inputs',inputs)
    for src,pin in [(uv,'UV'),(rem,'Remaining'),(intensity,'Intensity')]:assert M.connect_material_expressions(src,'',custom,pin)
    color=M.create_material_expression(mat,u.MaterialExpressionVectorParameter,0,-180)
    color.set_editor_properties(dict(parameter_name='EdgeColor' if edge else 'MaskColor',default_value=u.LinearColor(.95,.72,.34,1) if edge else u.LinearColor(.004,.006,.009,1)))
    assert M.connect_material_property(color,'RGB',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert M.connect_material_property(custom,'',u.MaterialProperty.MP_OPACITY)
    M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
    return mat

cooldown=material('M_ReviewCooldownCCW',False)
edge=material('M_ReviewActiveEdgeCCW',True)
assert u.UmbraSkillFrameReviewLibrary.author_review(cooldown,edge)
bp=u.load_asset(folder+'/WBP_SkillSlot_Review')
ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
for n in ['ContentBorder','W_Item_Slot','keyboard_shortcut_label','ReviewCooldown','ReviewActiveEdge','ReviewCooldownText']:
    assert n in ws,n
assert ws['ReviewCooldown'].slot.get_editor_property('layout_data').export_text()==ws['Pb_Cooldown'].slot.get_editor_property('layout_data').export_text()
assert ws['ReviewActiveEdge'].slot.get_editor_property('layout_data').export_text()==ws['Pb_Cooldown'].slot.get_editor_property('layout_data').export_text()
assert ws['ReviewCooldownText'].slot.get_z_order()>ws['ReviewActiveEdge'].slot.get_z_order()>ws['ReviewCooldown'].slot.get_z_order()
(out/'authoring.json').write_text(json.dumps(dict(result='passed',assets=list(E.list_assets(folder,True,False)),source='/Game/UI/Skills/WBP_SkillSlot',scope='Review-only copies; no gameplay or production HUD writes'),indent=2),encoding='utf8')
u.log('SKILL_FRAME_REVIEW_AUTHORED')
