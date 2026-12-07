"""Isolate the actual trail at a camera distance beyond the original disabled LOD threshold."""
from pathlib import Path
p=Path(__file__).with_name('smoke_orbit_sword.py')
s=p.read_text(encoding='utf-8')
s=s.replace("cases=['stationary','moving','empty','cancel_windup','expiry','other_skill','death']", "cases=['empty']")
s=s.replace("state['camera_arm_length']=player.get_component_by_class(u.SpringArmComponent).get_editor_property('target_arm_length')", "player.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',1600.);state['camera_arm_length']=1600.;u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')")
s=s.replace("mode in ['stationary','moving']", "mode in ['empty']")
s=s.replace("orbit-pie.json", "orbit-visibility-pie.json")
exec(compile(s,str(p),'exec'))
