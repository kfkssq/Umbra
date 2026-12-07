import unreal as u,json,time,shutil
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ProjectilePrediction';out.mkdir(exist_ok=True)
w=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
shutil.copy2(Path(u.Paths.project_content_dir())/'Skills/Greystone/DA_BreachSlash.uasset',out/('DA-before-'+str(int(time.time()))+'.uasset'))
w.set_editor_property('show_projectile_prediction',True)
if not w.target_indicator_material:w.set_editor_property('target_indicator_material',u.load_asset('/Game/Skills/TargetingPrototype/M_TargetDirection'))
assert u.EditorAssetLibrary.save_loaded_asset(w,False)
(out/'config.json').write_text(json.dumps(dict(enabled=w.show_projectile_prediction,range=w.target_line_length,half_width=w.target_line_half_width,speed=w.projectile_initial_speed,release=w.get_release_delay(),material=str(w.target_indicator_material)),indent=2))
