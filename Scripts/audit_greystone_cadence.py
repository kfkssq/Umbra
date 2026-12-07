import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GreystoneCadence';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
r={p:str(d.get_editor_property(p)) for p in ['montage','play_rate','strike_time','windup_end_time','windup_duration','resource_cost','cooldown_seconds','cast_while_moving','toggle_primary_attack_mode','execution']}
r['length']=d.montage.get_play_length()
(out/'before.json').write_text(json.dumps(r,indent=2),encoding='utf8')
(out/'montage-before.txt').write_text(u.UmbraSkillEditorLibrary.describe_sparrow_combat_animation(None,d.montage),encoding='utf8')
u.SystemLibrary.quit_editor()
