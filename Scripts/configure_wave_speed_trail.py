"""Match flight to the start of the montage's recovery blend and widen the world-space ribbon."""
import unreal as u,json,shutil,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SlashWaveVFX'
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');fx=u.load_asset('/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly')
fields=['damage','strike_time','play_rate','windup_duration','windup_end_time','target_line_length','target_line_half_width','resource_cost']
before={k:str(d.get_editor_property(k)) for k in fields}
for rel in ['DA_BreachSlash','FX/NS_SlashWave_ArcOnly']:
 shutil.copy2(Path(u.Paths.project_content_dir())/('Skills/Greystone/'+rel+'.uasset'),out/(rel.split('/')[-1]+'-before-speed-trail-'+str(int(time.time()))+'.uasset'))
remaining=(d.montage.get_play_length()-d.strike_time)/d.play_rate
blend=d.montage.get_editor_property('blend_out').get_editor_property('blend_time')
flight=remaining-blend
assert .2<flight<2
speed=d.target_line_length/flight
old_speed=d.projectile_initial_speed
d.set_editor_properties(dict(projectile_initial_speed=speed,projectile_max_speed=speed,projectile_lifetime=flight))
width=2*d.target_line_half_width
report=u.UmbraSkillEditorLibrary.tune_wave_trail(fx,'.InitializeParticle.Ribbon Width',width)
assert not report.startswith('Changed=0'),report
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert u.EditorAssetLibrary.save_loaded_asset(fx,False)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'speed-trail.json').write_text(json.dumps(dict(previous_speed=old_speed,speed=speed,flight_seconds=flight,release_delay=d.get_release_delay(),full_remaining=remaining,recovery_blend=blend,ribbon_width_cm=width,parameters=report),indent=2),encoding='utf8')
