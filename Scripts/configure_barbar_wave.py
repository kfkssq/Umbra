"""Use the imported Blueprint as a local cosmetic; preserve combat/timing configuration."""
import unreal as u,json,shutil,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SlashWaveVFX';out.mkdir(exist_ok=True)
bp=u.load_asset('/Game/Asset/Barbar/Blueprints/Projectiles/BP_BarBar_Projectile')
(out/'barbar.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(bp),encoding='utf8')
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
child=u.load_asset('/Game/Skills/Greystone/BP_SlashWave_BarBar')
if not child:
 factory=u.BlueprintFactory();factory.set_editor_property('parent_class',bp.generated_class())
 child=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_SlashWave_BarBar','/Game/Skills/Greystone',u.Blueprint,factory)
cdo=u.get_default_object(child.generated_class())
fx=u.load_asset('/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly') if u.EditorAssetLibrary.does_asset_exist('/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly') else u.EditorAssetLibrary.duplicate_asset('/Game/Asset/Barbar/Particles/Projectiles/PS_Projectile_Ground','/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly')
assert fx
report=u.UmbraSkillEditorLibrary.filter_wave_emitters(fx,['Projectile','sparks_front','sparks_Back','Trail_Small_Ground'])
assert report.count('enabled=1')==4,report
assert u.UmbraSkillEditorLibrary.align_wave_renderer(fx,u.Rotator(pitch=-11.5,yaw=0,roll=0),u.Vector(0,0,-4.26))
report=u.UmbraSkillEditorLibrary.filter_wave_emitters(fx,[])
(out/'arc-only-emitters.txt').write_text(report,encoding='utf8')
assert u.EditorAssetLibrary.save_loaded_asset(fx,False)
cdo.set_editor_properties({'Projectile':fx,'Speed':0.,'LifeTime':10.})
u.BlueprintEditorLibrary.compile_blueprint(child)
assert u.EditorAssetLibrary.save_loaded_asset(child,False)
fields=['strike_time','windup_end_time','windup_duration','play_rate','resource_cost','target_line_length','target_line_half_width','projectile_initial_speed','damage']
before={k:str(d.get_editor_property(k)) for k in fields}
shutil.copy2(Path(u.Paths.project_content_dir())/'Skills/Greystone/DA_BreachSlash.uasset',out/('DA_BreachSlash-before-barbar-'+str(int(time.time()))+'.uasset'))
d.set_editor_properties(dict(projectile_visual_class=child.generated_class(),projectile_visual_rotation=u.Rotator(pitch=0,yaw=0,roll=90),projectile_visual_reference_width=500.,projectile_niagara=None,projectile_effect=None,projectile_mesh=None,projectile_material=None))
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert u.EditorAssetLibrary.save_loaded_asset(d)
(out/'barbar-config.json').write_text(json.dumps(dict(preserved=before,blueprint=bp.get_path_name(),rotation=str(d.projectile_visual_rotation),reference_width=d.projectile_visual_reference_width),indent=2),encoding='utf8')
