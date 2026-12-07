"""Preserve the original four-emitter fire trail; adapt only orbit sampling."""
import unreal as u,time
from pathlib import Path
source='/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Fire'
destination='/Game/Skills/Greystone/FX/NS_OrbitSword_OriginalFireTrail'
trail=u.load_asset(destination) if u.EditorAssetLibrary.does_asset_exist(destination) else u.EditorAssetLibrary.duplicate_asset(source,destination)
assert trail and u.UmbraSkillEditorLibrary.bind_original_fire_trail(trail)
assert u.EditorAssetLibrary.save_loaded_asset(trail,False)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
d.set_editor_property('orbit_fire_trail',trail)
d.set_editor_property('orbit_fire_trail_cleanup_delay',3.)
saved=u.EditorAssetLibrary.save_loaded_asset(d,False)
if not saved:
    u.log_warning('FIRE_TRAIL_SAVE_RETRY: waiting for transient file readers')
    time.sleep(30)
    saved=u.EditorAssetLibrary.save_loaded_asset(d,False)
assert saved
out=Path(u.Paths.project_saved_dir())/'OrbitFireTrail';out.mkdir(exist_ok=True)
(out/'emitters.txt').write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(trail,[]),encoding='utf8')
exec(compile((Path(u.Paths.project_dir())/'Scripts/smoke_original_fire_orbit.py').read_text(encoding='utf8'),'smoke_original_fire_orbit.py','exec'))
