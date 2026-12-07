import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TeleportSkill'
u.EditorLoadingAndSavingUtils.load_map('/Game/Asset/TeleportationFX/Map/Overview')
rows=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if 'Teleport' not in a.get_class().get_name():continue
 row=dict(label=a.get_actor_label(),name=a.get_name(),cls=a.get_class().get_path_name(),location=str(a.get_actor_location()))
 for p in ['Niagara','End_Teleport','Scale_Niagara','Color Teleport','Asset']:
  try:row[p]=str(a.get_editor_property(p))
  except Exception as e:row[p]=str(e)
 rows.append(row)
(out/'overview-instances.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');u.log('OVERVIEW_AUDIT_DONE')
