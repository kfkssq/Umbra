import unreal as u,json
from pathlib import Path
r={};M=u.MaterialEditingLibrary
for path in u.EditorAssetLibrary.list_assets('/Game/Skills/Rogue/ArrowComparison/Neutral',True,False):
 a=u.load_asset(path)
 if isinstance(a,u.Material):
  r[path]={'attributes':a.get_editor_property('use_material_attributes'),'emissive':str(M.get_material_property_input_node(a,u.MaterialProperty.MP_EMISSIVE_COLOR)),'base':str(M.get_material_property_input_node(a,u.MaterialProperty.MP_BASE_COLOR)),'attributes_node':str(M.get_material_property_input_node(a,u.MaterialProperty.MP_MATERIAL_ATTRIBUTES))}
 if isinstance(a,u.MaterialInstanceConstant):r[path]={'parent':str(a.get_editor_property('parent'))}
(Path(u.Paths.project_saved_dir())/'RogueTrailPolish/material-audit.json').write_text(json.dumps(r,indent=2))
u.SystemLibrary.quit_editor()
