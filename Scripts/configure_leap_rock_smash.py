"""UE-only: actual slot 3 RockSmash and radial sword-contact footprint."""
import unreal as u,datetime,shutil,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/LeapRockSmash';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_RockSmash');assert d and bp
shutil.copy2(root/'Content/Skills/Greystone/DA_LeapSlam.uasset',out/('Before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset'))
d.set_editor_properties(dict(leap_ground_crack=False,leap_rock_smash=True,leap_impact_indicator_material=u.load_asset('/Game/Skills/TargetingPrototype/M_TargetRockSmash') if u.EditorAssetLibrary.does_asset_exist('/Game/Skills/TargetingPrototype/M_TargetRockSmash') else None,radius=590.,arc_degrees=360.,strike_visual_class=bp.generated_class(),strike_ground_socket='None',strike_visual_lifetime=8.,strike_effect=None,strike_niagara=None,effect_offset=u.Vector(),effect_scale=u.Vector(1,1,1),leap_contact_offset=u.Vector(206,32,0),target_indicator_material=u.load_asset('/Game/Skills/TargetingPrototype/M_TargetCircle'),description='选择落点跃起下砸，在剑身接地点引发环形碎岩冲击，依次对中心坑、展开的裂痕和外侧岩石圈造成伤害，岩石迸发时将圈内敌人向四周击飞。'))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
(out/'configuration.json').write_text(json.dumps(dict(visual=bp.get_path_name(),radius=590,contact_offset=[206,32,0],shape='pit_cracks_outer_ring',resource_cost=d.resource_cost),indent=2),encoding='utf8')
u.log('LEAP_ROCK_SMASH_CONFIGURED')
