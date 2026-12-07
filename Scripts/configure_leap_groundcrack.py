import unreal as u,shutil,datetime
from pathlib import Path
root=Path(u.Paths.project_dir());out=root/'Saved/GroundCrack';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_LeapSlam');bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_BarBar_Skill_GroundCrack');assert d and bp
backup=out/('DA_LeapSlam_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset');shutil.copy2(root/'Content/Skills/Greystone/DA_LeapSlam.uasset',backup)
d.set_editor_properties(dict(strike_visual_class=bp.generated_class(),strike_ground_socket='FX_Sword_Top',strike_visual_lifetime=8.,strike_effect=None,strike_niagara=None,effect_offset=u.Vector(0,0,0)))
assert u.EditorAssetLibrary.save_loaded_asset(d,False);u.log('GROUND_CRACK_CONFIGURED')
