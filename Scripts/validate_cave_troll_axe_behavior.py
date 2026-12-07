from pathlib import Path
import unreal as u,json
P=Path(u.Paths.project_dir()).resolve()
for name in ['verify_cave_troll_repair.py','smoke_cave_troll_behavior.py']:
 if name.startswith('smoke'):
  report=json.loads((P/'Saved/TrollGolemImport/Repair/verification.json').read_text());assert report['result']=='passed',report.get('error')
 p=P/'Scripts'/name;exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),{})
