import unreal as u,json
from pathlib import Path
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerCharacter');c=u.get_default_object(bp.generated_class())
r={'components':[]}
for m in c.get_components_by_class(u.MeshComponent):
 r['components'].append({'name':m.get_name(),'class':m.get_class().get_name(),'materials':[str(x) for x in m.get_materials()]})
s=u.load_asset('/Game/ParagonGreystone/FX/Meshes/Heroes/Greystone/SM_Greystone_Blade_01')
r['blade_bounds']=str(s.get_bounds());r['blade_materials']=[str(x.material_interface) for x in s.get_editor_property('static_materials')]
r['skeletal']=str(c.get_component_by_class(u.SkeletalMeshComponent).get_editor_property('skeletal_mesh_asset'))
Path(u.Paths.project_saved_dir()+'SwordStorm/orbit-audit.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
