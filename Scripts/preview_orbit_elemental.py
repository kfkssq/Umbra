"""Preview current elemental orbit without targets/blur; reuse actual input and lifetime assertions."""
from pathlib import Path
p=Path(__file__).with_name('smoke_orbit_sword.py');s=p.read_text(encoding='utf-8')
s=s.replace("cases=['stationary','moving','empty','cancel_windup','expiry','other_skill','death']", "cases=['empty']")
s=s.replace("state['camera_arm_length']=player.get_component_by_class(u.SpringArmComponent).get_editor_property('target_arm_length')", "state['camera_arm_length']=player.get_component_by_class(u.SpringArmComponent).get_editor_property('target_arm_length');u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')")
s=s.replace("mode in ['stationary','moving']", "mode in ['empty']")
s=s.replace('orbit-pie.json','orbit-elemental-preview.json')
exec(compile(s,str(p),'exec'))
