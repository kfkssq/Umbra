import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
assert json.loads((P/'Saved/TrollGolemImport/FootReview/configuration.json').read_text())['result']=='passed'
s=(P/'Scripts/smoke_cave_troll_playable.py').read_text().replace("/'TrollGolemImport/Playable'","/'TrollGolemImport/FootReview'")
exec(compile(s,'foot_behavior','exec'),{})
