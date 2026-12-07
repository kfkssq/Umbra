import unreal as u,json
from pathlib import Path
r={}
for name in ['RapidFire','PenetratingShot']:
 d=u.load_asset('/Game/Skills/Rogue/DA_'+name)
 props=['arrow_count','arrow_interval','resource_cost','cooldown_seconds','play_rate','strike_time','montage','toggle_primary_attack_mode']
 r[name]={}
 for p in props:
  try:r[name][p]=str(d.get_editor_property(p))
  except Exception as e:r[name][p]=str(e)
 m=d.montage;r[name]['length']=m.get_play_length()
 try:r[name]['slots']=str(m.get_editor_property('slot_anim_tracks'))
 except:pass
Path(u.Paths.project_saved_dir(),'RogueCore','assets-before.json').write_text(json.dumps(r,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
