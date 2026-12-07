"""Fresh-process readback of saved visuals and untouched gameplay/audio/source packages."""
import unreal as u, json, re, hashlib
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill1Schools'
record=json.loads((out/'configuration.json').read_text(encoding='utf8'))
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
def stable(s):return re.sub(r'0x[0-9A-Fa-f]+','ADDRESS',s)
for k,v in record['preserved'].items():assert stable(str(d.get_editor_property(k)))==stable(v),k
for p,h in record['source_hashes'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
rows=[]
for school,style in d.projectile_school_visuals.items():
 assert style.visual_class and style.reference_width>0
 fx=u.get_default_object(style.visual_class).get_editor_property('Projectile')
 assert fx
 report=u.UmbraSkillEditorLibrary.filter_wave_emitters(fx,[])
 rows.append(dict(school=str(school),prefab=style.visual_class.get_path_name(),system=fx.get_path_name(),rotation=str(style.rotation),reference_width=style.reference_width,enabled_emitters=report.count('enabled=1')))
assert u.UmbraWeaponDamageType.FIRE not in d.projectile_school_visuals
assert u.UmbraWeaponDamageType.SHADOW in d.projectile_school_visuals
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Asset/Barbar/Maps/Showcase')
actors=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 row=dict(label=a.get_actor_label(),cls=a.get_class().get_path_name(),components=[])
 for comp in a.get_components_by_class(u.NiagaraComponent):
  row['components'].append(dict(name=comp.get_name(),asset=comp.get_asset().get_path_name() if comp.get_asset() else None,transform=str(comp.get_world_transform())))
 actors.append(row)
(out/'barbar-showcase.json').write_text(json.dumps(actors,indent=2),encoding='utf8')
(out/'verification.json').write_text(json.dumps(dict(result='passed',preserved_fields=len(record['preserved']),source_hashes_unchanged=True,rows=rows),indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
