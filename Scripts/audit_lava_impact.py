import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'LavaImpactHeavy';out.mkdir(exist_ok=True)
b=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy');assert b
(out/'blueprint.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(b),encoding='utf8')
a=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(b.generated_class(),u.Vector())
rows=[]
for c in a.get_components_by_class(u.ActorComponent):
 r=dict(name=c.get_name(),type=c.get_class().get_name())
 if isinstance(c,u.NiagaraComponent):r['asset']=str(c.get_asset())
 for p in ['relative_location','relative_scale3d','auto_activate']:
  try:r[p]=str(c.get_editor_property(p))
  except:pass
 rows.append(r)
(out/'components.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
u.log('ROCK_AUDIT_DONE')

