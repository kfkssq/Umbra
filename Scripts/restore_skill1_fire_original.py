"""Remove only Fire flight-art override; exercise original and Fire casts without captures."""
import unreal as u,json,runpy
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/Skill1FireOriginal';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');assert d and d.projectile_visual_class
fields=['base_hit_damage','enchantment_damage','damage','damage_audio','damage_audio_phases','montage','projectile_visual_class','projectile_visual_rotation','projectile_visual_reference_width','projectile_initial_speed','target_line_length','target_line_half_width']
before={k:str(d.get_editor_property(k)) for k in fields}
styles=dict(d.projectile_school_visuals);removed=styles.pop(u.UmbraWeaponDamageType.FIRE,None)
d.set_editor_property('projectile_school_visuals',styles)
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(original=d.projectile_visual_class.get_path_name(),removed=removed.visual_class.get_path_name() if removed and removed.visual_class else None,preserved=before),indent=2),encoding='utf-8')
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Maps/L_Prototype')
runpy.run_path(str(root/'Scripts/smoke_skill1_school_visuals.py'),init_globals={'REVIEW_OUTPUT':'Skill1FireOriginal','REVIEW_CASES':[dict(school=-1,mode='hit',yaw=0),dict(school=0,mode='hit',yaw=0)]})
