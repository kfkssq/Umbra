import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SlashWaveVFX'
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
fields=['play_rate','strike_time','windup_duration','windup_end_time','projectile_initial_speed','projectile_max_speed','projectile_lifetime','target_line_length','target_line_half_width','projectile_visual_reference_width']
r={k:d.get_editor_property(k) for k in fields};r['montage_length']=d.montage.get_play_length();r['blend_out']=d.montage.get_editor_property('blend_out').get_editor_property('blend_time');r['blend_out_trigger_time']=d.montage.get_editor_property('blend_out_trigger_time')
(out/'timing-trail-audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
fx=u.load_asset('/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly')
if hasattr(u.UmbraSkillEditorLibrary,'tune_wave_trail'):
 (out/'trail-parameters.txt').write_text(u.UmbraSkillEditorLibrary.tune_wave_trail(fx,'',0),encoding='utf8')
