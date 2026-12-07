"""Bind an existing enemy hit reaction; preserve skill tuning and original vendor assets."""
import unreal as u
bp=u.load_asset('/Game/Blueprints/Enemies/BP_Enemy_Melee_01')
enemy=u.get_default_object(bp.generated_class())
clip=u.load_asset('/Game/ParagonMinions/Characters/Minions/Down_Minions/Animations/Melee/HitReact_Front')
assert clip.get_editor_property('skeleton')==enemy.mesh.skeletal_mesh_asset.get_editor_property('skeleton')
enemy.get_component_by_class(u.UmbraEnemyControlComponent).set_editor_property('stagger_animation',clip)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
d.set_editor_property('description','起手产生引力，将附近敌人持续吸向自身，飞升后选择落点。坠地使敌人踉跄并形成燃烧岩浆；落地1.5秒后的岩浆喷发将区域内敌人原地向上击飞。')
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
u.log('RECOVERY_STAGGER_CONFIGURED: '+clip.get_path_name())
