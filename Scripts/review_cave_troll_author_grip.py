"""Unsaved source-shape / authored weapon-axis candidates before activation."""
from pathlib import Path
import unreal as u
p=Path(u.Paths.project_dir()).resolve()/'Scripts/review_cave_troll_repair.py'
s=p.read_text(encoding='utf8').replace("/'TrollGolemImport/Repair'","/'TrollGolemImport/AuthorGripPreview'")
s=s.replace('   b.mesh.play_animation(clip,False);',"   candidate=json.loads((Path(u.Paths.project_saved_dir())/'TrollGolemImport/AuthorComparison/grip-candidates.json').read_text())['candidates'][int(kind[3])]\n   club.set_static_mesh(u.load_asset('/Game/Asset/GiantGolem/Demo/Props/GiantClub/SMGiantClubHandR'))\n   club.set_relative_transform(u.Transform(location=u.Vector(*candidate['location']),rotation=u.Rotator(**candidate['rotation']),scale=u.Vector(*([candidate['scale']]*3))),False,True)\n   b.mesh.play_animation(clip,False);")
shots=[('BodyRatioIdle','raw0','Idle',1.),('BodyRatioGrip','raw0_close','Idle',1.),('BodyRatioKneel','raw0','CriticalHitKneelLoop',1.),('BodyRatioGetup','raw0','CriticalHitKneelEnd',2.55),('MediumGrip','raw1_close','Idle',1.),('MediumKneel','raw1','CriticalHitKneelLoop',1.)]
exec(compile(s,str(p),'exec'),{'review_shots':shots})
