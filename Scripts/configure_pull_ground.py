"""Author production mesh-decal variant from the approved recipe; never edits shared art."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
recipe=(root/'Scripts/configure_pull_boundary_review.py').read_text(encoding='utf-8-sig')
recipe=recipe.replace('/Game/Skills/Greystone/Review/Pull/M_InwardBoundaryReview','/Game/Skills/Greystone/Presentation/M_PullGround')
recipe=recipe.replace("'WindWidth':12.","'WindWidth':12.,'HeightLimit':144.")
recipe=recipe.replace("vectors={'Tint':", "vectors={'Center':u.LinearColor(0,0,0,0),'Tint':")
recipe=recipe.replace("params={'UV':M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-800,-100)}", "params={'Position':M.create_material_expression(mat,u.MaterialExpressionWorldPosition,-800,-100)}")
recipe=recipe.replace('float2 p=(UV-.5)*2*WorldRadius;', 'float2 p=Position.xy-Center.xy;')
recipe=recipe.replace('return float4(color,inside*Strength*', 'float heightMask=1-smoothstep(HeightLimit-2,HeightLimit,abs(Position.z-Center.z));\nreturn float4(color,heightMask*inside*Strength*')
# A small world-space lift avoids coplanar depth fighting without flattening ground detail.
recipe=recipe.replace('M.recompile_material(mat);', "lift=M.create_material_expression(mat,u.MaterialExpressionConstant3Vector,500,450);lift.set_editor_property('constant',u.LinearColor(0,0,.15,0));prop(lift,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)\nM.recompile_material(mat);")
exec(compile(recipe,'approved_pull_ground_recipe','exec'),globals())
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');assert d
# Binding saved only after PIE validation; command-line authoring explicitly opts in.
if '-BindPullGround' in u.SystemLibrary.get_command_line():
 d.set_editor_property('recovery_pull_ground_material',mat)
 d.set_editor_property('recovery_pull_ground_fade',.2)
 assert u.EditorAssetLibrary.save_loaded_asset(d,False)
else:
 d.set_editor_property('recovery_pull_ground_material',mat)
 d.set_editor_property('recovery_pull_ground_fade',.2)
u.log('PULL_GROUND_AUTHORED')
