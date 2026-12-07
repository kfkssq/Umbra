"""Author three modular enemy definitions and a separate, navigable encounter map."""
import unreal as u,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyDevelopment';out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.UmbraEnemyRecoveryEditorLibrary
root='/Game/Enemies/DarkKnight';vendor='/Game/Asset/DarkKnightMaleFemale/Dark_Knight/Dark_Knight_Male'
report={'assets':[],'materials':{}}
def load(p):
 a=u.load_asset(p);assert a,p
 return a
def save(a):
 assert E.save_loaded_asset(a,False),a.get_path_name()
 report['assets'].append(a.get_path_name())
def data(n,c):
 p=root+'/Definitions/'+n
 if E.does_asset_exist(p):return load(p)
 f=u.DataAssetFactory();f.set_editor_property('data_asset_class',c)
 return T.create_asset(n,root+'/Definitions',c,f)
def bp(n,parent):
 p=root+'/'+n
 if E.does_asset_exist(p):a=load(p)
 else:
  f=u.BlueprintFactory();f.set_editor_property('parent_class',parent);a=T.create_asset(n,root,u.Blueprint,f)
 return a,u.get_default_object(a.generated_class())
def done(a):u.BlueprintEditorLibrary.compile_blueprint(a);save(a)
def run():
 old=u.get_default_object(load(root+'/GA_DarkKnightAttack').generated_class())
 attacks=[]
 for name,seq,rate,hit,area in [('Soldier','Attack_01',1.,.35,False),('Raider','Attack_01',1.25,.28,False),('Elite','Attack_02',.75,.8,True)]:
  path=root+'/Animation/A_DK_'+name+'Strike'
  source=load(vendor+'/Animations/Anim_DKM_'+seq)
  clip=load(path) if E.does_asset_exist(path) else L.bake_clip(source,path,0.,source.get_play_length(),rate)
  assert clip
  path=root+'/Animation/AM_DK_'+name+'Strike'
  montage=load(path) if E.does_asset_exist(path) else L.create_recovery_montage(clip,path,hit,min(hit+.25,clip.get_play_length()))
  assert montage and L.ensure_recovery_montage_section(montage)
  ability,cdo=bp('GA_DK_'+name+'Strike',u.UmbraEnemyBasicAttackAbility)
  cdo.set_editor_properties(dict(attack_montage=montage,damage_effect_class=old.get_editor_property('damage_effect_class'),damage_config=old.get_editor_property('damage_config'),hit_radius=300. if area else 240.,area_attack=area));done(ability);attacks.append(ability.generated_class())
 parts=[load(vendor+'/Meshes/Parts/SKM_DKM_'+n) for n in ['Armor','Boots','Gauntlets','Helmet','Pants']]
 mats=[load(vendor+'/Materials/Instances/MI_DKM_'+n) for n in ['Armor','Boots','Gauntlets','Helmet','Pants']]
 for m in mats:report['materials'][m.get_name()]={'vector_parameters':[str(n) for n in u.MaterialEditingLibrary.get_vector_parameter_names(m)],'scalar_parameters':[str(n) for n in u.MaterialEditingLibrary.get_scalar_parameter_names(m)]}
 # Duplicate material instances under the feature folder; keep vendor assets untouched.
 looks=[]
 for family,color in [('Steel',(.12,.17,.22)),('Crimson',(.24,.035,.025)),('Bronze',(.30,.16,.045))]:
  variants=[]
  for finish,factor in [('Clean',1.),('Dark',.55)]:
   palette=[]
   for original in mats:
    path=root+'/Materials/'+original.get_name()+'_'+family+finish
    mat=load(path) if E.does_asset_exist(path) else E.duplicate_asset(original.get_path_name(),path)
    assert mat
    # UE 5.8's setter returns false even after applying; validate the stored value instead.
    u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mat,'Base Color - Part 01',u.LinearColor(color[0]*factor,color[1]*factor,color[2]*factor,1.))
    actual=u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(mat,'Base Color - Part 01')
    assert abs(actual.r-color[0]*factor)<.0001
    save(mat);palette.append(mat)
   variants.append(u.UmbraEnemyAppearance(id=family+finish,pose_mesh=load(vendor+'/Meshes/SKM_DKM_Full'),parts=parts,weapon=load(vendor+'/Meshes/SM_DKM_Sword'),weapon_bone='ik_hand_r',weapon_transform=u.Transform(),part_material_overrides=palette))
  looks.append(variants)
 definitions=[]
 for i,(name,label,hp,power,speed,poise,interval) in enumerate([('Soldier','黑暗剑士',360.,12.,330.,4,1.2),('Raider','黑暗突袭者',240.,10.,440.,3,.9),('Elite','黑暗处刑者',900.,22.,280.,7,2.0)]):
  ai=data('DA_AI_'+name,u.UmbraEnemyAIProfile);ai.set_editor_properties(dict(detection_range=1100.,lose_target_range=1800.,leash_radius=1600.,attack_interval=interval,approach_spread_degrees=45.,repath_interval=.4,stuck_timeout=2.5));save(ai)
  d=data('DA_Enemy_'+name,u.UmbraEnemyDefinition)
  options=[u.UmbraEnemyAttackOption(ability=attacks[i],maximum_range=230. if i<2 else 270.,cooldown=interval,weight=1.)]
  if i==2:options.append(u.UmbraEnemyAttackOption(ability=attacks[0],maximum_range=230.,cooldown=1.3,weight=.4))
  d.set_editor_properties(dict(display_name=label,ai=ai,recovery=load(root+'/DA_DarkKnightRecovery'),animation_class=load(root+'/Animation/ABP_DarkKnight').generated_class(),hit_montage=load(root+'/Animation/AM_DK_Hit'),death_montage=load(root+'/Animation/AM_DK_Death'),physical_poise=poise,magical_tolerance=4,attributes=u.UmbraEnemyAttributes(max_health=hp,attack_power=power,move_speed=speed,armor=10. if i==2 else 0.,health_regen=0.),attacks=options,appearances=looks[i]));save(d);definitions.append(d)
 base,cdo=bp('BP_Enemy_ARPGDarkKnight',u.UmbraARPGEnemyCharacter)
 source=u.get_default_object(load(root+'/BP_Enemy_DarkKnight').generated_class())
 for prop in ['initial_attributes_effect','attack_highlight_material','enemy_growth','loot_table','world_item_class','gold_pickup_class']:cdo.set_editor_property(prop,source.get_editor_property(prop))
 cdo.set_editor_properties(dict(definition=definitions[0],ai_behavior_enabled=True))
 cdo.get_component_by_class(u.UmbraEnemyHealthBarComponent).set_editor_property('widget_class',load('/Game/UI/Enemy/WBP_EnemyHealthBar_01').generated_class())
 audio=cdo.get_component_by_class(u.UmbraAudioComponent);src=source.get_component_by_class(u.UmbraAudioComponent)
 for prop in ['library_override','character_type','default_weapon','foot_contact_steps','hit_surface']:audio.set_editor_property(prop,src.get_editor_property(prop))
 done(base)
 variants=[]
 for name,d in zip(['Soldier','Raider','Elite'],definitions):
  a,c=bp('BP_DK_'+name,base.generated_class());c.set_editor_property('definition',d);done(a);variants.append(a)
 spawner,sc=bp('BP_DarkKnightEncounter',u.UmbraEnemySpawner);sc.set_editor_properties(dict(enemy_class=base.generated_class(),definitions=definitions,count=6,radius=380.,seed=1337));done(spawner)
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
 path=root+'/Maps/L_DarkKnightEncounter'
 if not E.does_asset_exist(path):
  assert level.new_level(path)
  floor=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,-25));floor.static_mesh_component.set_static_mesh(load('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(u.Vector(60,60,.5));floor.set_actor_label('ArenaFloor')
  actors.spawn_actor_from_class(u.PlayerStart,u.Vector(-650,0,100))
  for i,a in enumerate(variants):
   actor=actors.spawn_actor_from_class(a.generated_class(),u.Vector(250,(i-1)*350,100));actor.set_actor_label('Fixed_'+['Soldier','Raider','Elite'][i]);actor.set_editor_property('appearance_seed',100+i)
  actors.spawn_actor_from_class(spawner.generated_class(),u.Vector(800,650,100)).set_actor_label('SeededEncounter_1337')
  actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,500),u.Rotator(pitch=-55,yaw=-30,roll=0));actors.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,300))
 else:assert level.load_level(path)
 assert u.UmbraSkillEditorLibrary.configure_lab_navigation(editor.get_editor_world())
 for a in actors.get_all_level_actors():
  if isinstance(a,u.RecastNavMesh):a.set_editor_property('force_rebuild_on_load',True)
 report['navigation']=[{'class':a.get_class().get_name(),'name':a.get_name(),'bounds':str(a.get_actor_bounds(False))} for a in actors.get_all_level_actors() if isinstance(a,(u.NavMeshBoundsVolume,u.RecastNavMesh))]
 assert level.save_current_level()
 report['result']='passed';report['map']=path
try:run()
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'stage34-assets.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
