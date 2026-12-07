"""Read source module geometry for grid-based dungeon assembly, without saving assets."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedSkeleton';out.mkdir(exist_ok=True)
r=[]
root='/Game/Asset/HallowedDepths/Meshes/Modules/'
names=['SM_Floor_Chamber_Var_01','SM_Floor_Crypt_Var_01','SM_Wall_Chamber_Var_01','SM_Wall_01_Chamber_Var_01','SM_Wall_Crypt_Var_01','SM_Column_Crypt_Var_01','SM_Tomb_Crypt_Damage_Var_01','SM_Candle_Wall_Crypt_Var_01']
names += ['SM_Wall_UP_Chamber_Var_01','SM_Wall_02_Crypt_Var_01','SM_Wall_02_Chamber_Var_01','SM_Wall_Cell_Chamber_Var_01']
for n in names:
    m=u.load_asset(root+n);b=m.get_bounds()
    r.append(dict(name=n,origin=[b.origin.x,b.origin.y,b.origin.z],extent=[b.box_extent.x,b.box_extent.y,b.box_extent.z],materials=[str(s.material_interface.get_path_name()) if s.material_interface else '' for s in m.get_editor_property('static_materials')]))
(out/'modules.json').write_text(json.dumps(r,indent=2),encoding='utf8')


