import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
assert json.loads((P/'Saved/TrollGolemImport/OuterKneel/authoring.json').read_text())['result']=='passed'
s=(P/'Scripts/review_cave_troll_upright_kneel.py').read_text()
s=s.replace('UprightKneel','OuterKneel').replace('UprightFront','OuterFront').replace('UprightSide','OuterSide').replace('UprightHand','OuterHand')
s=s.replace("samples=['OuterKneel']","samples=['OuterKneel','HandleGrip']")
s=s.replace("'u.Vector(0,0,0)'","'u.Vector(0,i*1000,0)'")
s=s.replace("('OuterHand','repair_close_palm','OuterKneel',0.)]","('OuterHand','repair_close_palm','OuterKneel',0.),('GripHand','repair_close','HandleGrip',0.),('GripPalm','repair_close_palm','HandleGrip',0.)]")
exec(compile(s,'outside_kneel_review','exec'),{})
