import unreal as u
from pathlib import Path
root=Path(u.Paths.project_dir());out=root/'Saved/OrbitTrailJoin';out.mkdir(exist_ok=True)
source=(root/'Scripts/smoke_orbit_tip_frame.py').read_text(encoding='utf8')
source=source.replace("'OrbitTipFrame'","'OrbitTrailJoin'").replace("cases=['fire_stationary','fire_moving','fire_recall','ice_stationary','ice_moving','ice_recall','neutral']","cases=['ice_stationary','ice_moving']")
source=source.replace("    if positions:\n", "    if positions:\n        c.setdefault('head_gaps',[]).append(min((p-anchor).length() for p in positions))\n")
source=source.replace("'r.MotionBlurQuality 0'","'r.MotionBlurQuality 0'")
source=source.replace("            state['stage']='next'", "            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')\n            state['stage']='next'",1)
exec(compile(source,'diagnose_orbit_join.py','exec'))
