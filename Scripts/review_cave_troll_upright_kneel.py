import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
assert json.loads((P/'Saved/TrollGolemImport/UprightKneel/authoring.json').read_text())['result']=='passed'
# Reuse presentation plumbing, with a separate one-pose map and report.
s=(P/'Scripts/create_cave_troll_anatomy_review.py').read_text()
s=s.replace("out=P/'Saved/TrollGolemImport/GripStudy'","out=P/'Saved/TrollGolemImport/UprightKneel'")
s=s.replace("(out/'study.json')","(P/'Saved/TrollGolemImport/GripStudy/study.json')")
s=s.replace('L_CaveTrollAnatomyStudy','L_CaveTrollUprightKneel')
s=s.replace("samples=['GripIdle','FingerIsolation','SmashContact','KneelContact']","samples=['UprightKneel']")
s=s.replace(" if E.does_asset_exist('/Game/Enemies/CaveTroll/Boss/Study/A_Study_KneelCycle'):samples+=['AttackSwingSmashDown01','KneelCycle']",'')
s=s.replace('u.Vector((i//2)*1400,(i%2)*1400-700,0)','u.Vector(0,0,0)')
s=s.replace('u.Vector(4000,2800,2200)','u.Vector(1100,1000,650)').replace('u.Vector(700,0,300)','u.Vector(0,0,230)')
exec(compile(s,'upright_map','exec'),{})
assert json.loads((P/'Saved/TrollGolemImport/UprightKneel/map.json').read_text())['result']=='passed'
s=(P/'Scripts/preview_cave_troll_grip_study.py').read_text();s=s[s.index("p=P/'Scripts/review_cave_troll_repair.py'"):]
s=s.replace("/'TrollGolemImport/GripStudy'","/'TrollGolemImport/UprightKneel'").replace("club.set_visibility(suffix=='GripIdle')","club.set_visibility(True)")
start=s.index('shots=[');end=s.index('\nexec(',start)
s=s[:start]+"shots=[('UprightFront','repair','UprightKneel',0.),('UprightSide','repair_side','UprightKneel',0.),('UprightHand','repair_close_palm','UprightKneel',0.)]"+s[end:]
exec(compile(s,'upright_preview','exec'),{'P':P,'u':u,'json':json})
