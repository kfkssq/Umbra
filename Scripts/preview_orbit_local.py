"""Capture a long owner-centered ribbon during moving/turning and recall; no asset saves."""
import unreal as u
from pathlib import Path
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm');d.set_editor_property('orbit_trail_lifetime',.6)
p=Path(u.Paths.project_dir())/'Scripts/smoke_orbit_sword.py';s=p.read_text(encoding='utf-8')
s=s.replace("cases=['stationary','moving','empty','cancel_windup','expiry','other_skill','death']", "cases=['moving']")
s=s.replace("'orbit-", "'orbit-local-visual-")
s=s.replace("u.Vector2D(1 if t<4 else -1,0)","[u.Vector2D(1,0),u.Vector2D(0,1),u.Vector2D(-1,0),u.Vector2D(0,-1)][min(3,int(t/2))]")
exec(compile(s,str(p),'exec'))
