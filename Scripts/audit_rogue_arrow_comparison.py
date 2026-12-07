"""Read-only source art and current Rogue defaults; run with the associated editor."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueArrowComparison'
out.mkdir(exist_ok=True)
r={}
for name in ['RapidFire','PenetratingShot']:
    d=u.load_asset('/Game/Skills/Rogue/DA_'+name)
    r[name]={p:str(d.get_editor_property(p)) for p in ['execution','montage','strike_time','play_rate','arrow_count','arrow_interval','cooldown_seconds','cast_socket','projectile_mesh','arrow_mesh_rotation','projectile_effect','projectile_niagara','impact_effect','impact_niagara','projectile_initial_speed']}
for name in ['Arrow','IceCrystal','Iceicle3D','FireBall','VenomDart']:
    a=u.load_asset('/Game/Asset/ProjectileHitVFX/_GenericSource/BP/BP_Projectile_'+name)
    if a:
        r[name]=u.UmbraSkillEditorLibrary.describe_template_behavior(a)
(out/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
