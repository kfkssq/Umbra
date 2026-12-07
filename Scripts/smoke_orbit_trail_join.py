"""Three source schools, real ribbon endpoint checks, three frame caps, cleanup and screenshots."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.project_dir())
source=(root/'Scripts/smoke_orbit_tip_frame.py').read_text(encoding='utf8')
source=source.replace("'OrbitTipFrame'","'OrbitTrailJoinFinal'")
source=source.replace("'ice_recall','neutral'","'ice_recall','poison_stationary','poison_moving','poison_recall','neutral'")
source=source.replace("cases=['fire_stationary','fire_moving','fire_recall','ice_stationary','ice_moving','ice_recall',", "cases=['ice_recall','fire_stationary','fire_moving','fire_recall','ice_stationary','ice_moving',")
source=source.replace("else 0 if name.startswith('fire') else 2", "else 0 if name.startswith('fire') else 4 if name.startswith('poison') else 2")
source=source.replace('d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].source_visual',"d.orbit_school_visuals[u.UmbraWeaponDamageType.POISON if c['name'].startswith('poison') else u.UmbraWeaponDamageType.COLD].source_visual")
source=source.replace("            c={'name':name};", "            fps=30 if name.endswith('stationary') else 120 if name.endswith('recall') else 60\n            u.SystemLibrary.execute_console_command(world,'t.MaxFPS '+str(fps))\n            c={'name':name,'fps_cap':fps};")
source=source.replace("    if positions:\n", "    if positions:\n        gap=min((p-anchor).length() for p in positions)\n        c['max_head_gap_cm']=max(c.get('max_head_gap_cm',0),gap)\n        assert gap<2.,'ribbon head lags blade: '+str(gap)\n")
source=source.replace("'target_arm_length',550.","'target_arm_length',650.")
exec(compile(source,'smoke_orbit_trail_join.py','exec'))
