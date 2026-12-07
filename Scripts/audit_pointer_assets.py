import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_dir())/'Saved/PointerFeedback'
assets=[]
for name in ['Cursor_Attack','G_Cursor_Attack','Cursor_Move1','Cursor_Move2']:
 a=u.load_asset('/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/Cursors/'+name)
 assets.append(dict(name=name,type=a.get_class().get_name() if a else None))
 if isinstance(a,u.Texture2D):
  task=u.AssetExportTask();task.object=a;task.filename=str(out/(name+'.png'));task.automated=True;task.prompt=False;task.exporter=u.TextureExporterPNG();u.Exporter.run_asset_export_task(task)
(out/'audit.json').write_text(json.dumps(assets,indent=2))

