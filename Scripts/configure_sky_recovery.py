"""Editor-only slot 5 staging; project copies, original Paragon assets preserved."""
import unreal as u,datetime,json,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SkyRecovery';out.mkdir(exist_ok=True);backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def load(p):
 o=u.load_asset(p);assert o,p;return o
def save(o):
 src=root/'Content'/(o.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(o,False)
u.EditorLoadingAndSavingUtils.load_map('/Game/Asset/TeleportationFX/Map/Overview')
instances=[x for x in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label()=='BP_Teleport_4']
assert len(instances)==1,'Expected the Overview fire teleport instance'
instance=instances[0];ascent=instance.get_editor_property('Niagara');landing=instance.get_editor_property('End_Teleport');scale=instance.get_editor_property('Scale_Niagara')
assert ascent and landing
p='/Game/Skills/Greystone';animpath=p+'/A_StoneRecovery_Teleport'
a=load(animpath) if u.EditorAssetLibrary.does_asset_exist(animpath) else u.EditorAssetLibrary.duplicate_asset('/Game/Asset/TeleportationFX/Demo/ParagonGreystone/Characters/Heroes/Greystone/Animations/Ability_Ultimate',animpath)
a.set_editor_properties(dict(force_root_lock=True,enable_root_motion=False));save(a)
d=load(p+'/DA_StoneRecovery');bp=load('/Game/Asset/TeleportationFX/Blueprint/BP_Teleport_4')
cp=p+'/CV_RecoveryTeleport'
cv=load(cp) if u.EditorAssetLibrary.does_asset_exist(cp) else u.AssetToolsHelpers.get_asset_tools().create_asset('CV_RecoveryTeleport',p,u.CurveVector,u.CurveVectorFactory())
report=u.UmbraSkillEditorLibrary.configure_recovery_teleport(d,bp,cv,a,load('/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone_Skeleton'))
assert report.startswith('OK'),report
(out/'teleport-authoring.txt').write_text(report,encoding='utf-8');save(a);save(cv)
mp=p+'/AM_StoneRecovery_Sky';factory=u.AnimMontageFactory();factory.set_editor_properties(dict(source_animation=a,target_skeleton=a.get_editor_property('skeleton')))
m=load(mp) if u.EditorAssetLibrary.does_asset_exist(mp) else u.AssetToolsHelpers.get_asset_tools().create_asset('AM_StoneRecovery_Sky',p,u.AnimMontage,factory)
assert u.UmbraSkillEditorLibrary.configure_sky_recovery_montage(m,a);save(m)
d=load(p+'/DA_StoneRecovery')
fire_path=p+'/FX/M_RecoveryFireDissolve';fire=load(fire_path) if u.EditorAssetLibrary.does_asset_exist(fire_path) else None
color=instance.get_editor_property('Color Teleport')
d.set_editor_properties(dict(sky_recovery=True,recovery_aim_after_ascent=True,target_indicator_material=load('/Game/Skills/TargetingPrototype/M_TargetCircle'),resource_cost=0.,montage=m,recovery_vanish_time=2.05 if fire else 1.55,recovery_hidden_duration=.1 if fire else .9,recovery_sky_height=2500.,recovery_fall_duration=.85,
 recovery_ascend_niagara=ascent,recovery_ascend_scale=scale,recovery_ascend_start_time=1.0,recovery_teleport_materials=[fire]*17 if fire else [],recovery_material_start_time=.9,recovery_teleport_color=u.LinearColor(color.x,color.y,color.z,1),
 strike_effect=None,strike_niagara=None,strike_visual_class=load('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy').generated_class(),strike_ground_socket='None',strike_visual_lifetime=8.,effect_scale=u.Vector(1,1,1),
 active_effect=None,active_niagara=None,cast_voice=None,cast_sound=None,resource_cost=0.,effect_offset=u.Vector(0,0,0),
 resolve_voice=load('/Game/ParagonGreystone/Audio/Cues/Greystone_Effort_Ability_Ultimate_Rebirth'),
 description='上指并在赤焰中飞升；鼠标选择任意距离的有效落点，左键确认后怒吼并从天而降，落地引发熔岩冲击并恢复生命。右键取消。'))
fall_voice=p+'/Audio/Recovery/SW_Recovery_Roar_Fall';land_voice=p+'/Audio/Recovery/SW_Recovery_Roar_Land'
if u.EditorAssetLibrary.does_asset_exist(fall_voice) and u.EditorAssetLibrary.does_asset_exist(land_voice):
 d.set_editor_properties(dict(resolve_voice=load(fall_voice),recovery_landing_voice=load(land_voice),recovery_sky_height=4200.,recovery_fall_duration=1.43))
if d.recovery_lava:
 d.set_editor_properties(dict(strike_visual_lifetime=d.recovery_lava_duration,
  description='起手产生引力，将附近敌人持续吸向自身，飞升后选择落点。坠地使敌人踉跄并形成燃烧岩浆；落地1.5秒后的岩浆喷发将区域内敌人原地向上击飞。'))
save(d)
(out/'configuration.json').write_text(json.dumps(dict(asset=d.get_path_name(),montage=m.get_path_name(),ascent=d.recovery_ascend_niagara.get_path_name() if d.recovery_ascend_niagara else None,height=d.recovery_sky_height,vanish=d.recovery_vanish_time,hidden=d.recovery_hidden_duration,fall=d.recovery_fall_duration,voice=d.resolve_voice.get_path_name(),backup=str(backup)),ensure_ascii=False,indent=2),encoding='utf-8');u.log('SKY_RECOVERY_CONFIGURED')


