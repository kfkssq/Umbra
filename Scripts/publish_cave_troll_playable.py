import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
p=P/'Scripts/configure_cave_troll_playable.py';exec(compile(p.read_text(),str(p),'exec'),{})
if json.loads((P/'Saved/TrollGolemImport/Playable/configuration.json').read_text())['result']=='passed':
 p=P/'Scripts/smoke_cave_troll_playable.py';exec(compile(p.read_text(),str(p),'exec'),{})
else:u.SystemLibrary.quit_editor()
