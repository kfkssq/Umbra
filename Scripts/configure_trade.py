"""Configure the existing shop and merchant through Unreal; no binary file edits."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterInventory'
assert u.UmbraSkillEditorLibrary.configure_trade_ui()
root='/Game/Items/GeneratedEquipment/V2/Items'
paths=sorted(u.EditorAssetLibrary.list_assets(root,recursive=False,include_folder=False))
weapons=[];armor=[];weapon_types=set();armor_slots=set();armor_extra=[]
for path in paths:
 if len(weapons)>=5 and len(armor)>=4:break
 if 'EquipParamWeapon_' not in path and 'EquipParamProtector_' not in path:continue
 d=u.load_asset(path)
 if not isinstance(d,u.UmbraItemDefinition):continue
 if d.item_category==u.UmbraItemCategory.WEAPON and len(weapons)<5 and str(d.weapon_type) not in weapon_types:
  weapons.append(d);weapon_types.add(str(d.weapon_type))
 if d.item_category==u.UmbraItemCategory.ARMOR:
  key=str(d.allowed_slots)
  if key not in armor_slots:armor.append(d);armor_slots.add(key)
  else:armor_extra.append(d)
assert len(weapons)==5 and armor_extra
armor=(armor+armor_extra)[:5];assert len(armor)==5
accessory_paths=sorted(p for p in u.EditorAssetLibrary.list_assets('/Game/Items/NativeAccessoriesV1/Items',recursive=False,include_folder=False) if 'EquipParamAccessory_' in p)
relics=[u.load_asset(p) for p in accessory_paths[:5]]
stone_paths=sorted(p for p in u.EditorAssetLibrary.list_assets('/Game/Items/NativeAccessoriesV1/Items',recursive=False,include_folder=False) if 'EquipParamGoods_' in p)
stones=[u.load_asset(p) for p in stone_paths]
assert len(stones)==19 and all(d.item_category==u.UmbraItemCategory.MATERIAL for d in stones)
gold=u.load_asset('/Game/Items/Currency/DA_Gold');rows=[];report=[]
for d,q in [(d,1) for d in weapons+armor+relics]+[(gold,10000)]+[(d,20) for d in stones]:
 r=u.UmbraMerchantStockRow();r.set_editor_properties(dict(definition=d,quantity=q));rows.append(r)
 report.append(dict(path=d.get_path_name(),name=str(d.display_name),quantity=q,category=str(d.item_category)))
bp=u.load_asset('/Game/Blueprints/Services/BP_GideonMerchant');cls=u.EditorAssetLibrary.load_blueprint_class('/Game/Blueprints/Services/BP_GideonMerchant');defaults=u.get_default_object(cls)
defaults.set_editor_property('initial_stock',rows);defaults.set_editor_property('replicates',True)
u.BlueprintEditorLibrary.compile_blueprint(bp)
assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
(out/'trade-catalog.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('TRADE_CONFIGURED: 5 weapons, 5 armor, 5 relics, 10000 gold, 19 stone kinds x20')
