"""Save fire/ice tip-aligned, owner-centered sampling through UE Editor."""
import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitTipFrame';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
systems={'fire':d.orbit_fire_trail,'ice':d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].trail}
for name,system in systems.items():
    assert system and u.UmbraSkillEditorLibrary.bind_original_fire_trail(system) # Shared sampling; legacy API name.
    assert u.EditorAssetLibrary.save_loaded_asset(system,False)
    report=u.UmbraSkillEditorLibrary.filter_wave_emitters(system,[])
    sims=[line for line in report.splitlines() if line.startswith('SIM ')]
    assert sims and all('local=1' in line for line in sims)
    (out/(name+'_configuration.txt')).write_text(report,encoding='utf8')
u.SystemLibrary.quit_editor()
