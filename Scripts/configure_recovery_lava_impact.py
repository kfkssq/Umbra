"""Replace only the slot 5 landing presentation through UE Editor."""
import unreal as u,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/LavaImpactHeavy';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
bp=u.load_asset('/Game/Asset/Barbar/Blueprints/BP_Barbar_Skill_LavaImpactHeavy');assert d and bp
shutil.copy2(root/'Content/Skills/Greystone/DA_StoneRecovery.uasset',out/('Before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset'))
d.set_editor_properties(dict(strike_visual_class=bp.generated_class(),strike_ground_socket='None',strike_visual_lifetime=8.,strike_effect=None,strike_niagara=None,effect_offset=u.Vector(),effect_scale=u.Vector(1,1,1),description='上指蓄势时怒吼，在赤焰中化为余烬后从天而降，落地引发重型熔岩冲击并恢复生命。'))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
u.log('RECOVERY_LAVA_IMPACT_CONFIGURED')
