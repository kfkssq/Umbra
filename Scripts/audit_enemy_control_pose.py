import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryLava'
m=u.load_asset('/Game/Blueprints/Enemies/Animation/AM_Enemy_Death')
r={}
for key in ['slot_anim_tracks','sequence_length','composite_sections']:
 try:r[key]=str(m.get_editor_property(key))
 except Exception as e:r[key]=str(e)
(out/'death-montage.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
