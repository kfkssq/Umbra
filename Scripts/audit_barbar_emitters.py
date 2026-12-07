import unreal as u
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SlashWaveVFX'
for name in ['PS_Projectile_Ground','PS_Projectile_Slash']:
 s=u.load_asset('/Game/Asset/Barbar/Particles/Projectiles/'+name)
 (out/(name+'-emitters.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(s,[]),encoding='utf8')
mesh=u.load_asset('/Game/Asset/Barbar/Meshes/Projectiles/SM_Projectile_Ground')
task=u.AssetExportTask();task.object=mesh;task.filename=str((out/'wave-mesh.obj').resolve());task.automated=True;task.prompt=False;task.replace_identical=True
assert u.Exporter.run_asset_export_task(task)
