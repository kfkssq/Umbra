"""Author complete vendor flight derivatives through UE; preserve neutral art and gameplay."""
import unreal as u, json, hashlib, shutil, time
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill1Schools';out.mkdir(exist_ok=True)
content=Path(u.Paths.project_content_dir()).resolve()
source='/Game/Asset/Barbar/Particles/Projectiles/PS_Projectile_Ground'
parent='/Game/Asset/Barbar/Blueprints/Projectiles/BP_BarBar_Projectile'
paths=[content/'Asset/Barbar/Particles/Projectiles/PS_Projectile_Ground.uasset',content/'Asset/Barbar/Blueprints/Projectiles/BP_BarBar_Projectile.uasset']
paths.append(content/'Asset/StylizedSlashesVol1/Particles/NiagaraSystems/NS_EzrealSlash03.uasset')
hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
L=u.UmbraSkillEditorLibrary
u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Asset/Barbar/Maps/Showcase')
rows=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if 'BarBar' in a.get_class().get_name():rows.append(dict(actor=a.get_actor_label(),cls=a.get_class().get_path_name(),transform=str(a.get_actor_transform())))
(out/'barbar-showcase.json').write_text(json.dumps(rows,indent=2))
for name,path in [('projectile',parent),('source-skill','/Game/Asset/Barbar/Blueprints/BP_BarBar_Skill_SlashHeavyProj')]:
 (out/(name+'-graph.txt')).write_text(L.describe_template_behavior(u.load_asset(path)),encoding='utf8')
original=u.load_asset(source)
(out/'fire-source.txt').write_text(L.filter_wave_emitters(original,[]),encoding='utf8')
dest='/Game/Skills/Greystone/FX/NS_SlashWave_OriginalFire'
fx=u.load_asset(dest) if u.EditorAssetLibrary.does_asset_exist(dest) else u.EditorAssetLibrary.duplicate_asset(source,dest)
assert fx
# Match the existing mesh's actual symmetry axis and center; keep all source emitters/materials.
assert L.align_wave_renderer(fx,u.Rotator(pitch=-11.5),u.Vector(0,0,-4.26))
report=L.filter_wave_emitters(fx,[])
assert report.count('enabled=1')==L.filter_wave_emitters(original,[]).count('enabled=1')
(out/'fire-project.txt').write_text(report,encoding='utf8')
assert u.EditorAssetLibrary.save_loaded_asset(fx,False)
path='/Game/Skills/Greystone/FX/BP_SlashWave_OriginalFire'
bp=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else None
if not bp:
 f=u.BlueprintFactory();f.set_editor_property('parent_class',u.load_asset(parent).generated_class())
 bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_SlashWave_OriginalFire','/Game/Skills/Greystone/FX',u.Blueprint,f)
u.get_default_object(bp.generated_class()).set_editor_properties({'Projectile':fx,'Speed':0.,'LifeTime':10.})
u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
fields=['execution','damage','base_hit_damage','enchantment_damage','montage','strike_time','play_rate','windup_duration','windup_end_time','target_line_length','target_line_half_width','resource_cost','cooldown_seconds','projectile_initial_speed','projectile_max_speed','projectile_lifetime','projectile_radius','projectile_half_width','projectile_turn_rate','projectile_acceleration','projectile_visual_class','projectile_visual_rotation','projectile_visual_reference_width','projectile_niagara','projectile_effect','projectile_mesh','projectile_material','projectile_sound','strike_sound','cast_voice','active_sound','impact_sound','damage_audio','damage_audio_phases']
before={k:str(d.get_editor_property(k)) for k in fields}
shutil.copy2(content/'Skills/Greystone/DA_BreachSlash.uasset',out/('DA_BreachSlash-before-schools-'+str(int(time.time()))+'.uasset'))
styles=dict(d.projectile_school_visuals)
style=u.UmbraProjectileSchoolVisual();style.set_editor_properties(dict(visual_class=bp.generated_class(),rotation=u.Rotator(roll=90),reference_width=500.))
# User rejected the fire flight replacement; Fire must use the neutral sword wave.
styles.pop(u.UmbraWeaponDamageType.FIRE,None);d.set_editor_property('projectile_school_visuals',styles)
shadow_source='/Game/Asset/StylizedSlashesVol1/Particles/NiagaraSystems/NS_EzrealSlash03'
shadow_path='/Game/Skills/Greystone/FX/NS_SlashWave_OriginalShadow'
shadow=u.load_asset(shadow_path) if u.EditorAssetLibrary.does_asset_exist(shadow_path) else u.EditorAssetLibrary.duplicate_asset(shadow_source,shadow_path)
assert shadow and L.configure_ezreal_projectile(shadow)
assert u.EditorAssetLibrary.save_loaded_asset(shadow,False)
(out/'shadow-project.txt').write_text(L.filter_wave_emitters(shadow,[]),encoding='utf8')
shadow_bp_path='/Game/Skills/Greystone/FX/BP_SlashWave_OriginalShadow'
shadow_bp=u.load_asset(shadow_bp_path) if u.EditorAssetLibrary.does_asset_exist(shadow_bp_path) else None
if not shadow_bp:
 f=u.BlueprintFactory();f.set_editor_property('parent_class',u.load_asset(parent).generated_class())
 shadow_bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_SlashWave_OriginalShadow','/Game/Skills/Greystone/FX',u.Blueprint,f)
u.get_default_object(shadow_bp.generated_class()).set_editor_properties({'Projectile':shadow,'Speed':0.,'LifeTime':10.})
u.BlueprintEditorLibrary.compile_blueprint(shadow_bp);assert u.EditorAssetLibrary.save_loaded_asset(shadow_bp,False)
shadow_style=u.UmbraProjectileSchoolVisual();shadow_style.set_editor_properties(dict(visual_class=shadow_bp.generated_class(),rotation=u.Rotator(yaw=90),reference_width=500.))
styles[u.UmbraWeaponDamageType.SHADOW]=shadow_style;d.set_editor_property('projectile_school_visuals',styles)
assert before=={k:str(d.get_editor_property(k)) for k in fields}
assert hashes=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(preserved=before,source_hashes=hashes,fire=bp.get_path_name(),source=source,shadow=shadow_bp.get_path_name(),shadow_source=shadow_source),indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
