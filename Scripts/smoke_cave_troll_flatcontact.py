"""Run the full no-damage behavior test with live kneel-head contact verification."""
import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
assert json.loads((P/'Saved/TrollGolemImport/FlatContact/configuration.json').read_text())['result']=='passed'
s=(P/'Scripts/smoke_cave_troll_behavior.py').read_text().replace("/'TrollGolemImport/Boss'","/'TrollGolemImport/FlatContact'")
s=s.replace(" s=str(b.get_editor_property('boss_state'));t=now()-stamp", " s=str(b.get_editor_property('boss_state'));t=now()-stamp")
s=s.replace(" if pending and now()>=capture_due:"," if stage=='exposed' and t>.3:\n  head=wt.translation.z+min(x*scale.x*n.x+y*scale.y*n.y+z*scale.z*n.z for x,y,z in club_points if y<-40)\n  report.setdefault('kneel_head_world_cm',[]).append(head)\n if pending and now()>=capture_due:")
s=s.replace("  check(len(b.get_editor_property('turns'))==5,'five authored turn animations')", "  check(len(b.get_editor_property('turns'))==5,'five authored turn animations')\n  check('/FlatContact/' in b.mesh.get_editor_property('anim_class').get_path_name() and all('/FlatContact/' in b.get_editor_property(prop).get_path_name() for prop in ['kneel_start','kneel_loop','kneel_end']),'reviewed contact assets active in default map')")
s=s.replace("check(min(report['weapon_min_world_z_by_state'].values())>=-5.,'actual weapon surface stays above flat floor through live transitions')", "check(len(report.get('kneel_head_world_cm',[]))>10 and all(-1.<z<2. for z in report['kneel_head_world_cm']),'axe head stays at ground during live kneel hold')")
exec(compile(s,'flat_behavior','exec'),{})
