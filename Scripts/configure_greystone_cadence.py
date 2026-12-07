"""UE 5.8 only. Modify skill-one timing opt-in and its montage blend durations."""
import unreal as u
import json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GreystoneCadence';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');m=d.montage
fields=['play_rate','strike_time','windup_end_time','windup_duration','resource_cost','cooldown_seconds','damage','projectile_initial_speed','projectile_max_speed','projectile_lifetime','projectile_visual_class','cast_while_moving']
before={k:str(d.get_editor_property(k)) for k in fields}
previous={'enabled':d.scale_cast_with_attack_speed,'minimum':str(d.cast_phase_minimum_seconds),'blend':{k:m.get_editor_property(k).get_editor_property('blend_time') for k in ['blend_in','blend_out']}}
d.set_editor_properties(dict(scale_cast_with_attack_speed=True,cast_phase_minimum_seconds=u.Vector(.16,.06,.12)))
for k in ['blend_in','blend_out']:
    blend=m.get_editor_property(k);blend.set_editor_property('blend_time',.06);m.set_editor_property(k,blend)
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
assert u.EditorAssetLibrary.save_loaded_asset(m,False)
(out/'configuration.json').write_text(json.dumps({'previous':previous,'preserved':before,'phases':{str(s):str(d.get_cast_phase_durations(s)) for s in [1,2,10]}},indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
