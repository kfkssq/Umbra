"""Rendered PIE: square-path movement/turning and a long local ribbon, including recall fade."""
from pathlib import Path
import unreal as u

d = u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_property('orbit_trail_lifetime', .6)  # In memory only; no asset save.
p = Path(__file__).with_name('smoke_orbit_sword.py')
s = p.read_text(encoding='utf-8')
s = s.replace("cases=['stationary','moving','empty','cancel_windup','expiry','other_skill','death']", "cases=['moving']")
s = s.replace("'orbit-", "'orbit-local-")
# Synchronous screenshot readback stalls simulation and introduces chord interpolation.
# Validate live trajectories without captures; a separate rendered pass records screenshots.
s = s.replace("u.SystemLibrary.execute_console_command(world,'Shot", "u.log('Shot")
s = s.replace("u.Vector2D(1 if t<4 else -1,0)", "[u.Vector2D(1,0),u.Vector2D(0,1),u.Vector2D(-1,0),u.Vector2D(0,-1)][min(3,int(t/2))]")
s = s.replace("   cur['samples'].append(s)", """   if actors and s.get('trail_particles',0)>0:
    fx=next(c for c in actors[0].get_components_by_class(u.NiagaraComponent) if c.get_name()=='ElementalTrail')
    loc=fx.get_world_location();rot=fx.get_world_rotation()
    positions=lib.read_orbit_trail_positions(actors[0],definition.orbit_trail_niagara)
    radii=[math.hypot(v.x,v.y) for v in positions]
    assert radii,'No CPU ribbon positions'
    spread=max(radii)-min(radii)
    error=(loc-p).length()
    assert error<2.,'Ribbon frame did not follow the character'
    assert abs(rot.yaw)+abs(rot.pitch)+abs(rot.roll)<.01,'Ribbon inherited rotation'
    assert min(radii)>80 and spread<2.,f'Noncircular radius t={t} range={min(radii)}..{max(radii)} positions={positions[:3]} input={fx.get_variable_position("User.OrbitBladePosition")}'
    assert max(v.z for v in positions)-min(v.z for v in positions)<2.,'Ribbon left its orbit plane'
    s.update(radius_spread=spread,frame_error=error,local_particle_count=len(positions),player_yaw=player.get_actor_rotation().yaw)
   cur['samples'].append(s)""")
s = s.replace("    cur['result']='passed'", """    retired=next(x['t'] for x in samples if x.get('blade_visible')==False)
    assert any(x.get('trail_particles',0)>0 and x['speed']>100 for x in samples if x['t']>retired+.35),'Moving recall tail was truncated'
    yaw=[x['player_yaw'] for x in samples if 'player_yaw' in x]
    assert max(yaw)-min(yaw)>90,'Character did not turn during the test'
    cur['result']='passed'""")
exec(compile(s, str(p), 'exec'))
