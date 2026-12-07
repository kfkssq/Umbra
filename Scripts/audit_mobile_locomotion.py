import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'MobileLocomotion';out.mkdir(exist_ok=True)
b=u.load_asset('/Game/Blueprints/Player/Greystone_AnimBlueprint')
(out/'graph.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(b),encoding='utf8')
r={}
base='/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/'
for name in ['Blendspaces/Locomotion_BS','Blendspaces/Greystone_Locomotion_BS']:
 a=u.load_asset(base+name)
 r[name]=dict(params=str(a.get_editor_property('blend_parameters')),samples=str(a.get_editor_property('sample_data')))
(out/'blendspaces.json').write_text(json.dumps(r,indent=2),encoding='utf8')
