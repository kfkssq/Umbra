"""Author the approved five-arrow core mode via the associated UE Editor only."""
import unreal as u,json,os
from pathlib import Path
E=u.EditorAssetLibrary;L=u.UmbraSkillEditorLibrary
r={}
for name,cost in [('RapidFire',25.),('PenetratingShot',35.)]:
 d=u.load_asset('/Game/Skills/Rogue/DA_'+name)
 backup='/Game/Skills/Rogue/ArrowComparison/Rollback/DA_'+name+'_BeforeCore'
 if not E.does_asset_exist(backup):assert E.duplicate_asset(d.get_path_name().split('.')[0],backup);assert E.save_asset(backup,False)
 # Resource cost is user tuning; the current mobile-cast request explicitly preserves it.
 d.set_editor_properties(dict(cooldown_seconds=0.,toggle_primary_attack_mode=True))
 if name=='RapidFire':
  m=d.montage;mb='/Game/Skills/Rogue/ArrowComparison/Rollback/AM_RapidFire_BeforeCore'
  if not E.does_asset_exist(mb):assert E.duplicate_asset(m.get_path_name().split('.')[0],mb);assert E.save_asset(mb,False)
  seq=u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/Primary_Fire_Fast')
  # The phase montage owns independent sections. Do not flatten it back into the legacy loop.
  if not d.get_editor_property('use_bow_phase_timeline'):
   assert L.configure_sparrow_cyclic_montage(m,seq,.4,5)
  d.set_editor_properties(dict(arrow_count=5,arrow_interval=.24,play_rate=2.5,arrow_arc_height=16.,arrow_lateral_spread=18.))
  assert E.save_loaded_asset(m,False)
 else:d.set_editor_property('arrow_count',1)
 assert E.save_loaded_asset(d,False)
 r[name]={'cost':d.resource_cost,'cooldown':d.cooldown_seconds,'arrows':d.arrow_count,'interval':d.arrow_interval,'play_rate':d.play_rate,'montage_length':d.montage.get_play_length(),'mode':d.get_editor_property('toggle_primary_attack_mode')}
Path(u.Paths.project_saved_dir(),'RogueCore','configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8')
if os.environ.get('UMBRA_CORE_SMOKE')=='1':
 script=Path(u.Paths.project_dir())/'Scripts/smoke_rogue_core.py'
 exec(compile(script.read_text(encoding='utf8'),str(script),'exec'),{})
else:u.SystemLibrary.quit_editor()
