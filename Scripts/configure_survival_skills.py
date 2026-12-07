"""UE-only survival skill authoring. Preserves existing skills and supplier assets."""
import unreal as u, json, shutil, datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SurvivalSkills';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 src=root/'Content'/(a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert E.save_loaded_asset(a,False)
def create(path,cls,factory):
 return load(path) if E.does_asset_exist(path) else T.create_asset(path.rsplit('/',1)[1],path.rsplit('/',1)[0],cls,factory)
def tag(s):
 t=u.GameplayTag();t.import_text('(TagName="'+s+'")');return t
psbp=load('/Game/Blueprints/Player/BP_UmbraPlayerState');ps=u.get_default_object(psbp.generated_class())
slots=list(ps.initial_skill_slots);before=[str(s.definition) for s in slots[:6]]
for i in [6,7]:
 if len(slots)>i:assert not slots[i].definition or str(slots[i].definition.skill_id) in ['HealingPotion','BlinkDash'],'Occupied survival slot'
survival=ps.survival_component
survival.set_editor_properties(dict(potion_capacity=4,potion_heal_fraction=.35,potion_refill_seconds=30.,fire_dash_effect=load('/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Dash_Fire'),fire_blink_effect=load('/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Blink_Fire')))
survival.set_editor_property('pickup_sound',load('/Game/Asset/Audio/Asset/Loot/Pickup'))
survival.set_editor_property('drink_sound',load('/Game/Asset/Audio/Asset/Loot/Pickup'))
survival.set_editor_property('fire_dash_sound',load('/Game/Skills/Survival/Audio/SW_FireDash_Ignite'))
imc=load('/Game/Input/IMC_Default');pbp=load('/Game/Blueprints/Player/BP_UmbraPlayerCharacter');player=u.get_default_object(pbp.generated_class())
bindings=list(player.ability_input_actions)
settings=[('HealingPotion','治疗药水','R','R',u.UmbraSkillExecution.HEALING_POTION,'/Game/Asset/fantasy_gui_4/textures/icons/gold/fg4_iconsGold_potion'),('BlinkDash','闪烁冲刺','SpaceBar','空格',u.UmbraSkillExecution.BLINK_DASH,'/Game/UI/Icons/EldenRing/T_Skill_LeapSlam_ER08400')]
defs=[]
for i,(name,title,keyname,label,execution,icon) in enumerate(settings,6):
 d=create('/Game/Skills/Survival/DA_'+name,u.UmbraSweepDefinition,u.DataAssetFactory())
 d.set_editor_properties(dict(skill_id=name,display_name=title,execution=execution,resource_cost=0.,cooldown_seconds=5. if i==7 else .1,cooldown_tag=tag('Cooldown.Skill.'+name),icon=load(icon),dash_distance=500.,dash_duration=.18))
 save(d);defs.append(d)
 action=create('/Game/Input/IA_'+name,u.InputAction,u.InputAction_Factory());action.set_editor_property('value_type',u.InputActionValueType.BOOLEAN);save(action)
 key=u.Key();key.import_text(keyname)
 # Space intentionally replaces the template's jump binding. R is reserved for potion.
 for m in list(imc.get_editor_property('default_key_mappings').get_editor_property('mappings')):
  if str(m.key.get_editor_property('key_name'))==keyname:imc.unmap_key(m.action,key)
 imc.unmap_all_keys_from_action(action);imc.map_key(action,key)
 bindings=[b for b in bindings if b.input_action!=action];bindings.append(u.UmbraTaggedInputAction(input_action=action,input_tag=tag('Input.Utility.'+name)))
 while len(slots)<=i:slots.append(u.UmbraSkillSlot())
 slots[i]=u.UmbraSkillSlot(definition=d,input_tag=tag('Input.Utility.'+name),key_label=label)
player.set_editor_property('ability_input_actions',bindings);ps.set_editor_property('initial_skill_slots',slots)
save(imc)
for bp in [pbp,psbp]:u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
assert u.UmbraSkillEditorLibrary.configure_warrior_skill_bar(),'extend existing skill row'
bar=load('/Game/UI/Skills/WBP_SkillBar')
for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bar):
 if isinstance(w,u.UmbraSkillSlotWidget) and w.slot_index in [6,7]:
  w.set_editor_properties(dict(preview_icon=defs[w.slot_index-6].icon,preview_key_label=settings[w.slot_index-6][3],preview_resource_cost=0.))
u.BlueprintEditorLibrary.compile_blueprint(bar);save(bar)

# Project-owned material: deep red glass-like body with a brighter rim, readable from the top-down camera.
m=create('/Game/Skills/Survival/M_PotionRuby',u.Material,u.MaterialFactoryNew());ME=u.MaterialEditingLibrary;ME.delete_all_material_expressions(m)
c=ME.create_material_expression(m,u.MaterialExpressionConstant3Vector,-400,0);c.set_editor_property('constant',u.LinearColor(.5,.002,.009,1));ME.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR)
glow=ME.create_material_expression(m,u.MaterialExpressionConstant3Vector,-400,120);glow.set_editor_property('constant',u.LinearColor(1.8,.004,.014,1));ME.connect_material_property(glow,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
r=ME.create_material_expression(m,u.MaterialExpressionConstant,-400,240);r.set_editor_property('r',.16);ME.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
ME.recompile_material(m);save(m)
factory=u.BlueprintFactory();factory.set_editor_property('parent_class',u.UmbraPotionPickup)
pickup=create('/Game/Skills/Survival/BP_HealthPotionPickup',u.Blueprint,factory);cdo=u.get_default_object(pickup.generated_class())
cdo.mesh.set_static_mesh(load('/Engine/BasicShapes/Sphere'));cdo.mesh.set_material(0,m)
cdo.neck.set_static_mesh(load('/Engine/BasicShapes/Cylinder'))
u.BlueprintEditorLibrary.compile_blueprint(pickup);save(pickup)
enemy=load('/Game/Blueprints/Enemies/BP_Enemy_Melee_01');ecdo=u.get_default_object(enemy.generated_class());ecdo.set_editor_properties(dict(potion_pickup_class=pickup.generated_class(),potion_drop_chance=.15));u.BlueprintEditorLibrary.compile_blueprint(enemy);save(enemy)
assert before==[str(s.definition) for s in list(ps.initial_skill_slots)[:6]]
(out/'configuration.json').write_text(json.dumps({'slots':[6,7],'keys':['R','SpaceBar'],'unchanged_first_six':before,'backup':str(backup),'pickup':pickup.get_path_name()},ensure_ascii=False,indent=2),encoding='utf8')
u.log('SURVIVAL_CONFIGURED')
exec(compile((root/'Scripts/audit_survival_skills.py').read_text(encoding='utf8'),'audit_survival_skills.py','exec'))
