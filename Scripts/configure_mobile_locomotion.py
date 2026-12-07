import unreal as u,json,shutil,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'MobileLocomotion';out.mkdir(exist_ok=True)
project=Path(u.Paths.project_dir())
for f in ['Blueprints/Player/Greystone_AnimBlueprint.uasset','Skills/Greystone/DA_BreachSlash.uasset']:
 shutil.copy2(project/'Content'/f,out/(Path(f).stem+'-before-'+str(int(time.time()))+'.uasset'))
source='/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Blendspaces/Locomotion_BS'
path='/Game/Skills/Greystone/BS_Greystone_CastMovement'
b=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.EditorAssetLibrary.duplicate_asset(source,path)
assert b
params=b.get_editor_property('blend_parameters');params[0].set_editor_property('wrap_input',True);b.set_editor_property('blend_parameters',params)
assert u.EditorAssetLibrary.save_loaded_asset(b,False)
abp=u.load_asset('/Game/Blueprints/Player/Greystone_AnimBlueprint')
ok=u.UmbraSkillEditorLibrary.configure_directional_cast_locomotion(abp,b)
(out/'attempt-graph.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(abp),encoding='utf8')
assert ok
assert u.EditorAssetLibrary.save_loaded_asset(abp,False)
w=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');w.set_editor_property('mobile_cast_move_speed_multiplier',.7)
assert u.EditorAssetLibrary.save_loaded_asset(w,False)
(out/'configured-graph.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(abp),encoding='utf8')
(out/'config.json').write_text(json.dumps(dict(multiplier=w.mobile_cast_move_speed_multiplier,blendspace=b.get_path_name()),indent=2))

