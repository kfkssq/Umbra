"""Save approved-scope repair configuration, reload audit, then capture PIE pose checks."""
import unreal as u,json
from pathlib import Path
scripts=Path(u.Paths.project_dir()).resolve()/'Scripts'
for name in ['configure_cave_troll_repair.py','verify_cave_troll_repair.py','review_cave_troll_repaired_poses.py']:
 if name.startswith('review'):
  report=json.loads((scripts.parent/'Saved/TrollGolemImport/Repair/verification.json').read_text())
  assert report['result']=='passed',report.get('error')
 p=scripts/name;exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),{})
