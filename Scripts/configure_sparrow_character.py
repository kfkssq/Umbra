"""Explicit Sparrow authoring; writes only project-owned Rogue assets, never vendor or Greystone assets."""
import json
from pathlib import Path
import unreal as u

E=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
ROOT='/Game/Characters/Rogue'
SKILLS='/Game/Skills/Rogue'
ANIM='/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'
FX='/Game/ParagonSparrow/FX/Particles/Sparrow/Abilities/'
out=Path(u.Paths.project_saved_dir())/'RogueReview'
out.mkdir(parents=True,exist_ok=True)
def load(path):
    asset=u.load_asset(path)
    assert asset,path
    return asset
def save(asset):
    assert asset.get_path_name().startswith((ROOT,SKILLS)),asset
    if isinstance(asset,u.Blueprint):u.BlueprintEditorLibrary.compile_blueprint(asset)
    assert E.save_loaded_asset(asset,False)
def copy(source,dest):
    asset=u.load_asset(dest) if E.does_asset_exist(dest) else E.duplicate_asset(source,dest)
    assert asset,dest
    return asset
def tag(value):
    result=u.GameplayTag();result.import_text('(TagName="'+value+'")');return result
def create(path,cls,factory):
    return load(path) if E.does_asset_exist(path) else T.create_asset(path.rsplit('/',1)[1],path.rsplit('/',1)[0],cls,factory)
def montage(name,source,loops=1):
    anim=load(ANIM+source)
    factory=u.AnimMontageFactory();factory.set_editor_properties(dict(source_animation=anim,target_skeleton=anim.get_editor_property('skeleton')))
    result=create(SKILLS+'/AM_'+name,u.AnimMontage,factory)
    assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(result,anim,loops)
    save(result);return result

assert u.UmbraSkillEditorLibrary.create_sparrow_anim_blueprint()
primary=montage('Primary','Primary_Fire_Med')
fast=montage('RapidFire','Primary_Fire_Fast',3)
penetrate=montage('PenetratingShot','RMB_Fire')
assert u.UmbraSkillEditorLibrary.configure_sparrow_penetrating_montage(penetrate,load(ANIM+'RMB_Drawback'),load(ANIM+'RMB_Fire'))
save(penetrate)
rain=montage('ArrowRain','Q_Ability')

rules=load('/Game/Balance/V1/DA_DamageRules')
arrowmesh=load('/Game/ParagonSparrow/FX/Meshes/Heroes/Sparrow/Abilities/SM_Sparrow_Arrow')
base=load('/Game/Skills/Greystone/DA_BreachSlash')
defs=[]
settings=[('RapidFire','连射',u.UmbraSkillExecution.RAPID_FIRE,fast,.20,1.2,4.,'连续射出三支箭；每支箭独立命中，移动可中止后续射击。'),
          ('PenetratingShot','穿透射击',u.UmbraSkillExecution.PENETRATING_SHOT,penetrate,.68,1.,6.,'短暂拉弓后射出贯穿箭，每个敌人最多命中一次；障碍会阻挡箭矢。'),
          ('ArrowRain','箭雨',u.UmbraSkillExecution.ARROW_RAIN,rain,.45,1.,10.,'朝鼠标指定区域发射一轮箭雨；发射后移动不取消落箭，每个敌人结算一次伤害。')]
for i,(name,title,execution,am,strike,rate,cd,desc) in enumerate(settings):
    factory=u.DataAssetFactory();factory.set_editor_property('data_asset_class',u.UmbraSweepDefinition)
    d=create(SKILLS+'/DA_'+name,u.UmbraSweepDefinition,factory)
    # Copy only the common GAS growth/enchantment contract, not sword mechanics or presentation.
    for prop in ['damage','damage_effect','base_hit_damage','enchantment_damage','enchantment_conversion_share','enchantment_extra_ap']:
        d.set_editor_property(prop,base.get_editor_property(prop))
    d.set_editor_properties(dict(skill_id=name,display_name=title,description=desc,execution=execution,
        montage=am,strike_time=strike,play_rate=rate,cooldown_seconds=cd,cooldown_tag=tag('Cooldown.Skill.'+name),
        resource_cost=0.,use_level_damage=True,base_damage_is_cast_total=False,
        targeted_direction=True,quick_cast=True,target_line_length=1400.,target_line_half_width=12.,
        radius=320.,arc_degrees=360.,height_tolerance=220.,cast_socket='BowEmitterSocket',
        projectile_mesh=arrowmesh,projectile_initial_speed=2400.,projectile_max_speed=2400.,projectile_acceleration=0.,
        projectile_turn_rate=0.,projectile_lifetime=1.,projectile_radius=6.,projectile_mesh_scale=u.Vector(1,1,1),
        arrow_count=3,arrow_interval=.5,rain_delay=.5,
        impact_effect=load(FX+'Primary/FX/P_Sparrow_Primary_Ballistic_HitPlayer')))
    if name=='ArrowRain':
        d.set_editor_properties(dict(strike_effect=load(FX+'RainOfArrows/FX/P_RainofArrows'),active_effect=load(FX+'RainOfArrows/FX/P_RainArrowsTarget')))
    icon='/Game/ParagonSparrow/UI/Icons/Abilities/'
    # Vendor icons are selected by their actual asset names below; no Greystone icon fallback.
    icons=[p for p in E.list_assets('/Game/ParagonSparrow',True,False) if 'icon' in p.lower() and ('ability' in p.lower() or 'skill' in p.lower())]
    if icons:
        candidates=[p for p in icons if isinstance(u.load_asset(p),u.Texture2D)]
        if candidates:d.set_editor_property('icon',load(candidates[min(i,len(candidates)-1)]))
    if not d.icon:
        d.set_editor_property('icon',load('/Game/Asset/Icons/flat_skills_icons_no_color/rogue_assassin/rogue_'+['07','08','09'][i]))
    save(d);defs.append(d)

attackbp=copy('/Game/Blueprints/Abilities/Attack/GA_BasicAttack',SKILLS+'/GA_SparrowBasicAttack')
attack=u.get_default_object(attackbp.generated_class())
damage=attack.get_editor_property('damage_config');typed=damage.get_editor_property('typed')
typed.set_editor_property('channels',[u.UmbraAttackDamageChannel(type=u.UmbraWeaponDamageType.PIERCING,attack_power_coefficient=1.)])
damage.set_editor_property('typed',typed)
attack.set_editor_properties(dict(attack_montages=[primary],high_speed_attack_montages=[primary],enable_high_speed_attack_mode=False,
    arrow_definition=defs[0],damage_config=damage,base_attack_interval=1.,attack_windup_ratio=.3,
    visual_strike_time_overrides={primary:.3},hit_detection_socket_name='BowEmitterSocket',hit_detection_start_socket_name='None'))
save(attackbp)
playerbp=copy('/Game/Blueprints/Player/BP_UmbraPlayerCharacter',ROOT+'/BP_Sparrow')
player=u.get_default_object(playerbp.generated_class())
player.mesh.set_skeletal_mesh_asset(load('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Skins/Rogue/Meshes/Sparrow_Rogue'))
player.mesh.set_editor_property('override_materials', [])
player.mesh.set_anim_instance_class(load(ROOT+'/ABP_Sparrow').generated_class())
player.set_editor_properties(dict(primary_attack_range=1100.,require_primary_attack_sight=True,death_animation=load(ANIM+'Death_Fwd')))
player.audio_events.set_editor_properties(dict(character_type='Sparrow',default_weapon=u.UmbraWeaponType.BOW,foot_contact_steps=True))
save(playerbp)
statebp=copy('/Game/Blueprints/Player/BP_UmbraPlayerState',ROOT+'/BP_SparrowPlayerState')
state=u.get_default_object(statebp.generated_class())
slots=list(state.initial_skill_slots)
for i in range(6):
    slots[i]=u.UmbraSkillSlot(definition=defs[i] if i<3 else None,input_tag=tag('Input.Skill.'+['One','Two','Three','Four','Five','Six'][i]),key_label=str(i+1))
state.set_editor_properties(dict(character_display_name='Sparrow',character_class_name='游侠',initial_abilities=[attackbp.generated_class()],initial_skill_slots=slots))
# Never play a Greystone-skeleton montage on Sparrow. Shared dash movement/charges remain unchanged.
state.survival_component.set_editor_property('dash_montage',None)
save(statebp)
modebp=copy('/Game/Blueprints/Core/BP_UmbraGameMode',ROOT+'/BP_SparrowGameMode')
mode=u.get_default_object(modebp.generated_class())
mode.set_editor_properties(dict(default_pawn_class=playerbp.generated_class(),player_state_class=statebp.generated_class()))
save(modebp)
map_path=ROOT+'/Maps/L_SparrowPrototype'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
exists=E.does_asset_exist(map_path)
assert level.load_level(map_path if exists else '/Game/Maps/L_Prototype')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode',modebp.generated_class())
assert level.save_current_level() if exists else u.EditorLoadingAndSavingUtils.save_map(world,map_path)
report={'mode':modebp.get_path_name(),'player':playerbp.get_path_name(),'state':statebp.get_path_name(),
        'skills':[d.get_path_name() for d in defs],'costs':'zero during animation iteration, matching current Greystone',
        'next_steps':['run ordered retarget/presentation authoring','run Sparrow combat/parity and shared survival smoke'],
        'validation_report':'See Docs/SparrowImplementation.md and Saved/RogueReview test reports; authoring is not validation.'}
(out/'character-configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('SPARROW_CHARACTER_CONFIGURED')
