import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SurvivalPolish';out.mkdir(exist_ok=True)
report={}
for path in ['/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Dash','/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Dash_Wind','/Game/Blueprints/Player/BP_UmbraPlayerCharacter']:
 a=u.load_asset(path);data={'class':a.get_class().get_name() if a else 'missing'}
 if isinstance(a,u.AnimSequence):
  data.update(skeleton=a.get_editor_property('skeleton').get_path_name(),length=a.get_play_length(),root_motion=a.get_editor_property('enable_root_motion'))
 if isinstance(a,u.Blueprint):
  c=u.get_default_object(a.generated_class());m=c.get_editor_property('mesh');data.update(mesh=m.get_editor_property('skeletal_mesh_asset').get_path_name(),anim_class=str(m.get_editor_property('anim_class')))
 report[path]=data
(out/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('SURVIVAL_POLISH_AUDITED')
