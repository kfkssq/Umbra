"""Temporary non-default tuning: no asset saves. Check the real component values and tail lifetime."""
import unreal as u
from pathlib import Path
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_properties(dict(orbit_sword_glow_color=u.LinearColor(.02,1.,.01,1.),orbit_sword_glow_intensity=2.,orbit_flame_size_scale=2.,orbit_trail_color=u.LinearColor(.02,.2,5.,1.),orbit_trail_width=40.,orbit_trail_lifetime=.6))
p=Path(__file__).with_name('smoke_orbit_sword.py');s=p.read_text(encoding='utf-8')
s=s.replace("cases=['stationary','moving','empty','cancel_windup','expiry','other_skill','death']", "cases=['empty']")
s=s.replace("mode in ['stationary','moving']", "mode in ['empty']")
s=s.replace("orbit-pie.json", "orbit-tuning-pie.json")
s=s.replace("'orbit-visible-late-'", "'orbit-tuning-'" )
s=s.replace("   cur['samples'].append(s)","""   if actors and s.get('blade_visible') and t>1.5:
    fx={x.get_name():x for x in actors[0].get_components_by_class(u.NiagaraComponent)}
    def value(pair):
     assert pair[1],'Missing Niagara parameter'
     return pair[0]
    if not cur.get('material_audited'):
     cur['material_audited']=True
     mats=[u.find_object(actors[0],'MID_M_OrbitSword_TunableTrail'),u.find_object(actors[0],'MID_M_OrbitSword_TunableTrail_'+str(0))]
     u.log('TRAIL_MATS '+str(mats))
     for mat in mats:
      if isinstance(mat,u.MaterialInstanceDynamic): u.log('TRAIL_MID_CORE '+str(mat.get_vector_parameter_value('emissive color')))
    width=value(fx['ElementalTrail'].get_variable_float('User.Trail Width'))
    lifetime=value(fx['ElementalTrail'].get_variable_float('User.TrailLifetime'))
    size=value(fx['SwordAura'].get_variable_vec2('User.FlameSizeMax'))
    color=value(fx['ElementalTrail'].get_variable_color('User.Color'))
    assert abs(width-40.)<.01 and abs(lifetime-.6)<.01,'DA trail settings not applied'
    assert abs(size.x-21.005816)<.01,'DA flame scale not applied'
    assert abs(color.b-5.)<.01,'Independent trail color not applied'
    blade=actors[0].get_component_by_class(u.StaticMeshComponent)
    glow=blade.get_overlay_material().get_vector_parameter_value('Color')
    assert abs(glow.g-2.)<.01 and abs(glow.r-.04)<.01,'DA glow tint/intensity not applied'
    s.update(trail_width=width,trail_lifetime=lifetime,flame_size_x=size.x,glow_green=glow.g)
   cur['samples'].append(s)""")
s=s.replace("    cur['result']='passed'", """    retired=next(x['t'] for x in samples if x.get('blade_visible')==False)
    assert any(x.get('trail_particles',0)>0 for x in samples if x['t']>retired+.35),'Long trail was truncated at old cleanup delay'
    assert any(x['count'] and x.get('trail_particles')==0 for x in samples if x['t']>retired+.6),'Particles did not expire naturally'
    cur['result']='passed'""")
exec(compile(s,str(p),'exec'))

