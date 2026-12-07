"""UE editor authoring: slot 4 mobile shield; preserve vendor assets."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/GuardShield';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 rel=a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset';src=root/'Content'/rel
 if src.exists():
  dst=backup/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(a,False)
p='/Game/Skills/Greystone';d=load(p+'/DA_Guard');m=load(p+'/AM_Guard')
a=load(p+'/A_Guard_Mobile') if u.EditorAssetLibrary.does_asset_exist(p+'/A_Guard_Mobile') else u.EditorAssetLibrary.duplicate_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Deflect_InPlace',p+'/A_Guard_Mobile')
a.set_editor_properties(dict(force_root_lock=True,enable_root_motion=False));save(a)
assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(m,a,1);save(m)
fx=load('/Game/Asset/FANVFXCollection2/5_ParticleSystem/Shield/Shield_01/P_Shield_01_01')
d.set_editor_properties(dict(montage=m,play_rate=1.6,guard_duration=5.,guard_shield_fraction=.3,guard_armor=0.,guard_physical_resistance=0.,cast_socket='None',active_effect=fx,active_niagara=None,active_effect_offset=u.Vector(0,0,-114),active_effect_scale=u.Vector(2.5,2.5,2.5),strike_effect=None,strike_niagara=None,active_sound=None,description='短暂举盾后收手，获得可吸收30%最大生命值伤害的护盾，持续5秒。施放期间可移动；再次施放刷新护盾，不叠加。'))
save(d)
(out/'configuration.json').write_text(json.dumps(dict(animation_seconds=a.sequence_length/d.play_rate,duration=d.guard_duration,fraction=d.guard_shield_fraction,effect=fx.get_path_name(),scale=str(d.active_effect_scale),backup=str(backup)),ensure_ascii=False,indent=2),encoding='utf-8')
