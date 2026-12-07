"""Enable skill 5 control and lava rules; original vendor Blueprint remains unmodified."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryLava';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy')
graph=u.UmbraSkillEditorLibrary.describe_template_behavior(bp)
assert 'Duration 1.500000' in graph,'Re-audit eruption timing before changing gameplay'
assert d.strike_visual_class==bp.generated_class()
d.set_editor_properties(dict(radius=300.,recovery_lava=True,recovery_pull_radius=750.,recovery_pull_stop_radius=150.,recovery_pull_speed=250.,recovery_pull_acceleration=450.,recovery_pull_duration=1.,
 recovery_knockdown_duration=1.6,recovery_lava_duration=4.5,recovery_burn_interval=.5,recovery_burn_base_dps=12.,recovery_burn_ap_coefficient=.2,
 recovery_eruption_delay=1.5,recovery_launch_vertical=850.,strike_visual_lifetime=4.5,resource_cost=0.,
 description='起手产生引力，将附近敌人持续吸向自身，飞升后选择落点。坠地使敌人踉跄并形成燃烧岩浆；落地1.5秒后的岩浆喷发将区域内敌人原地向上击飞。'))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
enemy_bp=u.load_asset('/Game/Blueprints/Enemies/BP_Enemy_Melee_01')
enemy=u.get_default_object(enemy_bp.generated_class())
enemy.get_component_by_class(u.UmbraEnemyControlComponent).set_editor_property('stagger_animation',u.load_asset('/Game/ParagonMinions/Characters/Minions/Down_Minions/Animations/Melee/HitReact_Front'))
assert u.EditorAssetLibrary.save_loaded_asset(enemy_bp,False)
(out/'configuration.json').write_text(json.dumps(dict(asset=d.get_path_name(),radius=d.radius,duration=d.recovery_lava_duration,eruption=d.recovery_eruption_delay,
 enemy_mesh=str(enemy.mesh.skeletal_mesh_asset),death_montage=str(enemy.get_editor_property('death_montage'))),indent=2),encoding='utf-8')
u.log('RECOVERY_LAVA_CONFIGURED')

