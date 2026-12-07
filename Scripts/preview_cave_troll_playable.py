import unreal as u,json
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
s=(P/'Scripts/review_cave_troll_repair.py').read_text().replace("/'TrollGolemImport/Repair'","/'TrollGolemImport/Playable'").replace("'TrollGolemImport/Repair/authoring.json'","'TrollGolemImport/Playable/authoring.json'")
s=s.replace('   b.mesh.play_animation(clip,False);',"   g=json.loads((Path(u.Paths.project_saved_dir())/'TrollGolemImport/Playable/authoring.json').read_text())['grip']\n   club.set_relative_transform(u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1)),False,True)\n   b.mesh.play_animation(clip,False);")
shots=[('Kneel','repair','CriticalHitKneelLoop',1.),('Getup','repair','CriticalHitKneelEnd',1.7),('Smash','repair','AttackSwingSmashDown01',1.93),('SmashContact','repair','AttackSwingSmashDown01',2.13),('Sweep','repair','AttackSwingLow01',2.02),('Double','repair','AttackSwingDoubleLow01',3.15),('Triple','repair','Attack3SwingCombo',1.18),('Idle','repair','Idle',1.)]
exec(compile(s,'playable_preview','exec'),{'review_shots':shots})
