import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'OrbitElemental'
rows=[]
for name in ['NS_OrbitSword_RedTrail','NS_OrbitSword_RedAura']:
 a=u.load_asset('/Game/Skills/Greystone/FX/'+name);assert a
 (out/(name+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(a,[]),encoding='utf-8')
 t=u.AssetExportTask();t.set_editor_properties(dict(object=a,filename=str(out/(name+'.t3d')),automated=True,prompt=False,replace_identical=True,exporter=u.ObjectExporterT3D()));assert u.Exporter.run_asset_export_task(t)
d=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm');(out/'configured.json').write_text(json.dumps(dict(trail=d.orbit_trail_niagara.get_path_name(),body=d.orbit_sword_niagara.get_path_name(),overlay=d.orbit_sword_overlay.get_path_name(),color=str(d.orbit_enchant_color),duration=d.orbit_duration,cleanup=d.orbit_trail_cleanup_delay),indent=2),encoding='utf-8')
