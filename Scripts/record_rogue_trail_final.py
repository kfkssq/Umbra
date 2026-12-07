"""Apply the visually verified poison-fast hue, then record the staged comparison."""
import unreal as u,json
from pathlib import Path
d=u.load_asset('/Game/Skills/Rogue/DA_RapidFire')
rows=d.arrow_school_visuals;v=rows[u.UmbraWeaponDamageType.POISON]
before=str(v)
parameters=v.flight_float_parameters;parameters['User._ColorHUe']=.25
v.set_editor_property('flight_float_parameters',parameters)
rows[u.UmbraWeaponDamageType.POISON]=v;d.set_editor_property('arrow_school_visuals',rows)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
out=Path(u.Paths.project_saved_dir())/'RogueTrailPolish'
(out/'poison-fast.json').write_text(json.dumps({'before':before,'after':str(v),'visual_evidence':'RogueStockGallery/PoisonColorAudit01/V1/frame_010.png; partial palette run, later stopped with invalid world'},indent=2),encoding='utf8')
source=Path(u.Paths.project_dir())/'Scripts/record_rogue_arrow_comparison.py'
exec(compile(source.read_text(encoding='utf8'),str(source),'exec'),{})
