"""UE-only calibration of slot 3 to RockSmash's authored outer ground decals; only Radius is saved."""
import unreal as u,json,math,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RockSmashFit';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');assert d.leap_rock_smash and not d.leap_ground_crack
scale=d.effect_scale;assert abs(scale.x-scale.y)<.001 and scale.x>0,'Circular preview requires uniform XY VFX scale'
sub=u.get_editor_subsystem(u.EditorActorSubsystem);actor=sub.spawn_actor_from_class(d.strike_visual_class,u.Vector(0,0,-5000));assert actor
rows=[]
try:
 for c in actor.get_components_by_class(u.DecalComponent):
  if not c.get_name().startswith('Decal_Center_outer'):continue
  p=c.relative_location;size=c.decal_size;s=c.relative_scale3d
  half=max(size.y*abs(s.y),size.z*abs(s.z));extent=(math.hypot(p.x,p.y)+half)*scale.x
  rows.append(dict(component=c.get_name(),center=math.hypot(p.x,p.y)*scale.x,half_width=half*scale.x,radial_extent=extent))
finally:sub.destroy_actor(actor)
assert rows,'RockSmash outer ground decals not found'
measured=max(r['radial_extent'] for r in rows);radius=math.ceil(measured/10)*10
assert 100<=radius<=1000
before=d.radius;shutil.copy2(root/'Content/Skills/Greystone/DA_LeapSlam.uasset',out/('Before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset'))
d.set_editor_property('radius',radius);assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'calibration.json').write_text(json.dumps(dict(before_radius=before,radius=radius,measured_ground_extent=measured,components=rows),indent=2),encoding='utf8')
u.log('ROCK_SMASH_FIT_SAVED radius='+str(radius))
