"""Small neutral orbit shields plus original FANVFX color variants by cast school."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GuardLayers'
out.mkdir(exist_ok=True)
def derived(src,name):
 p='/Game/Skills/Greystone/FX/'+name
 return u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else u.EditorAssetLibrary.duplicate_asset(src,p)
orbit=u.load_asset('/Game/Skills/Greystone/FX/NS_Guard_DoubleShields')
if not orbit:
 orbit=derived('/Game/Asset/ProtectionFX/FX/NS_DoubleShields','NS_Guard_DoubleShields')
 assert u.UmbraSkillEditorLibrary.configure_guard_layer(orbit,False,None)
 assert u.EditorAssetLibrary.save_loaded_asset(orbit,False)
palette={'FIRE':1,'LIGHTNING':5,'COLD':2,'RADIANT':3,'POISON':4,'SHADOW':5}
shells={getattr(u.UmbraWeaponDamageType,k):u.load_asset(f'/Game/Asset/FANVFXCollection2/5_ParticleSystem/Shield/Shield_01/P_Shield_01_{i:02}') for k,i in palette.items()}
assert all(shells.values())
d=u.load_asset('/Game/Skills/Greystone/DA_Guard')
d.set_editor_properties(dict(guard_orbit_niagara=orbit,guard_shell_niagara=None,guard_school_effects=shells,guard_orbit_offset=u.Vector(0,0,0),guard_orbit_scale=u.Vector(.8,.8,.8),guard_shell_offset=u.Vector(0,0,-114),guard_shell_scale=u.Vector(2.5,2.5,2.5),guard_shell_color_parameter='None'))
assert u.UmbraAssetOrganizationLibrary.save_guard_visual_defaults()
(out/'configuration.json').write_text(json.dumps(dict(orbit=orbit.get_path_name(),orbit_scale=.8,shells={str(k):v.get_path_name() for k,v in shells.items()},shell_scale=2.5,shell_offset_z=-114,color=str(d.guard_shell_color_parameter)),indent=2),encoding='utf8')
