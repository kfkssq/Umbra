import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();p=P/'Scripts/author_cave_troll_grip_study.py';exec(compile(p.read_text(),str(p),'exec'),{})
p=P/'Scripts/review_cave_troll_repair.py';s=p.read_text().replace("/'TrollGolemImport/Repair'","/'TrollGolemImport/GripStudy'")
s=s.replace("path=next(row['path'] for row in manifest['clips'] if row['suffix']==suffix)","path='/Game/Enemies/CaveTroll/Boss/Study/A_Study_'+suffix")
s=s.replace('   b.mesh.play_animation(clip,False);',"   g=json.loads((Path(u.Paths.project_saved_dir())/'TrollGolemImport/GripStudy/study.json').read_text())['grip']\n   club.set_relative_transform(u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1)),False,True)\n   club.set_visibility(suffix=='GripIdle')\n   b.mesh.play_animation(clip,False);")
s=s.replace('   pos=target+offset;',"   if 'palm' in kind:offset=b.get_actor_forward_vector()*-240+b.get_actor_right_vector()*280+u.Vector(0,0,-40)\n   pos=target+offset;")
shots=[('StudyGripFront','repair_close','GripIdle',1.),('StudyGripPalm','repair_close_palm','GripIdle',1.),('StudyHandOpen','repair_close_palm','HandReference',1.),('StudyIndex','repair_close_palm','FingerIsolation',3.),('StudyRing','repair_close_palm','FingerIsolation',7.),('StudyPinky','repair_close_palm','FingerIsolation',9.)]
exec(compile(s,str(p),'exec'),{'review_shots':shots})
