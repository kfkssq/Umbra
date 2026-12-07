"""UE-only actual skill targeting integration; preserve authored animations, SFX and VFX."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/ActualTargeting';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def load(p):
 o=u.load_asset(p);assert o,p;return o
def save(o):
 src=root/'Content'/(o.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(o,False)
wave=load('/Game/Skills/Greystone/DA_BreachSlash');leap=load('/Game/Skills/Greystone/DA_LeapSlam')
assert wave.execution==u.UmbraSkillExecution.PROJECTILE and leap.execution==u.UmbraSkillExecution.LEAP_SLAM
assert wave.projectile_initial_speed==wave.projectile_max_speed and wave.projectile_acceleration==0 and wave.projectile_turn_rate==0
wave.set_editor_properties(dict(targeted_direction=True,target_indicator_material=load('/Game/Skills/TargetingPrototype/M_TargetDirection'),target_line_length=round(wave.projectile_initial_speed*wave.projectile_lifetime),target_line_half_width=wave.projectile_half_width,resource_cost=0.))
leap.set_editor_properties(dict(targeted_leap=True,distance_scaled_leap=True,target_leap_min_height=240.,leap_height=480.,leap_duration=1.,
 target_indicator_material=load('/Game/Skills/TargetingPrototype/M_TargetCircle'),target_leap_curve=load('/Game/Skills/TargetingPrototype/CV_TargetLeap'),target_max_height_difference=150.,effect_offset=u.Vector(0,0,0),resource_cost=0.))
for d in [wave,leap]:save(d)
(out/'configuration.json').write_text(json.dumps(dict(wave_length=wave.target_line_length,wave_half_width=wave.target_line_half_width,leap_range=leap.leap_distance,leap_radius=leap.radius,min_height=leap.target_leap_min_height,max_height=leap.leap_height,backup=str(backup)),indent=2),encoding='utf-8')
u.log('ACTUAL_TARGETING_CONFIGURED')
