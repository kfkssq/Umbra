"""Bind DA-driven user parameters without resetting the artist's other FX settings."""
import unreal as u,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();backup=root/'Saved/OrbitTuning/Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def save(a):
 src=root/'Content'/(a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset');dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst) if src.exists() else None
 assert u.EditorAssetLibrary.save_loaded_asset(a,False)
material_path='/Game/Skills/Greystone/FX/M_OrbitSword_TunableTrail'
if u.EditorAssetLibrary.does_asset_exist(material_path):
 material=u.load_asset(material_path)
else:
 material=u.EditorAssetLibrary.duplicate_asset('/Game/Asset/SlashTrailElemental/Material/M_SlashTrail_Fire',material_path)
 pc=u.find_object(material,'MaterialExpressionParticleColor_0')
 core=u.find_object(material,'MaterialExpressionVectorParameter_0')
 output=u.find_object(material,'MaterialExpressionMultiply_2')
 assert pc and core and output
 core.set_editor_property('default_value',u.LinearColor(300.,300.,300.,1.))
 u.MaterialEditingLibrary.recompile_material(material)
 save(material)
# Core tint is supplied by an instance MID; particle alpha still controls lifetime fading.
core=u.find_object(material,'MaterialExpressionVectorParameter_0')
output=u.find_object(material,'MaterialExpressionMultiply_2')
assert core and output
assert u.MaterialEditingLibrary.connect_material_expressions(core,'RGB',output,'A')
# Keep the pack's opacity texture/particle fade; use a single controllable glow tint.
glow=u.find_object(material,'MaterialExpressionMultiply_4')
if not glow: glow=u.MaterialEditingLibrary.create_material_expression(material,u.MaterialExpressionMultiply,-300,-300)
assert u.MaterialEditingLibrary.connect_material_expressions(core,'RGB',glow,'A')
glow.set_editor_property('const_b',.01)
# Break an obsolete B connection by replacing it with a scalar expression.
gain=u.find_object(material,'MaterialExpressionConstant_0') or u.MaterialEditingLibrary.create_material_expression(material,u.MaterialExpressionConstant,-500,-350)
gain.set_editor_property('r',.01)
assert u.MaterialEditingLibrary.connect_material_expressions(gain,'',glow,'B')
assert u.MaterialEditingLibrary.connect_material_property(glow,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
u.MaterialEditingLibrary.recompile_material(material);save(material)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_property('orbit_trail_material',material)
for a,trail in [(d.orbit_trail_niagara,True),(d.orbit_sword_niagara,False)]:
 assert u.UmbraSkillEditorLibrary.bind_orbit_tuning(a,trail,material if trail else None);save(a)
save(d)
u.log('ORBIT_TUNING_BOUND')
u.log('TUNING_PYTHON_API '+str([n for n in dir(u.MaterialInstanceDynamic) if 'vector_parameter' in n])+str([n for n in dir(u.StaticMeshComponent) if 'overlay' in n])+str([n for n in dir(u.NiagaraComponent) if n.startswith('get_variable')]))

