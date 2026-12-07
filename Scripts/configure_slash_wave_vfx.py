"""UE-only flight VFX replacement; preserve all current tuning, audio and impact effects."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SlashWaveVFX';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');fx=u.load_asset('/Game/Asset/ProjectileHitVFX/NS/NS_SonicBlade');assert d and isinstance(fx,u.NiagaraSystem)
assert not d.projectile_visual_class, 'Historical Niagara migration: use configure_barbar_wave.py for the current Blueprint presentation'
fields=['strike_time','windup_end_time','windup_duration','play_rate','resource_cost','damage','montage','targeted_direction','target_line_length','target_line_half_width','projectile_initial_speed','projectile_max_speed','projectile_radius','projectile_half_width','projectile_turn_rate','projectile_lifetime','cast_voice','strike_sound','impact_effect','impact_niagara','impact_sound']
before={k:str(d.get_editor_property(k)) for k in fields}
backup=out/('DA_BreachSlash-before-vfx-'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset');shutil.copy2(root/'Content/Skills/Greystone/DA_BreachSlash.uasset',backup)
old={k:str(d.get_editor_property(k)) for k in ['projectile_mesh','projectile_material','projectile_effect','projectile_niagara']}
d.set_editor_properties(dict(projectile_mesh=None,projectile_material=None,projectile_effect=None,projectile_niagara=fx))
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(previous=old,flight=fx.get_path_name(),preserved=before,backup=str(backup)),ensure_ascii=False,indent=2),encoding='utf-8')
u.log('SLASH_WAVE_IMPORTED_VFX_CONFIGURED')
