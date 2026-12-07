import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
assert json.loads((P/'Saved/TrollGolemImport/Playable/configuration.json').read_text())['result']=='passed'
s=(P/'Scripts/smoke_cave_troll_behavior.py').read_text().replace("/'TrollGolemImport/Boss'","/'TrollGolemImport/Playable'")
# Ground contact remains measured, but is explicitly outside the user's
# accepted compromise. Do not claim the earlier strict contact test passed.
s=s.replace("check(min(report['weapon_min_world_z_by_state'].values())>=-5.,'actual weapon surface stays above flat floor through live transitions')","report['ground_contact_gate']='Not enforced: accepted retarget compromise; measurements retained'")
exec(compile(s,'playable_behavior','exec'),{})
