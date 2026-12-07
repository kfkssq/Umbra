import unreal as u
from pathlib import Path
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_property('orbit_fire_rotation',u.Rotator(pitch=-90,yaw=0,roll=0))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
exec(compile((Path(u.Paths.project_dir())/'Scripts/smoke_original_fire_orbit.py').read_text(encoding='utf8'),'smoke_original_fire_orbit.py','exec'))
