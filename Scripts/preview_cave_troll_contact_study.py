import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
for name in ['verify_cave_troll_skin_study.py','author_cave_troll_contact_study.py']:
 p=P/'Scripts'/name;exec(compile(p.read_text(),str(p),'exec'),{})
assert json.loads((P/'Saved/TrollGolemImport/ContactStudy/study.json').read_text())['result']=='passed'
p=P/'Scripts/preview_cave_troll_grip_study.py';s=p.read_text();s=s[s.index("p=P/'Scripts/review_cave_troll_repair.py'"):]
s=s.replace("/'TrollGolemImport/GripStudy'","/'TrollGolemImport/ContactStudy'")
s=s.replace("club.set_visibility(suffix=='GripIdle')","club.set_visibility(True)")
start=s.index('shots=[');end=s.index('\nexec(',start)
s=s[:start]+"shots=[('ContactSmash','repair','SmashContact',0.),('ContactSmashSide','repair_side','SmashContact',0.),('ContactKneel','repair','KneelContact',0.),('ContactKneelSide','repair_side','KneelContact',0.),('ContactKneelHand','repair_close_palm','KneelContact',0.)]"+s[end:]
exec(compile(s,'contact_preview','exec'),{'P':P,'u':u,'json':json})
