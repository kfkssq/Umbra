import unreal as u,json
from pathlib import Path
bp=u.load_asset('/Game/Asset/Barbar/Blueprints/Projectiles/BP_BarBar_Projectile')
a=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,300))
rows=[]
for c in a.get_components_by_class(u.ActorComponent):
 r=dict(name=c.get_name(),type=c.get_class().get_name())
 for p in ['relative_location','relative_rotation','relative_scale3d','initial_speed','velocity','auto_activate']:
  try:r[p]=str(c.get_editor_property(p))
  except:pass
 if isinstance(c,u.NiagaraComponent):r['asset']=c.get_asset().get_path_name()
 rows.append(r)
out=Path(u.Paths.project_saved_dir())/'SlashWaveVFX';out.mkdir(exist_ok=True)
(out/'barbar-audit.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
(out/'barbar.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
(out/'barbar-skill.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(u.load_asset('/Game/Asset/Barbar/Blueprints/BP_BarBar_Skill_SlashHeavyProj')),encoding='utf8')
u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(a)
