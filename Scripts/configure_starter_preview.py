"""UE: isolated starter school/numeric preview kit; normal loot remains unchanged."""
import unreal as u,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir())/'Scripts'))
ROOT='/Game/Balance/StarterPreview'
T=u.AssetToolsHelpers.get_asset_tools();u.EditorAssetLibrary.make_directory(ROOT)
changed=[]
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def save(o):
 assert u.EditorAssetLibrary.save_loaded_asset(o,False);changed.append(o.get_path_name());return o
def clone(name,source):
 path=ROOT+'/'+name
 return u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else T.duplicate_asset(name,ROOT,source)
base=u.load_asset('/Game/Balance/V1/DA_Generation_Equipment')
# A single chosen formal tier and rarity make comparisons repeatable in purpose,
# while actual values still use the normal generator and are saved on the instance.
def profile(name,affix=None):
 b=clone('DA_Balance_'+name,base.balance)
 bands=list(b.bands)
 for band in bands:put(band,tier_weights=[0.,0.,100.,0.,0.,0.],rarity_weights=[0.,100.,0.,0.] if affix else [100.,0.,0.,0.])
 put(b,bands=bands);save(b)
 p=clone('DA_Profile_'+name,base)
 pool=base.pool
 if affix:
  pool=clone('DA_Pool_'+name,base.pool)
  put(pool,entries=[put(u.UmbraAffixPoolEntry(),affix=affix,weight=1.)]);save(pool)
 put(p,balance=b,pool=pool,minimum_level=1,maximum_level=1);return save(p)
plain=profile('Plain')
table=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
items=[t.item_definition for c in table.categories for g in c.types for t in g.templates if t.weight>0 and t.item_definition]
S=u.UmbraEquipmentSlot
sources={s:next(i for i in items if i.item_category==u.UmbraItemCategory.ARMOR and s in i.get_allowed_equipment_slots()) for s in [S.HEAD,S.CHEST,S.HANDS,S.LEGS]}
kit=[]
def item(name,source,label,slots,p):
 a=clone('DA_Item_'+name,source)
 put(a,definition_id='StarterPreview.'+name,display_name='[验证] '+label,item_level=1,requirements=u.UmbraPrimaryValues(),allowed_slots=slots,generation_profile=p,affix_roll_configs=[],attribute_bonuses=[],damage_bonuses=[],primary_bonuses=u.UmbraPrimaryValues(),source_rarity=-1,equipping_enabled=True)
 save(a);kit.append(a);return a
# Six input slots x six schools; one-slot definitions make each test explicit.
for element,cn in zip(['Fire','Lightning','Cold','Radiant','Poison','Shadow'],['火焰','雷电','寒冷','光耀','毒素','暗影']):
 source=next(i for i in items if 'SchoolPilot_Sword'+element+'_MainHand' in i.get_name())
 for slot,key,label in [(S.MAIN_HAND,'MainHand','技能1·主手'),(S.OFF_HAND,'OffHand','技能2·副手')]:
  item(key+element,source,cn+'·'+label,[slot],plain)
 for slot,key,label in [(S.HEAD,'Head','技能3·头'),(S.CHEST,'Chest','技能4·胸'),(S.HANDS,'Hands','技能5·手'),(S.LEGS,'Legs','技能6·腿')]:
  kind='Resistance' if slot==S.CHEST else 'Damage'
  affix=u.load_asset('/Game/Balance/V1/DA_Affix_'+element+kind);assert affix
  item(key+element,sources[slot],cn+'·'+label,[slot],profile(kind+element,affix))
assert len(kit)==36
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState');state=u.get_default_object(bp.generated_class())
# Preserve the separately authored evade verification set when regenerating skill samples.
talismans=[a for a in state.initial_inventory_items if a and 'DA_Item_EvadeTalisman' in a.get_name()]
put(state,initial_inventory_items=kit+talismans)
u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
out=Path(u.Paths.project_saved_dir())/'StarterPreview';out.mkdir(exist_ok=True)
(out/'assets.json').write_text(json.dumps(dict(kit=[a.get_path_name() for a in kit],total=len(state.initial_inventory_items),saved=changed),ensure_ascii=False,indent=2),encoding='utf-8')
u.log('STARTER_PREVIEW_SAVED '+str(len(kit)))
