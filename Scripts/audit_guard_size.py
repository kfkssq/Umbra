import unreal as u,json
from pathlib import Path
base='/Game/Asset/FANVFXCollection2/5_ParticleSystem/Shield/Shield_01/P_Shield_01_01.P_Shield_01_01';p=u.load_asset(base);r={}
for cls,prop in [('ParticleModuleSize','StartSize'),('ParticleModuleLocation','StartLocation')]:
 for i in range(4):
  name=cls+'_'+str(i);o=u.find_object(None,base+':'+name)
  if not o:continue
  try:
   dist=o.get_editor_property(prop).get_editor_property('Distribution');r[name]={}
   for key in ['Constant','Min','Max']:
    try:r[name][key]=str(dist.get_editor_property(key))
    except:pass
  except Exception as e:r[name]=str(e)
Path(u.Paths.project_saved_dir(),'GuardShield/size-values.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
