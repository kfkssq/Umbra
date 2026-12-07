"""Create project-owned Dark Knight enemy recovery assets; preserve vendor sources."""
import unreal as u
from pathlib import Path
import json
E=u.EditorAssetLibrary; T=u.AssetToolsHelpers.get_asset_tools(); L=u.UmbraEnemyRecoveryEditorLibrary
root='/Game/Enemies/DarkKnight'; vendor='/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male'
def load(p):
 a=u.load_asset(p);assert a,p
 return a
def save(a):assert E.save_loaded_asset(a,False)
def make(n,c,f,folder=root):return load(folder+'/'+n) if E.does_asset_exist(folder+'/'+n) else T.create_asset(n,folder,c,f)
def bp(n,parent):
 f=u.BlueprintFactory();f.set_editor_property('parent_class',parent)
 a=make(n,u.Blueprint,f);return a,u.get_default_object(a.generated_class())
def done(a):u.BlueprintEditorLibrary.compile_blueprint(a);save(a)
clips={}
for name,source,start,end,rate in [('Knockdown','ExplosionFront',.75,3.5,1.8),('Airborne','ExplosionFront',1.05,1.5,1.),('Landing','ExplosionFront',1.5,3.5,1.6),('Downed','ExplosionFront',3.5,3.6,1.),('GetUp','ExplosionFront',8.,11.5,1.3),('Knockback','HeavyFront',.75,2.,1.)]:
 p=root+'/Animation/A_DK_'+name
 clips[name]=load(p) if E.does_asset_exist(p) else L.bake_clip(load(root+'/Retarget/A_DK_'+source),p,start,end,rate)
 assert clips[name],name
 assert L.fix_recovery_weapon_track(clips[name],load(vendor+'/Animations/Anim_DKM_Idle_Alert'))
f=u.DataAssetFactory();f.set_editor_property('data_asset_class',u.UmbraEnemyRecoveryProfile)
profile=make('DA_DarkKnightRecovery',u.UmbraEnemyRecoveryProfile,f)
for prop,name in [('knockback','Knockback'),('knockdown','Knockdown'),('airborne','Airborne'),('landing','Landing'),('downed','Downed'),('get_up','GetUp')]:profile.set_editor_property(prop,clips[name])
save(profile)
p=root+'/Animation/ABP_DarkKnight'
abp=load(p) if E.does_asset_exist(p) else L.create_recovery_anim_blueprint(load(vendor+'/Animations/Anim_DKM_Idle_Alert'),load(vendor+'/Animations/Anim_DKM_Run_Alert_Fwd'),p)
assert abp,'ABP creation'
montages={}
for name,seq in [('Attack','Attack_01'),('Hit','Hit_Alert_Fwd'),('Death','Death')]:
 p=root+'/Animation/AM_DK_'+name;s=load(vendor+'/Animations/Anim_DKM_'+seq)
 montages[name]=load(p) if E.does_asset_exist(p) else L.create_recovery_montage(s,p,.35 if name=='Attack' else -1.,min(.65,s.get_play_length()) if name=='Attack' else -1.)
 assert montages[name],name
 assert L.ensure_recovery_montage_section(montages[name])
 tracks=montages[name].get_editor_property('slot_anim_tracks')
 populated=[t for t in tracks if len(t.get_editor_property('anim_track').get_editor_property('anim_segments'))>0]
 assert len(populated)==1,name
 if len(tracks)!=1:montages[name].set_editor_property('slot_anim_tracks',populated);save(montages[name])
source=u.get_default_object(load('/Game/Blueprints/Enemies/BP_Enemy_Melee_01').generated_class())
attack,acdo=bp('GA_DarkKnightAttack',u.UmbraEnemyBasicAttackAbility)
old=u.get_default_object(source.get_editor_property('basic_attack_ability_class'))
for prop in ['damage_effect_class','damage_config','hit_radius']:acdo.set_editor_property(prop,old.get_editor_property(prop))
acdo.set_editor_property('attack_montage',montages['Attack']);done(attack)
enemy,cdo=bp('BP_Enemy_DarkKnight',u.UmbraEnemyCharacter)
for prop in ['initial_attributes_effect','attack_highlight_material','enemy_growth','loot_table','world_item_class','gold_pickup_class']:
 cdo.set_editor_property(prop,source.get_editor_property(prop))
cdo.set_editor_properties(dict(enemy_display_name='黑暗骑士',basic_attack_ability_class=attack.generated_class(),hit_react_montage=montages['Hit'],death_montage=montages['Death']))
cdo.mesh.set_skeletal_mesh_asset(load(vendor+'/Meshes/SKM_DKM_Full_With_Sword'))
cdo.mesh.set_editor_properties(dict(relative_location=u.Vector(0,0,-90),relative_rotation=u.Rotator(pitch=0,yaw=-90,roll=0)))
cdo.mesh.set_anim_instance_class(abp.generated_class())
cdo.get_component_by_class(u.UmbraEnemyControlComponent).set_editor_property('recovery_profile',profile)
health=cdo.get_component_by_class(u.UmbraEnemyHealthBarComponent)
health.set_editor_property('widget_class',load('/Game/UI/Enemy/WBP_EnemyHealthBar_01').generated_class())
audio=cdo.get_component_by_class(u.UmbraAudioComponent);source_audio=source.get_component_by_class(u.UmbraAudioComponent)
for prop in ['library_override','character_type','default_weapon','foot_contact_steps']:
 audio.set_editor_property(prop,source_audio.get_editor_property(prop))
audio.set_editor_property('hit_surface',u.PhysicalSurface.SURFACE_TYPE2)
done(enemy)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
p=root+'/Maps/L_DarkKnightRecovery'
if not E.does_asset_exist(p):
 assert level.new_level(p)
 floor=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,-25));floor.static_mesh_component.set_static_mesh(load('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(u.Vector(30,30,.5))
 actors.spawn_actor_from_class(u.PlayerStart,u.Vector(-350,0,100))
 knight=actors.spawn_actor_from_class(enemy.generated_class(),u.Vector(350,0,100));knight.set_actor_label('DarkKnight_RecoveryTarget');knight.set_editor_property('ai_behavior_enabled',False)
 actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,500),u.Rotator(pitch=-55,yaw=-30,roll=0))
 actors.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,300))
 assert level.save_current_level()
report={n:{'path':a.get_path_name(),'duration':a.get_play_length()} for n,a in clips.items()}
(Path(u.Paths.project_saved_dir())/'DarkKnightRecovery/assets.json').write_text(json.dumps(report,indent=2))
u.log('DARK_KNIGHT_CONFIGURED')






