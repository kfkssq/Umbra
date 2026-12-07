"""Activate visually reviewed repair clips and extracted turn curves in the default map."""
import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();E=u.EditorAssetLibrary
root='/Game/Enemies/CaveTroll/Boss';folder=root+'/Repair'
report=json.loads((P/'Saved/TrollGolemImport/Repair/authoring.json').read_text())
assert report['result']=='passed'
rows={r['suffix']:r for r in report['clips']}
def clip(s):
 a=u.load_asset(rows[s]['path']);assert a;return a
bp=u.load_asset(root+'/BP_CaveTrollBoss');c=u.get_default_object(bp.generated_class())
abppath=root+'/ABP_CaveTrollRepair'
abp=u.load_asset(abppath) if E.does_asset_exist(abppath) else u.UmbraEnemyRecoveryEditorLibrary.create_recovery_anim_blueprint(clip('Idle'),clip('MoveWalkForward'),abppath)
assert abp
c.mesh.set_anim_instance_class(abp.generated_class())
cfg=json.loads((P/'Scripts/CaveTrollRepair.json').read_text())
grip=json.loads((P/'Scripts/CaveTrollGrip.json').read_text())
c.get_editor_property('club').set_static_mesh(u.load_asset(cfg['weapon_mesh']))
c.get_editor_property('club').set_material(0,u.load_asset(cfg['weapon_material']))
c.get_editor_property('club').set_editor_properties(dict(relative_scale3d=u.Vector(*cfg['weapon_scale']),relative_location=u.Vector(*grip['location']),relative_rotation=u.Rotator(**grip['rotation'])))
for prop,s in [('alert_animation','IdleRestless'),('kneel_start','CriticalHitKneelStart'),('kneel_loop','CriticalHitKneelLoop'),('kneel_end','CriticalHitKneelEnd')]:c.set_editor_property(prop,clip(s))
attacks=list(c.get_editor_property('attacks'))
for a in attacks:
 s=a.animation.get_name().removeprefix('A_Combat_').removeprefix('A_Repair_')
 a.set_editor_properties(dict(animation=clip(s),root_yaw_samples=rows[s]['root_yaw'],facing_tolerance=35.))
 source=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+s)
 if hasattr(a,'root_translation_samples'):
  a.set_editor_property('root_translation_samples',[u.AnimationLibrary.get_bone_pose_for_time(source,'root',min(i/60,source.get_play_length()),False).translation for i in range(len(rows[s]['root_yaw']))])
 if str(a.id)=='TurnSmash':a.set_editor_properties(dict(minimum_facing_angle=130.,facing_tolerance=180.,facing_lock_time=0.))
c.set_editor_property('attacks',attacks)
turns=[u.UmbraTrollTurn(animation=clip(s),root_yaw_samples=rows[s]['root_yaw'],play_rate=1.4) for s in ['MoveTurnLeft45','MoveTurnRight45','MoveTurnLeft90','MoveTurnRight90','MoveTurn180']]
c.set_editor_properties(dict(turns=turns,animation_blend_time=.25,behavior_test_only=True,ai_behavior_enabled=True))
u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);assert level.load_level('/Game/Maps/L_Prototype')
bosses=[a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.UmbraTrollBoss)];assert len(bosses)==1
b=bosses[0]
b.set_editor_properties(dict(animation_blend_time=.25,behavior_test_only=True,ai_behavior_enabled=True))
b.mesh.set_anim_instance_class(abp.generated_class());b.get_editor_property('club').set_static_mesh(u.load_asset(cfg['weapon_mesh']))
b.get_editor_property('club').set_material(0,u.load_asset(cfg['weapon_material']))
b.get_editor_property('club').set_editor_properties(dict(relative_scale3d=u.Vector(*cfg['weapon_scale']),relative_location=u.Vector(*grip['location']),relative_rotation=u.Rotator(**grip['rotation'])))
assert len(b.get_editor_property('turns'))==5
assert all('/Repair/' in a.animation.get_path_name() for a in b.get_editor_property('attacks'))
assert level.save_current_level()
u.log('CAVE_TROLL_REPAIR_CONFIG_PASSED')
