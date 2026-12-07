import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RoguePreviewRepair'
out.mkdir(exist_ok=True)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
report={}
for path in ['/Game/UI/HeroPortrait/BP_HerorPortraitCapture','/Game/UI/HeroPortrait/BP_CharacterFullBodyPreview','/Game/Characters/Rogue/BP_Sparrow']:
 bp=u.load_asset(path)
 a=actors.spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,-100000),transient=True)
 rows=[]
 for c in a.get_components_by_class(u.ActorComponent):
  row={'name':c.get_name(),'class':c.get_class().get_name()}
  for p in ['skeletal_mesh_asset','animation_data','animation_mode','anim_class','override_materials','relative_location','relative_rotation','relative_scale3d','texture_target','fov_angle','intensity','show_flag_settings']:
   try:row[p]=str(c.get_editor_property(p))
   except Exception:pass
  rows.append(row)
 report[path]=rows
 actors.destroy_actor(a)
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
