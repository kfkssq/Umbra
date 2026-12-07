"""UE-only Sparrow audio and starter equipment; append central sound families without replacing others."""
import unreal as u,json
from pathlib import Path
E=u.EditorAssetLibrary
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):assert E.save_loaded_asset(a,False)
lib=load('/Game/Asset/Audio/Libraries/DA_Audio_Default')
rows=[e for e in lib.events if not (e.event==u.UmbraAudioEvent.DAMAGE_IMPACT and e.match.damage_form==u.UmbraDamageAudioForm.ARROW) and str(e.match.character_type)!='Sparrow']
att=load('/Game/Skills/Greystone/Audio/Damage/ATT_DamageImpact')
sounds=[]
for material,surface in [('Flesh',u.PhysicalSurface.SURFACE_TYPE_DEFAULT),('Flesh',u.PhysicalSurface.SURFACE_TYPE1),('Metal',u.PhysicalSurface.SURFACE_TYPE2),('Wood',u.PhysicalSurface.SURFACE_TYPE3)]:
 clips=[load(f'/Game/Asset/BattleSoundLibrary/Battle/Bow___Arrow/Arrow_On_{material}/{material}/Arrow_On_{material}_{material}_{i}') for i in range(1,6)]
 context=u.UmbraAudioContext(damage_form=u.UmbraDamageAudioForm.ARROW,surface=surface)
 row=u.UmbraAudioEntry(event=u.UmbraAudioEvent.DAMAGE_IMPACT,category=u.UmbraAudioCategory.COMBAT,match=context,sounds=clips,spatial=True,volume=.9,cooldown=.04,global_cooldown=.015,attenuation=att)
 rows.append(row);sounds.extend(a.get_path_name() for a in clips)
for event,voice in [(u.UmbraAudioEvent.HURT,'Pain'),(u.UmbraAudioEvent.DEATH,'Death'),(u.UmbraAudioEvent.ATTACK_VOICE,'Ability_Primary_Fire'),(u.UmbraAudioEvent.CRITICAL_VOICE,'Ability_Primary_Fire')]:
 clip=load('/Game/ParagonSparrow/Audio/Cues/Sparrow_Effort_'+voice)
 rows.append(u.UmbraAudioEntry(event=event,category=u.UmbraAudioCategory.CHARACTER,match=u.UmbraAudioContext(character_type='Sparrow'),sounds=[clip],spatial=True,volume=.65,cooldown=.8,global_cooldown=.1,attenuation=att))
lib.set_editor_property('events',rows);save(lib)
for name,voice in [('RapidFire','Ability_Primary_Fire'),('PenetratingShot','Ability_RMB_Draw'),('ArrowRain','Ability_Q_Fire')]:
 d=load('/Game/Skills/Rogue/DA_'+name)
 if name=='ArrowRain':d.set_editor_property('target_indicator_material',load('/Game/Skills/Greystone/DA_LeapSlam').target_indicator_material)
 d.set_editor_properties(dict(damage_audio=u.UmbraDamageAudioDescriptor(form=u.UmbraDamageAudioForm.ARROW),skill_attenuation=att,
   cast_voice=load('/Game/ParagonSparrow/Audio/Cues/Sparrow_Effort_'+voice),
   strike_sound=load('/Game/Asset/BattleSoundLibrary/Battle/Bow___Arrow/Arrow_Shot/Arrow_Shot_1')))
 save(d)
# Keep the shared school-preview kit, and add a real generated bow through the existing inventory path.
table=load('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
templates=[t.item_definition for c in table.categories for g in c.types for t in g.templates if t.weight>0 and t.item_definition]
source=next((i for i in templates if i.weapon_type==u.UmbraWeaponType.BOW),None)
if source is None:
 source=next(i for i in templates if i.weapon and i.item_category==u.UmbraItemCategory.WEAPON)
path='/Game/Characters/Rogue/Items/DA_StarterBow'
bow=load(path) if E.does_asset_exist(path) else E.duplicate_asset(source.get_path_name(),path)
bow.set_editor_properties(dict(definition_id='Rogue.StarterBow',display_name='游侠练习弓',item_level=1,requirements=u.UmbraPrimaryValues(),generation_profile=load('/Game/Balance/StarterPreview/DA_Profile_Plain'),equipping_enabled=True))
profile_path='/Game/Characters/Rogue/Items/DA_BowProfile'
profile=load(profile_path) if E.does_asset_exist(profile_path) else E.duplicate_asset(source.weapon.get_path_name(),profile_path)
damage=profile.damage
channels=list(damage.channels)
physical=next(c for c in channels if c.type in [u.UmbraWeaponDamageType.SLASHING,u.UmbraWeaponDamageType.BLUNT,u.UmbraWeaponDamageType.PIERCING])
physical.set_editor_property('type',u.UmbraWeaponDamageType.PIERCING)
damage.set_editor_property('channels',[physical])
profile.set_editor_property('damage',damage);save(profile)
bow.set_editor_properties(dict(weapon_type=u.UmbraWeaponType.BOW,weapon=profile,allowed_slots=[u.UmbraEquipmentSlot.MAIN_HAND],
 icon=load('/Game/Asset/fantasy_gui_4/textures/icons/items/fg4_icons_bow'),world_drop_mesh=None,world_drop_skeletal_mesh=None,
 affix_roll_configs=[],attribute_bonuses=[],damage_bonuses=[],primary_bonuses=u.UmbraPrimaryValues()))
save(bow)
bp=load('/Game/Characters/Rogue/BP_SparrowPlayerState');state=u.get_default_object(bp.generated_class())
state.set_editor_property('initial_inventory_items',[bow]+[i for i in state.initial_inventory_items if i!=bow])
u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
out=Path(u.Paths.project_saved_dir())/'RogueReview'
(out/'presentation.json').write_text(json.dumps({'arrow_sounds':sounds,'starter_bow':bow.get_path_name(),'rows':len(rows)},ensure_ascii=False,indent=2),encoding='utf8')
u.log('SPARROW_PRESENTATION_CONFIGURED')
