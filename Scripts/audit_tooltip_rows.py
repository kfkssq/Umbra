import unreal as u,json
from pathlib import Path
paths=['/Game/UI/CharacterMenu/InventoryMenu/WBP_InventorySlot','/Game/UI/Shop/WBP_TradeItemSlot','/Game/UI/Forge/WBP_ForgeInventorySlot','/Game/UI/Tooltip/WBP_ItemTooltip']
paths += ['/Game/UI/Tooltip/WBP_TooltipAffixEntry','/Game/UI/Tooltip/WBP_TooltipDamageEntry','/Game/UI/Tooltip/WBP_TooltipKeyValueEntry','/Game/UI/Tooltip/WBP_TooltipStatEntry']
r={}
for p in paths:
 b=u.load_asset(p);rows=[]
 for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(b):
  d={'name':w.get_name(),'class':w.get_class().get_name()}
  for prop in ['font','width_override','height_override','min_desired_width','max_desired_width','auto_wrap_text','wrap_text_at','padding','clipping','horizontal_alignment','vertical_alignment','render_transform','desired_size_scale','b_override_width_override','b_override_height_override']:
   try:d[prop]=str(w.get_editor_property(prop))
   except:pass
  if w.slot:
   d['slot']=w.slot.export_text() if hasattr(w.slot,'export_text') else str(w.slot)
   for prop in ['padding','horizontal_alignment','vertical_alignment','size']:
    try:d['slot_'+prop]=str(w.slot.get_editor_property(prop))
    except:pass
  rows.append(d)
 r[p]=rows
Path(u.Paths.project_saved_dir()+'CharacterInventory/readability-audit.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')


