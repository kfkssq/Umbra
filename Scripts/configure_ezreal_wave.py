"""Use EzrealSlash02 for the existing authoritative slash wave; retain combat and timing."""
import unreal as u,json,shutil,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SlashWaveVFX';out.mkdir(exist_ok=True)
source='/Game/Asset/StylizedSlashesVol1/Particles/NiagaraSystems/NS_EzrealSlash02'
copy='/Game/Skills/Greystone/FX/NS_EzrealSlash02_Projectile'
fx=u.load_asset(copy) if u.EditorAssetLibrary.does_asset_exist(copy) else u.EditorAssetLibrary.duplicate_asset(source,copy)
assert fx and u.UmbraSkillEditorLibrary.configure_ezreal_projectile(fx)
assert u.EditorAssetLibrary.save_loaded_asset(fx,False)
(out/'ezreal-audit.txt').write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(fx,[]),encoding='utf8')
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
fields=['damage','montage','strike_time','play_rate','windup_duration','windup_end_time','target_line_length','target_line_half_width','resource_cost','projectile_initial_speed','projectile_max_speed','projectile_lifetime']
before={k:str(d.get_editor_property(k)) for k in fields}
shutil.copy2(Path(u.Paths.project_content_dir())/'Skills/Greystone/DA_BreachSlash.uasset',out/('DA_BreachSlash-before-ezreal-'+str(int(time.time()))+'.uasset'))
path='/Game/Skills/Greystone/BP_SlashWave_Ezreal'
bp=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else None
if not bp:
 f=u.BlueprintFactory();f.set_editor_property('parent_class',u.load_asset('/Game/Asset/Barbar/Blueprints/Projectiles/BP_BarBar_Projectile').generated_class())
 bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_SlashWave_Ezreal','/Game/Skills/Greystone',u.Blueprint,f)
u.get_default_object(bp.generated_class()).set_editor_properties({'Projectile':fx,'Speed':0.,'LifeTime':10.})
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
d.set_editor_properties(dict(projectile_visual_class=bp.generated_class(),projectile_visual_rotation=u.Rotator(pitch=0,yaw=90,roll=0),projectile_visual_reference_width=500.,projectile_niagara=None,projectile_effect=None,projectile_mesh=None,projectile_material=None))
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'ezreal-config.json').write_text(json.dumps(dict(asset=fx.get_path_name(),preserved=before,rotation=str(d.projectile_visual_rotation),reference_width=d.projectile_visual_reference_width),indent=2),encoding='utf8')

