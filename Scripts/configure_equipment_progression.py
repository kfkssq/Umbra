"""UE-only idempotent migration. Keeps old definition IDs/assets; consolidates only future loot entries."""
import unreal as u, json, re, sys, hashlib
from pathlib import Path
root=Path(u.Paths.project_dir());sys.path.insert(0,str(root/'Scripts'))
import equipment_progression_data as d
lib=u.EditorAssetLibrary
weapon_names={getattr(u.UmbraWeaponType,re.sub(r'(?<!^)(?=[A-Z])','_',k).upper()):k for k in d.RATES}
slot_names={getattr(u.UmbraEquipmentSlot,k.upper()):k for k in d.ARMOR_BASE}
out=root/'Saved/EquipmentProgression';out.mkdir(parents=True,exist_ok=True)
report={'version':d.VERSION,'items':[],'saved':[],'missing_sources':[]}

def put(obj,**values):
 for key,value in values.items():obj.set_editor_property(key,value)
 return obj

def save(obj):
 assert lib.save_loaded_asset(obj,False),obj.get_path_name()
 report['saved'].append(obj.get_path_name())

def run():
 catalogs=sorted((root/'Saved/EquipmentImport/Catalog').glob('*/catalog.json'))
 assert catalogs,'Source catalog required; no fabricated weights'
 catalog=catalogs[-1];raw=catalog.read_bytes();data=json.loads(raw)
 source={f"ER_{x['table']}_{x['row_id']}":x for x in data['items']}
 report.update(catalog=str(catalog),sha256=hashlib.sha256(raw).hexdigest(),source_version=data.get('source_version'))
 items=[];profiles={}
 for folder in ['/Game/Items/GeneratedEquipment/V2/Items','/Game/Balance/V1']:
  for path in lib.list_assets(folder,True,False):
   if '/DA_Item_' not in path:continue
   item=u.load_asset(path)
   if not isinstance(item,u.UmbraItemDefinition):continue
   if item.item_category not in (u.UmbraItemCategory.ARMOR,u.UmbraItemCategory.WEAPON):continue
   match=re.search(r'ER_EquipParam(?:Weapon|Protector)_\d+',str(item.definition_id))
   src=source.get(match.group(0)) if match else None
   if match and not src:
    report['missing_sources'].append(path);continue
   record={'path':path,'source':match.group(0) if match else None}
   fields={}
   if src:
    weight=float(src['raw_params']['weight'])
    assert weight>=0 and d.math.isfinite(weight),path
    fields.update(source_weight=weight,weight=d.OVERRIDES.get(match.group(0),{}).get('weight',weight))
    record.update(source_weight=weight,gameplay_weight=fields['weight'])
   if item.weapon:
    # Enum names are stable source categories; two-handed names do not imply slot restrictions.
    kind=weapon_names.get(item.weapon_type)
    assert kind in d.RATES,(path,kind)
    rate=d.RATES[kind]
    assert item.weapon.get_path_name() not in profiles or profiles[item.weapon.get_path_name()][1]==rate
    profiles[item.weapon.get_path_name()]=(item.weapon,rate)
    fields.update(allowed_slots=[u.UmbraEquipmentSlot.MAIN_HAND,u.UmbraEquipmentSlot.OFF_HAND],equipment_template=kind)
    record.update(template=kind,base_attack_rate=rate)
   elif item.item_category==u.UmbraItemCategory.ARMOR:
    assert src,'Armor source required: '+path
    slots=list(item.get_allowed_equipment_slots());assert len(slots)==1,path
    slot=slot_names[slots[0]];template,reason=d.classify_armor(slot,weight,match.group(0))
    armor,mr=d.ARMOR_FACTORS[template];base=d.ARMOR_BASE[slot]
    fields.update(armor=base*armor,magic_resistance=base*mr,scale_intrinsic_magic_resistance=True,equipment_template=template)
    record.update(template=template,reason=reason,armor=base*armor,magic_resistance=base*mr)
   items.append((item,fields));report['items'].append(record)
 assert not report['missing_sources'],report['missing_sources']
 # All source/classification checks complete before writes.
 for item,fields in items:put(item,**fields);save(item)
 for weapon,rate in profiles.values():put(weapon,base_attack_rate=rate);save(weapon)
 # Keep old hand-specific definitions resolvable, but drop one canonical item with both slots.
 for path in ['/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype','/Game/Balance/V1/DA_Loot_Elite','/Game/Balance/V1/DA_Loot_Boss']:
  table=u.load_asset(path)
  if not table:continue
  cats=list(table.categories)
  for cat in cats:
   groups=list(cat.types)
   for group in groups:
    merged={};entries=[]
    for entry in group.templates:
     item=entry.item_definition
     if not item or not item.weapon:entries.append(entry);continue
     key=re.sub(r'_(MainHand|OffHand)$','',str(item.definition_id))
     if key in merged:
      old=merged[key];old.set_editor_property('weight',old.weight+entry.weight)
     else:merged[key]=entry;entries.append(entry)
    group.set_editor_property('templates',entries)
   cat.set_editor_property('types',groups)
  table.set_editor_property('categories',cats);save(table)
 report['result']='passed'
try:
 run()
except Exception as exc:
 report['result']='failed';report['error']=str(exc);raise
finally:
 (out/'assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
