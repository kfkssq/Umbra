"""Connect feature materials to UE 5.8 Substrate and finalize readable HUD icons.
Run with -AllowCommandletRendering (without -NullRHI) for the final compile/save.
"""
import unreal as u
from pathlib import Path
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;B='/Game/Skills/Survival/'
for name in ['M_PotionGlass','M_PotionMetal','M_PotionCork','M_EvadeDust','M_RecoveryMote']:
 m=u.load_asset(B+name);dust=name in ['M_EvadeDust','M_RecoveryMote']
 M.delete_all_material_expressions(m)
 def make(cls,**properties):
  expression=M.create_material_expression(m,cls);expression.set_editor_properties(properties);return expression
 def scalar(value):return make(u.MaterialExpressionConstant,r=value)
 def color(value):return make(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*value,1))
 node=make(u.MaterialExpressionSubstrateUnlitBSDF if dust else u.MaterialExpressionSubstrateSlabBSDF)
 def wire(a,b,pin):
  target=next(str(p) for p in M.get_material_expression_input_names(b) if str(p).replace(' ','').lower()==pin.lower())
  assert M.connect_material_expressions(a,'',b,target)
 if dust:
  m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT_COLORED_TRANSMITTANCE)
  m.set_editor_property('two_sided',True)
  uv=make(u.MaterialExpressionTextureCoordinate)
  sub=make(u.MaterialExpressionSubtract);wire(uv,sub,'A');wire(scalar(.5),sub,'B')
  dot=make(u.MaterialExpressionDotProduct);wire(sub,dot,'A');wire(sub,dot,'B')
  scale=make(u.MaterialExpressionMultiply);wire(dot,scale,'A');wire(scalar(4.),scale,'B')
  radial=make(u.MaterialExpressionOneMinus);assert M.connect_material_expressions(scale,'',radial,'')
  sat=make(u.MaterialExpressionSaturate);assert M.connect_material_expressions(radial,'',sat,'')
  power=make(u.MaterialExpressionPower);wire(sat,power,'Base');wire(scalar(2. if name=='M_EvadeDust' else 6.),power,'Exp')
  opacity=make(u.MaterialExpressionScalarParameter,parameter_name='Opacity',default_value=.4)
  alpha=make(u.MaterialExpressionMultiply);wire(power,alpha,'A');wire(opacity,alpha,'B')
  tint=make(u.MaterialExpressionVectorParameter,parameter_name='Tint',default_value=u.LinearColor(.2,.17,.13,1))
  mul=M.create_material_expression(m,u.MaterialExpressionMultiply);wire(tint,mul,'A');wire(alpha,mul,'B');wire(mul,node,'EmissiveColor')
  inv=M.create_material_expression(m,u.MaterialExpressionOneMinus);assert M.connect_material_expressions(alpha,'',inv,'');wire(inv,node,'TransmittanceColor')
 else:
  m.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE)
  values={'M_PotionGlass':((.32,.002,.006),(.025,.025,.025),.24,(.2,.0002,.0005)), 'M_PotionMetal':((.01,.008,.005),(.28,.20,.10),.34,(0,0,0)), 'M_PotionCork':((.11,.045,.015),(.025,.025,.025),.86,(0,0,0))}[name]
  wire(color(values[0]),node,'DiffuseAlbedo');wire(color(values[1]),node,'F0');wire(scalar(values[2]),node,'Roughness');wire(color(values[3]),node,'EmissiveColor')
 assert M.connect_material_property(node,'',u.MaterialProperty.MP_FRONT_MATERIAL)
 errors=M.recompile_material(m);assert not errors,(name,errors)
 assert E.save_loaded_asset(m,False)
for name,values in [('BP_EvadeDust',dict(size=22.,opacity=.7)),('BP_DrinkMotes',dict(size=5.,spread=45.,rise=100.,tint=u.LinearColor(12.,.04,.025,1))),('BP_PickupMotes',dict(size=4.,spread=40.,tint=u.LinearColor(8.,.025,.015,1)))]:
 bp=u.load_asset(B+name);u.get_default_object(bp.generated_class()).set_editor_properties(values);u.BlueprintEditorLibrary.compile_blueprint(bp);E.save_loaded_asset(bp,False)
icon=u.load_asset('/Game/Asset/fantasy_gui_4/textures/icons/gold/fg4_iconsGold_potion')
d=u.load_asset(B+'DA_HealingPotion');d.set_editor_property('icon',icon);E.save_loaded_asset(d,False)
bar=u.load_asset('/Game/UI/Skills/WBP_SkillBar')
for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bar):
 if isinstance(w,u.UmbraSkillSlotWidget) and w.slot_index in [6,7]:
  w.set_editor_property('preview_icon',u.load_asset(B+('DA_HealingPotion' if w.slot_index==6 else 'DA_BlinkDash')).icon)
u.BlueprintEditorLibrary.compile_blueprint(bar);E.save_loaded_asset(bar,False)
task=u.AssetExportTask();task.set_editor_properties(dict(object=icon,filename=str(Path(u.Paths.project_saved_dir()).resolve()/'SurvivalPolish/flask-icon.png'),automated=True,prompt=False,replace_identical=True,exporter=u.TextureExporterPNG()));assert u.Exporter.run_asset_export_task(task)
u.log('SURVIVAL_POLISH_FINALIZED')
