"""Inspect saved widget parents/stat bindings and live focus HUD text; no screenshots."""
import unreal as u,json,runpy
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'FocusHUD';out.mkdir(exist_ok=True)
rows=[]
for path in ['/Game/UI/HUD/WBP_CombatHUD','/Game/UI/HUD/StatsPanel/WBP_StatsPanel','/Game/UI/HUD/StatsPanel/WBP_AttackSpeed','/Game/UI/HUD/StatsPanel/WBP_CriticalHitChance']:
 bp=u.load_asset(path)
 if not bp:continue
 (out/(bp.get_name()+'.txt')).write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
 row=dict(path=path,native_panel=isinstance(u.get_default_object(bp.generated_class()),u.UmbraCharacterStatsPanel),native_entry=isinstance(u.get_default_object(bp.generated_class()),u.UmbraStatEntry),widgets=[])
 for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
  item=dict(name=w.get_name(),cls=w.get_class().get_path_name())
  for k in ['stat','stat_value_text','text','display_value']:
   try:item[k]=str(w.get_editor_property(k))
   except Exception:pass
  row['widgets'].append(item)
 rows.append(row)
(out/'assets.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
def read_hud(world):
 values=[]
 hud=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True) if w.get_class().get_name()=='WBP_CombatHUD_C')
 for key in ['WBP_AttackSpeed','WBP_CriticalHitChance']:
  widget=u.UmbraSkillEditorLibrary.find_presentation_widget(hud,'WBP_PlayerHUDGroup.WBP_StatsPanel.'+key)
  assert widget,key
  row=dict(widget=widget.get_path_name())
  for name in ['statValue','StatValueText']:
   text=u.UmbraSkillEditorLibrary.find_presentation_widget(widget,name)
   if isinstance(text,u.TextBlock):row[name]=str(text.get_text())
  try:row['display_value']=str(widget.get_editor_property('display_value'));row['stat']=str(widget.get_editor_property('stat'))
  except Exception:pass
  values.append(row)
 return values
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/smoke_focus_attack_speed.py'),init_globals={'READ_HUD':read_hud,'REVIEW_OUTPUT':'FocusHUD'})
