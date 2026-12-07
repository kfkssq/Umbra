import unreal as u
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve()
s=(P/'Scripts/verify_cave_troll_anatomy_map.py').read_text().replace('TrollGolemImport/GripStudy','TrollGolemImport/UprightKneel').replace('L_CaveTrollAnatomyStudy','L_CaveTrollUprightKneel').replace('len(axes)==expected-1','len(axes)==expected')
exec(compile(s,'upright_pie','exec'),{})
